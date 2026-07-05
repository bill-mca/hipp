# SVY447 — fiducial characterization (Session 11)

**SVY447 is the SAME camera as SVY306** (16-bit, ~20172×19594, 4-mark
mid-side-only dark rebate tabs, no corner marks). The full characterization,
detection method (`scripts/build_svy306.py`, which runs both films), PARTIAL
status and recommended next step are documented once in
**`workspace/hap_eval_SVY306/characterization.md`** — see there.

SVY447-specific numbers (5 frames):
- **T–B distance 18043 ± 38 px** (range 87) — reliable; principal point
  **pp_x ≈ 10075 ≈ frame centre 10086** (a physically sensible, reproducible
  PP axis).
- **L–R distance 18280 ± 365 px** — unstable on frames 5028 & 5036 (flat/stepped
  left/right tab inner edge + near-edge canopy spoofing).

Parked at PARTIAL. Next step: per-position native tab-chip NCC (CAB2004 method),
seeded from frame5027 where all four apexes are good.
