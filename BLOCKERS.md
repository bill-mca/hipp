# Blockers — issues needing human intervention / more data

## MAP451 (Session 10) — single under-exposed frame, not resolvable

**Status:** PARKED. Needs more MAP451 frames before detection can be validated.

**Frame:** `~/hap-frames/MAP/MAP451/MAP451_frame82970.tif` — the *only* MAP451
frame on disk. 8-bit L, 15739×11589 (~0.79× the linear scale of the 16-bit MAP
films), and badly **under-exposed** (median gray ~6–16 over the whole frame).

**What is established (not blocked):**
- MAP451 is the **same camera** as the 16-bit MAP films (MAP449/450/454): the
  same 4 mid-side long `+` cross layout, no corner marks. Its opposing-mark
  distances match the 16-bit films scaled by the frame ratio (T–B ≈ 10064 px vs
  12657 × 0.796 ≈ 10073; L–R ≈ 14000 px vs 17640 × 0.79 ≈ 13950).
- On MAP451 each cross is a **dark `+` sitting inside an over-exposed bright
  box** on near-black terrain (unlike the 16-bit films, where the cross is a
  bare dark `+` on mid-grey terrain). Blackhat lights up the box interior and
  swamps the thin cross, so the `cross_projection` method used for the 16-bit
  set does not work here.
- A `dark_cross_projection` method (dark-pixel-mask projection — the bright box
  drops out, the dark cross lines dominate) was added to `hap_fiducials.py` and
  **correctly located 3 of the 4 marks** (ML, MT, MB — visually verified
  dead-on). The 4th, **MR (right)**, is the faintest: its box interior is
  dark-terrain-heavy, the cross barely separates from terrain, and no window /
  percentile setting located it within ~170 px. True MR junction (visually) ≈
  (y=5725, x=15167), frac (0.4940, 0.9637).

**Why it is blocked, not just hard:**
- The guidelines validate a detection by **geometric reproducibility across the
  frames of a film** (opposing distances constant, angle stable frame-to-frame).
  With **n = 1** frame there is no reproducibility check — a single frame cannot
  distinguish a correct template/threshold from one that merely fit this frame.
- Combined with the marks being **mid-side only** (no corner cross-check) and
  the **under-exposure**, there is no independent signal to confirm MR or to
  tune a method that will generalise.

**To unblock:** obtain more MAP451 frames (ideally several, better-exposed). Then
re-run with `midside_method: "dark_cross_projection"`, tune per-position windows
+ `cross_pct`, and validate MR against the cross-frame opposing-distance /
angle invariants the same way the 16-bit MAP set was validated.

**Not a template-pipeline defect.** The 16-bit MAP films (MAP449, MAP450×2,
MAP454) converged cleanly in `config_MAP.json`.

## MAP1716 (Session 17) — under-exposed 8-bit MAP, short arms below noise floor

**Status:** PARKED. Detected to ~±50–70 px but does NOT meet the geometric-
convergence bar; a data-quality limit, not a method failure.

**Frames:** `~/hap-frames/MAP/MAP1716/` — 5 frames, 8-bit L, **PORTRAIT**
12236×14616 (taller than wide), **under-exposed** (median gray 16–41), grainy,
with a bottom **data strip** (clock / "Hueon River Tasmania" label / lens plate /
altimeter dials) at y≈0.90–0.96 (so the image mid-height is ~0.44 of the TIFF).

**What is established (not blocked):**
- MAP1716 is the **MAP family**: 4 mid-side long thin BLACK `+` crosses (long arm
  ⟂ edge, short arm ∥ edge) + a central `+` PP mark (not a fiducial); **no corner
  marks** (all 4 corners verified plain terrain / rebate).
- All 4 marks are **located on the correct fiducial on all 5 frames** (see
  `workspace/hap_eval_MAP1716/qc/closeups/`), and the reliable **long-arm**
  coordinate is tight (e.g. top mark long vertical arm → top_x std 16 px).

**Why it is blocked, not just hard:**
- Each **opposing distance** is dominated by the **short-arm (along-arm) junction
  coordinate**, and on this under-exposed grainy film the short arms sit **at or
  below the noise floor over terrain**. **Even by eye, the junction along the arm
  cannot be pinned better than ~±40 px.** Three detection methods
  (`cross_projection`; offset-band raw dark-mask; directional line-SE blackhat)
  all leave opposing-distance spread ~100–400 px (best: distA std 104 px, distB
  std 33 px), vs the **1–4 px** the same `cross_projection` method achieves on
  the well-exposed sibling **MAP3194**. So the method is sound; MAP1716's
  exposure/grain is the limit.

**To unblock:** obtain a better-exposed scan/re-scan of MAP1716 (the marks are
physically present; the emulsion/exposure is the problem), then re-run with
`cross_projection` + recentred fractions like MAP3194.

**Best-effort record:** `workspace/build_map1716.py` writes
`workspace/hap_eval_MAP1716/fiducial_coordinates.csv` (positions ±50–70 px) and
QC closeups. **MAP3194 (the other Session-17 film) converged cleanly** in
`config_MAP3194.json`.
