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
import re
import sys

import cv2
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.hap_fiducials import load_gray8  # noqa: E402

CORNER_LABELS = ["corner_tl", "corner_tr", "corner_br", "corner_bl"]
MIDSIDE_LABELS = ["midside_left", "midside_top", "midside_right", "midside_bottom"]
CORNER_CLR = (255, 240, 60)     # cyan-ish (BGR) — corner, OK
MIDSIDE_CLR = (60, 220, 255)    # amber (BGR)   — mid-side, OK
LOW_CLR = (0, 165, 255)         # orange (BGR)  — weak score, geometry OK
CHECK_CLR = (0, 0, 255)         # red (BGR)     — geometry outlier: verify
STATUS_CLR = {"ok": CORNER_CLR, "low": LOW_CLR, "check": CHECK_CLR}
SHORT = {"corner_tl": "TL", "corner_tr": "TR", "corner_br": "BR", "corner_bl": "BL",
         "midside_left": "ML", "midside_top": "MT", "midside_right": "MR",
         "midside_bottom": "MB"}
# Per-set "weak score" floor (below this a match is worth an eyeball even if its
# geometry checks out). Keyed by set name; default 0.40.
SCORE_FLOOR = {"SO345": 0.50, "CAC88": 0.35, "CAC80": 0.35, "CAC81": 0.40,
               "CAC60": 0.35, "CAGC19": 0.35, "CAGC7505": 0.40, "CAE3001": 0.30}
DIST_TOL = 12.0    # px deviation of an opposing distance that flags its pair
ANG_TOL = 0.10     # deg deviation of an intersection angle that flags its group
# Per-(set, group) angle tolerance override. Some cameras mark their mid-sides
# with shallow, symmetric edge notches whose apex localizes precisely across the
# edge but slides along it, so the mid-side intersection angle legitimately
# wobbles ~0.3-0.5 deg frame-to-frame without any misdetection (the corner
# geometry stays tight). For those sets the mid-side angle is not a per-frame
# discriminator; widen its tolerance so only genuine outliers flag. Corners keep
# the strict default.
# CAE3001: dark long-'+' junctions on bright boxes, mid-side-only. The junction
# localizes precisely PERPENDICULAR to each long arm (opposing distances tight,
# <0.06%) but its along-arm reference jitters a few px (box-interior brightness
# minimum), tilting the connecting lines ~0.25 deg without any misdetection and
# with no corners to cross-check. Widen the mid-side angle tolerance accordingly.
ANG_TOL_OVERRIDE = {("CAGC7505", "midside"): 1.2, ("CAGC19", "midside"): 0.9,
                    ("CAE3001", "midside"): 0.4}
PAIRS = {  # opposing pairs behind distA / distB, per mark group
    "corner": {"distA": ("corner_tl", "corner_br"), "distB": ("corner_tr", "corner_bl")},
    "midside": {"distA": ("midside_left", "midside_right"), "distB": ("midside_top", "midside_bottom")},
}


def present_labels(df):
    return [l for l in CORNER_LABELS + MIDSIDE_LABELS if f"{l}_y" in df.columns]


def set_name(cfg):
    return os.path.basename(cfg["outdir"].rstrip("/")).replace("hap_eval_", "")


