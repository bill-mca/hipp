# AUSC142 — image-set characterization (Stage 1)

## Set
- 5 frames: 08, 120, 140, 26, 28 (`~/hap-frames/AUSC/AUSC142/`).
- Format: **24-bit RGB** TIFF, ~1.2 GB each. Dimensions ~19324×20626 up to
  ~19353×20653 (a ~30 px spread). Positional logic proportional per frame.
- Channel → grayscale: **green single-channel**, same rationale as AUSC91
  (marks are neutral, in the black rebate; green is sharpest).

## Fiducial layout — DIFFERENT camera from AUSC91
- **The "AUSC" family name spans two different fiducial systems.** AUSC91 uses
  dot/tab/notch mid-side marks; **AUSC142 uses concentric-ring (bullseye)
  targets.** The AUSC91 templates score ~0.16–0.43 on AUSC142 (garbage) — see
  iteration_log.md iter 0. Nothing transferred.
- **4 mid-side fiducial marks only** — no corner marks. Each is a **concentric
  bullseye**: an outer bright annulus, a dark gap, an inner bright annulus, and
  a small dark centre with a bright central dot (the fiducial point). Outer
  diameter ~360 px.
- The four rings are the **same shape**, so **one shared ring template** covers
  all four positions (contrast AUSC91's four different per-position templates).
- **Contrast differs by position:** left/right rings are high-contrast
  (bright white); **top/bottom rings are lower-contrast grey.** NCC is contrast-
  normalized so this only depresses scores (top/bottom ~0.70 vs left 0.99), not
  localisation.
- **Data-annotation blocks:** beside each ring sits a bright **rectangular block
  with an inscribed cross** (frame/scale annotation). The top block in
  particular is brighter than the low-contrast top ring and will **win the NCC
  match if the ring is clipped by the window** — so the top window must be
  centred on the ring (which then wins, 0.70 > block's 0.40). Not fiducials.

## Mark positions (frac of frame, from converged detection)
- left  (0.5017, 0.0866), right (0.5036, 0.9736) — at mid-height.
- top   (0.0282, 0.5314), bottom (0.9750, 0.5295) — offset ~3 % right of centre.
- The vertical (top–bottom) axis therefore sits at x≈0.53, not 0.50; the
  principal point is (≈9724, 10953), right of frame-centre. This is the camera
  axis position, stable across frames.

## Geometry (from converged detections, 5 frames)
- **Opposing distances:** left–right (`distA`) mean 18318 px, std **0.42**
  (range 1.1); top–bottom (`distB`) mean 18321 px, std **0.45** (range 1.1).
  distA ≈ distB — the ring layout is essentially **square**.
- **Intersection angle:** **89.998° ± 0.001°** (range 0.001°) — textbook 90°.
- **Principal point:** (≈9724, 10953), std ~6.4 / 5.6 px.

## Appearance / preprocessing
- **Preprocess = raw** (green channel). The rings are high-contrast in the
  rebate; NCC on raw green suffices. No black-hat.

## Distractors / damage
- The rectangular cross-blocks (above) are the main distractor; handled by
  ring-centred windows. No torn film / clipped rings across the 5 frames.

## Implication for detection
- One shared **ring template** (380×380, `templates/ring.tif`) centred on the
  true bullseye centre, green channel, raw preprocess, windows proportional
  (`midside_window_half = 350`). Geometric QC uses the L–R and T–B axes; no
  corner marks (no PP cross-check, as with SO345 / AUSC91).
