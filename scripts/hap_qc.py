#!/usr/bin/env python
"""QC plots and adversarial detection grids for hap_fiducials output."""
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


def score_distribution(df, outdir):
    cols = [c for c in df.columns if c.endswith("_score")]
    fig, ax = plt.subplots(figsize=(8, 5))
    data = [df[c].values for c in cols]
    ax.boxplot(data, tick_labels=[c.replace("_score", "") for c in cols], showfliers=True)
    for i, d in enumerate(data):
        ax.scatter(np.full_like(d, i + 1, dtype=float), d, s=18, alpha=0.6, color="tab:blue")
    ax.set_ylabel("NCC match score")
    ax.set_title("SO345 corner match-score distribution (15 frames)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "score_distribution.png"), dpi=110)
    plt.close(fig)


def geometry_plots(df, outdir):
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.5))
    x = np.arange(len(df))
    axs[0].plot(x, df["corner_distA"], "o-", label="TL-BR (distA)")
    axs[0].plot(x, df["corner_distB"], "s-", label="TR-BL (distB)")
    axs[0].set_title("Opposing (diagonal) distances")
    axs[0].set_ylabel("px")
    axs[0].legend()
    axs[1].plot(x, df["corner_angle"], "o-", color="tab:green")
    axs[1].axhline(90, ls="--", color="k", alpha=0.5)
    axs[1].set_title("Diagonal intersection angle")
    axs[1].set_ylabel("degrees")
    axs[2].scatter(df["corner_pp_x"], df["corner_pp_y"], c=x, cmap="viridis")
    axs[2].set_title("Principal point (frame px)")
    axs[2].set_xlabel("x")
    axs[2].set_ylabel("y")
    axs[2].invert_yaxis()
    for a in axs[:2]:
        a.set_xticks(x)
        a.set_xticklabels([f.replace("SO345_frame", "").replace(".tif", "") for f in df.fileName], rotation=90)
        a.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "geometry.png"), dpi=110)
    plt.close(fig)


def detection_grid(df, cfg, frames, outdir, r=230):
    outp = os.path.join(outdir, "detection_grids")
    os.makedirs(outp, exist_ok=True)
    for fn in frames:
        row = df[df.fileName == fn].iloc[0]
        path = [p for p in cfg["frames"] if p.endswith(fn)][0]
        img = preprocess(load_gray8(path), cfg.get("preprocess", "raw"))
        fig, axs = plt.subplots(1, 4, figsize=(16, 4.4))
        for ax, lab in zip(axs, CORNER_LABELS):
            y, x = int(round(row[f"{lab}_y"])), int(round(row[f"{lab}_x"]))
            crop = img[max(0, y - r):y + r, max(0, x - r):x + r]
            ax.imshow(crop, cmap="gray")
            cy = y - max(0, y - r)
            cx = x - max(0, x - r)
            ax.plot(cx, cy, "r+", ms=18, mew=1.5)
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

    score_distribution(df, outdir)
    geometry_plots(df, outdir)

    # adversarial sample: worst score, worst geometry, random controls
    worst_score = df.loc[df[[f"{l}_score" for l in CORNER_LABELS]].min(axis=1).idxmin(), "fileName"]
    dmean = df["corner_distA"].mean()
    worst_geo = df.loc[(df["corner_distA"] - dmean).abs().idxmax(), "fileName"]
    rng = np.random.default_rng(0)
    controls = list(rng.choice(df["fileName"].values, size=2, replace=False))
    sample = list(dict.fromkeys([worst_score, worst_geo] + controls))
    print("adversarial frames:", sample)
    detection_grid(df, cfg, sample, outdir)


if __name__ == "__main__":
    main()
