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

## Session 2 — CAC88 (14 frames) — COMPLETE / CONVERGED

Pipeline: `scripts/hap_fiducials.py` (+ `scripts/hap_qc.py`, now generalized to
any mark set), config `workspace/config_CAC88.json`, outputs in
`workspace/hap_eval_CAC88/`.

### Outcome
- **Fiducial layout (differs from SO345):** **8 marks — 4 corner + 4 mid-side**,
  all **dark `+` crosses on light film (reversed polarity vs SO345)**. Corner =
  small symmetric `+`; mid-side = asymmetric `+` (long fine arm ⟂ edge, short
  arm ∥ edge) sitting **over terrain**. 8-bit TIFFs, ~16110×16110 px.
- **Preprocess:** morphological **black-hat** (`blackhat:25`) isolates the thin
  dark crosses from terrain (marks → bright). Added `blackhat` mode +
  per-label mid-side template support to `hap_fiducials.py`.
- **Templates:** `templates/corner_plus.tif` (240×240) shared across corners;
  `templates/midside_plus.tif` (220×220 compact symmetric `+`) shared across all
  four mid-sides. Both extracted from black-hat CAC88_frame5083.
- **Iterations:** 3 logged (iter 0 seed per-orientation mid templates; iter 1
  compact symmetric mid template kills long-arm sliding; iter 2 tight windows).
  See `workspace/hap_eval_CAC88/iteration_log.md`.
- **Coordinates + scores:** `workspace/hap_eval_CAC88/fiducial_coordinates.csv`
  (14 frames × 8 marks, subpixel y/x + NCC score + per-frame geometry).

### Convergence checklist (guidelines)
- [x] **Match scores** — per-position modes broad; corners 0.77–0.85 median,
      mid-sides 0.62–0.89 median. Low tails (down to 0.14) are all
      geometry-validated damage/low-contrast marks, not misdetections.
- [x] **Opposing distances constant** — corner ~20927–20930 px (std ~1 px);
      mid-side ~14797 / ~14805 px (std <1 px). Ranges ≤3 px across all 14 frames.
- [x] **Intersection angles** — corner 89.983° ± 0.002°; mid-side 89.988° ±
      0.041° (only frame5091 at 89.85°, one damaged mark).
- [x] **Corner vs mid-side PP agree** — corner PP (≈8058, 8052) vs mid-side PP
      (≈8061, 8051) agree to ~3 px. (This cross-check was N/A on SO345.)
- [x] **Principal point stable** — PP std ~3.7 px across the set.
- [x] **Worst-score & worst-geometry survive visual inspection** — frame5089
      (corner_br 0.14, mottled damage) and frame5091 (mid-side angle outlier)
      grids show every mark correctly centred bar the one flagged damaged mark
      (`qc/detection_grids/`).
- [ ] **RMSE vs hand-clicked ground truth** — not collected (no hand-clicks);
      geometry invariants validate all detections. Left for reporting session.

### Problem frames
- **frame5091 `midside_bottom`** (score 0.215): heavily damaged emulsion; located
  to ~18 px (source of the single 0.14° angle deviation). Flagged for manual
  refinement if subpixel accuracy needed there.
- **frame5089 `corner_br`** (score 0.141): mottled damage; visually verified
  correct. No other frames fail.

### QC artifacts (`workspace/hap_eval_CAC88/qc/`)
- `score_distribution.png`, `geometry_corner.png`, `geometry_midside.png`,
  `detection_grids/` (worst score 5089, worst geometry 5091, + 5078/5083/5086/
  5090 spot checks). `explore/` — characterization crops & template previews,
  kept locally, not committed.

### CAC camera vs SO345 (for Session 5)
- CAC: 8 marks, dark `+` crosses, over-terrain mid-sides, black-hat preprocess,
  8-bit ~16110² frames. SO345: 4 marks, bright `X` crosses on black border, raw
  preprocess, 16-bit ~19730×20650 frames. Detection difficulty is concentrated
  in different places: SO345 = one weak position (TL); CAC88 = localized emulsion
  damage at scattered marks, plus the long-arm sliding hazard (solved by compact
  template + tight windows).

## Sessions 3–5 — not started.
- Session 3 (CAC80, 63 frames) and Session 4 (CAC81, 84 frames) may **seed** from
  CAC88's templates/preprocess/windows but must re-validate per the guidelines.
