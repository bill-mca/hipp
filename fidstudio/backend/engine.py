"""engine.py -- shared HIPP fiducial detection / principal-point scoring library.

This is the refactored core of scripts/evaluate_hipp.py (T53). Both the CLI
(scripts/evaluate_hipp.py) and the Fiducial Studio web backend import from here,
so the numbers the UI shows are exactly the numbers the CLI produces.

The detection approach (proven on CAC80 / SO345):
  * CLEAN templates: CLAHE + linear stretch only, NO threshold_and_add_noise.
  * POSITION-based outlier rejection (median +/- N px), not the score gate.
  * Per-corner templates (asymmetric film edges), windowed match_template,
    opposing-pair midpoint principal point.

Drives HIPP's own functions (define_corner_windows / define_midside_windows /
match_template) so behaviour tracks the library. Run inside the HIPP venv.
"""
import os

import cv2
import numpy as np

import hipp.core
import hipp.image

CORNERS = ["tl", "tr", "br", "bl"]
MIDSIDES = ["left", "top", "right", "bottom"]
CORNER_PAIRS = [("tl", "br"), ("tr", "bl")]
MIDSIDE_PAIRS = [("left", "right"), ("top", "bottom")]

# overlay colours (BGR)
RED = (60, 60, 255)      # corners
CYAN = (255, 255, 0)     # mid-sides
GREEN = (0, 255, 0)      # principal point
GREY = (90, 90, 90)


# --------------------------------------------------------------------------- #
# image cleaning  (the transform applied to BOTH templates and search frames)
# --------------------------------------------------------------------------- #
def clean(a, clahe_clip=2.0, clahe_tile=(8, 8), stretch=(0.1, 99.9)):
    """The preprocessing HIPP applies to its search images -- match templates to it.

    Defaults reproduce scripts/evaluate_hipp.py exactly (CLI parity). The web
    backend may pass tuned CLAHE / stretch parameters."""
    eq = hipp.image.clahe_equalize_image(a, clipLimit=clahe_clip, tileGridSize=tuple(clahe_tile))
    return hipp.image.img_linear_stretch(eq, min_max=tuple(stretch))


def load(path):
    a = cv2.imread(os.path.expanduser(path), cv2.IMREAD_GRAYSCALE)
    if a is None:
        raise FileNotFoundError(f"could not read {path}")
    return a


# --------------------------------------------------------------------------- #
# template construction  (one clean template per fiducial)
# --------------------------------------------------------------------------- #
def build_corner_templates(ref, pts, half, outdir=None):
    """One clean template per corner (asymmetric film edges -> not one-fits-all)."""
    tpl = {}
    for k, (x, y) in pts.items():
        t = ref[y - half:y + half, x - half:x + half].copy()
        tpl[k] = (t, (half, half))   # (template, cross offset within template)
        if outdir:
            cv2.imwrite(os.path.join(outdir, f"tpl_corner_{k}.png"), t)
    return tpl


def build_midside_templates(ref, pts, d, outdir=None):
    """Clean templates with HIPP's crop geometry (cross at the edge HIPP expects).

    Suits a cross/mark sitting at the inner edge of the film rebate (e.g. CAC80
    mid-side crosses-on-bright-patches)."""
    lx, ly = pts["left"]
    tx, ty = pts["top"]
    rx, ry = pts["right"]
    bx, by = pts["bottom"]
    tpl = {
        "left":   (ref[ly - 2 * d:ly + 2 * d, lx - d:lx],     (d, 2 * d)),
        "top":    (ref[ty - d:ty, tx - 2 * d:tx + 2 * d],     (2 * d, d)),
        "right":  (ref[ry - 2 * d:ry + 2 * d, rx:rx + d],     (0, 2 * d)),
        "bottom": (ref[by:by + d, bx - 2 * d:bx + 2 * d],     (2 * d, 0)),
    }
    if outdir:
        for k, (t, _) in tpl.items():
            cv2.imwrite(os.path.join(outdir, f"tpl_midside_{k}.png"), t)
    return tpl


def build_midside_box_templates(ref, pts, half, outdir=None):
    """One clean symmetric box template per mid-side mark, fiducial point at centre.

    Suits a point-like mark sitting mid-rebate rather than at the inner edge --
    e.g. SO345's wedge/spike apexes that poke from the image into the film border."""
    H, W = ref.shape
    tpl = {}
    for k, (x, y) in pts.items():
        x0, x1 = max(0, x - half), min(W, x + half)
        y0, y1 = max(0, y - half), min(H, y + half)
        t = ref[y0:y1, x0:x1].copy()
        tpl[k] = (t, (x - x0, y - y0))   # (template, fiducial offset within template)
        if outdir:
            cv2.imwrite(os.path.join(outdir, f"tpl_midside_{k}.png"), t)
    return tpl


