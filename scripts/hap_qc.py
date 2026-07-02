#!/usr/bin/env python
"""QC plots and adversarial detection grids for hap_fiducials output.

Config-driven and mark-set agnostic: works for corner-only sets (e.g. SO345)
and corner+mid-side sets (e.g. CAC88). Reads the label groups actually present
in fiducial_coordinates.csv and plots score distributions, geometric invariants
(opposing distances, intersection angles, principal points) and adversarially
sampled detection-crop grids. Crops are shown in the frame's configured
preprocess space (so black-hat marks appear as they were matched).
"""
import argparse
import json
import os
import sys

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.hap_fiducials import load_gray8, preprocess  # noqa: E402

CORNER_LABELS = ["corner_tl", "corner_tr", "corner_br", "corner_bl"]
MIDSIDE_LABELS = ["midside_left", "midside_top", "midside_right", "midside_bottom"]


def present_labels(df):
    """Return the ordered list of mark labels that have coordinates in df."""
    return [l for l in CORNER_LABELS + MIDSIDE_LABELS if f"{l}_y" in df.columns]


def film_name(cfg):
    return os.path.basename(cfg["outdir"].rstrip("/")).replace("hap_eval_", "")


def score_distribution(df, outdir, film):
    cols = [c for c in df.columns if c.endswith("_score")]
    fig, ax = plt.subplots(figsize=(max(8, len(cols) * 1.1), 5))
    data = [df[c].values for c in cols]
    ax.boxplot(data, tick_labels=[c.replace("_score", "") for c in cols], showfliers=True)
    for i, d in enumerate(data):
        ax.scatter(np.full_like(d, i + 1, dtype=float), d, s=18, alpha=0.6, color="tab:blue")
    ax.set_ylabel("NCC match score")
    ax.set_title(f"{film} match-score distribution ({len(df)} frames)")
    ax.tick_params(axis="x", rotation=30)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "score_distribution.png"), dpi=110)
    plt.close(fig)


def _geometry_group(df, prefix, film, outdir):
    """Plot opposing distances, intersection angle and principal point for one
    mark group (prefix = 'corner' or 'midside')."""
    if f"{prefix}_distA" not in df.columns:
        return
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.5))
    x = np.arange(len(df))
    axs[0].plot(x, df[f"{prefix}_distA"], "o-", label="pair A")
    axs[0].plot(x, df[f"{prefix}_distB"], "s-", label="pair B")
    axs[0].set_title(f"{prefix} opposing distances")
    axs[0].set_ylabel("px")
    axs[0].legend()
    axs[1].plot(x, df[f"{prefix}_angle"], "o-", color="tab:green")
    axs[1].axhline(90, ls="--", color="k", alpha=0.5)
    axs[1].set_title(f"{prefix} intersection angle")
    axs[1].set_ylabel("degrees")
    axs[2].scatter(df[f"{prefix}_pp_x"], df[f"{prefix}_pp_y"], c=x, cmap="viridis")
    axs[2].set_title(f"{prefix} principal point (frame px)")
    axs[2].set_xlabel("x")
    axs[2].set_ylabel("y")
    axs[2].invert_yaxis()
    labels = [f.replace(f"{film}_frame", "").replace(".tif", "") for f in df.fileName]
    for a in axs[:2]:
        a.set_xticks(x)
        a.set_xticklabels(labels, rotation=90)
        a.grid(True, alpha=0.3)
    fig.suptitle(f"{film} — {prefix} geometry")
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, f"geometry_{prefix}.png"), dpi=110)
    plt.close(fig)


def detection_grid(df, cfg, frames, outdir, labels, r=230):
    outp = os.path.join(outdir, "detection_grids")
    os.makedirs(outp, exist_ok=True)
    ncol = 4
    nrow = int(np.ceil(len(labels) / ncol))
    for fn in frames:
        row = df[df.fileName == fn].iloc[0]
        path = [p for p in cfg["frames"] if p.endswith(fn)][0]
        img = preprocess(load_gray8(path), cfg.get("preprocess", "raw"))
        fig, axs = plt.subplots(nrow, ncol, figsize=(4 * ncol, 4 * nrow))
        axs = np.atleast_1d(axs).ravel()
        for ax in axs:
            ax.axis("off")
        for ax, lab in zip(axs, labels):
            y, x = int(round(row[f"{lab}_y"])), int(round(row[f"{lab}_x"]))
            crop = img[max(0, y - r):y + r, max(0, x - r):x + r]
            ax.imshow(crop, cmap="gray")
            ax.plot(x - max(0, x - r), y - max(0, y - r), "r+", ms=18, mew=1.5)
            ax.set_title(f"{lab}  s={row[f'{lab}_score']:.3f}")
            ax.axis("off")
        fig.suptitle(fn)
        fig.tight_layout()
        fig.savefig(os.path.join(outp, f"grid_{fn}.png"), dpi=95)
        plt.close(fig)
        del img
        print("grid", fn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    args = ap.parse_args()
    cfg = json.load(open(args.config))
    outdir = os.path.join(cfg["outdir"], "qc")
    os.makedirs(outdir, exist_ok=True)
    df = pd.read_csv(os.path.join(cfg["outdir"], "fiducial_coordinates.csv"))
    film = film_name(cfg)
    labels = present_labels(df)

    score_distribution(df, outdir, film)
    _geometry_group(df, "corner", film, outdir)
    _geometry_group(df, "midside", film, outdir)

    # adversarial sample: worst score, worst geometry, random controls
    score_cols = [f"{l}_score" for l in labels]
    worst_score = df.loc[df[score_cols].min(axis=1).idxmin(), "fileName"]
    # worst geometry: largest angle deviation from median across present groups
    geo_dev = pd.Series(0.0, index=df.index)
    for prefix in ("corner", "midside"):
        if f"{prefix}_angle" in df.columns:
            geo_dev = np.maximum(geo_dev, (df[f"{prefix}_angle"] - df[f"{prefix}_angle"].median()).abs())
    worst_geo = df.loc[geo_dev.idxmax(), "fileName"]
    rng = np.random.default_rng(0)
    controls = list(rng.choice(df["fileName"].values, size=2, replace=False))
    sample = list(dict.fromkeys([worst_score, worst_geo] + controls))
    print("adversarial frames:", sample, "(worst_score=%s worst_geo=%s)" % (worst_score, worst_geo))
    detection_grid(df, cfg, sample, outdir, labels)


if __name__ == "__main__":
    main()
