#!/usr/bin/env python
"""SVY1358 fiducial detection (Session 11).

SVY1358 is the 8-bit, ~15104^2 member of the SVY set and a DIFFERENT camera
from the 16-bit SVY306/SVY447. Its layout is an 8-mark reseau-style set of thin
DARK '+' crosses printed into the exposed image just inside the film rebate:
4 corner crosses (~395 px in from each film edge) + 4 mid-side crosses (~195 px
in from their one edge, centred on the perpendicular axis).

Detection strategy
------------------
* Black-hat preprocess (kernel 25, pre-blur 1.5) lifts the thin dark cross arms
  to bright on a dark field; broad terrain / canopy is suppressed.
* A synthetic bright '+' (arms ~180 px, 9 px thick) is NCC-matched in each
  window. Unlike a raw line-projection, a '+'-shaped matched filter responds to
  the ARM JUNCTION, so it does not lock onto the long straight film-rebate edge
  (the failure mode of column/row projection on these frames).
* Windows are ANCHORED to the per-mark local content boundary + a fixed inset,
  not to a fixed frame fraction. The film sits slightly rotated/mis-framed in
  the scan (thin top rebate, thick bottom), so a fixed-fraction window near the
  top corners swallows the tilted rebate edge; a boundary-anchored window stays
  fully inside the exposed image on every frame.

Geometry (opposing distances, angles, principal point) is the convergence
check, per docs/fiducial-detection-guidelines.md.
"""
import os, sys, glob, json
import numpy as np, cv2, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hap_fiducials import load_gray8, preprocess, _parabolic_subpixel
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hipp

FRAMES = sorted(glob.glob("/home/bilby/hap-frames/SVY/SVY1358/SVY1358_frame*.tif"))
OUTDIR = "workspace/hap_eval_SVY1358"
CUT = 14          # rebate/content brightness cutoff (raw uint8)
CORNER_INSET = 395
MID_INSET = 195
REACH = 250       # +/- search span around the expected inset
PAD_IN = 55       # keep template this far inside the content boundary
TR = 90           # template half-size (synth plus is 181 -> half 90)

# corner label -> (vertical edge, horizontal edge); mid label -> single edge
CORNERS = {"corner_tl": ("top", "left"), "corner_tr": ("top", "right"),
           "corner_br": ("bottom", "right"), "corner_bl": ("bottom", "left")}
MIDS = {"midside_left": "left", "midside_top": "top",
        "midside_right": "right", "midside_bottom": "bottom"}


def synth_plus(L=181, t=9):
    a = np.zeros((L, L), np.float32)
    c, h = L // 2, t // 2
    a[c - h:c + h + 1, :] = 1
    a[:, c - h:c + h + 1] = 1
    return a


TPL = synth_plus()


def boundary(raw, edge, at, strip=120):
    """Local content boundary (first/last index brighter than CUT) for `edge`,
    sampled over a +/-strip band centred on `at` (a column x for top/bottom, a
    row y for left/right). Robust to the tilted, jagged rebate line."""
    H, W = raw.shape
    if edge in ("top", "bottom"):
        prof = raw[:, max(0, at - strip):at + strip].mean(axis=1)
    else:
        prof = raw[max(0, at - strip):at + strip, :].mean(axis=0)
    prof = cv2.GaussianBlur(prof.astype(np.float32), (0, 0), 3).ravel()
    idx = np.where(prof > CUT)[0]
    if len(idx) == 0:
        return 0 if edge in ("top", "left") else (H - 1 if edge == "bottom" else W - 1)
    return int(idx.min()) if edge in ("top", "left") else int(idx.max())


def ncc(bh, win, band=0.05):
    y1, y2, x1, x2 = win
    sub = bh[y1:y2, x1:x2].astype(np.float32)
    if sub.shape[0] <= TPL.shape[0] or sub.shape[1] <= TPL.shape[1]:
        return np.nan, np.nan, 0.0
    res = cv2.matchTemplate(sub, TPL, cv2.TM_CCOEFF_NORMED)
    h, w = res.shape
    by, bx = int(h * band), int(w * band)
    reg = res[by:h - by, bx:w - bx]
    _, mv, _, ml = cv2.minMaxLoc(reg)
    px, py = ml[0] + bx, ml[1] + by
    dy, dx = _parabolic_subpixel(res, py, px)
    return y1 + py + dy + TPL.shape[0] / 2.0, x1 + px + dx + TPL.shape[1] / 2.0, float(mv)


