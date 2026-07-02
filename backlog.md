# Backlog — Fiducial detection across the hap-frames test library

**Goal:** identify the fiducial marks in every frame of every image set in
`~/hap-frames/`, following `docs/fiducial-detection-guidelines.md`, then
report on the process and results.

**Method:** one work session per image set (Sessions 1–4), then one reporting
session (Session 5). Each image-set session runs the full guidelines pipeline
independently — characterize, template, detect, iterate, verify, spot-check —
and must leave behind enough logged history for Session 5 to reconstruct the
iteration narrative.

## The image sets

| Session | Set | Frames | Path | Notes |
|---|---|---|---|---|
| 1 | SO345 | 15 | `~/hap-frames/SO/SO345/` | Existing templates + a sample frame (SO345_frame028) already in `workspace/input_data/` — use as the Stage 2 seed |
| 2 | CAC88 | 14 | `~/hap-frames/CAC/CAC88/` | Small set; pilot for the CAC camera |
| 3 | CAC80 | 63 | `~/hap-frames/CAC/CAC80/` | May seed templates from CAC88 results, but re-validate per guidelines |
| 4 | CAC81 | 84 | `~/hap-frames/CAC/CAC81/` | Largest set; same seeding caveat |
| 5 | — | — | — | Final report across all four sets |

Frames are full-resolution 16-bit grayscale TIFFs, roughly 20,000 × 20,000 px
and up to ~780 MB each. Plan for that: process frames one at a time or in
small batches, downsample for coarse window/mark localization where the
pipeline allows, and expect per-frame dimensions to vary within a film.

## Ground rules (all sessions)

- **Originals are immutable.** Never modify anything under `~/hap-frames/`.
  Copy or hardlink frames into the project workspace; all processing happens
  there.
- **Follow the guidelines.** `docs/fiducial-detection-guidelines.md` is the
  process definition: Stage 1–6 in order, convergence checklist before
  declaring a set done.
- **Nothing transfers without re-validation.** Templates or thresholds seeded
  from another film (or from the low-res preview work) must be re-tuned and
  re-validated at full resolution on the new set.
- **Outputs** go in `workspace/hap_eval_<FILM>/` (untracked; large artifacts
  stay out of git):
  - `templates/` — final template chips (standard + high-res)
  - `fiducial_coordinates.csv` — per-frame subpixel coordinates + match
    scores for every mark position
  - `qc/` — metric tables and plots (score distributions, opposing
    distances, angles, principal points, detection-crop grids)
  - `iteration_log.md` — see logging requirement below
- **Commit to git** (small files only): configs, final templates,
  per-set summary metrics, `iteration_log.md` copies if useful, and updates
  to `backlog.md` / `progress.md`. Push to Gitea only.
- **Logging requirement (critical for Session 5):** every template iteration
  must be recorded in the set's `iteration_log.md` at the time it happens:
  what was changed (template / preprocessing / window / threshold — one
  change per iteration), and the resulting median + spread of match scores
  per mark position. Session 5 cannot reconstruct this after the fact.
- Update `progress.md` at session end: status per set, blockers, and the
  convergence checklist state.

---

## Session 1 — SO345 (15 frames)

- [x] Stage 1: characterize SO345 — mark layout (corner/mid-side/both), mark
      appearance, polarity, per-frame pixel dimensions, resolution. Record in
      `workspace/hap_eval_SO345/characterization.md`.
      (4 corner X-crosses only; no mid-side marks; ~19730×20650 px per-frame.)
- [x] Stage 2: seed templates from the existing
      `workspace/input_data/fiducials/` chips (they derive from
      SO345_frame028); verify they match this set's marks at full res, else
      re-extract. (Seed chips **unusable** — re-extracted corner X template from
      SO345_frame029; midside chip was blank noise, dropped.)
- [x] Stage 3: run windowed detection over all 15 frames; capture the full
      per-mark, per-frame score table. (`fiducial_coordinates.csv`.)
- [x] Stage 4: iterate templates per the guidelines until the score
      distribution is high and unimodal; log every iteration in
      `iteration_log.md`; tune the rejection threshold last. (3 iterations;
      threshold = 0.30 absolute floor.)
- [x] Stage 5: compute geometric QC over the set — opposing-mark distances,
      intersection angles, principal-point consistency and stability. Flag
      outlier frames. (dist std <0.7 px; angle 90.00°±0.002°; PP std ~4 px;
      no outlier frames.)
