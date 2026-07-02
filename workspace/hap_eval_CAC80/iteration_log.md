# CAC80 — fiducial detection iteration log

Set: CAC80, 63 frames (`~/hap-frames/CAC/CAC80/`, 5001–5044, 5105–5125).
Full-res 8-bit TIFFs, ~16060×16060 px. Pipeline: `scripts/hap_fiducials.py`
(config `workspace/config_CAC80.json`). Same CAC camera as CAC88: 8 marks
(4 corner + 4 mid-side), dark `+` crosses, over-terrain mid-sides. **Seeded from
CAC88 and re-validated.**

Score = NCC correlation peak per mark. Geometry = opposing-mark distance (px),
intersection angle (deg), principal point (px). `distA` = left–right / TL–BR;
`distB` = top–bottom / TR–BL.

**Scale regimes:** frames ≤5022 and ≥5025 differ by ~18 px (~0.09 %) in every
mark distance — a real two-scale split. All geometry spreads below are quoted
**within regime** (pooling the two inflates every distance std by ~9–13 px).

---

## Iteration 0 — seed CAC88 templates + preprocess (Stage 2 verify)

- **Change:** ran CAC88's final templates (`corner_plus`, `midside_plus`),
  `preprocess=blackhat:25`, windows half=280, corner fractions from a CAC80 ref
  frame, mid-side fractions from CAC88.
- **Result (63 frames):** mid-sides transferred well on clean frames
  (`midside_left` median 0.70, distances tight) but corners were weak
  (medians 0.41–0.58, min <0.1) and geometry spread large (corner distA std 70,
  distB 89 px pooled). 
- **Diagnosis:** the mid-side template transfers; corners do not score well on
  CAC80's grainy film. Wide windows admit slides. Re-extract native templates
  and address grain + windows.

## Iteration 1 — native CAC80 templates

- **Change (one):** re-extracted corner + compact mid-side templates from a
  clean CAC80 frame (5018), windows still 280.
- **Result:** essentially neutral (corner medians ~0.44, geometry unchanged).
- **Diagnosis:** the marks are the *same shape* as CAC88 — a native template
  doesn't help because the problem is **image grain**, not template mismatch.

## Iteration 2 — tighten windows (280 → 200)

- **Change (one):** `corner/midside_window_half` 280 → 200.
- **Result:** geometry improved (corner distA std 70→19, distB 89→35 pooled) —
  slides suppressed — but corner scores unchanged (~0.44) and gross outliers
  remained on the grainiest frames.
- **Diagnosis:** windowing stops far slides but cannot fix low SNR; corners
  still jitter/mislocate onto grain within the window.

## Iteration 3 — Gaussian pre-blur before black-hat (grain suppression)

- **Change (one):** `preprocess = blackhat:25:2.5` (σ=2.5 Gaussian pre-blur,
  then black-hat); templates re-extracted in the same space. Added the
  `blackhat:k:sigma` preprocess option to `hap_fiducials.py`.
- **Result:** **scores jumped** — corners 0.44→0.64–0.70, mid-sides up to 0.81.
  Cross SNR in a corner window rose from ~6 to ~11. Geometry spread fell
  (corner distA std 19→28 pooled but the pooled figure now reflects the scale
  regimes; within-regime it improved). Grain speckle is finer than the ~8 px
  arms, so the blur suppresses it preferentially.
- **Diagnosis:** grain suppression is the key lever for this film. Remaining
  spread is the two scale regimes plus low-contrast corner jitter.

## Iteration 4 — re-centre windows on robust medians, tighten (200 → 160)

- **Change (one):** replaced the single-frame reference fractions with the
  **robust per-mark median** fractional positions from iter 3, and tightened
  windows to half=160.
- **Result (final), within-regime spread:**
  | regime | corner distA/B std | corner angle std | mid distA/B std | mid angle std |
  |---|---|---|---|---|
  | ≤5022 (n=22) | 10.3 / 10.8 px | 0.003° | 1.1 / 1.1 px | 0.002° |
  | ≥5025 (n=41) | 7.5 / 9.8 px | 0.032° | 13.5 / 5.9 px | 0.059° |
  - Corner PP and mid-side PP **agree to ~5 px** (mean) across the set.
  - Gross corner outliers (5120–5124 etc.) recovered.
- **Diagnosis:** mid-sides converged (≤ a few px within regime, bar damaged
  frames); corners bounded at ~8–11 px within regime. **Converged** for this
  film's quality.

## Rejected experiment — σ=3.5 pre-blur

- Tried `blackhat:25:3.5`; **worse** (early corner distA std 10→19, mid-side
  distB std 6→12, more outliers). Over-smoothing erodes the fine cross. Reverted
  to σ=2.5.

## Convergence & rejection threshold (final)

- **Stopped at iteration 4** (`preprocess blackhat:25:2.5`, native templates,
  windows 160, median-centred fractions). Subpixel: parabolic peak.
- **Score summary (medians):** corners 0.62–0.71, mid-sides 0.62–0.82; broad
  low tails on grainy/damaged frames. On this film the score is a **weak
  discriminator** — geometry (within-regime) and the corner/mid-side PP
  agreement are the real acceptance tests.
- **Rejection threshold:** soft absolute floor **0.20**. Below it, matches are
  on damaged/grainy regions and should be treated as suspect (estimate from the
  symmetric layout or hand-refine) rather than trusted; but because correct
  low-contrast marks can also score ~0.2–0.4 here, geometry — not the score — is
  authoritative.

## Flagged individual problem frames (grain/damage, not template issues)

16 frames deviate >15 px (distance) or >0.12° (angle) from their own-regime
median: **5001, 5006, 5027, 5029, 5032, 5036, 5043, 5105, 5109, 5110, 5111,
5118, 5119, 5121, 5124, 5125**. Worst are **5124, 5125, 5001** — severe grain/
degradation drops several marks into the noise floor (visual grids in
`qc/detection_grids/`). On these, one or two low-contrast corners (occasionally
a mid-side) are mislocated 30–60 px; the remaining marks and the mid-side
principal point are still reliable. Recommend manual refinement of the flagged
corners if subpixel accuracy is needed on these frames.