def edge_window(raw, edge, at, inset):
    """1-D window limits (lo, hi) along the edge-perpendicular axis, anchored to
    the local content boundary for `edge` and reaching +/-REACH around `inset`."""
    b = boundary(raw, edge, at)
    if edge in ("top", "left"):
        lo = max(b + PAD_IN, b + inset - REACH)
        hi = b + inset + REACH
    else:
        hi = min(b - PAD_IN, b - inset + REACH)
        lo = b - inset - REACH
    return int(lo), int(hi)


def _win(H, W, y1, y2, x1, x2):
    return [max(0, int(y1)), min(H, int(y2)), max(0, int(x1)), min(W, int(x2))]


def detect(raw, bh):
    """Two-stage detection.

    Stage 1 anchors the marks that touch the reliable film edges (bottom, left,
    right) to their local content boundary + inset. Stage 2 predicts the
    top-row marks (top mid + both top corners) by mirroring their bottom
    counterparts across the left/right axis, then NCC-searches a small window
    there. The top film rebate on this scan is thin-to-absent (the exposed image
    can reach row 0), so the top boundary is not a trustworthy anchor; the rigid
    fiducial geometry from the reliable edges is. The NCC still localises the
    real cross independently inside the predicted window."""
    H, W = raw.shape
    cyf, cxf = H // 2, W // 2
    coords, scores = {}, {}

    # --- Stage 1: bottom/left/right mids + bottom corners (boundary-anchored) ---
    def mid(lab, edge):
        if edge in ("left", "right"):
            x1, x2 = edge_window(raw, edge, cyf, MID_INSET)
            win = _win(H, W, cyf - 300, cyf + 300, x1, x2)
        else:
            y1, y2 = edge_window(raw, edge, cxf, MID_INSET)
            win = _win(H, W, y1, y2, cxf - 300, cxf + 300)
        coords[lab], (_, _, s) = (lambda cy, cx, s: ((cy, cx), (cy, cx, s)))(*ncc(bh, win))
        scores[lab] = s

    for lab, edge in (("midside_left", "left"), ("midside_right", "right"),
                      ("midside_bottom", "bottom")):
        mid(lab, edge)

    def corner(lab, ve, he):
        gx = int(0.06 * W) if he == "left" else int(0.94 * W)
        gy = int(0.06 * H) if ve == "top" else int(0.94 * H)
        y1, y2 = edge_window(raw, ve, gx, CORNER_INSET)
        x1, x2 = edge_window(raw, he, gy, CORNER_INSET)
        cy, cx, s = ncc(bh, _win(H, W, y1, y2, x1, x2))
        coords[lab], scores[lab] = (cy, cx), s

    corner("corner_bl", "bottom", "left")
    corner("corner_br", "bottom", "right")

    # --- Stage 2: predict top row from the reliable L-R axis, mirror bottom ---
    cy_axis = (coords["midside_left"][0] + coords["midside_right"][0]) / 2.0

    def top_search(lab, pred_y, x_center, xhalf, yhalf=200):
        cy, cx, s = ncc(bh, _win(H, W, pred_y - yhalf, pred_y + yhalf,
                                 x_center - xhalf, x_center + xhalf))
        coords[lab], scores[lab] = (cy, cx), s

    top_search("midside_top", 2 * cy_axis - coords["midside_bottom"][0],
               coords["midside_bottom"][1], 300)
    # top corners: x anchored to the reliable side edge, y mirrored from bottom
    for lab, bot, he in (("corner_tl", "corner_bl", "left"),
                         ("corner_tr", "corner_br", "right")):
        x1, x2 = edge_window(raw, he, int(cy_axis), CORNER_INSET)
        pred_y = 2 * cy_axis - coords[bot][0]
        cy, cx, s = ncc(bh, _win(H, W, pred_y - 220, pred_y + 220, x1, x2))
        coords[lab], scores[lab] = (cy, cx), s
    return coords, scores


