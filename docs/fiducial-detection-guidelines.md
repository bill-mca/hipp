# Fiducial Mark Detection Guidelines

A step-by-step process for detecting fiducial marks on a set of scanned
historic aerial photographs with HIPP, iterating templates until detection is
reliable, and verifying — with metrics — that the marks have been identified
correctly across the entire image set.

**The core principle:** match *scores* tell you a template resembles something
in the search window; only *geometry* tells you it found the right thing. The
camera's fiducial layout is physically fixed, so correct detections must
reproduce the same mark-to-mark geometry on every frame. A wrong detection
that preserves that geometry across a whole film is essentially impossible —
which is why the convergence criteria below lean on geometric invariants, not
correlation scores alone.

---

## Stage 1 — Characterize the image set

Do this once per cohort (one film / one camera). Nothing transfers
automatically between cohorts: not templates, not thresholds, not window
positions.

1. **Inspect a handful of frames end to end.** Identify:
   - Where the marks are: corners, mid-sides, or both (4 or 8 marks).
   - What they look like: dot, cross, wedge, half-arrow. Corner and mid-side
     marks usually differ and need **separate templates**.
   - Film polarity (negative/positive), typical contrast, presence of data
     strips or labels near the frame edge that could distract the matcher.
2. **Check frame dimensions per frame, not per cohort.** Scan crops vary
   frame-to-frame within a single film. Anything positional (search windows,
   expected mark locations) must be computed proportionally to each frame's
   own dimensions (`define_corner_windows`, `define_midside_windows`).
3. **Note the scan resolution.** Thresholds and window sizes tuned at one
   resolution (e.g. preview JPGs) will not transfer to another (full-res
   archival TIFFs). Plan to re-tune when you change resolution.

## Stage 2 — Create the initial templates

1. **Pick one clean frame** — sharp marks, decent exposure, no damage.
2. **Crop a template per mark type** (`create_fiducial_template`): one for
   corners, one for mid-sides if present.
   - Crop tight: the template should be mostly mark, minimal background.
     Excess context dilutes the correlation and drags scores down set-wide.
   - Also extract (or upsample) a **high-resolution version** of each template
     for the subpixel refinement pass (`detect_high_res_fiducial`,
     `detect_subpixel_fiducial_coordinates`).
3. Treat this template as a hypothesis about what the *average* mark in the
   set looks like. It is biased toward the frame you took it from; the
   iteration loop below removes that bias.

## Stage 3 — Run detection over the whole set

1. Preprocess consistently: grayscale, contrast normalization/stretch. If the
   set mixes polarities or exposure regimes, normalize hard enough that one
   template can cover them — or plan for multiple templates (Stage 4).
2. Restrict matching to the expected windows; never search the full frame.
3. Run normalized cross-correlation matching (`detect_fiducials`,
   `match_template`) on **every frame**, keeping the match score for every
   mark. The per-mark, per-frame score table is the raw material for
   iteration.
4. Refine each accepted match to subpixel precision with the high-res
   template around the correlation peak.

## Stage 4 — Iterate: read the score distribution, refine the template

The loop is **pick → run → look at the score distribution → refine → rerun**.
Plot the score distribution across all frames × all mark positions and act on
its shape:

| Score distribution shape | Diagnosis | Action |
|---|---|---|
| Uniformly high, tight spread (e.g. all > 0.8) | Template is good | Stop iterating; go to Stage 5 |
| Bimodal | Two appearance regimes in the set (exposure shift mid-film, film stock change, polarity mix) | Build a second template for the low mode, or strengthen contrast normalization |
| One mark position consistently lower than the rest | That position's mark differs from the template, or its search window clips it | Separate template for that position; check/widen the window |
| Broadly mediocre everywhere | Template has too much background, or wrong scale | Re-crop tighter; re-extract at the correct resolution |

Iteration tactics:

- **Re-seed from failures, not successes.** Take a frame that scored poorly,
  locate its mark manually, and use that crop as (or average it into) the
  template. You are optimizing for the worst frame in the set, not the best.
- **One change per iteration.** Change the template *or* the preprocessing
  *or* the window, then rerun, so you can attribute the score shift.
- **Track the median score per mark position across iterations.** It should
  ratchet upward; if a change helps one position and hurts another, the
  positions need separate templates.

