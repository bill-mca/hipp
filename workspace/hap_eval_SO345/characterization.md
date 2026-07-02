# SO345 — image-set characterization (Stage 1)

## Set
- 15 frames: 029, 030, 031, 032, 079, 080, 081, 082, 083, 112, 113, 114, 115,
  116, 117 (`~/hap-frames/SO/SO345/`).
- Format: single-page 16-bit grayscale TIFF, LZW/uncompressed, ~780–816 MB each.
- Pixel dimensions **vary per frame** (H×W): 19717×20636 up to 19750×20667,
  i.e. ~±20 px across the set. Positional logic must be proportional per frame
  (handled: HIPP `define_corner_windows` computes windows from each frame's own
  shape).

## Fiducial layout
- **4 corner fiducials only. No mid-side fiducials.**
- Corner marks are **bright (white) X-crosses on the black film border**, one
  set into each corner just outside the rounded photo edge. Each X has a small
  **central dot** marking the precise fiducial point; arm half-length ~185 px,
  arm width ~6–8 px. The X arms are aligned to the frame diagonals.
- The two diagonals (TL–BR and TR–BL) intersect at **90.0°** and the opposing
  (diagonal) mark-to-mark distance is ~**25050 px**, constant across the set.

## Polarity / appearance
- Positive scan: aerial photo is mid/high tone, film border is near-black,
  fiducial X-crosses are bright. Corner X = high-contrast white-on-black.
- Preprocessing used: linear 16→8-bit reduction (÷256), no CLAHE. Normalized
  cross-correlation is contrast-invariant, so this is sufficient; the X-cross is
  extremely distinctive against the black border.

## Distractors / annotations in the border
- **Instrument dials** (a clock and an altimeter/statoscope dial, round white
  faces) are printed in the **left** film border near mid-height. These are the
  data instruments recorded by the camera, **not fiducials**. An earlier attempt
  mistook this region for a mid-side mark (blank-noise chip).
- **Frame annotation text** ("SO 345", frame number e.g. "029", roll numbers)
  is printed in the black border, notably near the **top-left** corner (~200 px
  from the TL X-cross). This text depresses the TL X-cross correlation score
  (see iteration_log.md) but does not move the detected location.

## Scan resolution
- ~20 µm scanning resolution is typical for this archive; not independently
  confirmed here. All thresholds/windows below are tuned at full archival
  resolution and do not transfer to the low-res preview JPGs.

## Implication for detection
- One corner template covers all four corners (the X is symmetric under 90°
  rotation / reflection). No mid-side template needed.
- Geometric QC uses the two diagonals as the opposing pairs.