- [x] Stage 6: adversarial visual spot-check (worst scores, worst geometry,
      random control); save the crop grids to `qc/`. (`qc/detection_grids/`.)
- [x] Work through the convergence checklist; record its state in
      `progress.md`. List any individual problem frames with cause. (Converged;
      no failing frames; TL is weakest-scoring but correctly located.)
- [x] Commit configs, templates, summary metrics, logs; push to Gitea.

## Session 2 — CAC88 (14 frames)

- [x] Same Stage 1–6 process as Session 1, seeded from scratch. (8 marks: 4
      corner + 4 mid-side, all dark `+` crosses. Corner template shared; a
      single compact symmetric `+` covers all four mid-sides. Black-hat
      preprocess isolates the crosses from terrain.)
- [x] Note in `characterization.md` what distinguishes the CAC camera from
      SO345. (8 vs 4 marks; dark `+` vs bright `X`; over-terrain mid-sides;
      8-bit ~16110² vs 16-bit ~19730×20650; black-hat vs raw preprocess.)
- [x] Convergence checklist, problem frames, commit + push as in Session 1.
      (Converged in 3 iterations; all distances std <1 px, corner & mid-side PP
      agree to ~3 px; flagged frame5091 midside_bottom + frame5089 corner_br as
      damaged but verified-located.)

## Session 3 — CAC80 (63 frames)

- [x] Stage 1 characterization — confirmed **same CAC camera/format as CAC88**
      (8 marks, dark `+` crosses, 8-bit ~16060²). Two new wrinkles: grainy
      low-contrast film + two internal scan-scale regimes (≤5022 vs ≥5025).
- [x] Stage 2: seeded CAC88 templates (verified as iter 0), then re-extracted
      native CAC80 templates; the real fix was preprocessing, not templates.
- [x] Stages 3–6 over all 63 frames, distribution-driven. Key iteration:
      **Gaussian pre-blur before black-hat (`blackhat:25:2.5`)** to beat film
      grain, then median-centred tight windows. Geometry evaluated within each
      scale regime.
- [x] Convergence checklist, problem frames, commit + push. (Mid-sides converged
      to ~1 px; corners ~8–11 px within regime; corner/mid-side PP agree ~5 px;
      16 grainy/damaged frames flagged — 5124/5125/5001 worst.)

## Session 4 — CAC81 (84 frames)

- [x] Same process as Session 3, seeded from CAC80 (its `blackhat:25:2.5`
      pre-blur + compact templates — which scored better than CAC81-native
      re-extraction) and re-validated. Single scale regime (unlike CAC80).
- [x] Largest set: processed one frame at a time (each frame loaded, matched,
      freed — see `hap_fiducials.py`); ~2 min wall-clock per full 84-frame pass.
      CAC81's trait is per-frame translation (±~100 px), so windows stay
      moderately wide and **geometry, not pixel position, is the outlier test**.
- [x] Convergence checklist, problem frames, commit + push. (60/84 clean at
      CAC88 quality, std 2–3 px; corner/mid-side PP agree ~5 px; weak position =
      top/bottom mid-side, ~15 low-score slips recoverable via symmetry; 24
      frames flagged, 5026 catastrophic.)

## Session 5 — Final report

Write `docs/hap-frames-fiducial-report.md` covering, for each image set and
across the four:

- [ ] **Characteristics of each image set:** camera/mark layout, mark
      appearance, polarity, resolution, frame-dimension variability, frame
      count, and anything unusual (damage, data strips, scanner artifacts).
- [ ] **How detection was progressively constrained:** the iteration
      narrative per set, reconstructed from the `iteration_log.md` files —
      initial template choice, what the score distributions showed, what was
      changed at each iteration and why, how the rejection threshold was
      placed, and how many iterations each set took.
- [ ] **Metrics:** per set, the final numbers behind the convergence
      checklist — match-score distribution (median/spread per mark
      position), opposing-distance spread across frames, intersection-angle
      deviation, principal-point stability (and corner vs mid-side agreement
      where both exist), RMSE vs hand-clicked marks if any were made.
      Present as tables; include the QC plots.
- [ ] **Problem frames:** every frame that failed convergence, with cause and
      disposition.
- [ ] **Process assessment:** what in the guidelines worked, what needed
      adaptation (e.g. full-res memory handling, template transfer between
      CAC films), and recommended guideline amendments.
- [ ] Commit the report; push to Gitea.