def build_templates(ref, corner_pts, midside_pts, cfg, outdir=None):
    """Build whichever fiducial groups the config provides. Returns (corner_tpl, midside_tpl)."""
    corner_tpl = (build_corner_templates(ref, corner_pts, cfg.get("corner_half", 400), outdir)
                  if corner_pts else None)
    if midside_pts:
        if cfg.get("midside_template", "strip") == "box":
            midside_tpl = build_midside_box_templates(ref, midside_pts, cfg.get("midside_half", 300), outdir)
        else:
            midside_tpl = build_midside_templates(ref, midside_pts, cfg.get("midside_buffer", 250), outdir)
    else:
        midside_tpl = None
    return corner_tpl, midside_tpl


# --------------------------------------------------------------------------- #
# detection
# --------------------------------------------------------------------------- #
def match_in_window(a, tpl, off, window):
    y0, y1, x0, x1 = window
    loc, score = hipp.core.match_template(a[y0:y1, x0:x1], tpl)  # loc=(y,x) top-left
    return int(x0 + loc[1] + off[0]), int(y0 + loc[0] + off[1]), float(score)


def tight_window(a, pt, tpl, margin):
    """Search window = reference fiducial +/- margin (plus template extent), clamped.

    Constrains the search to a margin around the reference position to prevent the
    confident-but-wrong along-edge runaway HIPP's quarter-frame windows invite on
    rigid cones (e.g. SO345's black rebate)."""
    x, y = pt
    th, tw = tpl.shape
    H, W = a.shape
    return (max(0, y - margin - th), min(H, y + margin + th),
            max(0, x - margin - tw), min(W, x + margin + tw))


def detect(a, corner_tpl, midside_tpl, corner_pts=None, midside_pts=None, margin=None):
    res = {}
    if corner_tpl:
        windows = ([tight_window(a, corner_pts[n], corner_tpl[n][0], margin)
                    for n in CORNERS] if margin
                   else hipp.core.define_corner_windows(a))
        for name, w in zip(CORNERS, windows):
            t, off = corner_tpl[name]
            res[name] = match_in_window(a, t, off, w)
    if midside_tpl:
        windows = ([tight_window(a, midside_pts[n], midside_tpl[n][0], margin)
                    for n in MIDSIDES] if margin
                   else hipp.core.define_midside_windows(a))
        for name, w in zip(MIDSIDES, windows):
            t, off = midside_tpl[name]
            res[name] = match_in_window(a, t, off, w)
    return res


# --------------------------------------------------------------------------- #
# principal point & scatter
# --------------------------------------------------------------------------- #
def pp_from_pairs(positions, pairs):
    """positions: {name:(x,y)}. PP = mean of opposing-pair midpoints. None if no pair."""
    mids = []
    for a_, b_ in pairs:
        if a_ in positions and b_ in positions:
            pa, pb = positions[a_], positions[b_]
            mids.append(((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2))
    if not mids:
        return None
    return (float(np.mean([m[0] for m in mids])), float(np.mean([m[1] for m in mids])))


def reject_by_position(all_pos, names, thresh):
    """Return per-frame kept-position dicts after rejecting > thresh px from median."""
    arr = {n: np.array([fp[n][:2] for fp in all_pos], float) for n in names}  # (nframes,2) x,y
    med = {n: np.median(arr[n], axis=0) for n in names}
    kept, n_rej = [], 0
    for i in range(len(all_pos)):
        keep = {}
        for n in names:
            if np.hypot(*(arr[n][i] - med[n])) <= thresh:
                keep[n] = (arr[n][i][0], arr[n][i][1])
            else:
                n_rej += 1
        kept.append(keep)
    return kept, n_rej


def scatter(pps):
    pps = np.array([p for p in pps if p is not None], float)
    if len(pps) == 0:
        return None
    x, y = pps[:, 0], pps[:, 1]
    mx, my = x.mean(), y.mean()
    r = np.hypot(x - mx, y - my)
    return {"n": int(len(pps)), "pp_mean": [round(mx, 1), round(my, 1)],
            "pp_x_std": round(float(x.std()), 2), "pp_y_std": round(float(y.std()), 2),
            "pp_x_range": round(float(np.ptp(x)), 1), "pp_y_range": round(float(np.ptp(y)), 1),
            "pp_radial_rms": round(float(np.sqrt((r ** 2).mean())), 1),
            "pp_radial_max": round(float(r.max()), 1),
            "pps": [[round(float(px), 1), round(float(py), 1)] for px, py in zip(x, y)]}


# --------------------------------------------------------------------------- #
# overlay rendering  (lifted from qc_composite.py)
# --------------------------------------------------------------------------- #
def draw_point_marker(img, x, y, colour, r=9, gap=4, thick=1):
    """Cross-hair with a centre gap (so the actual mark stays visible) + circle."""
    x, y = int(round(x)), int(round(y))
    cv2.line(img, (x - r, y), (x - gap, y), colour, thick, cv2.LINE_AA)
    cv2.line(img, (x + gap, y), (x + r, y), colour, thick, cv2.LINE_AA)
    cv2.line(img, (x, y - r), (x, y - gap), colour, thick, cv2.LINE_AA)
    cv2.line(img, (x, y + gap), (x, y + r), colour, thick, cv2.LINE_AA)
    cv2.circle(img, (x, y), r + 3, colour, thick, cv2.LINE_AA)


def label(img, text, org, colour=(255, 255, 255), scale=0.45, thick=1):
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale,
                (0, 0, 0), thick + 2, cv2.LINE_AA)
    cv2.putText(img, text, org, cv2.FONT_HERSHEY_SIMPLEX, scale,
                colour, thick, cv2.LINE_AA)


