# AUSC142 — fiducial detection iteration log

Set: AUSC142, 5 frames (`~/hap-frames/AUSC/AUSC142/`, frames 08/120/140/26/28).
Full-res **24-bit RGB** TIFFs, ~19350×20652 px (per-frame variation ~30 px).
Pipeline: `scripts/hap_fiducials.py` (config `workspace/config_AUSC142.json`).
Matching: HIPP normalized cross-correlation in per-frame proportional windows.
**Channel: green single-channel; preprocess: raw.**

Score = correlation peak per mark. Geometry = opposing-mark distance (px),
intersection angle (deg), principal point (px). Pairing: `distA` = left–right,
`distB` = top–bottom.

Fiducial layout (see characterization.md): **4 mid-side concentric-ring
(bullseye) targets** — a DIFFERENT fiducial system from AUSC91 (dot/tab/notch).
One shared ring template covers all four positions.

---

## Iteration 0 — reuse AUSC91 templates (per Session-6 seeding note) — FAILED

- **Change:** ran AUSC142 with AUSC91's 4 per-position dot/tab/notch templates
  and AUSC91's expected fractions (the backlog suggested AUSC142 might reuse the
  AUSC91 camera).
- **Result:** scores collapsed — midside_left **0.19**, midside_right **0.16**,
  midside_top 0.43, midside_bottom 0.61; geometry scattered (distA std **97 px**,
  angle 89.815° ± 0.10°).
- **Diagnosis:** **AUSC142 is a different camera** — its marks are concentric
  rings, nothing like AUSC91's dots/tabs, and they are at different fractions.
  The classic "nothing transfers without re-validation" outcome. Re-characterize
  from scratch: located a bright bullseye on all four mid-sides on frame08.

## Iteration 1 — shared ring template from frame08 (Stage 2)

- **Change (one):** extracted a single **ring template** (380×380) from the
  high-contrast left ring of AUSC142_frame08; used it for all four mid-sides;
  set expected fractions to the four ring locations (found by NCC self-search).
  Window `midside_window_half = 350`.
- **Result (5 frames), median score / (min):** left 0.989 / 0.987, top 0.659 /
  0.615, right 0.724 / 0.706, bottom 0.702 / 0.530.
  - **Geometry:** distA std **0.41** (range 1.1); distB std **0.49** (range 1.3);
    angle **89.998° ± 0.001°**; PP std ~5.5 px.
- **Diagnosis:** geometrically **converged** immediately — the ring is a strong,
  radially-symmetric feature. Top/bottom/right score lower only because those
  rings are lower-contrast grey (NCC is contrast-normalized, so localisation is
  unaffected). **But** the ring template was cropped ~22 px off the true bullseye
  centre, so the reported coordinates (and PP) were offset by a constant 22 px
  (harmless for geometry, but not the true fiducial point). Note the top-window
  gotcha: a bright rectangular cross-block sits just above the low-contrast top
  ring and wins the match (0.40) if the ring is clipped — the ring-centred
  window keeps the ring winning (0.61 > 0.40).

## Iteration 2 — re-centre the ring template on the true bullseye centre

- **Change (one):** re-extracted `ring.tif` centred on the true bullseye centre
  (the inner dot, located at (9708, 1788) on frame08 by fine-grid inspection);
  updated the four expected fractions to the re-located ring centres. Nothing
  else changed.
- **Result (5 frames), final median score / (min):** left 0.989 / 0.987, top
  0.705 / 0.610, right 0.752 / 0.741, bottom 0.715 / 0.710.
  - **Geometry:** distA mean 18318 std **0.42** (range 1.1); distB mean 18321
    std **0.45** (range 1.1); angle **89.998° ± 0.001°** (range 0.001°);
    PP (≈9724, 10953) std ~6.4 / 5.6 px.
- **Diagnosis:** reported coordinates now land on the ring centres (Stage-6
  closeups confirm reticles on the inner dot). Scores nudged up slightly.
  **Converged.**

## Convergence & rejection threshold (final)

- **Stopped at iteration 2.** Template: `templates/ring.tif` (380×380) shared
  across all four mid-sides. Channel green, preprocess raw, subpixel parabolic,
  `midside_window_half = 350`.
- **Geometry (final, 5 frames):** L–R 18318 px (std 0.4), T–B 18321 px
  (std 0.5), angle 89.998° ± 0.001°, PP std ~6 px — an essentially perfect
  square layout. All 5 frames pass Stage-6 closeups (`qc/closeups/`); 0 flagged.
- **Rejection threshold:** absolute floor **0.0** — the low-contrast top/bottom
  rings score ~0.61–0.71 but are geometrically exact; a relative cut would
  wrongly reject them. Geometry is the acceptance test.

## Flagged individual problem marks

- **None.** The top/bottom rings are low-contrast (scores ~0.61–0.71) but
  correctly located on every frame. No torn film or clipped rings.
