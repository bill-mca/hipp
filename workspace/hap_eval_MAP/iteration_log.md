# MAP (16-bit) — iteration log (Session 10)

Set: MAP449 (1) + MAP450 (2) + MAP454 (1) = 4 frames, 16-bit L, wide aspect.
Marks: 4 mid-side long `+` crosses, no corners. Metric = median match/junction
score per position + opposing-distance / angle spread.

## iter 0 — synthetic compact `+` template, blackhat:25, wide window (half 700)
- Located 3/4 positions to ≤7 px, but **MAP454 bottom slid 224 px** down the
  long arm (score 0.57): busy bright terrain crosses the stem and forms a false
  `+`. Template matching cannot distinguish the true junction from stem+terrain.

## iter 1 — tighten window (half 320 → 240 → 200)
- Did **not** fix the slide (MAP454 bottom still 150–360 px off; tighter windows
  also mis-centred MAP454's right mark, which sits ~220 px from the group
  median). Rejected: template matching is the wrong tool for this mark.

## iter 2 — line-enhancing preprocess (line-SE blackhat) + template
- Suppressed terrain blobs but MAP454 bottom **still slid 151–338 px**. The long
  bare arm is intrinsically ambiguous to a `+` template. Rejected.

## iter 3 — line-projection detector (`detect_cross_junction`), blackhat:25 — ADOPTED
- Junction = intersection of dominant bright column & row after blackhat. Cannot
  slide (uses the whole line). Added `midside_method: "cross_projection"` to the
  pipeline. Central-band guard (`cross_band`) rejects the bright rebate edge
  (which otherwise captured MAP454's right mark at the frame boundary).
- **Result (half 400, band 0.15):** all 16 marks (4 frames × 4) located to ≤1.5
  px of the visually-verified junctions; no slides, no rebate captures.

## Final scores / geometry (config_MAP.json)
- Scores: MT 0.85, MR 0.82, MB 0.83, ML 0.74 medians (ML 0.56 & MAP454 MR 0.69 /
  MB 0.55 are faint / busy-terrain marks — geometry-validated, not misdetects).
- Opposing distances: **L–R 17627–17652 px (range 25, 0.14 %)**, **T–B
  12650–12664 px (range 14, 0.1 %)** across all 4 frames — one camera at one
  scale. MAP450's two frames agree to <1 px.
- Angle: **89.96–89.99°** (std 0.014°). PP stable bar MAP454's ~75 px lateral
  shift (real: its marks sit slightly further out/left).

## Convergence
- [x] Scores unimodal per position (low tail = intrinsic faint marks).
- [x] Opposing distances constant to ~0.1 % across the set.
- [x] Angles within 0.03° of 90°.
- [n/a] Corner vs mid-side PP — no corner marks on this camera.
- [x] PP stable (MAP454 lateral shift is a real per-frame offset).
- [x] Worst frame (MAP454, 1 REVIEW) inspected: all 4 reticles dead-on the
      junctions; the REVIEW is the benign +20 px cross-film L–R distance, not a
      misdetection.
- MAP451 parked — see `BLOCKERS.md`.
