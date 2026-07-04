# SOC694 — iteration log

## iter 0 — characterize + shared reticle template (CONVERGED)
- **Channel study:** corner reticle p99 R/G/B = 64/48/35 → **red** (strongest
  record; S113-consistent). Preprocess raw.
- **Layout / localization:** first corner crops centred at frac x=0.05 found
  reticles only on the RIGHT (TR/BR) and empty black on the LEFT — because the
  left reticles are shifted inboard to x-frac ~0.117 and the left rebate is
  under-exposed (p99≈14). A whole-frame reticle matched-filter scan (real TR chip,
  ×4 downsample) then found all 4 cleanly:
  | reticle | score | frac (y,x) |
  |---|---|---|
  | TL | 0.974 | (0.0534, 0.1165) |
  | BL | 0.974 | (0.9467, 0.1199) |
  | BR | 0.958 | (0.9428, 0.9537) |
  | TR | 0.934 | (0.0496, 0.9503) |
  Next-best peak 0.48 ⇒ exactly 4 reticles, no mid-side fiducials.
- **Template:** shared 230×230 reticle chip from frame2 TR, centred by aligning a
  symmetric synthetic reticle (plain bright-pixel centroid was dragged ~70 px by
  the adjacent bright terrain blob). Windows `corner_window_half=400`.
- **Memory:** whole 5-frame run peaked at **6.1 GB RSS**, one 2.4 GB frame
  resident at a time, freed between frames.
- **Result (5 frames):**
  | mark | score median (min) |
  |---|---|
  | corner_tl | 0.995 (0.992) |
  | corner_tr | 0.997 (0.996) |
  | corner_br | 0.987 (0.980) |
  | corner_bl | 0.984 (0.980) |
  - Opposing diag A (TL–BR) 25125.3 ± 4.4 px; B (TR–BL) 25133.2 ± 3.4 px;
    angle 89.997° ± 0.002°; PP std ~5–6 px.
  - Highest, tightest scores of any set; geometry constant to ~4 px.
    **Converged — no further iteration needed.** 0 flagged frames.
