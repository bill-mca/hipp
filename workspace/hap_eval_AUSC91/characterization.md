# AUSC91 — image-set characterization (Stage 1)

## Set
- 5 frames: 000, 001, 006, 008, 013 (`~/hap-frames/AUSC/AUSC91/`).
- Format: **24-bit RGB** TIFF, ~1.2 GB each — the **first colour set** in the
  library (Phase 1 and the other easy Phase-2 sets were single-channel).
- Pixel dimensions vary per frame, ~19335×20630 up to ~19353×20653 (a ~20 px
  spread). Positional logic is proportional per frame.

## Channel → grayscale reduction (the RGB decision)
- **Green single-channel** (`"channel": "green"` in the config; new
  `load_gray8(path, channel)` support in `scripts/hap_fiducials.py`).
- Rationale: the fiducial marks sit in the **neutral black film rebate**, so
  they are effectively colourless; a single sharp channel maximises SNR and
  avoids the mild cross-channel mis-registration blur an RGB→luminance average
  would introduce. Green is the sharpest / least-noisy layer on this colour
  film. Templates are extracted from the same green channel so matching is
  self-consistent.

## Fiducial layout
- **4 mid-side fiducial marks only** — no corner marks (like SO345, which was
  corner-only; here it is the mirror image, mid-side-only).
- The four marks are **different shapes on each side** (an orientation-coding
  design), but **all are bright features sitting in the dark rebate**:
  - **left / right:** a small **bright round dot** (~30 px) in the rebate.
  - **top:** a **triangular tab** — the image-content boundary throws a bright
    triangular spike up into the top rebate; the apex is the fiducial point.
  - **bottom:** a small **notch/step** in the top edge of the bottom rebate.
- Because the four shapes differ, **per-position templates are required** (one
  template each for left, top, right, bottom) — unlike a single shared template.
- A distinctive **chevron / sawtooth content edge** runs down the left and right
  mid-sides; it is the film-aperture shape (format-fixed) and is *not* the
  fiducial — the dot beside it is.

## How the marks were confirmed (Stage-1 method)
- Compared the same mid-side regions on frame000 vs frame001: a true fiducial
  keeps a fixed position in the rebate while terrain shifts. All four marks
  (dot/tab/notch) reproduced exactly → confirmed as fiducials, not terrain.
  Crops in `qc/explore/cmp_*.png`.

## Geometry (from converged detections, 5 frames)
- **Opposing distances:** left–right (`distA`) mean 18562 px, std 1.07
  (range 2.7); top–bottom (`distB`) mean 19030 px, std 3.34 (range 8.3). Note
  distA ≠ distB — the mark rectangle is ~470 px taller than wide.
- **Intersection angle:** 89.948° ± 0.006° (range 0.014°). The small constant
  0.05° bias from 90° reflects the tab/notch template centres sitting a few px
  off the true apex/vertex; it is stable across all frames (self-consistent).
- **Principal point:** (≈ 9673, 10277), std ~5.5 / 5.7 px across the set.

## Appearance / preprocessing
- **Preprocess = raw** (green channel, no black-hat). The marks are already
  high-contrast bright-on-black in the rebate, so morphological isolation is
  unnecessary — NCC on the raw channel scores 0.90–0.99.

## Distractors / damage
- The left/right dots sit in clean black rebate (trivial to match, scores ~0.99).
- The top tab and bottom notch sit **at the content boundary over terrain**, so
  their lower portion is variable terrain; the stable signal is the bright
  tab/notch silhouette against the black rebate. These are the lower-scoring
  positions (top 0.97, bottom 0.90) but geometrically solid.
- No torn film, no clipped marks across the 5 frames.

## Implication for detection
- 4 per-position mid-side templates (dot / tab / notch), green channel, raw
  preprocess, windows proportional per-frame (`midside_window_half = 300`).
- Geometric QC uses the left–right and top–bottom axes as opposing pairs; no
  corner marks, so no corner↔mid-side PP cross-check (as with SO345).
- **AUSC142 does NOT share this fiducial system** — see that set's docs; the
  AUSC family name spans two different fiducial designs.
