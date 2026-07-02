# CAC88 — image-set characterization (Stage 1)

## Set
- 14 frames: 5078–5091 (`~/hap-frames/CAC/CAC88/`).
- Format: single-page **8-bit** grayscale TIFF, ~250–260 MB each.
- Pixel dimensions vary slightly per frame (H×W), ~16105×16099 up to
  16116×16110 — a ~10–15 px spread across the set. Positional logic is computed
  proportionally per frame (windows centred on `frac × frame_dims`).

## Fiducial layout
- **8 fiducial marks: 4 corner + 4 mid-side.** (Contrast with SO345, which had
  4 corner marks only.)
- All marks are **thin DARK `+` crosses on the light film** — i.e. **reversed
  polarity** vs SO345 (whose corner X-crosses were bright-on-black). The marks
  are also axis-aligned `+` crosses, not diagonal `X` crosses.
- **Corner marks:** small, roughly **symmetric** `+`, arm half-length ~100 px,
  ~6 px thick, set just inside each film corner on clean light film.
- **Mid-side marks:** larger **asymmetric** `+` — a long fine arm running
  **perpendicular to the frame edge** (pointing inward, half-length ≳250 px) and
  a **short arm parallel to the edge** (half-length ~100 px), ~6 px thick. The
  intersection is the fiducial point. Left/right marks are "long-horizontal";
  top/bottom marks are "long-vertical" — the two are 90° rotations of each other.
- Mid-side marks sit **over image terrain** (houses, fields), unlike the corner
  marks which sit on uniform film. This is the defining detection challenge for
  this camera (see below / iteration_log.md).

## Geometry (from converged detections, 14 frames)
- **Corner opposing (diagonal) distances:** ~20927–20930 px, std ~1 px.
- **Corner diagonal intersection angle:** 89.983° ± 0.002°.
- **Mid-side opposing distances:** left–right ~14797 px, top–bottom ~14805 px,
  std <1 px.
- **Mid-side intersection angle:** ~89.99° (axis-aligned crosses cross at 90°).
- **Principal point:** corner-derived (≈ 8058, 8052) and mid-side-derived
  (≈ 8061, 8051) agree to ~3 px — an independent cross-check unavailable on
  SO345 (no mid-side marks there). PP std ~3.7 px across the set.

## Polarity / appearance / preprocessing
- Positive scan: aerial photo mid-tone, film border near-black, fiducial crosses
  darker than their local background (dark-on-light).
- **Preprocess = morphological black-hat (`blackhat:25`).** Black-hat =
  `closing(a) − a` with a 25 px ellipse isolates thin dark structures (the ~6 px
  cross arms survive as bright) while suppressing broad terrain. This is
  essential for the mid-side marks, which lie over textured terrain that
  otherwise dominates the correlation. After black-hat the marks are **bright on
  a dark field**, so templates are extracted from a black-hat frame too.

## Distractors / damage
- **Emulsion damage / mottling** appears near several corner and mid-side marks
  (notably around the bottom mid-side and the bottom-right corner on some
  frames). Black-hat amplifies this blotchy texture, depressing NCC scores at
  those marks even though the cross itself is correctly located (geometry-
  validated). This is the CAC88 analogue of SO345's faint-TL behaviour.
- **Frame annotation text** ("CAC-88-50xx") is printed in the black film border
  to the left of the top-left corner; it is outside the tight corner windows.
- The long mid-side arms invite the matcher to **slide along the arm**; handled
  by a compact symmetric template + tight windows (see iteration_log.md).

## Scan resolution
- Not independently confirmed; all thresholds/windows are tuned at full archival
  resolution and do not transfer to other resolutions.

## Implication for detection
- **Corner template:** one shared symmetric `+` covers all four corners.
- **Mid-side template:** one compact symmetric `+` (tightly cropped around the
  intersection so the long arm is excluded) covers all four mid-sides — the
  tight crop removes the long-arm sliding degeneracy and makes the mark
  rotation-symmetric, so a single template serves left/right/top/bottom.
- Geometric QC uses the two diagonals (corners) and the two edge-midpoint axes
  (mid-sides) as opposing pairs, and cross-validates the two principal points.
