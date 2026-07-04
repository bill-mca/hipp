# CAE3001 iteration log (Session 15 — NEW family CAE)

Frames: 5 × ~15761×15954 uint8 (8-bit L, near-square, W>H, terrain median ~65).
Seed frame: `CAE3001_frame5001`. Seed builder: `workspace/build_cae.py`.
Config: `workspace/config_CAE3001.json`.

## Stage 1 — characterization
Native-res crops of all 4 corners + 4 mid-sides + centre (`explore_cae.py`):
- **Corners: black/empty** (raw max ≤57, median ~1) — NO corner fiducials on any
  of the four. Mid-side-only camera.
- **Mid-sides: 4 dark long-`+` crosses**, each junction sitting on a bright
  over-exposed square **box**. Long arm ⟂ its edge (reaches toward rebate/centre),
  short arm ∥ edge. Same long-cross layout as **MAP** (Session 10) but 8-bit.
- The central image `+` is the **principal-point mark, not a fiducial**.
- Backlog's iter-0 guess (CAC dark-`+` compact seed) does **not** apply.

## Iterations (median match score per mark; geometry std)

| # | change | dist std (A / B px) | angle | verdict |
|---|--------|--------------------|-------|---------|
| 0 | per-position box+cross chips (240px→400px), raw NCC, window 300; seed junctions pinned by dark-projection long arm + seed-anchored short arm (`build_cae.py`) | **58.7 / 8.2** | 89.88° | T–B tight but L–R blown out — **template slides along the long horizontal arm** of the left/right marks (box interior noisy → flat correlation ridge; both marks slide toward the OUTER/rebate edge) |
| 1 | replace with `midside_method: dark_box_cross` (long-arm coord = full dark-mask projection; short-arm coord = perpendicular projection anchored ±short_half of expected) | 55 / 40 | 89.36° | **worse.** Two failures: (a) the arms are dark-*grey* ~40–60, NOT among the frame's darkest pixels, so a global dark-mask projection locks onto terrain/rebate; (b) the short arm is out-voted by the box's parallel edges (top_y hit the box top edge on 4/5 frames). Dead end. |
| 2 | back to template NCC + `midside_refine: box_arm`: keep the template's reliable PERPENDICULAR coord, re-pick the ALONG-arm coord as the darkest line (min mean brightness, a *local* minimum inside the over-exposed box) within ±along_half of the per-frame expected position over a ±perp_half strip | **6.5 / 8.3** | 89.87° | **CONVERGED** — the slide is gone; every mark lands on its junction (verified on the 5×4 detection grid) |
| 3 | re-centre `midside_expected` windows to per-frame median fractions | 6.5 / 8.3 | 89.87° | detections unchanged → **robust** |

## Final (config re-centred to medians)
- Opposing distances: **A (L–R) 14796.8 ± 6.5 px** (std 0.04 %, range 15 px),
  **B (T–B) 14811.4 ± 8.3 px** (std 0.06 %, range 19 px). Mid-sides are the sole authority.
- Mid-side angle **89.87° ± 0.15°** (range 0.29°). The ~0.25° wobble on frames
  5003/5006 is the along-arm reference jitter (a few px shift of the brightness
  minimum tilts the connecting lines); the strong opposing-distance check stays
  tight. Registered `ANG_TOL_OVERRIDE[("CAE3001","midside")] = 0.4` +
  `SCORE_FLOOR["CAE3001"] = 0.30` in `hap_qc_visual.py` (cf. the CAGC precedent).
- Match scores ~0.40–0.53 median (min 0.25) — inherently low because the box
  interior terrain varies frame-to-frame; **geometry, not score, is authoritative.**
- Principal point wanders ~60 px = whole-constellation scan translation (no
  corners to anchor it), consistent with CAB2004.
- QC: **1 REVIEW (frame5003, MT–MB +12 px = 0.08 %, benign — on-junction), 0 weak, 4 OK.**

## New reusable pipeline capability (Session 15)
- `refine_box_arm` + `midside_refine: box_arm` in `scripts/hap_fiducials.py`:
  template NCC for the perpendicular lock, local brightness-minimum line search
  for the along-arm coordinate — the general fix for dark long-cross-on-box marks
  where NCC slides along the arm and the arms are too grey for a dark-mask
  projection. (`detect_dark_box_cross` / `dark_box_cross` was also added but
  proved inferior here; kept for reference.)
