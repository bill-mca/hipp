# CAC2635 — fiducial characterization (Session 13)

**Frames:** 5 (`CAC2635_frame144/213/291/359/430`), 8-bit L, ~16978×15785 (W>H),
~268 MB each. GA scan; median gray ~149 (bright).

## Camera / layout — NOT the Phase-1 CAC camera
Despite the `CAC` name, CAC2635 is **not** the Phase-1 CAC dark-`+` camera. It is
the **CAGC19 layout** (Session 9): **8 marks = 4 corner reticles + 4 mid-side
tabs.**

- **Corners: crosshair-in-circle reticles** — a bright ring with an X cross, a
  `+` crosshair, and a central dot, on the dark film rebate. Same mark as the
  CAGC19 corner reticle (the CAGC19 chip located them but a **native reticle
  chip** cut from frame144 is brighter and discriminates against the solid
  bright image content that fooled the faint green CAGC19 chip). Scores
  0.74–1.00.
- **Mid-sides: 4 triangular tabs / apexes poking into the rebate** — top = broad
  triangular tab (apex up), bottom = content needle (apex down inside a wider
  notch), left = tab (apex left), right = tab (apex right). Per-position native
  apex chips, NCC, scores 0.86–1.00.
- **Asymmetric mark positions** (as CAGC19): the left margin carries the
  **instrument cluster** (clock, altimeter, data label) so the image + left
  marks sit ~11 % in — left corners at x-frac **0.117**, right corners **0.951**;
  left mid-side tab at x-frac **0.082** (tucked between the instrument dials).

## Detection method
- Corners: native reticle chip (`corner_reticle_native.tif`, 260×260), NCC,
  `corner_window_half=500`, raw preprocess.
- Mid-sides: per-position native apex chips (240×240), NCC,
  `midside_window_half=300`, raw preprocess.
- `reject_threshold=0.3` absolute floor.

## Result — CONVERGED (0 flags, 5/5 OK)
- Corner diagonals: A 20002.3 ± 4.3 px, B 20000.9 ± 3.4 px (range 0.06 %).
- Corner angle 89.991° ± 0.003°.
- Mid-side distances: A 15420.3 ± 2.5, B 15454.6 ± 3.4; mid-side angle
  89.996° ± 0.001° (sharp apexes — no slide problem here, unlike CAGC19).
- Corner PP (7870, 9055) vs mid-side PP (7873, 9094): agree ~4 px in y, ~39 px in
  x. The ~20–40 px x gap is a **common-mode template-centre offset** (the native
  reticle chip centre sits ~20 px off the ring dot); harmless for cross-frame
  reproducibility, which is the acceptance criterion.

## Note
Corners are the geometric authority. Left mid-side is recoverable here (the tab
protrudes clear of the instruments), unlike CAC8719 where terrain is busier.
