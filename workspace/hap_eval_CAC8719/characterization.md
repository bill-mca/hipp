# CAC8719 — fiducial characterization (Session 13)

**Frames:** 5 (`CAC8719_frame7/76/164/229/293`), 8-bit L, ~16563×15761 (W>H),
~260 MB each. GA scan; median gray ~57 (darker, busy terrain).

## Camera / layout — DIFFERENT camera from CAC2635
CAC8719 shares the mid-side family with CAC2635 but has **different corner
marks**, so the two `CAC`-named films of this session are **distinct cameras**
(directly answers the backlog question). 8 marks = 4 corner X-crosses + 4
mid-side tabs.

- **Corners: bright X-crosses** (two diagonal bright bars + central dot) on the
  dark rebate — the CAGC7505 / SO345 style, **not** CAC2635's crosshair-in-circle
  reticle. Native X chip cut from frame7 (`corner_xcross_native.tif`), NCC,
  scores 0.49–1.00. **corner_bl scores low (~0.61)** because the handwritten
  `8719` frame annotation overlaps its left arms — the mark is still placed dead
  on the X centre (verified); geometry, not score, is the arbiter.
- **Mid-sides: 4 triangular tabs** poking into the rebate — top tab (apex up),
  bottom needle (apex down), left tab (apex left), right tab (apex right). Same
  family as CAC2635. Native per-position apex chips (200×200), NCC, 0.72–1.00.
- Left margin carries an **instrument cluster** (data label, second dial, clock,
  `0007` counter) like CAC2635; the left tab sits between the dials.

## Detection method
- Corners: native X chip, NCC, `corner_window_half=480`, raw.
- Mid-sides: **busy dark terrain defeats boundary/threshold auto-location** (it
  latches onto bright terrain streaks and the instrument dials). Each tab apex
  was **pinned visually** on the seed frame, then cut as a native per-position
  chip; NCC then locks the local tab appearance robustly across all 5 frames
  (`midside_window_half=300`, raw). `reject_threshold=0.3`.

## Result — CONVERGED (0 flags, 5/5 OK)
- Corner diagonals: A 19996.5 ± 1.6 px, B 19993.1 ± 1.5 px (range 0.02 % — the
  tightest corner geometry of the session).
- Corner angle 89.996° ± 0.002°.
- Mid-side distances: A 15538.5 ± 4.0, B 15531.3 ± 2.4; mid-side angle
  89.980° ± 0.005°.
- Corner PP (7898, 8709) vs mid-side PP (7863, 8677): agree ~35 px y / ~32 px x
  (common-mode template-centre offset, as CAC2635).

## Note
X-cross corners are the authority. Mid-side NCC with native chips works despite
the busy terrain — the local tab+rebate pattern is discriminative where a bare
boundary trace is not.