def compute_concerns(df, cfg):
    """Per-frame, per-mark match-quality flags, from the geometry (authoritative)
    and the score (secondary). Returns {fileName: {"marks": {label: status},
    "banner": str, "level": "ok"|"weak"|"review"}}. status in ok/low/check.

    - A frame is a REVIEW if an opposing distance deviates > DIST_TOL from its
      (within-regime) median, or an intersection angle > ANG_TOL: the offending
      mark(s) are flagged 'check' (the lower-scoring member of an off pair; both
      members of an off group for an angle miss).
    - Otherwise any mark scoring below the set's floor is 'low' (verify, but
      geometry says it's placed correctly).
    """
    name = set_name(cfg)
    floor = SCORE_FLOOR.get(name, 0.40)
    labels = present_labels(df)

    # regime label per frame (CAC80 has two scan-scale regimes split at 5022)
    def regime(fn):
        if name == "CAC80":
            num = int(re.findall(r"\d+", fn)[-1])
            return "early" if num <= 5022 else "late"
        return "all"
    df = df.copy()
    df["_regime"] = df["fileName"].map(regime)

    geo_cols = [c for c in ["corner_distA", "corner_distB", "corner_angle",
                            "midside_distA", "midside_distB", "midside_angle"]
                if c in df.columns]
    med = {rg: {c: g[c].median() for c in geo_cols} for rg, g in df.groupby("_regime")}

    out = {}
    for _, row in df.iterrows():
        rg = row["_regime"]
        status = {l: "ok" for l in labels}
        reasons = []
        for grp in ("corner", "midside"):
            if f"{grp}_distA" not in geo_cols:
                continue
            for key in ("distA", "distB"):
                col = f"{grp}_{key}"
                dev = row[col] - med[rg][col]
                if abs(dev) > DIST_TOL:
                    a, b = PAIRS[grp][key]
                    culprit = a if row[f"{a}_score"] <= row[f"{b}_score"] else b
                    status[culprit] = "check"
                    reasons.append(f"{SHORT[a]}-{SHORT[b]} dist {dev:+.0f}px -> {SHORT[culprit]}")
            acol = f"{grp}_angle"
            adev = row[acol] - med[rg][acol]
            ang_tol = ANG_TOL_OVERRIDE.get((name, grp), ANG_TOL)
            if abs(adev) > ang_tol:
                grp_labels = [l for l in labels if l.startswith(grp)]
                worst = sorted(grp_labels, key=lambda l: row[f"{l}_score"])[:2]
                for l in worst:
                    status[l] = "check"
                reasons.append(f"{grp} angle {adev:+.2f}deg -> {'/'.join(SHORT[l] for l in worst)}")
        # low-score (only downgrade marks not already 'check')
        lows = []
        for l in labels:
            if status[l] == "ok" and row[f"{l}_score"] < floor:
                status[l] = "low"
                lows.append(f"{SHORT[l]} {row[f'{l}_score']:.2f}")
        if any(v == "check" for v in status.values()):
            level = "review"
            banner = "REVIEW: " + "; ".join(reasons)
        elif lows:
            level = "weak"
            banner = "weak score (geometry OK): " + ", ".join(lows)
        else:
            level = "ok"
            banner = "match OK"
        out[row["fileName"]] = {"marks": status, "banner": banner, "level": level}
    return out


def reticle(img, x, y, color, size=20, gap=6, th=2):
    x, y = int(round(x)), int(round(y))
    cv2.line(img, (x - size, y), (x - gap, y), color, th)
    cv2.line(img, (x + gap, y), (x + size, y), color, th)
    cv2.line(img, (x, y - size), (x, y - gap), color, th)
    cv2.line(img, (x, y + gap), (x, y + size), color, th)


def _mark_color(lab, status):
    if status in ("low", "check"):
        return STATUS_CLR[status]
    return CORNER_CLR if lab.startswith("corner") else MIDSIDE_CLR


