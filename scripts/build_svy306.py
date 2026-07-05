#!/usr/bin/env python
"""SVY306 + SVY447 mid-side fiducial detection (Session 11, 16-bit SVY pair).

SVY306 and SVY447 are the SAME camera (16-bit, ~20150x19580): a 4-mark,
MID-SIDE-ONLY film. There are NO corner fiducials (corners carry only the
frame-number handwriting in the rebate). Each mid-side mark is a DARK rebate
TAB/SPIKE protruding inward from the black film rebate into the bright exposed
image, with a sharp apex pointing toward the frame centre (top tab points down,
left tab points right, etc.). Same tab family as CAB2004 but INVERTED polarity
(dark tab into bright image, vs CAB2004's bright tab into dark rebate), so the
reference is the deepest INWARD point of the rebate->content boundary.

Detection: for each mid-side window, trace the rebate->content boundary
perpendicular to the edge using a run-length rule (first position that begins a
solid >=RUN-px bright run, so grain/scratches in the rebate do not trigger),
then take the apex = the extreme inward boundary position. Geometry (opposing
distances / angle / principal point) across the 5 frames is the convergence
check; with no corners the mid-side reproducibility IS the whole signal.

STATUS (Session 11): PARTIAL / PROTOTYPE, not converged.
* The apexes land on the real tabs and the T-B (top<->bottom) axis reproduces
  well (std ~40-55 px over 5 frames; SVY447 principal point pp_x ~10075 sits on
  the frame centre ~10086). This establishes a CONSISTENT principal point axis.
* The L-R (left<->right) axis is unstable on ~2/5 frames per film: the left/right
  tabs have a FLAT / stepped inner edge, so the single "deepest inward point" is
  ambiguous and slides, and near-edge dark canopy occasionally spoofs a deeper
  boundary. std ~365-510 px on L-R.
RECOMMENDED NEXT STEP: replace the boundary-depth apex with a per-position
NATIVE TAB-CHIP NCC (the CAB2004 method) that pins the whole tab shape - this
removes both the flat-edge ambiguity and the canopy spoofing. The boundary-depth
apex here is retained as the seed/first pass.
"""
import os, sys, glob
import numpy as np, cv2, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hap_fiducials import load_gray8
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hipp

FILMS = {
    "SVY306": "/home/bilby/hap-frames/SVY/SVY306/SVY306_frame*.tif",
    "SVY447": "/home/bilby/hap-frames/SVY/SVY447/SVY447_frame*.tif",
}
THR = 55          # rebate(<~10) vs content(>~120) split in uint8
RUN = 40          # bright-run length that confirms true content (not a speck)
ALONG = 1300      # window half-size ALONG the edge, around the edge midpoint
PERP = 1600       # window depth perpendicular from the frame edge inward
MID_LABELS = ["midside_left", "midside_top", "midside_right", "midside_bottom"]


def boundary_apex(raw, edge, along_c):
    """Return (y, x) of the dark tab apex on `edge`.

    along_c is the approximate along-edge coordinate of the mark (column x for
    top/bottom, row y for left/right). A window spans +/-ALONG around it and
    PERP inward from the frame edge. The window is oriented so axis-0 runs ALONG
    the edge and axis-1 runs INWARD; for each along-scanline we find the
    boundary = start of the first >=RUN bright run; the apex is the scanline
    whose boundary reaches deepest inward (the dark tab protrudes past the
    straight rebate line)."""
    H, W = raw.shape
    if edge in ("top", "bottom"):
        x0, x1 = max(0, along_c - ALONG), min(W, along_c + ALONG)
        if edge == "top":
            win = raw[0:PERP, x0:x1].T                    # (along=x, depth=down)
        else:
            win = raw[H - PERP:H, x0:x1].T[:, ::-1]       # depth inward = up
        bnd = _boundary(win)
        j = _apex_index(bnd)
        depth = bnd[j]
        ax, ay = x0 + j, (depth if edge == "top" else H - 1 - depth)
    else:
        y0, y1 = max(0, along_c - ALONG), min(H, along_c + ALONG)
        if edge == "left":
            win = raw[y0:y1, 0:PERP]                      # (along=y, depth=right)
        else:
            win = raw[y0:y1, W - PERP:W][:, ::-1]         # depth inward = left
        bnd = _boundary(win)
        j = _apex_index(bnd)
        depth = bnd[j]
        ay, ax = y0 + j, (depth if edge == "left" else W - 1 - depth)
    return float(ay), float(ax)


