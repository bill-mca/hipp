# S113 — characterization (Session 18)

**Family S — new, first RGB colour set outside AUSC.** RGB 8-bit, 5 frames
~19447×20832 px (~1.2 GB each). Path `~/hap-frames/S/S113/`.

## Camera / fiducial layout

**8 marks = 4 corner reticles + 4 mid-side edge tabs** (the CAGC19 / CAC2635
reticle-corner + edge-tab family, but a distinct camera — see distances).

- **Corners:** crosshair-in-circle **reticles** (ring + diagonal X + orthogonal
  `+` + centre dot), dark-grey on the black film rebate. One shared, near-
  symmetric reticle template covers all four.
- **Mid-sides:** triangular **edge tabs** — bright terrain protruding into the
  rebate, apex outward (top up, bottom V-down, left/right outward). Per-position
  apex-centred templates.

The constellation is **offset right of frame centre** (principal point ≈
(0.499, 0.534) of the frame; reticle x-fracs ≈ 0.115 / 0.95). The left mid-side
tab sits amid the aircraft **instrument-dial cluster** + a vertical film scratch
(→ its slightly lower, still-correct, match).

## Channel → gray

**RED single-channel** (index 0). Re-validated against the Session-6 green
default and green is **wrong** for S113: the reticles are printed strongest in
the red record (~2× green contrast on every corner; tabs similar in R/G). See
`iteration_log.md` for the per-corner numbers.

## Detection

- **Preprocess:** raw (NCC contrast-normalized; reticles + tabs are distinctive
  silhouettes).
- **Templates:** `templates/reticle.tif` (shared) + `top/bottom/left/right.tif`
  (per-position), all from RED channel of frame3617 (`build_s113.py`).
- **Windows:** corner half=380, mid-side half=320; expected fracs per-frame
  proportional.
- Config: `workspace/config_S113.json`.

## Result — CONVERGED at iter 0, 0 flagged, 5/5 OK

| metric | value |
|---|---|
| corner diagonals A / B | 24621.0 / 24622.5 px (std 1.5 / 1.0) |
| corner angle | 89.999° ± 0.001° |
| mid-side dist L–R / T–B | 18996.4 / 19017.0 px (std 1.0 / 0.7) |
| mid-side angle | 89.984° ± 0.002° |
| corner PP vs mid-side PP | (9709.9, 11121.5) vs (9702.3, 11122.5) — agree ~8 px |
| PP stability | std ~6 px across 5 frames |
| scores | corners 0.94–1.00, mid-sides 0.87–1.00 (unimodal) |

Corner geometry and mid-side geometry independently reproduce across all 5
frames and their principal points agree to ~8 px — the strongest available
cross-check. Both the reticles and the tabs are near-perfectly square
(angles ≈ 89.98–90.00°), unlike CAG67's off-square asymmetric tabs.

Outputs: `fiducial_coordinates.csv`, `qc/` (score/geometry plots,
detection_grids, overlays, closeups, FLAGGED_FRAMES.txt), `iteration_log.md`.
