# SOC305 — iteration log

## iter 0 — characterize + shared ring template (CONVERGED)
- **Channel study:** measured per-channel ring contrast (bright-disk p95 R/G/B =
  133/166/182). Chose **green** (sharp dark ring + clean centre dot; AUSC142
  precedent). Preprocess raw.
- **Layout:** synthetic-annulus + real-chip matched-filter scan of the whole
  frame located 4 mid-side bullseye rings; confirmed no corner marks (rounded
  corners carry data labels only). Fractions: left (0.499,0.088),
  top (0.026,0.533), right (0.500,0.976), bottom (0.974,0.531).
- **Template:** shared 270×270 ring chip from frame01 left ring, centred on disk
  centroid. Windows `midside_window_half=300`, ring-centred (excludes the
  adjacent rectangular annotation block, cf. AUSC142).
- **Result (5 frames):**
  | mark | score median (min) |
  |---|---|
  | midside_left | 0.813 (0.802) |
  | midside_top | 0.732 (0.729) |
  | midside_right | 0.697 (0.696) |
  | midside_bottom | 0.760 (0.750) |
  - Opposing dist A (L–R) 18296.7 ± 1.5 px; B (T–B) 18298.2 ± 1.9 px;
    angle 89.998° ± 0.001°; PP std ~7–8 px.
  - Scores unimodal and tight; geometry constant to ~2 px; angle square.
    **Converged — no further iteration needed** (clean textbook ring set like
    AUSC142 / S113). 0 flagged frames.
