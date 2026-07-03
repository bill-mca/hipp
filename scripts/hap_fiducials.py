#!/usr/bin/env python
"""Full-resolution fiducial-mark detection pipeline for hap-frames image sets.

Config-driven (JSON). Detects corner and mid-side fiducial marks on large
16-bit grayscale scanned aerial TIFFs using HIPP's windowed normalized
cross-correlation, then computes geometric QC (opposing distances, intersection
angles, principal points).

Follows docs/fiducial-detection-guidelines.md. Windows are computed
proportionally per-frame (define_corner_windows / define_midside_windows) so
per-frame dimension variation is handled.

Usage:
    python scripts/hap_fiducials.py <config.json>

Config keys:
    frames:        list of TIFF paths (immutable originals; read-only)
    outdir:        output directory
    corner_template / midside_template: path to 200x200 uint8 chip (mark centred)
    preprocess:    "raw" | "stretch" | "clahe_stretch"
    subpixel:      bool (parabolic peak interpolation)
    reject_threshold: score below which a mark is NaN'd (applied last; optional)
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np
import pandas as pd
import tifffile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hipp  # noqa: E402


# ---------------------------------------------------------------------------
# IO / preprocessing
# ---------------------------------------------------------------------------
def load_gray8(path, channel=None):
    """Load a (possibly 16-bit) TIFF as uint8, replicating cv2 IMREAD_GRAYSCALE
    16->8 linear reduction (divide by 256) so it matches seed chips made with
    plain cv2.imread.

    channel: RGB reduction for 3-channel scans. None/"red"/"green"/"blue" pick a
    single channel (default red, index 0, back-compat); "lum" uses BT.601
    luminance; an int selects that channel index. Single-channel is preferred
    for these colour aerial scans because the fiducial marks sit in the neutral
    black film rebate, so one sharp channel maximises SNR without cross-channel
    mis-registration blur."""
    a = tifffile.imread(path)
    if a.ndim == 3:
        cmap = {None: 0, "red": 0, "green": 1, "blue": 2}
        if channel == "lum":
            a = (0.299 * a[..., 0] + 0.587 * a[..., 1]
                 + 0.114 * a[..., 2]).astype(a.dtype)
        else:
            idx = channel if isinstance(channel, int) else cmap[channel]
            a = a[..., idx]
    if a.dtype == np.uint16:
        a = (a.astype(np.float32) / 256.0).clip(0, 255).astype(np.uint8)
    elif a.dtype != np.uint8:
        a = cv2.normalize(a, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    return a


def preprocess(a, mode):
    if mode == "raw":
        return a
    if mode == "stretch":
        p_min, p_max = np.percentile(a, (0.1, 99.9))
        out = np.clip((a.astype(np.float32) - p_min) / max(p_max - p_min, 1e-6), 0, 1)
        return (out * 255).astype(np.uint8)
    if mode == "clahe_stretch":
        a = hipp.image.clahe_equalize_image(a)
        p_min, p_max = np.percentile(a, (0.1, 99.9))
        out = np.clip((a.astype(np.float32) - p_min) / max(p_max - p_min, 1e-6), 0, 1)
        return (out * 255).astype(np.uint8)
    if mode.startswith("blackhat"):
        # Isolate thin DARK marks (fiducial crosses) on a lighter background by
        # morphological black-hat: closing(a) - a. Structures thinner than the
        # kernel (the ~6-8px cross arms) survive as bright; broad terrain does
        # not. Marks come out BRIGHT on a dark field, so templates must be
        # extracted from a black-hat frame too.
        #   "blackhat"          -> kernel 25, no pre-blur
        #   "blackhat:25"       -> kernel 25
        #   "blackhat:25:2.5"   -> kernel 25, Gaussian pre-blur sigma 2.5 to
        #                          suppress film grain on noisy scans (grain is
        #                          finer than the arms, so blur lifts mark SNR).
        parts = mode.split(":")
        k = int(parts[1]) if len(parts) > 1 else 25
        sigma = float(parts[2]) if len(parts) > 2 else 0.0
        if sigma > 0:
            a = cv2.GaussianBlur(a, (0, 0), sigma)
        ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
        return cv2.morphologyEx(a, cv2.MORPH_BLACKHAT, ker)
    raise ValueError(f"unknown preprocess mode {mode}")


# ---------------------------------------------------------------------------
# Matching
# ---------------------------------------------------------------------------
def match_in_window(img, tpl, window, subpixel=True):
    """Match tpl inside window=[y1,y2,x1,x2]. Returns (cy, cx, score) where
    (cy,cx) is the mark centre in full-frame coords (template assumed centred
    on the mark)."""
    y1, y2, x1, x2 = window
    sub = img[y1:y2, x1:x2]
    res = cv2.matchTemplate(sub, tpl, cv2.TM_CCOEFF_NORMED)
    _, maxv, _, maxloc = cv2.minMaxLoc(res)
    px, py = maxloc  # (x, y) top-left of template in sub
    dy, dx = 0.0, 0.0
    if subpixel:
        dy, dx = _parabolic_subpixel(res, py, px)
    th, tw = tpl.shape[:2]
    cy = y1 + py + dy + th / 2.0
    cx = x1 + px + dx + tw / 2.0
    return cy, cx, float(maxv)


def _parabolic_subpixel(res, py, px):
    """Sub-pixel peak offset via 1-D parabolic fit on the correlation surface."""
    h, w = res.shape
    dy = dx = 0.0
    if 0 < py < h - 1:
        a, b, c = res[py - 1, px], res[py, px], res[py + 1, px]
        denom = a - 2 * b + c
        if abs(denom) > 1e-9:
            dy = 0.5 * (a - c) / denom
    if 0 < px < w - 1:
        a, b, c = res[py, px - 1], res[py, px], res[py, px + 1]
        denom = a - 2 * b + c
        if abs(denom) > 1e-9:
            dx = 0.5 * (a - c) / denom
    return float(np.clip(dy, -1, 1)), float(np.clip(dx, -1, 1))


# ---------------------------------------------------------------------------
# Geometry QC
# ---------------------------------------------------------------------------
def opposing_distances(coords):
    """coords in [P0,P1,P2,P3] order; opposing pairs (0,2) and (1,3)."""
    return hipp.qc.compute_opposing_fiducial_distances(np.array(coords))


def intersection_angle(coords):
    return hipp.qc.compute_opposing_fiducial_intersection_angle(np.array(coords))


def principal_point(coords):
    """Intersection of the two opposing lines (least-squares midpoint proxy):
    midpoint of the two diagonal/opposing midpoints."""
    c = np.array(coords, dtype=float)
    A0, A1 = c[0], c[2]
    B0, B1 = c[1], c[3]
    # line A: A0->A1, line B: B0->B1; solve intersection
    p = _line_intersection(A0, A1, B0, B1)
    if p is None:
        p = (c.mean(axis=0))
    return p  # (y, x)


def _line_intersection(p1, p2, p3, p4):
    """Intersect line(p1,p2) with line(p3,p4). Points are (y,x)."""
    x1, y1 = p1[1], p1[0]
    x2, y2 = p2[1], p2[0]
    x3, y3 = p3[1], p3[0]
    x4, y4 = p4[1], p4[0]
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-9:
        return None
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / d
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / d
    return np.array([py, px])


# ---------------------------------------------------------------------------
# Main detection
# ---------------------------------------------------------------------------
CORNER_LABELS = ["corner_tl", "corner_tr", "corner_br", "corner_bl"]
MIDSIDE_LABELS = ["midside_left", "midside_top", "midside_right", "midside_bottom"]


def _tpl_for(templates, label):
    """templates may be a single ndarray (shared across labels) or a dict
    {label: ndarray}. Returns the template for `label` or None."""
    if templates is None:
        return None
    if isinstance(templates, dict):
        return templates.get(label)
    return templates


def detect_frame(path, cfg, corner_tpl, midside_tpl):
    img = load_gray8(path, cfg.get("channel"))
    img = preprocess(img, cfg.get("preprocess", "raw"))
    row = {"fileName": os.path.basename(path), "h": img.shape[0], "w": img.shape[1]}
    coords = {}

    if corner_tpl is not None:
        exp = cfg.get("corner_expected")
        if exp:
            half = int(cfg.get("corner_window_half", 700))
            H, W = img.shape[:2]
            cwins = []
            for lab in CORNER_LABELS:
                fy, fx = exp[lab]
                cy, cx = int(fy * H), int(fx * W)
                cwins.append([max(0, cy - half), min(H, cy + half),
                              max(0, cx - half), min(W, cx + half)])
        else:
            cwins = hipp.core.define_corner_windows(img)
        for lab, win in zip(CORNER_LABELS, cwins):
            tpl = _tpl_for(corner_tpl, lab)
            if tpl is None:
                continue
            cy, cx, sc = match_in_window(img, tpl, win, cfg.get("subpixel", True))
            row[f"{lab}_y"], row[f"{lab}_x"], row[f"{lab}_score"] = cy, cx, sc
            coords[lab] = (cy, cx)

    if midside_tpl is not None:
        mexp = cfg.get("midside_expected")
        if mexp:
            half = int(cfg.get("midside_window_half", cfg.get("corner_window_half", 700)))
            H, W = img.shape[:2]
            mwins = []
            for lab in MIDSIDE_LABELS:
                fy, fx = mexp[lab]
                cy, cx = int(fy * H), int(fx * W)
                mwins.append([max(0, cy - half), min(H, cy + half),
                              max(0, cx - half), min(W, cx + half)])
        else:
            mwins = hipp.core.define_midside_windows(img)
        for lab, win in zip(MIDSIDE_LABELS, mwins):
            tpl = _tpl_for(midside_tpl, lab)
            if tpl is None:
                continue
            cy, cx, sc = match_in_window(img, tpl, win, cfg.get("subpixel", True))
            row[f"{lab}_y"], row[f"{lab}_x"], row[f"{lab}_score"] = cy, cx, sc
            coords[lab] = (cy, cx)

    del img
    return row, coords


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    ap.add_argument("--limit", type=int, default=None, help="process only first N frames")
    args = ap.parse_args()

    with open(args.config) as f:
        cfg = json.load(f)

    outdir = cfg["outdir"]
    os.makedirs(outdir, exist_ok=True)

    def load_tpls(single_key, dict_key):
        """Load a single shared template, or a {label: path} dict of per-position
        templates (dict_key takes precedence). Returns ndarray | dict | None."""
        d = cfg.get(dict_key)
        if d:
            return {lab: cv2.imread(p, cv2.IMREAD_GRAYSCALE) for lab, p in d.items()}
        p = cfg.get(single_key)
        return cv2.imread(p, cv2.IMREAD_GRAYSCALE) if p else None

    corner_tpl = load_tpls("corner_template", "corner_templates")
    midside_tpl = load_tpls("midside_template", "midside_templates")

    frames = cfg["frames"]
    if args.limit:
        frames = frames[: args.limit]

    rows = []
    for i, fr in enumerate(frames):
        print(f"[{i+1}/{len(frames)}] {os.path.basename(fr)}", flush=True)
        row, _ = detect_frame(fr, cfg, corner_tpl, midside_tpl)
        rows.append(row)

    df = pd.DataFrame(rows)

    # Geometry per frame
    have_corner = corner_tpl is not None
    have_midside = midside_tpl is not None
    geo = []
    for _, r in df.iterrows():
        g = {"fileName": r["fileName"]}
        if have_corner:
            cc = [(r[f"{l}_y"], r[f"{l}_x"]) for l in CORNER_LABELS]
            dA, dB = opposing_distances(cc)
            g["corner_distA"], g["corner_distB"] = dA, dB
            g["corner_angle"] = intersection_angle(cc)
            pp = principal_point(cc)
            g["corner_pp_y"], g["corner_pp_x"] = pp[0], pp[1]
        if have_midside:
            mc = [(r[f"{l}_y"], r[f"{l}_x"]) for l in MIDSIDE_LABELS]
            dA, dB = opposing_distances(mc)
            g["midside_distA"], g["midside_distB"] = dA, dB
            g["midside_angle"] = intersection_angle(mc)
            pp = principal_point(mc)
            g["midside_pp_y"], g["midside_pp_x"] = pp[0], pp[1]
        if have_corner and have_midside:
            g["pp_y"] = np.nanmean([g["corner_pp_y"], g["midside_pp_y"]])
            g["pp_x"] = np.nanmean([g["corner_pp_x"], g["midside_pp_x"]])
        geo.append(g)
    gdf = pd.DataFrame(geo)

    merged = df.merge(gdf, on="fileName")
    out_csv = os.path.join(outdir, "fiducial_coordinates.csv")
    merged.to_csv(out_csv, index=False)
    print("wrote", out_csv)

    # Score summary
    score_cols = [c for c in df.columns if c.endswith("_score")]
    print("\n=== score medians / (min) per mark ===")
    for c in score_cols:
        print(f"  {c:22s} median={df[c].median():.4f}  min={df[c].min():.4f}  max={df[c].max():.4f}")

    print("\n=== geometry spread ===")
    for c in gdf.columns:
        if c == "fileName":
            continue
        v = gdf[c].astype(float)
        print(f"  {c:16s} mean={v.mean():.3f}  std={v.std():.3f}  range={v.max()-v.min():.3f}")


if __name__ == "__main__":
    main()
