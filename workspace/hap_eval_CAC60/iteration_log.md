# CAC60 — iteration log

5 frames, 14848×15104 uint8 (**wider than tall, W>H**, unlike the ~16060²
square Phase-1 CAC films). Same CAC camera family: 8 marks = 4 corner + 4
mid-side, dark `+` crosses over terrain. Preprocess `blackhat:25:2.5` (Gaussian
pre-blur σ2.5 then black-hat), seeded from CAC80. One change per iteration;
median/spread of match scores + key geometry recorded each step.

## iter 0 — CAC80 seed (templates + preprocess + fractions), wide windows
- Change: seed CAC80 `corner_plus.tif` (240) + `midside_plus.tif` (220),
  `blackhat:25:2.5`, CAC80 `*_expected` fractions, window half=**350**.
- Scores (median): corner TL 0.376 / TR 0.272 / BR 0.339 / BL 0.486;
  midside L 0.809 / T 0.767 / R 0.748 / B 0.773.
- Geometry: **mid-sides converged immediately** — distA/B std 0.34/0.39 px,
  angle 89.999°±0.001°, PP std ~5–7 px. **Corners poor** — distA/B std
  35.6/92.9 px, angle 89.233°±0.743°. Faint corner crosses slip to terrain
  distractors inside the wide window.
- Verdict: mid-side template transfers cleanly from CAC80; corners need work.

## iter 1 — native corner template (REJECTED)
- Change: corner template re-extracted from CAC60 frame5101 TL (220 px chip).
- Scores: corner TL 0.380 / TR 0.247 / BR 0.247 / BL 0.327 (no better; TR/BR
  worse). corner distB std **142 px**, angle 89.613°.
- Verdict: **rejected** — overfits frame5101's grain (score 1.0 on 5101 TL,
  garbage elsewhere). A single grainy chip is worse than the CAC80 chip.

## iter 2 — re-centre windows on robust medians + tighten 350→150
- Change: revert to CAC80 corner template; set `corner_expected` /
  `midside_expected` to iter-0 per-mark **medians**; window half=**150**.
- Scores: corner TL 0.362 / TR 0.209 / BR 0.339 / BL 0.486 (unchanged; faint).
- Geometry: corner distA std **0.82**, distB std **16.4**, angle
  **89.621°±0.048°**. Big jump, but a **systematic** ~0.4° angle error remains:
  TR (worst score) locks to a distractor ~112 px right of the true cross.
  corner PP vs mid-side PP gap ~44 px.

## iter 3 — locate true corner crosses, recentre TR (−112 px), tighten 150→110
- Change: a synthetic cross matched-filter located the true cross centre in each
  corner window; `corner_tr` moved −112 px in x (it had been on a distractor),
  small TL/BR nudges; window half=**110**.
- Scores: corner TL 0.261 / TR 0.151 / BR 0.303 / BL 0.516 (still faint;
  TR min 0.006).
- Geometry: corner distA std **3.73**, distB std **2.30**, angle
  **89.975°±0.018°** — corners now geometrically **correct** (even the near-zero
  TR lands right because the tight window is centred on the true cross). corner
  PP (7377, 7566) vs mid-side PP (7347, 7539) gap ~30 px.
- Note discovered: OpenCV `matchTemplate` slides the *smaller* array over the
  larger, so the 240 px CAC80 template in a 220 px (half=110) window yields only
  a 21×21 (±10 px) search surface — a real but very tight search, which is why
  faint corners stay put once the window is well centred.

## iter 4a — averaged / idealized 220 px corner templates (REJECTED)
- Change: (a) 220 px template averaged from 20 correctly-located corner crops;
  (b) 220 px idealized cross.
- Result: **degenerate** — a 220 px template in a 220 px window gives a 1×1
  correlation surface (no search), so every corner pins to the window centre
  (geometry std **0.000**, scores ~0). Not detection. **Rejected.** Lesson: the
  template must be smaller than the window to search.

## iter 4 — 150 px idealized synthetic cross corner template (ACCEPTED)
- Change: corner template = synthetic bright thin `+` (arm ±68 px, 5 px thick)
  on mid-grey, **150 px** → searches the full 220 px window (±35 px).
- Scores (median): corner TL 0.465 / TR **0.587** / BR 0.478 / BL 0.571
  (big jump vs iter 3; TR 0.151→0.587). mid-sides unchanged.
- Geometry: corner distA std **0.554**, distB std **0.285** (tighter than
  mid-sides), angle **89.987°±0.002°**. corner PP (7345.5, 7540.0) vs mid-side
  PP (7347.3, 7538.9) **agree to ~2 px** — CAC88-quality.
- Verdict: **CONVERGED.** The synthetic clean cross both scores higher and
  removes the terrain-contamination localization bias of the real CAC80 chip
  (which had dragged the corner PP ~30–44 px off the mid-side PP).

## Final config
Templates: `templates/corner_ideal150.tif` (synthetic) +
`templates/midside_plus.tif` (CAC80 seed, reused as-is). Preprocess
`blackhat:25:2.5`. Windows: corner half=110, mid-side half=150. Fractions =
`workspace/config_CAC60.json`.
