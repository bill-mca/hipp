# MAP3194 — characterization (Session 17) — CONVERGED

- **Format:** 8-bit L, near-square ~8999×9133 (~half the pixel count of the
  Session-10 16-bit MAP films), moderately-to-well exposed (median gray 66–184
  across the 5 frames), light film grain.
- **Layout:** the **MAP family** — 4 **mid-side long thin BLACK `+` crosses**
  (long arm ⟂ its edge reaching the rebate, short arm ∥ edge; junction ~7–9 % in
  from the edge), NO corner marks (chamfered). A central `+` principal-point mark
  exists but is not a fiducial.
- **Detection:** `cross_projection` (line-projection junction detector after
  `blackhat:25`), the Session-10 MAP method — it transfers directly. The only
  tuning needed was **recentring the fractions** (Session-10 values were
  mis-centred for this film) and a **tight per-label window for the left mark**
  (half 110 vs 300 elsewhere) to reject a false bright column over the dark,
  busy vegetated left side.
- **Result:** CONVERGED. Opposing distances **L–R 7596 ± 4.3 px** (0.13 %),
  **T–B 7611 ± 1.3 px**; angle **89.871° ± 0.014°** (~0.13 % off-square, a
  systematic property of this mid-side long-cross layout, cf. Session-10 MAP's
  89.96–89.99°). No corner marks → mid-side opposing distance is the sole
  geometric authority; PP wanders ~20–24 px = per-frame scan translation.
- **Scores:** bottom 0.71 / right 0.69 / top 0.68 / **left 0.30** medians. The
  left mark is intrinsically faint over dark vegetation (score is a weak
  discriminator on grainy MAP film; geometry is authoritative). 0 outlier frames.
- Config `workspace/config_MAP3194.json`; iteration detail in
  `iteration_log.md`; QC closeups in `qc/closeups/`.
