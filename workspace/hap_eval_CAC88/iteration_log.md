# CAC88 — fiducial detection iteration log

Set: CAC88, 14 frames (`~/hap-frames/CAC/CAC88/`, frames 5078–5091).
Full-res 8-bit TIFFs, ~16110×16110 px (per-frame variation ~10–15 px).
Pipeline: `scripts/hap_fiducials.py` (config `workspace/config_CAC88.json`).
Matching: HIPP normalized cross-correlation (`cv2.TM_CCOEFF_NORMED`) in
per-frame proportional windows. **Preprocess: morphological black-hat
(`blackhat:25`)** — isolates the thin dark `+` crosses from terrain; marks come
out bright, so templates are extracted from a black-hat frame (CAC88_frame5083).

Score = correlation peak per mark. Geometry = opposing-mark distance (px),
intersection angle (deg), principal point (px). Pairing:
`distA` = left–right (mid-side) / TL–BR (corner); `distB` = top–bottom / TR–BL.

Fiducial layout (see characterization.md): **8 marks — 4 corner + 4 mid-side,
all dark `+` crosses (reversed polarity vs SO345).** Corner = small symmetric
`+`; mid-side = asymmetric `+` (long arm ⟂ edge, short arm ∥ edge) over terrain.

Stage 1 characterization located all 8 marks on the reference frame
(CAC88_frame5083) by synthetic-cross matching (corners) and arm-projection
intersection finding (mid-sides); see `qc/explore/frame5083_centers.json`.

---

## Iteration 0 — seed templates (Stage 2), full black-hat frame

- **Change:** extracted black-hat template chips from CAC88_frame5083 — one
  corner `+` (240×240, from TL) and **per-orientation** mid-side chips:
  `midside_h` (440×440, long-horizontal, from left) for left/right and
  `midside_v` (440×440, long-vertical, from top) for top/bottom. Preprocess
  `blackhat:25`, windows `half=450`.
- **Result (14 frames), median score / (min):**
  | position | median | min |
  |---|---|---|
  | corner_tl | 0.847 | 0.773 |
  | corner_tr | 0.777 | 0.318 |
  | corner_br | 0.770 | 0.258 |
  | corner_bl | 0.787 | 0.446 |
  | midside_left | 0.814 | 0.654 |
  | midside_top | 0.569 | 0.473 |
  | midside_right | 0.554 | 0.457 |
  | midside_bottom | 0.358 | 0.270 |
  - **Geometry:** corner distA std 3.1 / distB 0.66 px; corner angle 89.945° ±
    0.14° (range 0.53°). **Mid-side distA std 60 / distB std 72 px (ranges
    ~230 px)** — large.
- **Diagnosis:** corners mostly fine (a couple of low-score frames). Mid-sides
  have big distance spreads while the **intersection angle stays ~90°** — the
  signature of the matcher **sliding along a long arm** (sliding moves the
  intersection along a line without rotating it). The per-orientation V template
  in particular (top/bottom) let the match slide vertically. Next: kill the long
  arm.

## Iteration 1 — compact symmetric mid-side template (one template, all sides)

- **Change (one):** replaced the two long mid-side templates with a single
  **compact** template `midside_plus.tif` (220×220), cropped tightly (±110 px)
  around the intersection so only ~110 px of each arm is included. This turns
  the mark into a **symmetric compact `+`** — no long arm to slide along, and
  rotation-symmetric, so one template serves all four mid-sides. Corner template
  and windows unchanged.
- **Result (14 frames):**
  - **distA (left–right) std 0.54 px (range 1.9)** — fixed.
  - distB (top–bottom) std 103 px (range 331) — improved from ~230-spread noise
    to just **2 residual outlier frames** (5087, 5091) where top/bottom still
    slid ~200–300 px along the vertical arm.
  - Mid-side medians up: left 0.888, right 0.751, top 0.653, bottom 0.623.
- **Diagnosis:** the compact template removed most sliding; the two survivors
  slide because their intersection is faint (damage) and the ±450 window still
  admits a competing terrain feature far along the arm. Mark positions are
  extremely stable across the set (each mark's y/x spans only ~2–11 px on the
  good frames), so the window can be made far tighter. Next: tighten windows.

## Iteration 2 — tight per-frame windows

- **Change (one):** `corner_window_half` and `midside_window_half` 450 → **180**
  (window 360 px vs templates 220–240 px ⇒ the match can move only ±60–70 px
  from the proportional expected centre — comfortably more than the ~11 px real
  per-frame variation, but far too little to permit a 200 px slide).
- **Result (14 frames), final:**
  - **Corner** distA std 1.01 / distB 0.66 px (ranges ≤3 px); angle 89.983° ±
    0.002° (range 0.006°); PP std ~3.7 px.
  - **Mid-side** distA std 0.54 / distB 0.81 px (ranges ≤2.9 px); angle 89.988°
    ± 0.041° (one frame, 5091, at 89.85°); PP std ~3.7 px.
  - **Corner PP (≈8058, 8052) and mid-side PP (≈8061, 8051) agree to ~3 px.**
  - Scores unchanged in shape (windowing cannot change an NCC peak value):
    corners 0.77–0.85 median, mid-sides 0.62–0.89 median, with low tails on
    damage-affected marks (down to 0.14).
- **Diagnosis:** all sliding eliminated; every opposing distance now constant to
  ~1 px. Remaining low scores are intrinsic (local emulsion damage / low
  contrast), not misdetections — confirmed by geometry and Stage-6 crops.
  **Converged.**

## Convergence & rejection threshold (final)

- **Stopped at iteration 2.** Templates: `templates/corner_plus.tif` (240×240)
  shared across corners; `templates/midside_plus.tif` (220×220, compact
  symmetric `+`) shared across mid-sides. Preprocess `blackhat:25`. Subpixel:
  parabolic peak interpolation.
- **Score summary (final medians / min):** corner_tl 0.847/0.773, corner_tr
  0.777/0.318, corner_br 0.770/0.141, corner_bl 0.787/0.446; midside_left
  0.888/0.743, midside_top 0.653/0.498, midside_right 0.751/0.688,
  midside_bottom 0.623/0.215. Per-position modes are broad; the low tails are
  all geometry-validated (damage/low-contrast marks), analogous to SO345's TL.
- **Geometry (final, 14 frames):** corner diagonal distance ~20927–20930 px
  (std ~1 px), angle 89.983° ± 0.002°; mid-side distances ~14797 / ~14805 px
  (std <1 px), angle ~89.99°; corner & mid-side principal points agree to ~3 px,
  PP std ~3.7 px. Worst-score frame (5089, corner_br 0.14 — mottled-damage
  corner) and worst-geometry frame (5091) both pass Stage-6 visual inspection.
- **Rejection threshold:** absolute floor **0.12** on the NCC score (below the
  lowest geometry-validated detection, 0.141). As with SO345, a median-relative
  cut is inappropriate — the true-match modes here are intrinsically broad and
  a relative cut would wrongly NaN correct low-contrast/damaged marks. No marks
  are rejected; geometry is the acceptance test.

## Flagged individual problem marks (not template issues)

- **frame5091 `midside_bottom`** (score 0.215): the mark sits in a heavily
  damaged/blotchy emulsion region; it is located to within ~18 px (the source
  of the set's single 0.14° angle deviation) but the exact intersection is
  obscured. Flag for manual refinement if subpixel accuracy is required here.
- **frame5089 `corner_br`** (score 0.141): mottled-damage region; visually
  verified correctly located (Stage-6 crop) despite the very low score. Kept.
