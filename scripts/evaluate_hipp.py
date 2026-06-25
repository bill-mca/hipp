#!/usr/bin/env python3
"""
evaluate_hipp.py -- test HIPP fiducial detection / principal-point recovery on a
GA cohort, and measure whether the result is trustworthy.

Drives HIPP's own functions (define_corner_windows / define_midside_windows /
slice_image_frame / match_template, and the opposing-pair midpoint PP math) but
with the two cohort-appropriate fixes found in T53:
  * CLEAN templates (CLAHE + linear stretch only, NO threshold_and_add_noise)
  * POSITION-based outlier rejection (median +/- N px), not the score gate

Evaluates whichever fiducial groups the config provides (corner, midside) plus the
combined all-8 config, reports principal-point repeatability, and writes QC
overlays. Run inside the HIPP venv (see docs/hipp-new-imageset-runbook.md).

Config JSON:
{
  "frames":   ["/path/f1.tif", "..."],          # frames to evaluate
  "reference":"/path/fref.tif",                  # frame to cut templates from
  "fiducials": {
     "corner":  {"tl":[x,y],"tr":[x,y],"br":[x,y],"bl":[x,y]},
     "midside": {"left":[x,y],"top":[x,y],"right":[x,y],"bottom":[x,y]}
  },
  "corner_half": 400,            # optional, corner template half-size (px)
  "midside_template": "strip",   # optional, "strip" (mark at rebate inner edge,
                                 #   e.g. CAC80) or "box" (point-like mark mid-rebate,
                                 #   e.g. SO345 wedge apex). default "strip".
  "midside_buffer": 250,         # optional, mid-side strip template extent (px)
  "midside_half": 300,           # optional, mid-side box template half-size (px)
  "search_margin_px": 200,       # optional; if set, search a tight window this far
                                 #   around each reference fiducial instead of HIPP's
                                 #   quarter-frame windows. Use for rigid cones whose
                                 #   interior orientation barely moves (e.g. SO345),
                                 #   where the wide window invites along-edge runaway.
  "position_reject_px": 150      # optional, outlier rejection radius (px)
}
"""
import argparse
import json
import os

import cv2
import hipp.core
import hipp.image
import numpy as np


def clean(a):
    """The preprocessing HIPP applies to its search images -- match templates to it."""
    return hipp.image.img_linear_stretch(hipp.image.clahe_equalize_image(a))


def load(path):
    a = cv2.imread(os.path.expanduser(path), cv2.IMREAD_GRAYSCALE)
    if a is None:
        raise SystemExit(f"could not read {path}")
    return a


def build_corner_templates(ref, pts, half, outdir):
    """One clean template per corner (asymmetric film edges -> not one-fits-all)."""
    tpl = {}
    for k, (x, y) in pts.items():
        t = ref[y - half:y + half, x - half:x + half].copy()
        tpl[k] = (t, (half, half))   # (template, cross offset within template)
        cv2.imwrite(os.path.join(outdir, f"tpl_corner_{k}.png"), t)
    return tpl


def build_midside_templates(ref, pts, d, outdir):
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
    for k, (t, _) in tpl.items():
        cv2.imwrite(os.path.join(outdir, f"tpl_midside_{k}.png"), t)
    return tpl


def build_midside_box_templates(ref, pts, half, outdir):
    """One clean symmetric box template per mid-side mark, fiducial point at centre.

    Suits a point-like mark sitting mid-rebate rather than at the inner edge --
    e.g. SO345's wedge/spike apexes that poke from the image into the film border.
    Same geometry as the corner builder, but driven by the mid-side coordinates and
    searched in HIPP's mid-side windows."""
    H, W = ref.shape
    tpl = {}
    for k, (x, y) in pts.items():
        # Clamp to image bounds: these apexes sit right at the frame edge, so a
        # symmetric box runs off three of four sides. Offset is the apex position
        # within the (clamped) template so match_in_window still recovers the apex.
        x0, x1 = max(0, x - half), min(W, x + half)
        y0, y1 = max(0, y - half), min(H, y + half)
        t = ref[y0:y1, x0:x1].copy()
        tpl[k] = (t, (x - x0, y - y0))   # (template, fiducial offset within template)
        cv2.imwrite(os.path.join(outdir, f"tpl_midside_{k}.png"), t)
    return tpl


def match_in_window(a, tpl, off, window):
    y0, y1, x0, x1 = window
    loc, score = hipp.core.match_template(a[y0:y1, x0:x1], tpl)  # loc=(y,x) top-left
    return int(x0 + loc[1] + off[0]), int(y0 + loc[0] + off[1]), float(score)


def tight_window(a, pt, tpl, margin):
    """Search window = reference fiducial +/- margin (plus template extent), clamped.

    HIPP's define_*_windows are quarter-frame; on a rigid cone whose interior
    orientation barely moves frame-to-frame, that wide a window lets matchTemplate
    lock onto self-similar background (e.g. SO345's black rebate) far from the mark.
    Constraining the search to a margin around the reference position prevents those
    confident-but-wrong matches at source."""
    x, y = pt
    th, tw = tpl.shape
    H, W = a.shape
    return (max(0, y - margin - th), min(H, y + margin + th),
            max(0, x - margin - tw), min(W, x + margin + tw))


