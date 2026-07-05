# SVY1358 — fiducial characterization (Session 11, deferred set revisited)

**Frames:** 5 (`SVY1358_frame5096/5107/5123/5133/5191`), **8-bit L**,
**15104×15104 (square)**, GA scan. Median gray ~52 (dark, heavily forested
terrain with bright cleared patches). This is the tractable member of the SVY
set the backlog flagged as "may be a different camera" — **it is**: SVY306/447
are 16-bit ~20150×19580 with dark notch/tab mid-sides; SVY1358 is a completely
different 8-mark reseau-`+` camera. Do not share templates/config between them.

## Camera / layout — 8 dark `+` crosses (4 corner + 4 mid-side)
Thin **dark `+` fiducial crosses** printed into the exposed image just inside
the film rebate (a reseau/RC-style plate, not rebate tabs):

- **4 corner crosses**, inset **~395 px from each film edge** (both axes).
  Diagonals ~19050 px, ~90° corner angle.
- **4 mid-side crosses**, inset **~195 px from their one edge**, centred on the
  perpendicular axis. Form a near-perfect **square, side ~13856 px**.
- Cross arms ~180 px long, ~8–9 px thick. Frame-number handwriting sits in the
  rebate at the corners (bright), well outside the crosses.

The scan is slightly **rotated/mis-framed**: the top film rebate is thin — the
exposed image can reach row 0 at mid-top — while the bottom rebate is thick.
A fixed-fraction top window therefore swallows the tilted rebate edge.

## Detection method — `scripts/build_svy1358.py`
- **Preprocess:** black-hat (kernel 25, pre-blur 1.5) lifts the thin dark cross
  arms to bright on a dark field; broad canopy is suppressed.
- **Detector:** NCC of a **synthetic bright `+`** (181 px, 9 px arms) in each
  window. A `+`-shaped matched filter responds to the ARM JUNCTION, so it does
  **not** lock onto the long straight rebate edge — the failure mode of the
  column/row line-projection detectors (`detect_cross_junction`) on these
  frames, where the full-width rebate edge out-votes the 200 px cross arm.
- **Windows anchored to the local content boundary + fixed inset**, not to a
  frame fraction (tilt-proof). Boundaries found per-mark from a ±120 px strip
  brightness profile (rebate < 14).
- **Two-stage** (handles the thin/absent top rebate): Stage 1 locks the marks
  on the reliable **bottom/left/right** edges (3 mids + 2 bottom corners).
  Stage 2 **predicts the top-row marks by mirroring their bottom counterparts
  across the left↔right axis**, then NCC-searches a small window there. The
  rigid fiducial geometry from the reliable edges anchors the top; the NCC still
  localises each real cross independently.

## Result — CONVERGED
Mid-sides are the geometric authority; corners are an independent cross-check.

- **Mid-side square (5/5 frames):** L–R **13855.1 ± 5.2 px** (range 14.0,
  0.037 %), T–B **13857.4 ± 3.1 px** (range 7.5, 0.054 %),
  **angle 89.997° ± 0.002°** (range 0.004°). A dead-square, sub-10 px-reproducible
  fiducial set.
- **Corner diagonals (4/5 frames):** A **19056.7 ± 4.8 px**, B **19038.0 ± 5.5 px**,
  **angle 89.986° ± 0.006°**.
- **Independent PP agreement: mid vs corner principal point 0.80 px mean,
  1.02 px max** over the 4 valid-corner frames — the strongest convergence check
  in the guidelines, satisfied to ~1 px.
- Mid-side scores 0.47–0.83; corner scores 0.18–0.85. Scores run low because
  black-hat grain dilutes the synthetic-`+` NCC; geometry (not score) is the
  validator here and it is excellent.

### One rejected frame — physical, not a detector fault
`SVY1358_frame5133`: **all four corner crosses fall on dense black forest
canopy** — a black `+` on black canopy has no contrast and is unrecoverable
(verified in `qc/closeups/`). Corners rejected (reject threshold 0.35); the four
mid-sides on 5133 remain clean (min 0.47) and carry the principal point. This is
the guideline's "estimate rejected marks from the surviving symmetric layout"
case.

## Notes / reusable findings
- **`+`-NCC beats line-projection near rebate edges.** For thin crosses printed
  close to a strong straight rebate, a `+`-shaped matched filter (junction
  response) is robust where `detect_cross_junction`'s column/row sum locks onto
  the rebate line. Worth promoting to a general `midside_method`/`corner_method`
  in `hap_fiducials.py` if more reseau-`+` cameras appear.
- **Boundary-anchored + mirror-predicted windows** handle a tilted/mis-framed
  scan with an asymmetric (thin-top) rebate — anchor to the reliable edges,
  predict the unreliable edge from rigid geometry.
- **Corners on forest canopy are a known dropout** for dark-`+` cameras; keep
  mid-sides as the authority so a canopy corner does not sink the frame.
- A family/number prefix implies nothing: `SVY1358` ≠ `SVY306/447` (standing
  rule). Characterize each film from scratch.
