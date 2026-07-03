# CAGC7505 iteration log (Session 9)

Format: ~20650×19732 **RGB uint16 (16-bit, W>H)**, ~2.4 GB/frame — the **largest
frames in the library**. Processed one frame at a time. Channel→gray = **green**
(Session-6 finding: marks sit in the neutral black film rebate; one sharp
channel beats an RGB→luminance blur). 5 frames.

**Layout: 8 marks = 4 corner + 4 mid-side.**
- **Corners:** bright diagonal **× crosses** with a small central gap, on the
  black rebate, inset ~1000 px from each film corner. Clean, high-contrast.
- **Mid-sides:** 4 **triangular notches cut into the film rebate edge**, one per
  side. Shallow, symmetric; terrain-backed (so NCC score is terrain-sensitive).

**Different camera from CAGC19** (that film is 8-bit with crosshair-ring
corners). Same *layout family* as CAG67 (X corners + edge marks) but the corners
are × not +, and it is 16-bit — treat as its own camera.

## Iterations

- **iter 0 — corners, synthetic × template.** Per the CAC60 finding (a clean
  synthetic idealized cross localizes to the true centre, unbiased, and beats a
  real chip that carries terrain), built a 240 px synthetic × (arm 110, thick
  14, centre gap 10). matchTemplate over each 3200 px corner quadrant found all
  4 corners at scores **0.78–0.81**, fractions symmetric, diagonals **~25040 px**
  (std < 1 px). Adopted as the corner template. `corner_window_half=500`.
- **iter 1 — mid-side notch apexes.** Located each notch as the largest local
  deviation of the film edge from its smoothed baseline (robust to terrain and
  the rounded corners). Extracted per-position real chips (R=200) centred on
  each apex from frame826. Raw NCC scores **left 0.98 / top 0.98 / right 0.92 /
  bottom 0.85**. `midside_window_half=350`.
- **iter 2 — tried edge-focused (tall-narrow / wide-short) mid templates** to
  cut terrain: no improvement (bottom/right unchanged), reverted to the R=200
  square chips.

## Convergence (guidelines checklist)

- **Match scores** — corners 0.77–0.81 (tight, synthetic template); mid-sides
  0.85–0.98. All unimodal.
- **Opposing distances** — corner distA **25040.4 (std 0.95)**, distB **25038.4
  (std 0.79)**; mid-side distA (L–R) **19097.8 (std 0.94)**, distB (T–B)
  **19068.7 (std 9.7)**, the T–B spread inflated by the shallow bottom-notch
  apex y-wobble.
- **Intersection angles** — corner **89.996°±0.001°** (authoritative); mid-side
  **86.54°±0.48°**. The mid-side angle is **off-square and wobbles ~0.5°**: the
  symmetric triangular notches localize precisely *across* the edge but slide
  *along* it, so the apex along-edge coordinate (and hence the angle) is loosely
  constrained. This is a mark-type limitation, not a misdetection — validated by
  the low opposing-distance spread and the corner geometry. (Registered a
  per-set mid-side angle tolerance of 1.2° in hap_qc_visual so this wobble does
  not false-flag every frame.)
- **Corner vs mid-side PP agree** — corner PP (9859, 10791) vs mid-side PP
  (9688, 10654); pp_y agrees ~170 px, pp_x ~137 px (looser than CAG67's ~14 px
  because the notch apexes are shallow). Corner PP is the reliable one
  (std ~3.3 px).
- **Worst frame inspected** — frame835 (MB opposing distance +17 px) closeup:
  all 4 × corners exactly centred, ML/MT/MR notches correct, MB apex ~17 px low
  on a nearly-straight stretch of the bottom edge — a benign apex y-wobble, not
  a wrong mark. 1 REVIEW / 0 weak (`qc/FLAGGED_FRAMES.txt`).
- **RMSE vs ground truth** — not collected.

## Key finding for the Phase-2 report (Session 12)
- **Synthetic × corner template + 16-bit RGB green channel** gives the tightest
  corner geometry of any Phase-2 set (angle std 0.001°, diagonal std < 1 px) on
  the largest frames in the library, processed one at a time.
- **Shallow symmetric edge notches are reliable *across* the edge but not
  *along* it.** Their opposing distances converge (std ~1 px on the well-defined
  axis) but the intersection angle wobbles ~0.5° — the opposite trade-off to
  CAG67's sharp apex tabs (angle std 0.003°). When a camera marks its mid-sides
  this way, verify the mid-sides by opposing distance, not by angle, and treat
  the corners as the principal-point authority.
