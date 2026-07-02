#!/usr/bin/env python
"""Qualitative visual QC for hap_fiducials output.

For a given set (config), in a single pass over each frame:
  1. `overlays/<frame>.png` — a downscaled copy of the *raw* frame with a
     reticle + label on every detected fiducial and faint opposing-pair lines,
     for a whole-frame sanity check of every frame in the set.
  2. `closeups/<frame>.png` — for a selected handful of frames, a composite of
     **native-resolution** crops (no downscaling) centred on each detected mark,
     so the template match can be checked at the pixel level. The reticle leaves
     the exact centre pixel visible.

Crops are taken from the raw 8-bit frame (what the eye expects), not the
black-hat preprocess space used for matching.

Usage:
    python scripts/hap_qc_visual.py <config.json> [--width 1500] [--r 170]
        [--closeups 5001,5040,...]   # else auto-selects 6 (worst + spread)
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.hap_fiducials import load_gray8  # noqa: E402

CORNER_LABELS = ["corner_tl", "corner_tr", "corner_br", "corner_bl"]
MIDSIDE_LABELS = ["midside_left", "midside_top", "midside_right", "midside_bottom"]
CORNER_CLR = (255, 240, 60)     # cyan-ish (BGR)
MIDSIDE_CLR = (60, 220, 255)    # amber (BGR)
SHORT = {"corner_tl": "TL", "corner_tr": "TR", "corner_br": "BR", "corner_bl": "BL",
         "midside_left": "ML", "midside_top": "MT", "midside_right": "MR",
         "midside_bottom": "MB"}


def present_labels(df):
    return [l for l in CORNER_LABELS + MIDSIDE_LABELS if f"{l}_y" in df.columns]


def reticle(img, x, y, color, size=20, gap=6, th=2):
    x, y = int(round(x)), int(round(y))
    cv2.line(img, (x - size, y), (x - gap, y), color, th)
    cv2.line(img, (x + gap, y), (x + size, y), color, th)
    cv2.line(img, (x, y - size), (x, y - gap), color, th)
    cv2.line(img, (x, y + gap), (x, y + size), color, th)


def overlay_frame(img, row, labels, width):
    h, w = img.shape[:2]
    scale = width / float(w)
    small = cv2.resize(img, (width, int(round(h * scale))), interpolation=cv2.INTER_AREA)
    vis = cv2.cvtColor(small, cv2.COLOR_GRAY2BGR)

    def pt(lab):
        return (row[f"{lab}_x"] * scale, row[f"{lab}_y"] * scale)

    # faint opposing-pair lines (geometry at a glance)
    def line(a, b):
        if f"{a}_y" in row and f"{b}_y" in row:
            pa, pb = pt(a), pt(b)
            cv2.line(vis, (int(pa[0]), int(pa[1])), (int(pb[0]), int(pb[1])), (70, 70, 70), 1)
    line("corner_tl", "corner_br"); line("corner_tr", "corner_bl")
    line("midside_left", "midside_right"); line("midside_top", "midside_bottom")

    for lab in labels:
        x, y = pt(lab)
        clr = CORNER_CLR if lab.startswith("corner") else MIDSIDE_CLR
        reticle(vis, x, y, clr, size=13, gap=4, th=1)
        sc = row.get(f"{lab}_score", np.nan)
        cv2.putText(vis, f"{SHORT[lab]} {sc:.2f}", (int(x) + 10, int(y) - 6),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, clr, 1, cv2.LINE_AA)
    cv2.putText(vis, row["fileName"], (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                (255, 255, 255), 2, cv2.LINE_AA)
    return vis


def closeup_frame(img, row, labels, r):
    h, w = img.shape[:2]
    cells = []
    for lab in labels:
        cy, cx = int(round(row[f"{lab}_y"])), int(round(row[f"{lab}_x"]))
        y0, x0 = cy - r, cx - r
        crop = np.zeros((2 * r, 2 * r), np.uint8)
        sy0, sx0 = max(0, y0), max(0, x0)
        sy1, sx1 = min(h, cy + r), min(w, cx + r)
        crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = img[sy0:sy1, sx0:sx1]
        cell = cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR)
        clr = CORNER_CLR if lab.startswith("corner") else MIDSIDE_CLR
        reticle(cell, r, r, clr, size=18, gap=6, th=1)
        cv2.rectangle(cell, (0, 0), (2 * r - 1, 2 * r - 1), clr, 2)
        sc = row.get(f"{lab}_score", np.nan)
        cv2.putText(cell, f"{SHORT[lab]} s={sc:.2f}", (6, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, clr, 1, cv2.LINE_AA)
        cells.append(cell)
    ncol = 4 if len(cells) > 4 else len(cells)
    nrow = int(np.ceil(len(cells) / ncol))
    pad = 4
    cw = 2 * r
    canvas = np.full((nrow * cw + (nrow + 1) * pad + 26,
                      ncol * cw + (ncol + 1) * pad, 3), 30, np.uint8)
    cv2.putText(canvas, row["fileName"] + "  (native-resolution crops)",
                (8, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    for i, cell in enumerate(cells):
        rr, cc = divmod(i, ncol)
        y = 26 + pad + rr * (cw + pad)
        x = pad + cc * (cw + pad)
        canvas[y:y + cw, x:x + cw] = cell
    return canvas


def auto_closeups(df, labels, n=6):
    score_cols = [f"{l}_score" for l in labels]
    order = df.assign(_min=df[score_cols].min(axis=1)).sort_values("_min")
    picks = list(order["fileName"].iloc[:2])  # two worst
    frames = list(df["fileName"])
    for i in (0, len(frames) // 3, 2 * len(frames) // 3, len(frames) - 1):  # spread
        picks.append(frames[i])
    seen, out = set(), []
    for f in picks:
        if f not in seen:
            seen.add(f); out.append(f)
    return out[:n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--width", type=int, default=1500)
    ap.add_argument("--r", type=int, default=170)
    ap.add_argument("--closeups", default=None, help="comma-sep frame numbers")
    args = ap.parse_args()
    cfg = json.load(open(args.config))
    outdir = cfg["outdir"]
    df = pd.read_csv(os.path.join(outdir, "fiducial_coordinates.csv"))
    labels = present_labels(df)
    ov_dir = os.path.join(outdir, "qc", "overlays")
    cu_dir = os.path.join(outdir, "qc", "closeups")
    os.makedirs(ov_dir, exist_ok=True)
    os.makedirs(cu_dir, exist_ok=True)

    if args.closeups:
        want = set(args.closeups.split(","))
        closeups = [f for f in df["fileName"] if any(n in f for n in want)]
    else:
        closeups = auto_closeups(df, labels)
    print("closeup frames:", closeups)

    frame_by_name = {os.path.basename(p): p for p in cfg["frames"]}
    for i, (_, row) in enumerate(df.iterrows()):
        fn = row["fileName"]
        path = frame_by_name.get(fn)
        if path is None:
            continue
        img = load_gray8(path)
        cv2.imwrite(os.path.join(ov_dir, fn.replace(".tif", ".jpg")),
                    overlay_frame(img, row, labels, args.width),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
        if fn in closeups:
            cv2.imwrite(os.path.join(cu_dir, fn.replace(".tif", ".png")),
                        closeup_frame(img, row, labels, args.r))
        del img
        print(f"[{i+1}/{len(df)}] {fn}", flush=True)


if __name__ == "__main__":
    main()
