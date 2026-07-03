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
