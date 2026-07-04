# SOC305 — characterization

**Family:** SOC (new). **Frames:** 5 (frame01, 54, 107, 164, 217).
**Format:** RGB **8-bit**, ~19302×20601 px (~1.2 GB each).

## Channel → grayscale
- **GREEN single-channel.** The fiducials are concentric-ring bullseye targets
  sitting on the neutral black film rebate. All three channels carry the ring at
  high contrast (left-ring bright-disk p95 R/G/B = 133/166/182); green is sharp
  with a clean dark ring + centre dot, and matches the AUSC142 ring precedent.
  Blue is marginally higher-contrast but hazier at the disk edge. Green chosen.
- Re-validates the Session-18 lesson that RGB channel choice is per-film: SOC305
  works on green (rings), whereas the sibling SOC694 needs red (reticles).

## Fiducial layout
- **4 mid-side concentric-ring BULLSEYE targets, NO corner marks.** Each mark =
  bright disk + a dark ring near its rim + a small centre dot/ring, on black
  rebate. The rounded/chamfered image corners carry only data labels
  (focal length "152.01", frame number) — no corner fiducial.
- Same layout family as **AUSC142** (mid-side rings, corner-less). A bright
  rectangular annotation block sits beside each ring (the AUSC142 cross-block
  distractor) but the ring-centred windows keep the match on the ring.
- **Constellation shifted inboard on the left:** left ring x-frac 0.088 (x≈1804)
  not the naive mirror ≈0.024 — the far-left margin holds the aircraft
  instrument-dial cluster + sprocket rail. Top/bottom are near-symmetric.
- Mark fractions (y,x): left (0.4990, 0.0876), top (0.0259, 0.5327),
  right (0.5005, 0.9758), bottom (0.9741, 0.5313).

## Detection
- Shared ring template (270×270, green channel of frame01 left ring, centred on
  the disk centroid), raw NCC, `midside_window_half=300`, subpixel on.
- Opposing pairs: A = left–right, B = top–bottom.

## Outcome — CONVERGED at iter 0, 0 flags, 5/5 OK
- Scores (median): left 0.813, top 0.732, right 0.697, bottom 0.760 — unimodal,
  very tight per position (min 0.696). Low absolute value is intrinsic (ring vs
  black rebate is a low-texture NCC target); NCC is contrast-normalised so
  localisation is unaffected.
- **Opposing distances:** A (L–R) **18296.7 ± 1.5 px** (0.008 %), B (T–B)
  **18298.2 ± 1.9 px** (0.010 %). Near-identical A≈B ⇒ square layout. Mid-side
  distance is the **sole geometric authority** (no corners) and is excellent.
- **Intersection angle 89.998° ± 0.001°** (range 0.002°).
- **Principal point** (≈9662, 10959), std ~7–8 px across the 5 frames (scan
  translation only).
- Visual spot-check (`qc/closeups/`): every ring-cross sits on the bullseye
  centre on the worst-score frame (frame217) and controls.

## Same-or-different camera verdict
- **DIFFERENT camera from SOC694.** SOC305 = 8-bit, mid-side bullseye rings,
  no corners. SOC694 = 16-bit, corner crosshair-in-circle reticles, no mid-side
  fiducials. Different bit depth, different mark type, different layout — like the
  Session-9 CAGC pair, the family name spans two cameras. No template shared.
