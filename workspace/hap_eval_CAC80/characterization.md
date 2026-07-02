# CAC80 — image-set characterization (Stage 1)

## Set
- 63 frames: 5001–5044 and 5105–5125 (`~/hap-frames/CAC/CAC80/`).
- Format: single-page **8-bit** grayscale TIFF, ~257–259 MB each.
- Pixel dimensions vary slightly per frame, ~16035×16029 up to 16087×16081.

## Same camera as CAC88
- **Identical fiducial layout to CAC88: 8 marks — 4 corner + 4 mid-side, all
  dark `+` crosses on light film.** Corner = small symmetric `+` (arm half
  ~90 px); mid-side = asymmetric `+` (long fine arm ⟂ edge, short arm ∥ edge)
  over terrain. Same black-hat detection strategy applies. Templates, windows
  and thresholds were **seeded from CAC88 and re-validated** per the guidelines.

## What makes CAC80 harder than CAC88
1. **Grainy, low-contrast film.** The scan is much noisier than CAC88's clean
   film. Plain black-hat amplifies the pixel grain into speckle that competes
   with the ~8 px cross arms, collapsing NCC scores (corner medians ~0.44,
   many <0.2). **Fix: a Gaussian pre-blur (σ=2.5) before black-hat**
   (`preprocess = blackhat:25:2.5`) suppresses grain (finer than the arms) and
   lifts mark SNR ~2× (corner medians recovered to ~0.65–0.70). σ=3.5
   over-smooths and is worse.
2. **Two scan-scale regimes.** Frames **≤5022** have every mark-to-mark
   distance ~18 px (~0.09 %) **larger** than frames **≥5025** — corners *and*
   mid-sides move together, so it is a genuine scale difference between two
   portions of the roll (note the 5022→5025 frame-number gap), not a detection
   error. This is the guidelines' "mixed resolutions" case: geometric QC is
   computed **within each regime**, not pooled.
3. **63 frames** (vs CAC88's 14): the score/geometry distributions drive
   iteration; frames are not all eyeballed.

## Detection outcome (see iteration_log.md)
- **Mid-sides: excellent.** Within-regime opposing-distance std ~1 px (early)
  to ~6–14 px (late, inflated by a few damaged frames); intersection angle
  ~90° ± 0.03°. The compact symmetric `+` template transfers cleanly from CAC88.
- **Corners: good but noisy.** Within-regime distance std ~8–11 px — the grainy,
  low-contrast corner crosses (TL near the annotation, and BL/TR on the worst
  frames) jitter ~10 px and occasionally mislocate 30–50 px onto grain. This is
  the SO345 weak-TL behaviour, generalised across corners by the noisy film.
- **Principal-point cross-check:** corner-derived and mid-side-derived principal
  points agree to ~5 px on average across the set — independent confirmation the
  solution is correct despite the corner score noise.

## Distractors / damage
- Heavy film **grain** throughout (the defining challenge).
- **Localised emulsion damage / degradation** on a minority of frames (worst:
  5124, 5125, 5001) where corners and even mid-sides drop into the noise floor —
  flagged as individual problem frames.
- **Annotation text** in the black border near the top-left corner (as CAC88),
  a distractor for the low-contrast TL cross.

## Scan resolution
- Not independently confirmed; two internal scale regimes as above. All
  thresholds/windows tuned at full archival resolution.

## Implication for detection
- Preprocess `blackhat:25:2.5`; native CAC80 templates (corner + compact
  mid-side `+`) from a clean frame (5018); windows half=160; expected fractions
  re-centred on robust per-mark medians; per-regime geometric QC.
