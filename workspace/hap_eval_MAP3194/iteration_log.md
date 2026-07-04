# MAP3194 — iteration log (Session 17)

Set: 5 frames, 8-bit L, near-square ~8999×9133 (~half the pixel count of the
Session-10 16-bit MAP films). Same MAP camera FAMILY: 4 mid-side long thin BLACK
`+` crosses, NO corner marks (chamfered). A central `+` PP mark exists but is not
a fiducial. Metric = median junction score per position + opposing-distance /
angle spread across the 5 frames.

## iter 0 — Session-10 MAP config transferred (blackhat:25, cross_projection, half 500, old fractions)
- distB (T–B) tight (std 1.05 px), angle 89.87° stable, top/right/bottom marks
  dead-on. **distA (L–R) std 32 px**: the **left mark** slid on frame2247
  (detected x=811 vs true ≈748) — its short vertical arm is faint over the dark,
  busy vegetated left side, and a false bright column (blackhat lights fine
  vegetation texture / the veg–sandbar boundary at x≈815) out-votes the true arm
  in the wide window. Session-10 fractions were also mis-centred (left 0.0565 vs
  true ≈0.080; right 0.9447 vs true ≈0.929).

## iter 1 — recentre fractions + tight per-label left window — ADOPTED
- Measured true junctions on all 5 frames; set fractions
  left [0.4954,0.0797] top [0.0772,0.5037] right [0.4969,0.9286]
  bottom [0.9156,0.5040].
- Per-label `midside_window_half`: **left 110** (top/right/bottom 300). A tight
  left window (half 110, band 0.15) excludes the false column at x≈815 so
  cross_projection locks onto the true short arm; the mark only translates
  681–748 px across the 5 frames, well inside the window.
- **Result:** distA (L–R) **7596.4 ± 4.27 px** (range 9.5, 0.13 %), distB (T–B)
  **7611.4 ± 1.26 px** (range 3.0), angle **89.871° ± 0.014°**. All 20 marks
  (5×4) land on their junctions in the closeups; frame2247 left now x=735
  (≈true 748, residual 13 px — the only non-trivial residual, benign).

## Final scores / geometry (config_MAP3194.json)
- Scores: bottom 0.71, right 0.69, top 0.68 medians; **left 0.30** (intrinsically
  faint over dark vegetation — geometry-validated, as on CAC80 / the Session-10
  MAP set; the score is a weak discriminator on these grainy MAP films).
- distA 7596 ± 4.3 px, distB 7611 ± 1.3 px, angle 89.871° ± 0.014°.
- PP wanders ~20–24 px (pp_y std 20.7, pp_x std 24.4) — per-frame scan-framing
  translation; no corner marks to cross-check (mid-side distance is the sole
  geometric authority, as on CAB/CAE/MAP).

## Convergence checklist
- [x] Scores unimodal per position (left low tail = intrinsic faint mark).
- [x] Opposing distances constant to ~0.1 % across the set (distA 4.3 px, distB
      1.3 px std).
- [x] Angle within 0.02° of a stable 89.87° (~0.13° off-square is systematic for
      this mid-side long-cross layout, cf. Session-10 MAP 89.96–89.99°).
- [n/a] Corner vs mid-side PP — no corner marks on this camera.
- [x] PP stable modulo whole-frame scan translation.
- [x] Worst mark (left, score 0.30) inspected on every frame — red cross on the
      black `+` junction; 0 misdetections.
- [ ] RMSE vs ground truth — not collected.
