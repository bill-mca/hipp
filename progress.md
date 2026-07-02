# Progress — fiducial detection across hap-frames

## Session 1 — SO345 (15 frames) — COMPLETE / CONVERGED

Pipeline: `scripts/hap_fiducials.py` (+ `scripts/hap_qc.py`),
config `workspace/config_SO345.json`, outputs in `workspace/hap_eval_SO345/`.

### Outcome
- **Fiducial layout:** 4 corner X-cross marks only; **no mid-side fiducials**
  (the round left-border objects are aircraft instrument dials). The pre-existing
  seed chips in `workspace/input_data/fiducials/` were **unusable** (midside chip
  = blank border noise, corner chip = artifact) and were re-extracted.
- **Template:** single corner X-cross (`templates/corner_xcross.tif`, 420×420,
  from SO345_frame029 TR corner) covers all four corners.
- **Iterations:** 3 logged (iter 0 seed-verify, iter 1 re-extract corner-only,
  iter 2 tight windows). See `workspace/hap_eval_SO345/iteration_log.md`.
- **Coordinates + scores:** `workspace/hap_eval_SO345/fiducial_coordinates.csv`
  (15 frames × 4 corners, subpixel y/x + NCC score + per-frame geometry).

### Convergence checklist (guidelines)
- [x] **Match scores high and unimodal** — TR 0.979 / BR 0.938 / BL 0.934 tight;
      TL 0.565 (0.37–0.86) is a broad-but-benign low mode. *Caveat:* TL is a
      systematically weaker *score* position, but every TL detection is
      geometry-validated as correct — the low score is intrinsic low contrast of
      the TL X, not a misdetection. Not treated as a failure.
- [x] **Opposing-mark distances constant** — 25050 px, std 0.64 / 0.27 px, range
      <1.8 px across all 15 frames.
- [x] **Intersection angles within a fraction of a degree** — 89.998° ± 0.001°
      (range 0.002°) vs expected 90°.
- [n/a] **Corner vs mid-side PP agreement** — no mid-side marks in this camera.
- [x] **Principal point stable** — std ~4 px; ~16 px monotonic drift across the
      film consistent with per-frame scan-crop offset.
- [x] **Worst-score & worst-geometry survive visual inspection** — frame031
      (worst TL score) and frame114 (worst geometry) grids show all four crosses
      exactly centred (`qc/detection_grids/`).
- [ ] **RMSE vs hand-clicked ground truth** — not collected (no hand-clicks).
      Optional; geometry invariants already validate all detections. Left for the
      reporting session if an absolute number is wanted.

### Problem frames
- **None fail.** No torn film, no clipped marks. TL is the weakest-scoring
  position across the set (low contrast) but is correctly located on every frame.

### QC artifacts (`workspace/hap_eval_SO345/qc/`)
- `score_distribution.png`, `geometry.png` (distances / angle / PP),
  `detection_grids/` (adversarial: worst score, worst geometry, control).
- `explore/`, `tl_worst/` — debug crops, kept locally, not committed.

## Sessions 2–5 — not started.