def geom(coords, labels):
    c = np.array([coords[l] for l in labels], float)
    dA, dB = hipp.qc.compute_opposing_fiducial_distances(c)
    ang = hipp.qc.compute_opposing_fiducial_intersection_angle(c)
    return float(dA), float(dB), float(ang), c


CORNER_LABELS = ["corner_tl", "corner_tr", "corner_br", "corner_bl"]
MID_LABELS = ["midside_left", "midside_top", "midside_right", "midside_bottom"]
REJECT = 0.35     # NCC below this -> mark unusable (dark cross on dark canopy)


def principal_point(coords, labels):
    from hap_fiducials import principal_point as _pp
    return _pp([coords[l] for l in labels])


def main():
    os.makedirs(f"{OUTDIR}/qc", exist_ok=True)
    rows = []
    for i, f in enumerate(FRAMES):
        raw = load_gray8(f)
        bh = preprocess(raw, "blackhat:25:1.5")
        coords, scores = detect(raw, bh)
        r = {"fileName": os.path.basename(f)}
        for l in CORNER_LABELS + MID_LABELS:
            r[f"{l}_y"], r[f"{l}_x"] = coords[l]
            r[f"{l}_score"] = scores[l]
        # mid-sides are the geometric authority; corners are a cross-check that
        # is only valid when all four survive the reject threshold.
        corners_ok = all(scores[l] >= REJECT for l in CORNER_LABELS)
        mdA, mdB, mang, _ = geom(coords, MID_LABELS)
        mpp = principal_point(coords, MID_LABELS)
        r.update(mid_distA=mdA, mid_distB=mdB, mid_angle=mang,
                 mid_pp_y=mpp[0], mid_pp_x=mpp[1], corners_ok=corners_ok)
        if corners_ok:
            cdA, cdB, cang, _ = geom(coords, CORNER_LABELS)
            cpp = principal_point(coords, CORNER_LABELS)
            r.update(corner_distA=cdA, corner_distB=cdB, corner_angle=cang,
                     corner_pp_y=cpp[0], corner_pp_x=cpp[1],
                     pp_agree=float(np.hypot(mpp[0] - cpp[0], mpp[1] - cpp[1])))
        else:
            r.update(corner_distA=np.nan, corner_distB=np.nan, corner_angle=np.nan,
                     corner_pp_y=np.nan, corner_pp_x=np.nan, pp_agree=np.nan)
        rows.append(r)
        cmsg = (f"corner d={r['corner_distA']:.1f}/{r['corner_distB']:.1f} "
                f"a={r['corner_angle']:.3f} ppΔ={r['pp_agree']:.1f}px"
                if corners_ok else "corner REJECTED (all <%.2f)" % REJECT)
        print(f"[{i+1}/{len(FRAMES)}] {r['fileName']}  "
              f"mid d={mdA:.1f}/{mdB:.1f} a={mang:.3f}  {cmsg}  "
              f"minmid={min(scores[l] for l in MID_LABELS):.2f}", flush=True)
        del raw, bh
    df = pd.DataFrame(rows)
    df.to_csv(f"{OUTDIR}/fiducial_coordinates.csv", index=False)
    print("\n=== score medians ===")
    for l in CORNER_LABELS + MID_LABELS:
        c = df[f"{l}_score"]
        print(f"  {l:16s} median={c.median():.3f} min={c.min():.3f}")
    print("\n=== geometry spread (px / deg; corners over valid frames only) ===")
    for c in ["mid_distA", "mid_distB", "mid_angle",
              "corner_distA", "corner_distB", "corner_angle"]:
        v = df[c].dropna()
        print(f"  {c:14s} n={len(v)} mean={v.mean():.3f} std={v.std():.3f} range={np.ptp(v):.3f}")
    pa = df["pp_agree"].dropna()
    print(f"\n  mid vs corner PP agreement: mean={pa.mean():.2f}px max={pa.max():.2f}px "
          f"({len(pa)}/{len(df)} frames with valid corners)")
    print(f"  corners rejected on: {list(df.loc[~df.corners_ok, 'fileName'])}")
    print("wrote", f"{OUTDIR}/fiducial_coordinates.csv")


if __name__ == "__main__":
    main()
