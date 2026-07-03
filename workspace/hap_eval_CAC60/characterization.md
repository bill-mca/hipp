# CAC60 — Stage 1 characterization

- **Frames:** 5 — 5101, 5103, 5105, 5113, 5114. All `224 MB`, uint8 (8-bit L).
- **Dimensions:** 14848 × 15104 (H × W), identical across all 5. **Wider than
  tall (W > H)** — distinct from the ~16060² near-square Phase-1 CAC films
  (CAC88/80/81). The frame is ~7 % smaller per side than those films, which
  shifts the mark fractions inward slightly and required re-centred windows.
- **Camera family:** **same CAC camera** as Phase 1 — 8 marks = 4 corner + 4
  mid-side, all **dark `+` crosses on lighter film**, over terrain. Corner =
  small symmetric `+`; mid-side = asymmetric `+` (long fine arm ⟂ edge, short
  arm ∥ edge). Left film rebate carries handwritten annotations (bright squiggles
  in the black border) — outside all mark windows, no interference.
- **Contrast:** grainy, low-contrast over-terrain crosses (like CAC80/CAC81).
  `blackhat:25:2.5` (σ2.5 pre-blur + black-hat) isolates the thin crosses as
  bright-on-dark, exactly as tuned for the grainy Phase-1 CAC films. Corner
  crosses are notably **fainter** than the mid-sides on this film — the mid-side
  long-armed crosses are the strongest marks; corners run low NCC (0.35–0.68).
- **Single scan-scale regime** (unlike CAC80's two regimes): all 5 frames share
  one distance scale — corner distances std 0.55/0.29 px, mid-side 0.34/0.39 px.
- **Reduction/preprocess:** load as uint8 L directly; `blackhat:25:2.5`.

## Layout summary (final, `fiducial_coordinates.csv`)
- Corner opposing distances ≈ 19615 / 19611 px; mid-side ≈ 13866 / 13874 px.
- Corner angle 89.987°±0.002°; mid-side angle 89.999°±0.001°.
- Principal point ≈ (7346, 7540); corner- and mid-side-derived PPs agree ~2 px.