def overlay_frame(img, row, labels, width, concern):
    h, w = img.shape[:2]
    scale = width / float(w)
    small = cv2.resize(img, (width, int(round(h * scale))), interpolation=cv2.INTER_AREA)
    vis = cv2.cvtColor(small, cv2.COLOR_GRAY2BGR)
    marks = concern["marks"]

    def pt(lab):
        return (row[f"{lab}_x"] * scale, row[f"{lab}_y"] * scale)

    def line(a, b):
        if f"{a}_y" in row and f"{b}_y" in row:
            pa, pb = pt(a), pt(b)
            cv2.line(vis, (int(pa[0]), int(pa[1])), (int(pb[0]), int(pb[1])), (70, 70, 70), 1)
    line("corner_tl", "corner_br"); line("corner_tr", "corner_bl")
    line("midside_left", "midside_right"); line("midside_top", "midside_bottom")

    for lab in labels:
        x, y = pt(lab)
        st = marks[lab]
        clr = _mark_color(lab, st)
        big = st == "check"
        reticle(vis, x, y, clr, size=22 if big else 13, gap=6 if big else 4, th=2 if big else 1)
        if big:
            cv2.circle(vis, (int(round(x)), int(round(y))), 26, clr, 2)
        sc = row.get(f"{lab}_score", np.nan)
        tag = {"check": " CHECK", "low": " low", "ok": ""}[st]
        cv2.putText(vis, f"{SHORT[lab]} {sc:.2f}{tag}", (int(x) + 12, int(y) - 8),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5 if big else 0.42, clr,
                    2 if big else 1, cv2.LINE_AA)

    # status banner across the top
    bar = {"ok": (30, 120, 30), "weak": (0, 120, 200), "review": (0, 0, 200)}[concern["level"]]
    cv2.rectangle(vis, (0, 0), (vis.shape[1], 34), bar, -1)
    cv2.putText(vis, f"{row['fileName']}  |  {concern['banner']}", (8, 24),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
    return vis


def closeup_frame(img, row, labels, r, concern):
    h, w = img.shape[:2]
    marks = concern["marks"]
    cells = []
    for lab in labels:
        cy, cx = int(round(row[f"{lab}_y"])), int(round(row[f"{lab}_x"]))
        y0, x0 = cy - r, cx - r
        crop = np.zeros((2 * r, 2 * r), np.uint8)
        sy0, sx0 = max(0, y0), max(0, x0)
        sy1, sx1 = min(h, cy + r), min(w, cx + r)
        crop[sy0 - y0:sy1 - y0, sx0 - x0:sx1 - x0] = img[sy0:sy1, sx0:sx1]
        cell = cv2.cvtColor(crop, cv2.COLOR_GRAY2BGR)
        st = marks[lab]
        clr = _mark_color(lab, st)
        reticle(cell, r, r, clr, size=18, gap=6, th=1)
        cv2.rectangle(cell, (0, 0), (2 * r - 1, 2 * r - 1), clr, 2 if st == "ok" else 4)
        sc = row.get(f"{lab}_score", np.nan)
        tag = {"check": " CHECK", "low": " low", "ok": ""}[st]
        cv2.putText(cell, f"{SHORT[lab]} s={sc:.2f}{tag}", (6, 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, clr, 2, cv2.LINE_AA)
        cells.append(cell)
    ncol = 4 if len(cells) > 4 else len(cells)
    nrow = int(np.ceil(len(cells) / ncol))
    pad = 4
    cw = 2 * r
    bar = {"ok": (30, 120, 30), "weak": (0, 120, 200), "review": (0, 0, 200)}[concern["level"]]
    canvas = np.full((nrow * cw + (nrow + 1) * pad + 30,
                      ncol * cw + (ncol + 1) * pad, 3), 30, np.uint8)
    cv2.rectangle(canvas, (0, 0), (canvas.shape[1], 30), bar, -1)
    cv2.putText(canvas, f"{row['fileName']} (native-res crops)  |  {concern['banner']}",
                (8, 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
    for i, cell in enumerate(cells):
        rr, cc = divmod(i, ncol)
        y = 30 + pad + rr * (cw + pad)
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

    concerns = compute_concerns(df, cfg)

    if args.closeups:
        want = set(args.closeups.split(","))
        closeups = [f for f in df["fileName"] if any(n in f for n in want)]
    else:
        closeups = auto_closeups(df, labels)
    print("closeup frames:", closeups)

    # text index of flagged frames, worst first
    idx_lines = []
    for fn, c in concerns.items():
        if c["level"] != "ok":
            idx_lines.append(f"{c['level'].upper():7s} {fn}  —  {c['banner']}")
    idx_lines.sort(key=lambda s: (not s.startswith("REVIEW"), s))
    with open(os.path.join(outdir, "qc", "FLAGGED_FRAMES.txt"), "w") as f:
        n_rev = sum(1 for c in concerns.values() if c["level"] == "review")
        n_weak = sum(1 for c in concerns.values() if c["level"] == "weak")
        f.write(f"{set_name(cfg)}: {n_rev} REVIEW (red CHECK), {n_weak} weak-score "
                f"(amber), {len(df) - n_rev - n_weak} OK, of {len(df)} frames.\n"
                "REVIEW = a geometry outlier (verify the CHECK mark); "
                "weak = low score but geometry OK.\n\n" + "\n".join(idx_lines) + "\n")
    print(f"flagged: {n_rev} review + {n_weak} weak  (qc/FLAGGED_FRAMES.txt)")

    frame_by_name = {os.path.basename(p): p for p in cfg["frames"]}
    for i, (_, row) in enumerate(df.iterrows()):
        fn = row["fileName"]
        path = frame_by_name.get(fn)
        if path is None:
            continue
        c = concerns[fn]
        img = load_gray8(path)
        cv2.imwrite(os.path.join(ov_dir, fn.replace(".tif", ".jpg")),
                    overlay_frame(img, row, labels, args.width, c),
                    [cv2.IMWRITE_JPEG_QUALITY, 88])
        if fn in closeups:
            cv2.imwrite(os.path.join(cu_dir, fn.replace(".tif", ".png")),
                        closeup_frame(img, row, labels, args.r, c))
        del img
        print(f"[{i+1}/{len(df)}] {fn}  [{c['level']}]", flush=True)


if __name__ == "__main__":
    main()
