# SVY306 + SVY447 — fiducial characterization (Session 11, 16-bit SVY pair)

**SVY306:** 5 frames (`frame170/174/190/210/216`), **16-bit**, 20141×19561.
**SVY447:** 5 frames (`frame5027/5028/5033/5035/5036`), **16-bit**, 20172×19594.
Both loaded via the `/256` 16→8 reduction; content is bright (median ~120–180
in 8-bit) over heavy, low-contrast terrain (scrub/forest) with pronounced film
grain, scratches and dust. This doc covers both because **SVY306 and SVY447 are
the SAME camera** (identical mark design and layout). Both are a **different
camera from SVY1358** (the 8-bit reseau-`+` film — see that dir).

## Camera / layout — 4-mark, MID-SIDE-ONLY, dark rebate tabs
- **No corner fiducials.** The corners carry only the frame-number handwriting
  in the black rebate (verified on the corner crops). Layout = the corner-less
  MAP/CAB family.
- **4 mid-side marks = DARK rebate TABS/SPIKES** protruding inward from the
  black film rebate into the bright exposed image, one per edge, apex pointing
  toward the frame centre (top tab points down, left points right, etc.). Each
  is a stepped/keystone black shape with a sharp-ish inner apex plus an adjacent
  rectangular step. Same **tab family as CAB2004**, but **INVERTED polarity**
  (dark tab into bright image vs CAB2004's bright tab into dark rebate) — so the
  reference is the deepest INWARD point of the rebate→content boundary, not a
  bright protrusion tip.
- Mid-sides are therefore the **sole geometric authority** (no corner
  cross-check), as with CAB2004/MAP.

## Detection — `scripts/build_svy306.py` (runs both films)
Boundary-protrusion apex: per mid-side window, orient the window so one axis
runs along the edge and the other inward; trace the rebate→content boundary as
the start of the first ≥40-px bright run (run-length rule rejects rebate
grain/scratches); the apex is the along-scanline whose boundary reaches deepest
inward. Windows anchored to the frame edge, ±1300 px along / 1600 px inward.

## Result — PARTIAL, principal-point AXIS consistent (not fully converged)
- **T–B (top↔bottom) axis is reliable.** Opposing T–B distance:
  SVY306 19533 ± 56 px (range 139), SVY447 18043 ± 38 px (range 87). Apexes land
  on the real top/bottom tabs. For **SVY447 the principal point pp_x ≈ 10075
  sits essentially on the frame centre (~10086)** — a physically sensible,
  reproducible PP axis.
- **L–R (left↔right) axis is unstable on ~2/5 frames** per film (SVY306 L–R std
  507, SVY447 std 365). Cause: the **left/right tabs have a flat / stepped inner
  edge**, so the single "deepest inward point" is ambiguous and slides along the
  flat, and near-edge **dark canopy occasionally spoofs a deeper boundary**.
- Intersection angle ~86–89° with a couple of NaNs (a vertical opposing line
  trips a divide-by-zero in `hipp.math`); not diagnostic while L–R is noisy.

**Conclusion:** the marks are correctly characterised and a **consistent
principal-point axis (T–B) is established**, but this is **not a clean
convergence**. Parked at PARTIAL.

## Recommended next step (to converge)
Replace the boundary-depth apex with a **per-position native TAB-CHIP NCC** —
the proven CAB2004 method: cut a native chip of each of the 4 tabs from a clean
seed frame (e.g. SVY447 frame5027, where all four apexes are good), then NCC-
match the whole tab shape per frame. Pinning the full tab removes both the
flat-edge ambiguity and the canopy spoofing that break L–R here. The current
boundary-depth apex is a usable **seed / first pass** for placing those chips.

## Notes / reusable findings
- **Inverted-polarity tab family:** first dark-tab-into-bright-image film in the
  library (CAB2004/CAC tabs are bright-into-dark). The run-length boundary trace
  works either way once oriented; the reference is the extreme *inward* boundary.
- **Flat-edged tabs need shape matching, not extreme-point picking:** a tab with
  a flat inner edge has no unique "apex", so a per-position chip NCC (which fixes
  the whole shape) is required for a stable reference — extreme-point detectors
  slide along the flat edge frame-to-frame.
- A family/number prefix implies nothing (standing rule): SVY306/447 (16-bit
  dark mid-side tabs, corner-less) ≠ SVY1358 (8-bit 8-mark reseau-`+`).
