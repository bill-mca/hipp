# MAP1716 — iteration log (Session 17) — PARKED (data-quality blocker)

Set: 5 frames, 8-bit L, **PORTRAIT** 12236×14616 (taller than wide — unusual for
the library), **under-exposed** (median gray 16–41), grainy, with a bottom
**data strip** (clock / "Hueon River Tasmania" label / lens plate / altimeter
dials) occupying y≈0.90–0.96 so the photo frame excludes it.

Layout (characterized from frame1543): the **MAP family** — 4 mid-side long thin
BLACK `+` crosses (long arm ⟂ its edge reaching the rebate, short arm ∥ edge) +
a **central `+` principal-point mark** (crisp, but not a fiducial). **NO corner
marks** (all 4 corners verified plain terrain / dark rebate). Because of the data
strip, the image mid-height is ~0.44 of the TIFF, not 0.50 — the Session-10 MAP
fractions miss (their `bottom` lands in the lens plate).

Metric = opposing-distance spread across the 5 frames + per-mark projection std.

## iter 0 — Session-10 cross_projection (blackhat:25), recentred fractions
- Long arms detectable: **top long vertical arm → top_x std 16 px** (reliable).
  But the SHORT arms — which set the junction position ALONG each arm, and which
  **both opposing distances depend on** — are faint. Scores 0.14–0.39.
- distA (L–R) std ~90 px, distB (T–B) std ~33 px; per-mark short-arm std 60–150.

## iter 1 — offset-band raw dark-mask short-arm finder
- Get the reliable long-arm line, then project a raw dark-mask in two bands
  offset ±[45,170] px from the junction (where only the short arm lies, not the
  parallel long arm), in a tight ±90 px window. Improved short arms but:
  left_x std 51, right_x std 60, top_y std 49, bottom_y std 70.
- **distA std 104 px, distB std 33 px** — best balanced result (adopted for the
  best-effort CSV, `build_map1716.py`).

## iter 2 — directional line-SE blackhat short-arm finder
- Blackhat with a horizontal (vertical) line structuring element to isolate the
  short vertical (horizontal) arm from the perpendicular long arm and isotropic
  grain. right_x tightened (std 38) but left_x/top_y worsened; distB spread blew
  to 400 px. Not better overall.

## Conclusion — PARKED (see BLOCKERS.md)
- All 4 marks are **located on the correct fiducial on all 5 frames** (closeups:
  `qc/closeups/`), but only to ~±50–70 px — **the short-arm junction coordinate
  cannot be recovered to the guideline precision** (a few px opposing-distance
  spread) because the marks sit at/below the grain + under-exposure noise floor
  over terrain. **Even by eye the left junction cannot be pinned better than
  ±40 px**, so this is a data-quality limit, not a method failure.
- Same root cause as the MAP451 blocker (8-bit under-exposed MAP, faint marks) —
  but here n = 5, so the block is on intrinsic mark faintness, not sample size.
- MAP3194 (the well-exposed 8-bit MAP sibling) converged to 1–4 px with the same
  cross_projection method, confirming the pipeline is sound and the issue is
  MAP1716's exposure/grain.

## Convergence checklist
- [~] Marks located on the correct fiducials (visual), but short-arm precision
      ±50–70 px.
- [ ] Opposing distances NOT constant to a few px (distA std 104, distB std 33).
- [n/a] Corner vs mid-side PP — no corner marks.
- [ ] RMSE vs ground truth — not collected (ground truth itself is ±40 px by eye).
