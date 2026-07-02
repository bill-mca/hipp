# SO345 — fiducial detection iteration log

Set: SO345, 15 frames (`~/hap-frames/SO/SO345/`, frames 029–032, 079–083, 112–117).
Full-res 16-bit TIFFs, ~19730×20650 px (per-frame variation ~±20 px).
Pipeline: `scripts/hap_fiducials.py` (config `workspace/config_SO345.json`).
Matching: HIPP normalized cross-correlation (`cv2.TM_CCOEFF_NORMED`) in
per-frame proportional windows. Preprocess: 16→8-bit linear reduction
(÷256, cv2-equivalent) so frames match chips made with `cv2.imread`.

Score = correlation peak per mark. Geometry = opposing-mark distance (px),
diagonal intersection angle (deg), principal point (px).

Fiducial layout (see characterization.md): **4 corner X-cross marks only, no
mid-side fiducials.** Opposing pairs are the diagonals TL–BR and TR–BL.

---

## Iteration 0 — verify seed chips (Stage 2)

- **Change:** ran detection with the pre-existing seed chips in
  `workspace/input_data/fiducials/` (corner_fiducial.tif, midside_fiducial.tif),
  corner+midside, preprocess=raw. 2-frame smoke test.
- **Result:**
  - corner scores median ≈ 0.61–0.69 (mediocre), midside median ≈ 0.06 (garbage).
  - geometry wildly inconsistent (corner distB std 1248 px; midside std >1000 px).
- **Diagnosis (from visual inspection of chips + frame windows):**
  - `midside_fiducial.tif` is **blank border noise** (values 0–28, no structure) —
    there is *no* mid-side fiducial in this camera; the round objects on the left
    border are aircraft **instrument dials** (clock + altimeter), not marks.
  - `corner_fiducial.tif` captured an artifact, not a clean X-cross.
  - **Verdict: seed chips unusable — re-extract.** Mid-side detection dropped
    entirely (marks do not exist).

## Iteration 1 — re-extracted corner X-cross template, corner-only

- **Change (one):** extracted a fresh 420×420 corner template centered on the
  X-cross central dot from `SO345_frame029` top-right corner
  (`templates/corner_xcross.tif`); midside detection removed. preprocess=raw,
  full quarter-frame search windows (`define_corner_windows`).
- **Result (15 frames):** median score / (min):
  | position | median | min | max |
  |---|---|---|---|
  | corner_tl | 0.565 | 0.372 | 0.861 |
  | corner_tr | 0.979 | 0.970 | 1.000 |
  | corner_br | 0.938 | 0.929 | 0.944 |
  | corner_bl | 0.934 | 0.870 | 0.941 |
  - **Geometry (excellent):** opposing distance mean 25050 px,
    distA std 0.64 px / distB std 0.27 px (range <1.8 px across all 15 frames);
    intersection angle 89.998° ± 0.001°; principal point std ~4 px.
- **Diagnosis:** TR/BR/BL scores high and tight. **TL systematically low and
  variable** — but distA (TL–BR pair) is constant to <1 px on *every* frame,
  including the 0.37-score frames, i.e. **TL is correctly located everywhere**.
  Cause: the bright "SO345" annotation text in the TL black border sits ~200 px
  from the X and depresses the normalized-correlation peak; the argmax still
  lands on the X. So this is a monitoring-signal issue, not a detection error.
  Next: tighten the corner search windows around the expected X location to see
  if the TL score can be lifted (window change, one variable).

## Iteration 2 — tight per-frame corner windows

- **Change (one):** replaced full quarter-frame windows with tight 1300×1300 px
  windows centred on the expected corner-X location (proportional fractions of
  each frame's own H×W, from frame029: TL 0.0488,0.0929 / TR 0.0510,0.9523 /
  BR 0.9494,0.9512 / BL 0.9482,0.0929). `corner_window_half=650`.
- **Result:** scores **identical** to iteration 1 (TL median 0.565/min 0.372;
  TR 0.979; BR 0.938; BL 0.934). Geometry identical. Runtime halved
  (~80 s → ~44 s for 15 frames).
- **Diagnosis:** as expected — the `TM_CCOEFF_NORMED` peak value depends only on
  the template-sized patch at the match location, so window extent cannot lift a
  score. Kept purely for speed and to exclude far-field distractors from the
  argmax. **TL cannot be improved by windowing.**
- **Root cause of low TL score (confirmed visually, Stage 6 crops in
  `qc/tl_worst/` and `qc/detection_grids/grid_SO345_frame031`):** the TL X-cross
  is genuinely **faint / low-contrast** (dim grey arms) on many frames, whereas
  the template was taken from the bright TR X. The mark shape is identical and
  the detected centre is exact on every frame; the reduced SNR simply lowers the
  normalised-correlation peak. Contrast normalisation cannot recover lost SNR,
  and averaging a faint TL into the template would only depress the strong
  TR/BR/BL positions (NCC is already contrast-invariant). **No further template
  iteration is warranted** — intrinsic image variation, not a template defect,
  and geometrically validated.

## Convergence & rejection threshold (final)

- **Stopped at iteration 2.** Template `templates/corner_xcross.tif`
  (420×420, from SO345_frame029 TR). Preprocess: raw ÷256. Subpixel: parabolic
  peak interpolation on the correlation surface.
- **Score summary (final):** TL 0.565 (0.372–0.861); TR 0.979 (0.970–1.000);
  BR 0.938 (0.929–0.944); BL 0.934 (0.870–0.941). Unimodal per position; TL is a
  broad-but-benign low mode (all validated correct).
- **Geometry (final, 15 frames):** opposing diagonal distance 25050.2 / 25051.0
  px, std 0.64 / 0.27 px, total range <1.8 px; intersection angle
  89.998° ± 0.001° (range 0.002°); principal point std ~4 px, wandering ~16 px
  monotonically across the film (per-frame scan-crop offset, not misdetection).
  Worst-score (frame031) and worst-geometry (frame114) frames pass visual
  inspection — all four crosses dead-on.
- **Rejection threshold:** absolute floor **0.30** on the corner NCC score.
  Every one of the 60 corner detections (15×4) is geometry-validated; the lowest
  is 0.372, so 0.30 sits below the true-match cloud and far above garbage. A
  per-position *median-relative* threshold (`nan_low_scoring_fiducial_matches`) is
  **inappropriate here** because the TL true-match mode is intrinsically broad
  (0.37–0.86); a median-relative cut would wrongly NaN correct TL points. No
  marks were rejected.
