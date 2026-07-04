# S113 — iteration log (Session 18)

New family **S**, first RGB colour set outside AUSC. RGB 8-bit, 5 frames
~19447×20832 (~1.2 GB each). Seed frame = S113_frame3617.

Pipeline: `scripts/hap_fiducials.py`, config `workspace/config_S113.json`,
templates in `workspace/hap_eval_S113/templates/` (built by
`workspace/build_s113.py`).

## Stage 1 — channel → gray reduction (re-validated, NOT green)

The backlog said to start from the Session-6 **green** reduction and
re-validate. Re-validation on S113 says **green is wrong** here — use **RED**:

Per-corner reticle contrast (p99 of a black-rebate window around each reticle),
RED / GREEN / BLUE:

| corner | R p99 | G p99 | B p99 |
|---|---|---|---|
| TL | 113 | 87 | 29 |
| TR | 97 | 35 | 20 |
| BL | 108 | 50 | 32 |
| BR | 107 | 59 | 40 |

RED gives ~2× the reticle contrast of green on every corner; blue is worst.
The mid-side tabs are terrain-vs-rebate silhouettes and read similarly in R and
G (both p99≈77), so RED is the best single channel overall. **channel = "red"**
(index 0). Recorded in the config. Session-6's green finding does NOT transfer —
S113's reticles are printed strongest in the red record.

## Stage 1 — layout characterization

8 marks (from enhanced red-channel crops of frame3617):

- **4 corner crosshair-in-circle RETICLES** — a ring + diagonal X + orthogonal
  `+` + centre dot, dark-grey (~40–110) on the black film rebate. Same reticle
  family as CAGC19 / CAC2635. The whole fiducial constellation is **offset right
  of frame centre**: reticle x-fracs ≈ 0.115 (left) / 0.95 (right), y-fracs ≈
  0.051 (top) / 0.943 (bottom); principal point ≈ (0.499, 0.534) of the frame.
  (This is why the left reticles were empty at the naive mirror-of-right
  position — they sit at x≈2440, not x≈1020.)
- **4 mid-side triangular EDGE TABS** — bright terrain protruding into the black
  rebate, one per side, apex pointing outward: top spike **up**, bottom V **down**,
  left/right tabs pointing **left/right**. Apex fracs top (0.010, 0.533), bottom
  (0.988, 0.535), left (0.500, 0.079), right (0.498, 0.990). The left tab sits
  amid the instrument-dial cluster / a vertical film scratch (→ its slightly lower
  score). Same edge-tab family as CAG67 / CAC2635 mid-sides.

Preprocess = **raw** (NCC is contrast-normalized; reticles and tabs are both
distinctive silhouettes — no black-hat needed).

## Stage 2 — templates (build_s113.py, RED channel of frame3617)

- `reticle.tif` (320×320) — one shared reticle chip from the clean TR corner
  (centroid-centred). Reticle is symmetric → one chip covers all 4 corners.
- `top/bottom/left/right.tif` (300×300) — per-position tab chips centred on each
  apex. Apex pinned as the extreme point of the **largest bright connected
  component** (terrain+tab), restricted to a ±110 px band around the expected
  cross-axis so a thin spike / terrain bump / rebate speck can't fool it
  (naive extreme-pixel and 5×5-open-then-extreme both mislocated the thin top
  spike and the bottom tab first — fixed with a 3×3 open + band restriction).

## Stage 3–5 — iter 0 (converged)

Config: channel red, raw, corner window half=380, mid-side half=320, shared
reticle template + 4 per-position tab templates, expected fracs above.

Ran all 5 frames (`hap_fiducials.py`, ~8 s total). **Converged immediately —
no iter 1 needed.**

Scores (median / min / max):

| mark | median | min | max |
|---|---|---|---|
| corner_tl | 0.968 | 0.967 | 0.971 |
| corner_tr | 0.996 | 0.992 | 1.000 |
| corner_br | 0.975 | 0.972 | 0.977 |
| corner_bl | 0.943 | 0.941 | 0.945 |
| midside_left | 0.979 | 0.871 | 1.000 |
| midside_top | 0.982 | 0.974 | 1.000 |
| midside_right | 0.982 | 0.962 | 1.000 |
| midside_bottom | 0.987 | 0.954 | 1.000 |

All scores high and tight (unimodal). No second mode, no systematically weak
position (midside_left's 0.871 min is the vertical-scratch frame; apex still
dead-on).

Geometry (5 frames):

| metric | mean | std | range |
|---|---|---|---|
| corner_distA (TL–BR) | 24621.0 px | 1.51 | 3.56 |
| corner_distB (TR–BL) | 24622.5 px | 1.05 | 2.48 |
| corner_angle | 89.999° | 0.001° | 0.002° |
| midside_distA (L–R) | 18996.4 px | 1.02 | 2.59 |
| midside_distB (T–B) | 19017.0 px | 0.68 | 1.69 |
| midside_angle | 89.984° | 0.002° | 0.004° |
| corner PP | (9709.9, 11121.5) | 6.1 / 6.3 | — |
| midside PP | (9702.3, 11122.5) | 6.1 / 6.2 | — |

Corner-derived and mid-side-derived principal points agree to **~8 px in y,
~1 px in x** — an independent cross-check that both mark sets are correct.
Corner diagonals are near-equal (24621 ≈ 24622) → square reticle layout; the
S camera diagonal (24621) is close to but distinct from CAGC19 (24617) and
CAC2635 (20002) — a different camera.

## Stage 6 — visual spot-check

`hap_qc_visual.py` (red channel) → 0 REVIEW, 0 weak, **5/5 OK**.
Closeup of the worst-score frame (3723): all 4 reticle crosshairs sit on the
centre dot; all 4 tab apexes on their tips (incl. ML over the scratch). QC
plots in `qc/` (score_distribution, geometry_corner, geometry_midside,
detection_grids, overlays, closeups, FLAGGED_FRAMES.txt).

## Rejection threshold

All scores > 0.87 with a clean high mode; no garbage mode to threshold against.
Left the config floor at 0.0 (absolute_floor) — geometry + PP agreement carry
acceptance, and there is nothing to reject. A conservative floor of ~0.5 would
be safe if a monitoring cut is wanted later.

**Result: CONVERGED at iter 0, 0 flagged frames.**
