# AUSC91 — fiducial detection iteration log

Set: AUSC91, 5 frames (`~/hap-frames/AUSC/AUSC91/`, frames 000/001/006/008/013).
Full-res **24-bit RGB** TIFFs, ~19335×20630 px (per-frame variation ~20 px).
Pipeline: `scripts/hap_fiducials.py` (config `workspace/config_AUSC91.json`).
Matching: HIPP normalized cross-correlation (`cv2.TM_CCOEFF_NORMED`) in
per-frame proportional windows. **Channel: green single-channel; preprocess:
raw** (marks are bright-on-black in the rebate — no black-hat needed).

Score = correlation peak per mark. Geometry = opposing-mark distance (px),
intersection angle (deg), principal point (px). Pairing: `distA` = left–right,
`distB` = top–bottom.

Fiducial layout (see characterization.md): **4 mid-side marks only**, one per
side, of **differing shapes** — left/right bright **dot**, top triangular
**tab** apex, bottom **notch** — all bright features in the black rebate.
Per-position templates required.

Stage-1 confirmation: frame000-vs-frame001 comparison of each mid-side region
showed all four marks fixed in the rebate while terrain shifted → fiducials, not
terrain (`qc/explore/cmp_*.png`).

---

## Iteration 0 — seed 4 per-position templates from frame000 (Stage 2), raw green

- **Change:** extracted 4 mid-side template chips from AUSC91_frame000 (green):
  `left.tif` / `right.tif` (180×180, centred on the bright dot by rebate-masked
  centroid) and `top.tif` / `bottom.tif` (240×240, on the tab apex / notch).
  Channel green, preprocess raw, windows `midside_window_half = 300`, subpixel
  parabolic.
- **Result (5 frames), median score / (min):**
  | position | median | min |
  |---|---|---|
  | midside_left  | 0.996 | 0.995 |
  | midside_top   | 0.968 | 0.860 |
  | midside_right | 0.994 | 0.992 |
  | midside_bottom| 0.901 | 0.869 |
  - **Geometry:** distA (L–R) mean 18562 std **1.07** (range 2.7); distB (T–B)
    mean 19030 std **3.34** (range 8.3); angle **89.948° ± 0.006°** (range
    0.014°); PP (≈9673, 10277) std ~5.5 / 5.7 px.
- **Diagnosis:** **converged on the first pass.** The marks are high-contrast
  bright-on-black, so raw-green NCC nails them immediately: dots ~0.99,
  tab 0.97, notch 0.90. Scores are unimodal per position (tight min–max) and
  every opposing distance is constant to ≤3.3 px std with the angle a hair under
  90°. The dot positions dominate accuracy; the tab/notch are the weaker
  (terrain-adjacent) positions but geometrically solid. Nothing to re-seed —
  there is no low mode to chase.

## Convergence & rejection threshold (final)

- **Stopped at iteration 0.** Templates: `templates/{left,top,right,bottom}.tif`
  (per-position). Channel green, preprocess raw, subpixel parabolic,
  `midside_window_half = 300`.
- **Score summary (final):** left 0.996, top 0.968, right 0.994, bottom 0.901
  (medians); all mins ≥ 0.86.
- **Geometry (final, 5 frames):** L–R 18562 px (std 1.1), T–B 19030 px
  (std 3.3), angle 89.948° ± 0.006°, PP std ~5.5 px. All 5 frames pass Stage-6
  visual closeups (`qc/closeups/`); 0 flagged.
- **Rejection threshold:** absolute floor **0.0** (config `reject_threshold`) —
  no marks are anywhere near garbage (min score 0.86), so no cut is needed;
  geometry is the acceptance test. A valley-seated threshold is moot with a
  single tight true-match mode per position.

## Flagged individual problem marks

- **None.** No torn film, no clipped or damaged marks across the 5 frames.
  Bottom notch (score 0.90) is the weakest position — terrain-adjacent — but
  correctly located on every frame.
