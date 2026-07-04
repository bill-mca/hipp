# SOC694 — characterization

**Family:** SOC (new). **Frames:** 5 (frame2, 42, 88, 127, 163).
**Format:** RGB **16-bit**, ~19891×21309 px (**~2.4 GB each — the first 16-bit
RGB set and the largest frames in the whole library**).

## Memory handling (critical for this set)
- Processed **strictly one frame at a time**: the pipeline loads a frame, reduces
  to the single red channel (÷256 → uint8), matches in the 4 corner windows, and
  frees the array before the next frame. Measured **peak RSS 6.1 GB** across the
  whole 5-frame run (one 2.4 GB frame + tifffile decode + red-channel copy);
  never two frames resident at once. Characterization crops likewise loaded one
  frame, cropped, freed. Coarse mark-localization used a ×4 downsample of the
  single channel.

## Channel → grayscale
- **RED single-channel.** The crosshair-in-circle reticles are dark-grey on the
  black rebate; the red record is strongest (corner p99 R/G/B = 64/48/35). Same
  finding as S113 (reticles brightest in red). Green would be ~25 % weaker.

## Fiducial layout
- **4 corner crosshair-in-circle RETICLES (⊕: ring + X diagonals + centre dot),
  NO mid-side fiducial marks.** The reticles score 0.93–0.97 on a whole-frame
  matched-filter scan; nothing else scores above 0.48. The film-edge
  notches/tabs visible at the mid-sides are **not** designed fiducials, and the
  left margin holds altimeter/clock instrument dials + the Australian Survey
  Office logo (not marks).
- **Constellation shifted inboard on the LEFT:** left reticles at x-frac ~0.117
  (x≈2500), not the mirror 0.05 — the instrument-dial cluster occupies the left
  margin (S113-style right-shift). Right reticles at x-frac ~0.95.
- Reticle fractions (y,x): TL (0.0534, 0.1165), TR (0.0496, 0.9503),
  BR (0.9428, 0.9537), BL (0.9467, 0.1199).

## Detection
- Shared reticle template (230×230, red channel of frame2 TR reticle, centred by
  aligning a symmetric synthetic reticle so the adjacent bright terrain blob does
  not bias the centre). Raw NCC, `corner_window_half=400`, subpixel on.
- Opposing pairs: A = TL–BR diagonal, B = TR–BL diagonal.

## Outcome — CONVERGED at iter 0, 0 flags, 5/5 OK
- Scores (median): TL 0.995, TR 0.997, BR 0.987, BL 0.984 — the **highest,
  tightest score modes of any set** (clean high-contrast reticles on black).
- **Opposing diagonals:** A (TL–BR) **25125.3 ± 4.4 px** (0.017 %),
  B (TR–BL) **25133.2 ± 3.4 px** (0.013 %). Corner geometry is authoritative.
- **Intersection angle 89.997° ± 0.002°** (range 0.005°).
- **Principal point** (≈9923, 11376), std ~5–6 px across the 5 frames.
- Visual spot-check (`qc/closeups/`): every reticle-cross dead-centre on the
  centre dot, worst-score frame (frame88) + controls.

## Same-or-different camera verdict
- **DIFFERENT camera from SOC305.** 16-bit vs 8-bit; corner reticles vs mid-side
  bullseye rings; corner-authority vs mid-side-only. The differing bit depth was
  the tell (cf. the Session-9 CAGC 8-bit/16-bit pair) — checked layout before any
  template share; nothing transferred between the two SOC films.
