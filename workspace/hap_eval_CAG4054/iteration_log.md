# CAG4054 — iteration log

5 frames, ~20663×19740 uint16 (**16-bit L, wider than tall, W>H**) — the **same
dimensions, scale and camera as CAG67** (Session 8; CAG67 was 20670×19753). 8
marks = 4 corner **bright white X-crosses** (central dot, on black film rebate) +
4 **mid-side triangular tab/notch marks** cut into the rebate edge (top bright
apex-up tab, bottom dark V-notch, left/right outward arrowhead tabs). Raw
preprocess (all marks are high-contrast film-vs-rebate silhouettes; no
morphology). Seeded directly from the CAG67 templates + fractions per the backlog.
One change per step; match-score medians + key geometry recorded each iteration.

## iter 0 — reuse the CAG67 templates + fractions wholesale (CONVERGED)
- **Characterization first (native res, frame5001):** confirmed the layout is
  **identical to CAG67** before running anything — all four corners are bright-X
  crosses (TL bright/clear, TR faint dark-grey — corner contrast varies
  frame-to-frame and position-to-position, but the shape and scale match), and
  the four mid-sides are the CAG67 edge tabs (top apex-up tab, bottom V-notch,
  left/right outward arrowheads). See `explore/corner_*.png`, `explore/mid_*.png`.
- **Change:** reuse the CAG67 `corner_xcross.tif` (SO345-lineage bright X) + the 4
  per-position `midside_{left,top,right,bottom}.tif` tab templates, and the CAG67
  expected fractions verbatim. Corner window half=500, mid-side half=350, raw
  preprocess, reject floor 0.30.
- **Scores (median / min):** corners TL 0.916 / TR 0.878 / BR 0.875 / BL 0.806;
  mid-sides ML 0.949 / MT 0.871 / MR 0.948 / MB 0.857. All high and unimodal per
  position (min ≥ 0.76, well clear of the 0.30 floor).
- **Geometry:**
  - Corner diagonals **25082 px** (distA std 0.54, distB std 0.81, range <2 px) —
    ≈ CAG67's 25055 and SO345's 25050 (~0.1 % larger, a tiny consistent
    cross-film scale offset) → **same 16-bit camera confirmed**.
  - Corner angle **89.999° ± 0.001°** (range 0.002°).
  - Mid-side opposing distances L–R **19438 px** (std 1.4), T–B **19467 px**
    (std 1.2), range ≤3.5 px.
  - Mid-side angle **89.884° ± 0.005°** — the same *consistent* ~0.12° off-square
    CAG67 showed (89.853°), a systematic consequence of the four tabs having
    different shapes (apexes are not a perfectly rectangular reference set), not
    noise; the std is 0.005°.
  - Corner PP (9862.9, 10799.7) vs mid-side PP (9874.9, 10786.2) agree to
    **~18 px** (cf. CAG67 ~14 px). PP std **~1 px** across the 5 frames (tighter
    than CAG67's ~9.5 px).
- **Verdict: CONVERGED at iter 0.** The CAG67 templates + fractions transfer with
  **zero adaptation** — CAG4054 is the same CAG camera as CAG67. No iteration 1/2
  needed. 0 flagged frames (0 review / 0 weak).

## Convergence summary
- Corner scores 0.81–0.92, mid-side 0.86–0.95, all unimodal per position.
- Corner diagonals std ≤0.81 px (range ≤2); mid-side distances std ≤1.4 px.
- Corner angle 89.999° ± 0.001°; mid-side angle 89.884° ± 0.005° (systematic tab
  asymmetry, stable across frames — same as CAG67).
- Corner PP (9862.9, 10799.7) vs mid-side PP (9874.9, 10786.2): agree ~18 px, PP
  std ~1 px across the 5 frames.
- **0 frames flagged.** Worst-scoring frame (5311, MT 0.76) closeup shows all 8
  marks correctly on their fiducials — the four corner crosshairs dead-centre on
  each faint X-junction, all four tabs apex-located (`qc/closeups/`).
- **RMSE vs hand-clicked ground truth** — not collected (no hand-clicks);
  geometry invariants + corner↔mid-side PP agreement validate all detections.

## For Session 20 (Phase-2 report)
- **CAG4054 = CAG67, same camera, textbook template reuse.** This is the cleanest
  reuse case in Phase 2: an entire template set + fraction map from one film of a
  family transferred to another film of the same family with zero iteration and
  reproduced the geometry (25082 vs 25055 px corner diagonal, 89.884° vs 89.853°
  mid-side angle). Contrast the CAGC and CAC "extras" sessions, where the family
  name did *not* imply one camera and templates had to be rebuilt — CAG is the
  counter-example where the family label *does* hold across two films.
- Corner contrast varies within the set (TL bright, TR faint dark-grey) but NCC's
  contrast-normalization handles it — all four corners score 0.80–0.94 and locate
  to sub-px-consistent diagonals regardless.
