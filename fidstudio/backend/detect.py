"""detect.py -- build per-fiducial templates from the web TemplateSet model and run
detection / scoring. Bridges the rich UI model (per-fiducial box + center + post-
processing) onto the proven engine primitives (windows, match_template, PP scatter).
"""
import os

import cv2
import numpy as np

from . import cache, engine

CORNERS = engine.CORNERS
MIDSIDES = engine.MIDSIDES


# --------------------------------------------------------------------------- #
# template post-processing (the four UI controls)
# --------------------------------------------------------------------------- #
def _fill_holes(binary):
    """Fill enclosed background holes in a binary (0/255) mark."""
    h, w = binary.shape
    ff = binary.copy()
    mask = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 255)          # flood background from a corner
    holes = cv2.bitwise_not(ff)                    # interior holes only
    return cv2.bitwise_or(binary, holes)


def process_template(patch, proc):
    """Apply threshold -> morphology -> mask -> invert to a template patch."""
    out = np.ascontiguousarray(patch, dtype=np.uint8)
    proc = proc or {}

    th = proc.get("threshold")
    if th:
        if th.get("mode") == "otsu":
            _, out = cv2.threshold(out, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        else:
            _, out = cv2.threshold(out, int(th.get("level", 128)), 255, cv2.THRESH_BINARY)

    morph = proc.get("morph")
    if morph:
        k = max(1, int(morph.get("ksize", 3)))
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        op = {"close": cv2.MORPH_CLOSE, "open": cv2.MORPH_OPEN,
              "dilate": cv2.MORPH_DILATE, "erode": cv2.MORPH_ERODE}[morph.get("op", "close")]
        out = cv2.morphologyEx(out, op, kernel, iterations=int(morph.get("iter", 1)))
        if morph.get("fill_holes"):
            out = _fill_holes(out)

    for m in proc.get("masks", []):
        x0, y0 = max(0, int(m["x0"])), max(0, int(m["y0"]))
        x1, y1 = int(m["x1"]), int(m["y1"])
        out[y0:y1, x0:x1] = 0

    if proc.get("invert"):
        out = 255 - out
    return out


def build_template_patch(ref_clean, box, proc):
    """Cut `box` from the cleaned reference and post-process it -> uint8 template."""
    H, W = ref_clean.shape
    x0, y0, x1, y1 = (int(v) for v in box)
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    patch = np.asarray(ref_clean[y0:y1, x0:x1])
    return process_template(patch, proc), (x0, y0)


# --------------------------------------------------------------------------- #
# build the whole set's templates + detection
# --------------------------------------------------------------------------- #
def build_set_templates(ts, ref_clean, scale=1.0):
    """{name: {tpl, off, center, group}} from a TemplateSet dict. `scale` downsamples."""
    templates = {}
    for f in ts["fiducials"]:
        tpl, (x0, y0) = build_template_patch(ref_clean, f["box"], f.get("proc"))
        cx, cy = float(f["center"][0]), float(f["center"][1])
        if scale != 1.0:
            tpl = cv2.resize(tpl, (max(1, round(tpl.shape[1] * scale)), max(1, round(tpl.shape[0] * scale))),
                             interpolation=cv2.INTER_AREA)
        off = ((cx - x0) * scale, (cy - y0) * scale)
        templates[f["name"]] = {"tpl": tpl, "off": off, "center": (cx * scale, cy * scale), "group": f["group"]}
    return templates


def _window_for(name, a):
    if name in CORNERS:
        return engine.hipp.core.define_corner_windows(a)[CORNERS.index(name)]
    return engine.hipp.core.define_midside_windows(a)[MIDSIDES.index(name)]


def detect_set(a_clean, templates, margin=None, scale=1.0):
    """Detect each defined fiducial. Returns {name: (x, y, score)} in FULL-RES px."""
    res = {}
    inv = 1.0 / scale
    for name, t in templates.items():
        if margin:
            w = engine.tight_window(a_clean, t["center"], t["tpl"], margin * scale)
        else:
            w = _window_for(name, a_clean)
        x, y, s = engine.match_in_window(a_clean, t["tpl"], t["off"], w)
        res[name] = (x * inv, y * inv, s)   # back to full-res coords
    return res


# --------------------------------------------------------------------------- #
# test (a couple of held-out frames) and full cohort evaluation
# --------------------------------------------------------------------------- #
def run_test(ts, frames, reject_px=None):
    """frames: [{id, name, path}]. Returns per-frame per-fiducial score/position/ok."""
    reject = reject_px if reject_px is not None else ts.get("position_reject_px", 150)
    ref = cache.get_clean(_path_of(ts["reference_id"]), ts["clean"])
    templates = build_set_templates(ts, ref)
    centers = {f["name"]: f["center"] for f in ts["fiducials"]}
    margin = ts.get("search_margin_px")

    out = []
    for fr in frames:
        a = cache.get_clean(fr["path"], ts["clean"])
        res = detect_set(a, templates, margin)
        fids = {}
        for n, (x, y, s) in res.items():
            cx, cy = centers[n]
            ok = float(np.hypot(x - cx, y - cy)) <= reject
            fids[n] = {"score": round(s, 3), "position": [round(x, 1), round(y, 1)], "ok": ok}
        out.append({"frame_id": fr["id"], "name": fr["name"], "fids": fids})
    return {"frames": out}


def run_full_eval(ts, frames, outdir, progress=None, downsample=None):
    """Score the whole cohort; write QC overlays; return engine-shaped results dict."""
    os.makedirs(outdir, exist_ok=True)
    ref_full = cache.get_clean(_path_of(ts["reference_id"]), ts["clean"])
    H, W = ref_full.shape
    scale = 1.0
    if downsample and downsample < W:
        scale = downsample / W

    ref = ref_full if scale == 1.0 else cv2.resize(np.asarray(ref_full),
                                                   (round(W * scale), round(H * scale)), interpolation=cv2.INTER_AREA)
    templates = build_set_templates(ts, ref, scale=scale)
    margin = ts.get("search_margin_px")
    thresh = ts.get("position_reject_px", 150)

    present = [f["name"] for f in ts["fiducials"]]
    total = len(frames)
    all_pos, per_frame, overlays = [], [], []
    for i, fr in enumerate(frames):
        a_full = cache.get_clean(fr["path"], ts["clean"])
        a = a_full if scale == 1.0 else cv2.resize(np.asarray(a_full),
                                                   (round(a_full.shape[1] * scale), round(a_full.shape[0] * scale)),
                                                   interpolation=cv2.INTER_AREA)
        res = detect_set(a, templates, margin, scale=scale)
        pos = {n: (res[n][0], res[n][1]) for n in res}
        all_pos.append(pos)
        per_frame.append({"frame": fr["name"],
                          "scores": {n: round(res[n][2], 3) for n in res},
                          "positions": {n: [round(res[n][0], 1), round(res[n][1], 1)] for n in res}})
        # overlay drawn on the full-res cleaned frame
        ov = engine.render_qc_overlay(np.asarray(a_full), {n: (res[n][0], res[n][1], res[n][2]) for n in res})
        oname = f"qc_{fr['name']}.png"
        cv2.imwrite(os.path.join(outdir, oname), ov)
        overlays.append(oname)
        if progress:
            progress(i + 1, total, fr["name"])

    summary = {"image_size": [W, H], "image_centre": [round(W / 2, 1), round(H / 2, 1)],
               "position_reject_px": thresh, "search_margin_px": margin,
               "n_frames": total, "configs": {}}

    def evaluate(cfg_name, names, pairs):
        if not all(n in present for n in names):
            return
        kept, n_rej = engine.reject_by_position(all_pos, names, thresh)
        pps = [engine.pp_from_pairs(kept[i], pairs) for i in range(total)]
        s = engine.scatter(pps)
        if s:
            s["n_fiducials_position_rejected"] = n_rej
            summary["configs"][cfg_name] = s

    evaluate("corner4", CORNERS, engine.CORNER_PAIRS)
    evaluate("midside4", MIDSIDES, engine.MIDSIDE_PAIRS)
    evaluate("all8", CORNERS + MIDSIDES, engine.CORNER_PAIRS + engine.MIDSIDE_PAIRS)

    return {"summary": summary, "per_frame": per_frame, "overlay_files": overlays}


# late import to avoid a cycle at module load
def _path_of(fid):
    from . import imagesets
    return imagesets.path_for(fid)
