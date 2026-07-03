# CAGC19 iteration log (Session 9)

Format: ~20803×19416 **RGB uint8 (8-bit, W>H)**, ~1.2 GB/frame. Channel→gray =
**green** (Session-6 finding). 5 frames.

**Layout: 8 marks = 4 corner + 4 mid-side.**
- **Corners:** **crosshair-in-circle reticles** (⊕ — a ring with a + crosshair
  through it, arms extending past the ring) on the black rebate, inset
  ~1000–2300 px. **Low contrast in 8-bit green** (mark peak ≈ 95/255).
- **Mid-sides:** 4 **notches cut into the film rebate edge**, one per side
  (top = clean apex-down V; right = an S-shaped edge step; left/bottom subtler).

**Different camera from CAGC7505** (that film is 16-bit with bright × corners).
Same layout family as CAG67 but corners are reticles, not X-crosses, and 8-bit.

## Iterations

- **iter 0 — corners, real reticle chip.** The reticle is a clean printed
  geometric shape, identical every frame, so a **real chip** transfers well.
  Synthetic-ring attempts scored only ~0.29 (wrong radius/arm). Extracted a
  260 px reticle chip from frame4931 TL; matchTemplate over each corner quadrant
  found all 4 at scores **0.80–1.00**, diagonals **~24617 px** (distA std
  0.28 px). Adopted. `corner_window_half=500`.
- **iter 1 — mid-side notch apexes.** Located each notch as the largest local
  deviation of the film edge from its smoothed baseline; extracted per-position
  real chips (R=200) from frame4931. Raw NCC **left 0.97 / top 0.90 / right 0.62
  / bottom 0.94**. `midside_window_half=350`.
- **iter 2 — tried edge-focused mid templates:** made the right worse
  (0.49), reverted to R=200 square chips.

## Convergence (guidelines checklist)

- **Match scores** — corners: tl 0.996, tr 0.808 (one frame 0.386 — low-contrast
  reticle, geometry still correct), br 0.864, bl 0.970. Mid-sides: left 0.97,
  top 0.90, bottom 0.94, **right 0.62** (the S-step notch is the weakest mark).
- **Opposing distances** — corner distA **24615.0 (std 0.29)**, distB **24617.4
  (std 2.65)**; mid-side distB (T–B) **18734.1 (std 2.79)** good; distA (L–R)
  spread is inflated (std 60) **entirely by frame5093's right misdetection**
  (see below) — the other 4 frames' right x agree to ~7 px.
- **Intersection angles** — corner **89.998°±0.002°** (authoritative); mid-side
  ~89.2° with ~0.28° wobble (shallow-notch along-edge slide; per-set mid-side
  angle tolerance set to 0.9° in hap_qc_visual so it doesn't false-flag).
- **Corner vs mid-side PP** — corner PP (9702, 11035, std ~4–7 px) is the
  authority; mid-side PP looser due to the notch apex wobble.
- **Worst frame inspected** — frame5093 (ML–MR distance +133 px) closeup: **all
  4 ⊕ corners exactly centred**, ML/MT/MB notches correct; **MR slid off the
  edge into the black rebate** (score 0.52) — a genuine single-frame
  misdetection, correctly flagged. 1 REVIEW / 0 weak
  (`qc/FLAGGED_FRAMES.txt`).
- **RMSE vs ground truth** — not collected.

## Key finding for the Phase-2 report (Session 12)
- **Crosshair-in-circle reticle corners on an 8-bit RGB film.** A real reticle
  chip is the right template (the mark is a clean, repeatable printed reticle);
  a synthetic ring failed to match without exact radius/arm calibration.
  Low green-channel contrast (peak ≈ 95) drags one corner's score to 0.39 but
  the geometry stays tight (diagonal std 0.28 px) — a reminder that **score and
  correctness are independent**: a low-contrast-but-correct reticle scores poorly
  yet places perfectly, while frame5093's higher-scoring wrong MR (0.52) is the
  actual error, caught by geometry.
- CAGC19 and CAGC7505 are **different cameras** (8-bit reticle corners vs 16-bit
  × corners), so the backlog's "check whether they're the same camera" resolves
  to **no** — do not share templates between them.
