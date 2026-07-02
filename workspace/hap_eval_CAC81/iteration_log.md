# CAC81 — fiducial detection iteration log

Set: CAC81, 84 frames (`~/hap-frames/CAC/CAC81/`, 5001–5095). Full-res 8-bit
TIFFs, ~16080² px (dims vary ~68 px; content also translates ±~100 px per
frame). Pipeline: `scripts/hap_fiducials.py` (config
`workspace/config_CAC81.json`). Same CAC camera as CAC80/CAC88;
**seeded from CAC80** (preprocess `blackhat:25:2.5`, compact `+` templates).

Geometry (dimension-invariant) is the acceptance criterion — absolute pixel
position is not, because CAC81's per-frame translation/crop variation moves
marks without moving the mark-to-mark geometry. `distA` = left–right / TL–BR;
`distB` = top–bottom / TR–BL.

---

## Iteration 0 — coarse pass, CAC80 templates, wide windows

- **Change:** CAC80 templates + `blackhat:25:2.5`, corner fractions from a CAC81
  ref frame (5052), mid-side fractions from CAC80, windows half=300.
- **Result:** scores healthy (corners 0.64–0.70, mid-sides 0.64–0.76); distance
  block-medians uniform across the roll (corner ~20942, mid-side ~14808) ⇒
  **single scale regime** (no CAC80-style split; frame-number gaps are not scale
  steps).
- **Diagnosis:** templates + preprocess transfer well. Wide windows admit some
  slides. Refine centering and windows.

## Iteration 1 — native CAC81 templates + tight windows (rejected)

- **Change:** re-extracted templates from a clean CAC81 frame; windows→160;
  median-centred fractions.
- **Result:** **worse** — scores fell (corners 0.55), geometry range exploded
  (>800 px). Two independent causes: (a) native templates scored below the CAC80
  ones; (b) windows 160 are **too tight for CAC81's ±100 px translation** — the
  mark leaves the search window on translated/smaller-crop frames.
- **Diagnosis:** revert templates to CAC80; keep windows moderate.

## Iteration 2 — CAC80 templates, windows 220, median-centred fractions

- **Change (one):** CAC80 compact templates (copied into the set for
  self-containment), windows half=220, median-centred fractions.
- **Result (geometry-based outliers):** **56 clean frames** with excellent
  spread (corner dist std ~2.8/3.0, mid-side ~2.0/2.2 px, angles std
  ~0.004/0.002°); corner & mid-side PP agree ~5 px. 28 geometry outliers,
  **dominated by the top/bottom mid-side pair (`distB`)** slipping on ~18 frames.
- **Diagnosis:** the top/bottom mid-side (V-cross over busy terrain) is the weak
  position; it slides along its long vertical arm on faint frames. Left/right
  mid-sides and corners are stable. Tighten only the mid-side window.

## Iteration 3 — tighten mid-side window (220 → 180)

- **Change (one):** `midside_window_half` 220 → 180 (corner stays 220 — corners
  are stable and need the translation headroom).
- **Result:** geometry outliers 28 → **24 / 84**; clean-set spread unchanged
  (corner 2.8/3.0, mid-side 2.0/2.2 px). The slipping mark on the remaining
  outliers is the top/bottom mid-side, and it almost always scores **<0.40**
  (e.g. 5037 midside_bottom 0.26, 5025 0.27, 5035 0.36) while its partner and
  the other six marks are correct.
- **Diagnosis:** further tightening would break the ±100 px translated frames.
  The residual slips are the designed rejection-threshold case: low-score,
  geometry-flagged, symmetry-recoverable. **Converged.**

## Convergence & rejection threshold (final)

- **Stopped at iteration 3** (`blackhat:25:2.5`, CAC80 compact templates,
  corner window 220 / mid-side 180, median-centred fractions). Subpixel:
  parabolic peak.
- **Clean set (60/84):** corner distance 20942/20938 px (std 2.8/3.0), mid-side
  14806/14812 px (std 2.0/2.2), angles 90° ± 0.004/0.002°. Corner & mid-side
  principal points agree to ~5–6 px across all 84 frames.
- **Score summary (medians):** corners 0.64–0.70, mid-sides 0.64–0.76.
- **Rejection threshold:** absolute floor **0.30**. Here the threshold does real
  work (unlike CAC88): the ~15 slipped top/bottom mid-sides score below it and
  should be **rejected and recovered from the symmetric layout** — the four
  corners + the two reliable (left/right) mid-sides fully constrain the missing
  point. Geometry + corner/mid-side PP agreement remain the authoritative tests.

## Flagged individual problem frames (24)

5001, 5002, 5003, 5009, 5010, 5019, 5020, 5022, 5023, 5024, 5025, 5026, 5027,
5028, 5030, 5031, 5035, 5037, 5039, 5040, 5043, 5050, 5052, 5089.

- **Dominant cause (~15):** top or bottom mid-side slipped along its long arm
  over busy terrain (low score; recover via symmetry — see 5037 grid).
- **frame5026:** catastrophic damage/misscan — every mark in the noise floor
  (distances off 500–970 px). Genuine problem frame; manual handling required.
- A handful (5010, 5023, 5024, 5039, 5040, 5089) have one low-contrast corner
  off; corners and PP otherwise reliable.
