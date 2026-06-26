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

The detection / scoring logic lives in fidstudio/backend/engine.py so that this CLI
and the Fiducial Studio web UI share one implementation; this file is a thin wrapper.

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
                                 #   interior orientation barely moves (e.g. SO345).
  "position_reject_px": 150      # optional, outlier rejection radius (px)
}
"""
import argparse
import json
import os
import sys

# share the detection engine with the Fiducial Studio web backend
_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)
from fidstudio.backend import engine


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", required=True, help="cohort JSON config")
    ap.add_argument("--out", required=True, help="output directory")
    args = ap.parse_args()

    cfg = json.load(open(os.path.expanduser(args.config)))
    out = engine.run_evaluation(cfg, outdir=args.out, write_qc=True)
    summary = out["summary"]
    W, H = summary["image_size"]
    thresh = summary["position_reject_px"]

    print(f"\nimage {W}x{H}, centre ({W//2},{H//2}), {summary['n_frames']} frames, reject>{thresh}px\n")
    print(f"{'config':10s} {'radial_rms':>11s} {'radial_max':>11s} {'pp_mean':>16s} {'rejected':>9s}")
    for name, s in summary["configs"].items():
        print(f"{name:10s} {s['pp_radial_rms']:11.1f} {s['pp_radial_max']:11.1f} "
              f"{str(s['pp_mean']):>16s} {s['n_fiducials_position_rejected']:9d}")
    print(f"\nwrote {args.out}/results.json and QC overlays in {args.out}/qc/")
    print("Check: corner should beat midside; PP mean near image centre; open the QC overlays.")


if __name__ == "__main__":
    main()