def _boundary(win):
    """win[a, :] is the along-scanline a, running inward from the frame edge.
    Return, per a, the index that begins the first >=RUN bright run (the
    rebate->content boundary). Vectorised run-length."""
    sm = cv2.GaussianBlur(win.astype(np.float32), (0, 0), 1.2)
    bright = (sm > THR).astype(np.int32)
    n, d = bright.shape
    # running count of consecutive bright pixels along axis-1
    run = np.zeros_like(bright)
    run[:, 0] = bright[:, 0]
    for k in range(1, d):
        run[:, k] = (run[:, k - 1] + 1) * bright[:, k]
    out = np.full(n, d, np.float32)
    hit = run >= RUN
    for a in range(n):
        idx = np.argmax(hit[a]) if hit[a].any() else -1
        if idx >= 0:
            out[a] = idx - RUN + 1
    return out


def _apex_index(bnd):
    """Column/row (along-edge index) of the deepest inward protrusion. Smooth
    lightly to reject single-scanline grain spikes, then take the max-depth
    index over a coherent protrusion."""
    s = cv2.GaussianBlur(bnd.reshape(-1, 1), (0, 0), 9).ravel()
    return int(np.argmax(s))


def detect(raw):
    H, W = raw.shape
    approx = {"midside_left": H // 2, "midside_right": H // 2,
              "midside_top": W // 2, "midside_bottom": W // 2}
    coords = {}
    for lab in MID_LABELS:
        edge = lab.split("_")[1]
        coords[lab] = boundary_apex(raw, edge, approx[lab])
    return coords


def geom(coords):
    c = np.array([coords[l] for l in MID_LABELS], float)
    dA, dB = hipp.qc.compute_opposing_fiducial_distances(c)
    ang = hipp.qc.compute_opposing_fiducial_intersection_angle(c)
    pp = hipp.qc.compute_principal_points(c) if hasattr(hipp.qc, "compute_principal_points") else None
    return float(dA), float(dB), float(ang), c


def run_film(film, pattern):
    frames = sorted(glob.glob(pattern))
    outdir = f"workspace/hap_eval_{film}"
    os.makedirs(f"{outdir}/qc", exist_ok=True)
    rows = []
    for i, f in enumerate(frames):
        raw = load_gray8(f)
        coords = detect(raw)
        dA, dB, ang, c = geom(coords)
        # principal point = intersection of L-R and T-B lines
        from hap_fiducials import principal_point
        pp = principal_point([coords[l] for l in MID_LABELS])
        r = {"fileName": os.path.basename(f), "distA_LR": dA, "distB_TB": dB,
             "angle": ang, "pp_y": pp[0], "pp_x": pp[1]}
        for l in MID_LABELS:
            r[f"{l}_y"], r[f"{l}_x"] = coords[l]
        rows.append(r)
        print(f"  [{i+1}/{len(frames)}] {r['fileName']}  L-R={dA:.1f} T-B={dB:.1f} "
              f"ang={ang:.3f} pp=({pp[0]:.0f},{pp[1]:.0f})", flush=True)
        del raw
    df = pd.DataFrame(rows)
    df.to_csv(f"{outdir}/fiducial_coordinates.csv", index=False)
    print(f"  --- {film} spread ---")
    for c in ["distA_LR", "distB_TB", "angle"]:
        v = df[c]
        print(f"    {c:9s} mean={v.mean():.2f} std={v.std():.2f} range={np.ptp(v):.2f}")
    return df


def main():
    for film, pat in FILMS.items():
        print(f"=== {film} ===")
        run_film(film, pat)


if __name__ == "__main__":
    main()