def detect(a, corner_tpl, midside_tpl, corner_pts=None, midside_pts=None, margin=None):
    res = {}
    if corner_tpl:
        windows = ([tight_window(a, corner_pts[n], corner_tpl[n][0], margin)
                    for n in ["tl", "tr", "br", "bl"]] if margin
                   else hipp.core.define_corner_windows(a))
        for name, w in zip(["tl", "tr", "br", "bl"], windows):
            t, off = corner_tpl[name]
            res[name] = match_in_window(a, t, off, w)
    if midside_tpl:
        windows = ([tight_window(a, midside_pts[n], midside_tpl[n][0], margin)
                    for n in ["left", "top", "right", "bottom"]] if margin
                   else hipp.core.define_midside_windows(a))
        for name, w in zip(["left", "top", "right", "bottom"], windows):
            t, off = midside_tpl[name]
            res[name] = match_in_window(a, t, off, w)
    return res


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
            "pp_radial_max": round(float(r.max()), 1)}


CORNER_PAIRS = [("tl", "br"), ("tr", "bl")]
MIDSIDE_PAIRS = [("left", "right"), ("top", "bottom")]


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, help="cohort JSON config")
    ap.add_argument("--out", required=True, help="output directory")
    args = ap.parse_args()

    cfg = json.load(open(os.path.expanduser(args.config)))
    os.makedirs(args.out, exist_ok=True)
    qc = os.path.join(args.out, "qc")
    os.makedirs(qc, exist_ok=True)
    thresh = cfg.get("position_reject_px", 150)
    margin = cfg.get("search_margin_px")   # None -> HIPP quarter-frame windows

    fid = cfg["fiducials"]
    corner_pts = {k: tuple(v) for k, v in fid.get("corner", {}).items()} or None
    midside_pts = {k: tuple(v) for k, v in fid.get("midside", {}).items()} or None

    ref = clean(load(cfg["reference"]))
    H, W = ref.shape
    corner_tpl = build_corner_templates(ref, corner_pts, cfg.get("corner_half", 400), args.out) if corner_pts else None
    if midside_pts:
        if cfg.get("midside_template", "strip") == "box":
            midside_tpl = build_midside_box_templates(ref, midside_pts, cfg.get("midside_half", 300), args.out)
        else:
            midside_tpl = build_midside_templates(ref, midside_pts, cfg.get("midside_buffer", 250), args.out)
    else:
        midside_tpl = None

    frames = cfg["frames"]
    all_pos, per_frame = [], []
    for fp in frames:
        a = clean(load(fp))
        res = detect(a, corner_tpl, midside_tpl, corner_pts, midside_pts, margin)
        pos = {n: (res[n][0], res[n][1]) for n in res}
        all_pos.append({**pos})
        per_frame.append({"frame": os.path.basename(fp),
                          "scores": {n: round(res[n][2], 3) for n in res},
                          "positions": {n: [round(res[n][0], 1), round(res[n][1], 1)] for n in res}})

        # QC overlay
        ov = cv2.cvtColor(cv2.resize(a, (1400, int(1400 * H / W))), cv2.COLOR_GRAY2BGR)
        sx, sy = 1400 / W, (1400 * H / W) / H
        for n in res:
            col = (0, 0, 255) if n in ("tl", "tr", "br", "bl") else (255, 255, 0)
            cv2.drawMarker(ov, (int(res[n][0] * sx), int(res[n][1] * sy)), col, cv2.MARKER_CROSS, 20, 2)
        cv2.imwrite(os.path.join(qc, f"qc_{os.path.basename(fp)}.png"), ov)

    # principal points per config, with position-based rejection
    summary = {"image_size": [W, H], "image_centre": [round(W / 2, 1), round(H / 2, 1)],
               "position_reject_px": thresh, "search_margin_px": margin,
               "n_frames": len(frames), "configs": {}}

    def evaluate(name, names, pairs):
        if not all(n in all_pos[0] for n in names):
            return
        kept, n_rej = reject_by_position(all_pos, names, thresh)
        pps = [pp_from_pairs(kept[i], pairs) for i in range(len(frames))]
        s = scatter(pps)
        if s:
            s["n_fiducials_position_rejected"] = n_rej
            summary["configs"][name] = s

    if corner_tpl:
        evaluate("corner4", ["tl", "tr", "br", "bl"], CORNER_PAIRS)
    if midside_tpl:
        evaluate("midside4", ["left", "top", "right", "bottom"], MIDSIDE_PAIRS)
    if corner_tpl and midside_tpl:
        evaluate("all8", ["tl", "tr", "br", "bl", "left", "top", "right", "bottom"],
                 CORNER_PAIRS + MIDSIDE_PAIRS)

    out = {"summary": summary, "per_frame": per_frame}
    with open(os.path.join(args.out, "results.json"), "w") as f:
        json.dump(out, f, indent=2)

    # human-readable
    print(f"\nimage {W}x{H}, centre ({W//2},{H//2}), {len(frames)} frames, reject>{thresh}px\n")
    print(f"{'config':10s} {'radial_rms':>11s} {'radial_max':>11s} {'pp_mean':>16s} {'rejected':>9s}")
    for name, s in summary["configs"].items():
        print(f"{name:10s} {s['pp_radial_rms']:11.1f} {s['pp_radial_max']:11.1f} "
              f"{str(s['pp_mean']):>16s} {s['n_fiducials_position_rejected']:9d}")
    print(f"\nwrote {args.out}/results.json and QC overlays in {qc}/")
    print("Check: corner should beat midside; PP mean near image centre; open the QC overlays.")


if __name__ == "__main__":
    main()
