#!/usr/bin/env python
"""QC visuals for SVY1358: per-frame full overlay + 8-mark native closeup grid."""
import os, sys, glob
import numpy as np, cv2, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hap_fiducials import load_gray8

OUT = "workspace/hap_eval_SVY1358/qc"
LABELS = ["corner_tl", "midside_top", "corner_tr", "midside_left",
          "midside_right", "corner_bl", "midside_bottom", "corner_br"]
df = pd.read_csv("workspace/hap_eval_SVY1358/fiducial_coordinates.csv")


def stretch(a, lo=2, hi=98):
    a = a.astype(np.float32); p1, p2 = np.percentile(a, [lo, hi])
    if p2 <= p1: p2 = p1 + 1
    return (np.clip((a - p1) / (p2 - p1), 0, 1) * 255).astype(np.uint8)


os.makedirs(f"{OUT}/overlays", exist_ok=True)
os.makedirs(f"{OUT}/closeups", exist_ok=True)
for f in sorted(glob.glob("/home/bilby/hap-frames/SVY/SVY1358/SVY1358_frame*.tif")):
    name = os.path.basename(f).replace(".tif", "")
    r = df[df.fileName == os.path.basename(f)].iloc[0]
    img = load_gray8(f); H, W = img.shape
    sc = 12
    vis = cv2.cvtColor(stretch(cv2.resize(img, (W // sc, H // sc))), cv2.COLOR_GRAY2BGR)
    tiles = []
    for l in LABELS:
        y, x, s = r[f"{l}_y"], r[f"{l}_x"], r[f"{l}_score"]
        col = (0, 0, 255) if s < 0.35 else (0, 255, 0)
        cv2.drawMarker(vis, (int(x / sc), int(y / sc)), col, cv2.MARKER_CROSS, 16, 2)
        R = 180; iy, ix = int(round(y)), int(round(x))
        crop = img[max(0, iy - R):iy + R, max(0, ix - R):ix + R]
        c = cv2.cvtColor(stretch(crop), cv2.COLOR_GRAY2BGR)
        c = cv2.resize(c, (240, 240))
        cv2.drawMarker(c, (120, 120), col, cv2.MARKER_CROSS, 30, 1)
        cv2.putText(c, f"{l.split('_')[1]} {s:.2f}", (5, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 255, 255), 1)
        tiles.append(c)
    cv2.imwrite(f"{OUT}/overlays/{name}.png", vis)
    grid = np.vstack([np.hstack(tiles[:4]), np.hstack(tiles[4:])])
    cv2.imwrite(f"{OUT}/closeups/{name}.png", grid)
    print("qc", name)
