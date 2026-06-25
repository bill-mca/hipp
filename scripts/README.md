# `scripts/hipp_eval/` — HIPP fiducial-detection evaluation toolkit (T53)

Tools for testing whether [HIPP](https://github.com/friedrichknuth/hipp) can
detect fiducials and recover a stable principal point on a GA image cohort,
**and** for measuring whether the result is trustworthy before it feeds Stage 1
(T54) or per-cone self-calibration (T55).

Read the evidence first: [`docs/hipp-cac80-evaluation.md`](../../docs/hipp-cac80-evaluation.md).
Follow the procedure: [`docs/hipp-new-imageset-runbook.md`](../../docs/hipp-new-imageset-runbook.md).

These run on **hectar** (raw scans + gdal are local). `evaluate_hipp.py` imports
`hipp`, so run it inside the HIPP venv from the runbook (§1). `preview_fiducials.py`
needs only `opencv-python` + `numpy`.

| tool | needs HIPP venv? | purpose |
|---|---|---|
| `preview_fiducials.py` | no (opencv+numpy) | downsampled full-frame + full-res edge/corner crops, optional `--reticle` zoom; **identify the fiducial layout and refine coordinates** |
| `evaluate_hipp.py` | yes | clean templates → HIPP detection (`define_*_windows` + `match_template`) → opposing-pair PP → **position**-based outlier rejection → scatter metrics + QC overlays; **test the result** |
| `example_config_cac80.json` | — | worked CAC80 config (frames 5008–5013, reference 5010, corner + mid-side fiducials) |
| `example_config_so345_corners.json` | — | **recommended** SO345 config (16 frames, corner X-crosses, wide windows, 16.8 px PP RMS; see [`docs/hipp-so345-evaluation.md`](../../docs/hipp-so345-evaluation.md)) |
| `example_config_so345.json` | — | SO345 **mid-side fallback** config (wedge apexes, `box` templates + tight `search_margin_px`) |

Both scripts print full usage with `--help`.

## Quick start (CAC80)

```bash
# 1. inspect the layout
python preview_fiducials.py --frame ~/hap-frames/CAC/CAC80/CAC80_frame5010.tif --out /tmp/preview

# 2. evaluate (inside the HIPP venv — see runbook §1)
python evaluate_hipp.py --config example_config_cac80.json --out /tmp/hipp_eval
```

`results.json` reports `pp_radial_rms` per config (`corner4`, `midside4`, `all8`);
QC overlays land in `<out>/qc/`. On CAC80 the corner config should land ~18 px
radial RMS after position rejection — see the evaluation doc for the full numbers.

## Key findings baked into these tools

- **Clean templates** (CLAHE + linear stretch), **not** HIPP's
  `threshold_and_add_noise` (NAGAP-tuned; destroys cross-on-bright-patch marks).
- **Corner fiducials** beat mid-side (~5×): the curved film-corner edge anchors
  the match.
- **Per-corner** templates (asymmetric film edges), not one-fits-all-corners.
- **Position-based** outlier rejection (median ± N px), not HIPP's score gate
  (which over-rejects small sets and misses confident-but-wrong matches).
- **Subpixel refinement skipped** — negligible at scan resolution.
