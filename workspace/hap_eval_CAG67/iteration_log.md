# CAG67 — iteration log

5 frames, ~19753×20670 uint16 (**16-bit L, wider than tall, W>H**). 8 marks =
4 corner **bright white X-crosses** (central dot, on black film rebate) + 4
**mid-side triangular tab/notch marks** cut into the rebate edge (one per side,
different shapes). Raw preprocess (all marks are high-contrast film-vs-rebate
silhouettes; no morphology needed). Seeded from SO345 per the backlog. One
change per step; match-score medians + key geometry recorded each iteration.

## iter 0 — SO345 corner-X seed, corners only (CONVERGED)
- Change: reuse SO345 `corner_xcross.tif` (420 px bright X). Corner windows from
  eyeballed fractions, half=700.
- Scores (median): TL 0.904 / TR 0.928 / BR 0.942 / BL 0.938.
- Geometry: corner diagonals **25055 px, std 0.6, range 1.6 px** across all 5
  frames — essentially identical to SO345's 25050 px. Angle 89.994°±0.003°.
- Verdict: **corners converge at iter 0**. CAG67 shares SO345's bright-X-on-
  corner layout and diagonal scale → the *same camera format*. Fractions
  fixed at the per-mark medians (tl 0.0513/0.0937, tr 0.0511/0.9508,
  br 0.9478/0.9512, bl 0.9484/0.0940), corner window tightened to half=500.

## iter 1 — characterize mid-sides (differ from SO345)
- SO345 was corner-only (its round left-border objects were instrument dials).
  CAG67 instead has **4 genuine mid-side fiducials**: triangular tabs/notches
  cut into the film rebate edge, one at each side midpoint, each a *different*
  shape — **top** a bright apex-up tab, **bottom** a dark V-notch, **left/right**
  arrowhead tabs pointing outward into the rebate. High-contrast bright-film-vs-
  black-rebate silhouettes; the tab apex is the natural symmetric reference.
- Boundary-extremum apex-finding was defeated by rebate scratches (bright specks
  in the black border) → apexes located visually from percentile-stretched edge
  strips instead.

## iter 2 — per-position tab templates, apex-centred (CONVERGED)
- Change: extract 4 per-position mid-side templates from frame5008, each centred
  on its tab apex (top 240², bottom 263×300, left 300², right 300×275). Raw
  preprocess. Mid-side windows half=350, fractions at the apex positions
  (L 0.5007/0.0510, T 0.0063/0.5227, R 0.4999/0.9940, B 0.9943/0.5210).
- Scores (median): L 0.997 / T 0.977 / R 0.983 / B 0.977 (min 0.89 on
  frame5257). The bright silhouette against the black rebate is nearly terrain-
  independent → very high, unimodal NCC.
- Geometry: mid-side opposing distances L–R **19475 px (std 6.6)**, T–B
  **19492 px (std 11.0)** — both inflated almost entirely by frame5257
  (−14 / −24 px). Mid-side angle **89.853°±0.003°**: a *consistent* ~0.15° off-
  square (systematic apex-asymmetry between the differently-shaped tabs, not
  noise — the std is 0.003°). Corner↔mid-side PP agree to **~14 px**.
- Verdict: **converged**. Corners are authoritative (SO345-quality); the tab
  marks add an independent mid-side PP cross-check that agrees with the corners.

## Convergence summary
- Corner scores 0.90–0.95, mid-side 0.89–1.00, all unimodal per position.
- Corner diagonals std 0.6 px (range 1.6); mid-side distances std 6.6/11.0 px.
- Corner angle 89.994°±0.003°; mid-side angle 89.853°±0.003° (systematic tab
  asymmetry, stable across frames).
- Corner PP (9870, 10802) vs mid-side PP (9883, 10788): agree ~14 px, PP std
  ~9.5 px across the 5 frames.
- **1 frame flagged (5257)** for a benign ~0.1 % mid-side distance deviation;
  the closeup shows all 8 marks correctly on their fiducials (no misdetection).
- Notes for Session 16 (CAG4054, same CAG family): CAG67 corners = the SO345
  bright-X template; mid-sides = these 4 per-position edge tabs. Try both as the
  CAG4054 iter-0 seed. Whether CAG4054 shares the exact tab shapes is unverified.