**Tune the rejection threshold last**, once the template is stable. The
threshold (`nan_low_scoring_fiducial_matches`) should sit in the valley
between the "true match" and "garbage" modes of the final score distribution
— that valley is only visible when the template is no longer moving. Marks
rejected by the threshold can be estimated from the surviving marks plus the
known symmetric layout rather than left missing.

## Stage 5 — Verify geometrically across the entire set

Scores alone are never sufficient: a template can correlate beautifully — and
consistently — with the wrong feature (reseau mark, dust, data-strip corner).
Verification comes from geometric invariants, computed on **every frame** and
examined as **distributions across the set**:

1. **Opposing-mark distances** (`compute_opposing_fiducial_distances`).
   The distance between opposite fiducials is a physical property of the
   camera. Within one film at one scan resolution it must be nearly constant
   frame to frame — a spread of a few pixels at most.
   - A single outlier frame ⇒ a misdetection on that frame.
   - A wide distribution overall ⇒ a systematic problem (wrong template,
     window clipping, mixed resolutions).
   - This is the strongest single check. Note the *scan crop* size varies per
     frame; the *mark-to-mark* distance on the film does not.
2. **Intersection angles** (`compute_opposing_fiducial_intersection_angle`,
   `compute_angle_diff`). Lines joining opposite marks must cross at the
   expected angle (90° for mid-sides; the fixed diagonal angle for corners).
   Deviations beyond roughly a tenth of a degree flag a bad point.
3. **Principal point consistency.** The intersection of those lines is the
   principal point (`compute_principal_points`).
   - If both corner and mid-side marks exist, the two independently derived
     principal points must agree (`compute_mean_midside_corner_principal_point`).
   - Across the set, the principal point's position relative to the frame
     should be stable, wandering only as much as scanner placement does.
4. **Score distribution as a monitoring signal.** Once a subset is
   geometrically validated, its score distribution defines "what good looks
   like"; any frame falling below it gets flagged rather than silently
   accepted.
5. **Ground truth where available** (`compute_coordinate_rmse`). Hand-click
   marks on 5–10 stratified frames and compute RMSE against the detections.
   Cheap insurance for a large set, and the only *absolute* accuracy number
   in this list.

## Stage 6 — Visual spot-checks, sampled adversarially

Plot a small crop centred on every detected coordinate as a grid
(`hipp.plot` / QC plots). You cannot eyeball 500 frames × 8 marks, but you
can eyeball:

- the N **lowest-scoring** detections,
- the N **worst geometric outliers** (from Stage 5),
- a **random handful** as a control.

If the worst cases look right, the rest almost certainly are. This step
catches the "confidently wrong" failure mode that all the metrics share.

## Convergence criteria — when to stop

Declare the set done when **all** of the following hold simultaneously:

- [ ] Match scores are high and unimodal across the set (no second mode, no
      systematically weak mark position).
- [ ] Opposing-mark distances are constant to within a few pixels across all
      frames.
- [ ] Intersection angles are within a fraction of a degree of expected.
- [ ] Corner-derived and mid-side-derived principal points agree (if both
      mark sets exist).
- [ ] Principal point is stable relative to the frame across the set.
- [ ] The worst-scoring and worst-geometry detections survive visual
      inspection.
- [ ] (If ground truth exists) RMSE against hand-clicked marks is within the
      accuracy budget.

Frames that still fail at this point are **individual problem frames** (torn
film, marks cut off by the scan, heavy damage) — flag them for manual
handling; they do not indicate a template problem and should not trigger
another template iteration.

---

## Quick reference — HIPP functions by stage

| Stage | Functions |
|---|---|
| Windows | `define_corner_windows`, `define_midside_windows`, `define_center_window` |
| Templates | `create_fiducial_template`, `create_midside_fiducial_proxies_template` |
| Detection | `detect_fiducials`, `match_template`, `detect_high_res_fiducial`, `detect_subpixel_fiducial_coordinates` |
| Rejection / recovery | `nan_low_scoring_fiducial_matches`, `eval_matches`, `nan_offset_fiducial_proxies` |
| Principal point | `compute_principal_point(s)`, `compute_mean_midside_corner_principal_point`, `compute_principal_point_from_proxies` |
| QC metrics | `compute_opposing_fiducial_distances`, `compute_opposing_fiducial_intersection_angle`, `compute_angle_diff`, `compute_coordinate_rmse`, `compute_coordinate_distance_diff_rmse` |