def render_qc_overlay(a_clean, res, width=1400):
    """Downsampled full-frame BGR with detected fiducials marked (the evaluate_hipp overlay)."""
    H, W = a_clean.shape
    ov = cv2.cvtColor(cv2.resize(a_clean, (width, int(width * H / W))), cv2.COLOR_GRAY2BGR)
    sx, sy = width / W, (width * H / W) / H
    for n in res:
        col = RED if n in CORNERS else CYAN
        cv2.drawMarker(ov, (int(res[n][0] * sx), int(res[n][1] * sy)), col, cv2.MARKER_CROSS, 20, 2)
    return ov


# --------------------------------------------------------------------------- #
# top-level cohort evaluation  (drives the CLI and the web "full evaluate" job)
# --------------------------------------------------------------------------- #
def run_evaluation(cfg, outdir=None, write_qc=True, progress=None):
    """Evaluate a cohort. Returns the results dict ({summary, per_frame}).

    cfg: the evaluate_hipp.py config dict.
    outdir: if set, write template PNGs + qc/ overlays + results.json there.
    progress: optional callback(done, total, frame_name) for live job updates.
    """
    thresh = cfg.get("position_reject_px", 150)
    margin = cfg.get("search_margin_px")
    clahe_clip = cfg.get("clahe_clip", 2.0)
    clahe_tile = cfg.get("clahe_tile", (8, 8))
    stretch = cfg.get("stretch", (0.1, 99.9))

    def _clean(a):
        return clean(a, clahe_clip, clahe_tile, stretch)

    fid = cfg["fiducials"]
    corner_pts = {k: tuple(v) for k, v in fid.get("corner", {}).items()} or None
    midside_pts = {k: tuple(v) for k, v in fid.get("midside", {}).items()} or None

    qcdir = None
    if outdir:
        os.makedirs(outdir, exist_ok=True)
        if write_qc:
            qcdir = os.path.join(outdir, "qc")
            os.makedirs(qcdir, exist_ok=True)

    ref = _clean(load(cfg["reference"]))
    H, W = ref.shape
    corner_tpl, midside_tpl = build_templates(ref, corner_pts, midside_pts, cfg, outdir)

    frames = cfg["frames"]
    total = len(frames)
    all_pos, per_frame = [], []
    for i, fp in enumerate(frames):
        a = _clean(load(fp))
        res = detect(a, corner_tpl, midside_tpl, corner_pts, midside_pts, margin)
        pos = {n: (res[n][0], res[n][1]) for n in res}
        all_pos.append({**pos})
        name = os.path.basename(fp)
        per_frame.append({"frame": name,
                          "scores": {n: round(res[n][2], 3) for n in res},
                          "positions": {n: [round(res[n][0], 1), round(res[n][1], 1)] for n in res}})
        if qcdir:
            cv2.imwrite(os.path.join(qcdir, f"qc_{name}.png"), render_qc_overlay(a, res))
        if progress:
            progress(i + 1, total, name)

    summary = {"image_size": [W, H], "image_centre": [round(W / 2, 1), round(H / 2, 1)],
               "position_reject_px": thresh, "search_margin_px": margin,
               "n_frames": total, "configs": {}}

    def evaluate(cfg_name, names, pairs):
        if not all_pos or not all(n in all_pos[0] for n in names):
            return
        kept, n_rej = reject_by_position(all_pos, names, thresh)
        pps = [pp_from_pairs(kept[i], pairs) for i in range(total)]
        s = scatter(pps)
        if s:
            s["n_fiducials_position_rejected"] = n_rej
            summary["configs"][cfg_name] = s

    if corner_tpl:
        evaluate("corner4", CORNERS, CORNER_PAIRS)
    if midside_tpl:
        evaluate("midside4", MIDSIDES, MIDSIDE_PAIRS)
    if corner_tpl and midside_tpl:
        evaluate("all8", CORNERS + MIDSIDES, CORNER_PAIRS + MIDSIDE_PAIRS)

    out = {"summary": summary, "per_frame": per_frame}
    if outdir:
        import json
        with open(os.path.join(outdir, "results.json"), "w") as f:
            json.dump(out, f, indent=2)
    return out
