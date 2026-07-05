# Backlog — Fiducial detection across the hap-frames test library

## Phase 1 image sets (complete)

| Session | Set | Frames | Path | Notes |
|---|---|---|---|---|
| 1 | SO345 | 15 | `~/hap-frames/SO/SO345/` | Existing templates + a sample frame (SO345_frame028) already in `workspace/input_data/` — use as the Stage 2 seed |
| 2 | CAC88 | 14 | `~/hap-frames/CAC/CAC88/` | Small set; pilot for the CAC camera |
| 3 | CAC80 | 63 | `~/hap-frames/CAC/CAC80/` | May seed templates from CAC88 results, but re-validate per guidelines |
| 4 | CAC81 | 84 | `~/hap-frames/CAC/CAC81/` | Largest set; same seeding caveat |
| 5 | — | — | — | Final report across the four Phase-1 sets |

## Phase 2 image sets (all remaining films — to do)

Measured 2026-07-03 from one sample frame per film (some via header read, not
full decode). This phase folds in **every hap-frames film Phase 1 does not
cover**: the first new families (AUSC, CAG, CAGC, MAP, SVY) plus a smaller CAC
member (CAC60), then extra CAC/CAG/MAP films and four further new families
(CAB, CAE, S, SOC) — **~20 films, ~100 frames, across ~14 work sessions with a
single report at the end.** All are full-resolution GA scans; per-frame
dimensions vary within a film (numbers below are representative, not exact).

**New wrinkles vs Phase 1:** the AUSC / CAGC / S / SOC families are **RGB**
(Phase 1 was all single-channel) — Stage 1 must decide a channel→grayscale
reduction before templating; a **16-bit RGB** family appears (SOC694 — also the
single largest frame in the whole library at ~2.4 GB); several families are
16-bit like SO345 rather than 8-bit like CAC; and MAP spans **16-bit
wide-aspect, 8-bit portrait, and half-res near-square** formats. Plan for the
size: process frames one at a time or in small batches, downsample for coarse
window/mark localization where the pipeline allows.

| Session | Set(s) | Frames | Path(s) | Format | Notes |
|---|---|---|---|---|---|
| 6 | AUSC91, AUSC142 | 5 + 5 | `~/hap-frames/AUSC/` | RGB 24-bit, ~20630×19335, ~1.2 GB | First colour sets; pick + record the channel→gray reduction |
| 7 | CAC60 | 5 | `~/hap-frames/CAC/CAC60/` | 8-bit L, 15104×14848, ~214 MB | Same CAC camera family as Phase 1 but smaller frame; seed from CAC88 templates + `blackhat` preprocess, re-validate |
| 8 | CAG67 | 5 | `~/hap-frames/CAG/CAG67/` | 16-bit, 20670×19753, ~779 MB | Single film; 16-bit like SO345 — try the SO seed as iter 0 |
| 9 | CAGC19, CAGC7505 | 5 + 5 | `~/hap-frames/CAGC/` | RGB, up to 20803×19732 | Largest frames on disk (CAGC7505 ~2.3 GB ea); plan memory carefully |
| 10 | MAP449, MAP450, MAP451, MAP454 | 1 + 2 + 1 + 1 | `~/hap-frames/MAP/` | 16-bit, ~19959×14573 | Distinct wide aspect (much shorter than tall dim of others) → likely different camera format; only 5 frames total across 4 films |
| 11 | SVY306, SVY447, SVY1358 | 5 + 5 + 5 | `~/hap-frames/SVY/` | Mixed | **SKIPPED (deferred)** — too hard for now; revisit later. SVY306/447 16-bit ~20150×19580; SVY1358 8-bit 15104² may be a different camera |
| 13 | CAC2635, CAC8719 | 5 + 5 | `~/hap-frames/CAC/` | 8-bit L; 16978×15785 & 16550×15747; ~256 / ~249 MB | Known CAC family (Phase 1). Seed from the CAC88/CAC80 templates + `blackhat` preprocess, re-centre windows per-film, re-validate |
| 14 | CAB2004 | 5 | `~/hap-frames/CAB/CAB2004/` | 8-bit L, 15883×14886, ~226 MB | **New family CAB.** Single-channel like CAC — try the CAC dark-`+` seed as iter 0, but characterize the mark layout from scratch |
| 15 | CAE3001 | 5 | `~/hap-frames/CAE/CAE3001/` | 8-bit L, 15954×15761 (~square), ~240 MB | **New family CAE.** Single-channel; characterize layout from scratch (CAC seed is the natural iter-0 guess) |
| 16 | CAG4054 | 5 | `~/hap-frames/CAG/CAG4054/` | 16-bit L, 20663×19740, ~779 MB | Same CAG family as Session 8 (CAG67). Reuse the CAG67 templates once Session 8 is done; else fall back to the SO345 16-bit seed |
| 17 | MAP1716, MAP3194 | 5 + 5 | `~/hap-frames/MAP/` | 8-bit L; MAP1716 12236×14616 (**portrait**), MAP3194 8999×9133 (~square, **half-res**); ~171 / ~79 MB | MAP family but **8-bit** (the Session-10 MAP was 16-bit wide-aspect). MAP1716 is taller-than-wide; MAP3194 is near-square at ~half the pixels — characterize each separately, don't assume one MAP template covers all |
| 18 | S113 | 5 | `~/hap-frames/S/S113/` | RGB 8-bit, 20832×19447, ~1.2 GB | **New family S.** First colour set outside AUSC — start from the Session-6 green-channel→gray reduction, re-validate the channel choice |
| 19 | SOC305, SOC694 | 5 + 5 | `~/hap-frames/SOC/` | RGB; SOC305 8-bit 20601×19302 (~1.2 GB), **SOC694 16-bit 21289×19870 (~2.4 GB)** | **New family SOC.** SOC694 is the **first 16-bit RGB set and the largest frame in the whole library** — process strictly one frame at a time. Different bit depths suggest 305 and 694 may be different cameras; check before sharing templates |
| 20 | — | — | — | — | **Single Phase-2 report** (same structure as Session 5), across every set above |

---

# Phase 1 — original CAC + SO sets (complete)

- [x] Session 1
- [x] Session 2
- [x] Session 3
- [x] Session 4
- [x] Session 5 --- final report

# Phase 2 — all remaining families: AUSC, CAC60, CAG, CAGC, MAP, SVY + CAC/CAG/MAP extras + new CAB, CAE, S, SOC (to do)

## Session 6 — AUSC (AUSC91 + AUSC142, 5 + 5 frames)

- [x] Full pipeline. **First RGB family** — Stage 1 must fix the channel→gray
      reduction before any templating. Both films likely share one AUSC camera;
      characterize AUSC91 first, then confirm AUSC142 reuses its templates.
      DONE: channel→gray = **green single-channel** (marks in neutral rebate).
      **The two films are DIFFERENT cameras**, not one: AUSC91 = 4 mid-side
      dot/tab/notch marks (per-position templates, converged iter 0, scores
      0.90–0.996); AUSC142 = 4 mid-side concentric-**ring** bullseyes (one
      shared template, converged; AUSC91 templates scored ~0.2 — did not
      transfer). Both: angle ≈ 90° (89.948° / 89.998°), opposing distances
      std ≤ 3.3 / 0.5 px, 0 flagged frames. No corner marks on either.

## Session 7 — CAC60 (5 frames)

- [x] Full pipeline, seeded from the Phase-1 CAC templates + `blackhat:25:2.5`
      preprocess (verified as iter 0), then re-validated. Note the smaller
      15104×14848 frame vs the ~16060² Phase-1 CAC films and whether that shifts
      the mark windows.
      DONE: same CAC 8-mark camera; frame is **14848×15104, wider than tall
      (W>H)** and ~7 % smaller/side → windows re-centred on CAC60 medians.
      Mid-sides converged iter 0 on the CAC80 template (dist std 0.34/0.39 px,
      angle 89.999°, scores 0.75–0.81). Corners are the faintest CAC corners yet
      (NCC ~0.2 with the real chip); solved with a **150 px synthetic idealized
      cross** template → scores 0.47–0.59, corner dist std 0.55/0.29 px, angle
      89.987°, corner↔mid-side PP agree ~2 px. 0 geometry flags, 1 weak-score.

## Session 8 — CAG67 (5 frames)

- [x] Full pipeline. 16-bit single film — try the SO345 corner-X seed as iter 0;
      characterize whether CAG shares SO's bright-X-on-corner layout or the CAC
      dark-`+` layout.
      DONE: **CAG shares SO's bright-X corners** — SO345 `corner_xcross`
      template converged at iter 0 (scores 0.90–0.95, diagonals 25055 px ≈
      SO345's 25050 → *same 16-bit camera*, W>H ~19753×20670). But CAG67 **adds 4
      mid-side fiducials SO345 lacks**: triangular tab/notch marks cut into the
      film rebate edge (top apex-up tab, bottom V-notch, left/right outward
      arrowheads), matched raw with per-position apex-centred templates (scores
      0.89–1.00). Corner angle 89.994°, mid-side 89.853° (systematic tab-shape
      asymmetry), corner↔mid PP agree ~14 px. 1 frame flagged (5257, benign
      ~0.1 % mid-side distance wobble, all marks correct).

## Session 9 — CAGC (CAGC19 + CAGC7505, 5 + 5 frames)

- [x] Full pipeline. RGB (reuse the Session 6 channel→gray finding as a starting
      point, re-validate). **Largest frames in the library** — CAGC7505 ~2.3 GB
      each; process strictly one frame at a time and downsample for coarse
      localization. Check whether CAGC19 and CAGC7505 are the same camera.
      DONE: green channel confirmed. **They are DIFFERENT cameras.** Both are
      8-mark (4 corner + 4 mid-side edge notches) W>H films. CAGC19 = **8-bit**,
      corners are **crosshair-in-circle reticles** (real chip, scores 0.80–1.0,
      diagonals ~24617 px, low green contrast). CAGC7505 = **16-bit** (largest
      frames in library, processed one at a time), corners are bright **×
      crosses** (synthetic idealized-× template per the CAC60 finding, scores
      0.78–0.81, diagonals ~25040 px). Corner geometry authoritative on both
      (angle 89.996–89.998°±≤0.002°, diagonal std ≤1 px). Mid-side triangular
      notches converge *across* the edge (opposing-dist std ~1–3 px) but their
      apex slides *along* the edge → mid-side angle wobbles 0.3–0.5° (registered
      a per-set mid-side angle tolerance in hap_qc_visual). 1 REVIEW frame each:
      CAGC19 frame5093 (MR slid into the rebate, genuine misdetect), CAGC7505
      frame835 (MB apex +17 px, benign wobble).

## Session 10 — MAP (MAP449 + MAP450 + MAP451 + MAP454, 5 frames total)

- [x] Full pipeline. Confirmed **distinct wide aspect (W:H ≈ 1.37)** = a
      different camera format. **Layout: 4 mid-side long `+` crosses only, NO
      corner marks** (corners are 45° chamfered). Each cross has a long arm ⟂ its
      edge (reaching the rebate) + short arm ∥ edge; template matching **slides**
      along the long arm, so detection uses a new **line-projection** method
      (`cross_projection`, `detect_cross_junction`) with a central-band rebate
      guard. The four **16-bit** frames (MAP449, MAP450×2, MAP454) CONVERGED in
      `config_MAP.json`: L–R 17627–17652 px (range 0.14 %), T–B 12650–12664 px,
      angle 89.96–89.99°, all reticles dead-on (1 REVIEW = benign +20 px
      cross-film scale on MAP454). **MAP451 PARKED as a blocker** (see
      `BLOCKERS.md`): 8-bit, single under-exposed frame, dark-cross-in-bright-box
      marks, mid-side-only → no cross-frame reproducibility possible with n=1;
      needs more MAP451 frames. Added a `dark_cross_projection` method (located
      3/4 MAP451 marks) for when they arrive / for Session 17's 8-bit MAPs.

## Session 11 — SVY (SVY306 + SVY447 + SVY1358, 5 + 5 + 5 frames) — REVISITED

- [x] **SVY1358 CONVERGED** (2026-07-05). Confirmed a **different camera** from
      SVY306/447: an **8-mark reseau-`+`** film (4 corner + 4 mid-side thin DARK
      `+` crosses printed into the image), 8-bit 15104². Detector
      `scripts/build_svy1358.py`: black-hat + **synthetic-`+` NCC** (junction
      matched filter — robust to the rebate edge that defeats line-projection),
      windows **anchored to the local content boundary + fixed inset** (corner
      ~395 px, mid ~195 px), **two-stage** (bottom/left/right anchored; top row
      mirror-predicted across the L–R axis, since the top rebate is thin/absent
      on this tilted scan). Result: mid-side square L–R 13855.1±5.2, T–B
      13857.4±3.1, **angle 89.997°±0.002°**; corner diagonals 19057/19038±~5 px
      (4/5 frames); **mid-vs-corner PP agreement 0.80 px mean, 1.02 px max**.
      Frame 5133 corners rejected (dark `+` on black forest canopy — physical
      dropout); its 4 mid-sides carry the PP. See
      `workspace/hap_eval_SVY1358/characterization.md`.
- [~] **SVY306 + SVY447 CHARACTERIZED, PARTIAL detection** (2026-07-05). Both
      are the **same camera**: 16-bit, ~20150×19580, **4-mark MID-SIDE-ONLY**,
      **dark rebate tabs** (stepped keystone spikes protruding inward, apex
      toward centre — CAB2004 tab family but INVERTED polarity), **no corner
      marks** (frame-number handwriting only). Detector `scripts/build_svy306.py`
      (boundary-protrusion apex, run-length rule): **T–B axis reliable** (SVY306
      19533±56, SVY447 18043±38; SVY447 pp_x≈10075≈frame-centre → a consistent
      PP axis), **L–R unstable on ~2/5 frames** (flat/stepped left/right tab
      inner edge slides + near-edge canopy spoofs the boundary). **Not converged
      — parked at PARTIAL.** Next: per-position **native tab-chip NCC** (CAB2004
      method), seeded from SVY447 frame5027. See
      `workspace/hap_eval_SVY306/characterization.md`. Do NOT reuse the SVY1358
      `+`-cross template.

## Session 13 — CAC extras (CAC2635 + CAC8719, 5 + 5 frames)

- [x] Full pipeline. **The `CAC` name is misleading — neither film is the
      Phase-1 CAC dark-`+` camera, and the two films are DIFFERENT cameras from
      each other.** Both are 8-mark (4 corner + 4 mid-side triangular tabs) W>H
      8-bit films. The CAC80/CAC88 dark-`+` seed does **not** apply.
      DONE: **CAC2635** = the **CAGC19 layout** — 4 **crosshair-in-circle
      reticle** corners (native reticle chip, scores 0.74–1.0) + 4 mid-side tabs
      (native apex chips, 0.86–1.0). Diagonals 20002 px (±4, 0.06 %), corner
      angle 89.991°, mid-side angle 89.996°. 0 flags, 5/5 OK.
      **CAC8719** = **different corners: bright X-crosses** (CAGC7505/SO345 style;
      native X chip, 0.49–1.0; `bl` weak 0.61 — frame-number annotation overlaps
      its arms, mark still dead-on) + 4 mid-side tabs (native apex chips,
      0.72–1.0). Diagonals 19996 px (±1.6, 0.02 %), corner angle 89.996°,
      mid-side angle 89.980°. 0 flags, 5/5 OK. Busy dark terrain (median 57)
      defeats boundary auto-location of tabs → apexes pinned visually then NCC'd
      with native chips. Both films: corners are the geometric authority; left
      mid-side sits amid the instrument-dial cluster on both.

## Session 14 — CAB2004 (5 frames)

- [x] Full pipeline. **New family CAB.** 8-bit single-channel like CAC, so the
      CAC dark-`+` template is the natural iter-0 seed — but characterize the
      mark layout (corners vs mid-sides, `+`/X/dot) from scratch and don't assume
      it matches CAC. Frame 15883×14886 (W>H).
      DONE: the CAC dark-`+` seed does **not** apply. CAB2004 is a **4-mark,
      MID-SIDE-ONLY** camera — all 4 corners are **rounded/chamfered with no
      fiducial** (verified at native res on all four). Layout = the **MAP
      pattern** (chamfered corners, mid-side-only) but with **bright wedge/finger
      tabs** (apex outward into the rebate, + adjacent V-notch), same tab family
      as the CAC8719/CAC2635 mid-sides. Detected by **native per-position tab
      chips + NCC** (raw, window 360); tips seeded by a **run-length protrusion
      finder** (`build_cab2004.py`). CONVERGED, 0 flags, 5/5 OK: opposing dist
      A(L–R) 14616.8 ±1.95, B(T–B) 14481.3 ±2.91 px (≤0.02 %); mid-side angle
      **88.381° ±0.005°** (the ~1.6° off-square is a reproducible reference
      asymmetry — thin left finger vs broader wedges — not a misdetect). Mid-side
      distance is the sole authority (no corners). `pp_x` spread is just seed
      frame5133's ~+130 px scan-framing translation. See
      `workspace/hap_eval_CAB2004/characterization.md`.

## Session 15 — CAE3001 (5 frames)

- [x] Full pipeline. **New family CAE.** 8-bit single-channel, near-square
      15954×15761. Characterize the layout from scratch; try the CAC seed as
      iter 0 and record whether it transfers.
      DONE: the CAC dark-`+` seed does **not** transfer. CAE3001 is a **4-mark,
      MID-SIDE-ONLY** camera — all 4 corners are **black/empty** (no fiducial,
      verified at native res). Each mid-side is a **DARK long-`+` cross whose
      junction sits on a bright over-exposed BOX** (long arm ⟂ edge, short arm ∥
      edge): the **MAP long-cross layout** (Session 10) but 8-bit and box-anchored.
      The central image `+` is the principal-point mark, not a fiducial. Detected
      by per-position box+cross chips + raw **NCC** (`build_cae.py`, window 300)
      — but NCC **slides along the long arm** (distA std 58 px). Fixed with a new
      `midside_refine: box_arm` step (keep the template's perpendicular coord,
      re-pick the along-arm coord as the darkest line — a *local* brightness
      minimum inside the box — near the expected position). A `dark_box_cross`
      projection method was tried first and rejected (arms are dark-*grey*, not in
      the frame's darkest pixels → projection locks onto terrain/rebate).
      CONVERGED, 0 weak, 4 OK, 1 benign REVIEW (5003, MT–MB +12 px = 0.08 %):
      opposing dist A(L–R) 14796.8 ±6.5, B(T–B) 14811.4 ±8.3 px (≤0.06 %);
      mid-side angle **89.87° ±0.15°** (the ~0.25° wobble is along-arm reference
      jitter, not a misdetect — registered a per-set angle tol like CAGC).
      Mid-side distance is the sole authority (no corners). See
      `workspace/hap_eval_CAE3001/characterization.md`.

## Session 16 — CAG4054 (5 frames)

- [x] Full pipeline. Same CAG family as Session 8 (CAG67), 16-bit. Reuse the
      CAG67 templates as iter 0 once Session 8 is complete; otherwise fall back
      to the SO345 corner-X 16-bit seed. Confirm CAG4054 shares CAG67's layout.
      DONE: **CAG4054 IS CAG67 — same camera, textbook template reuse.** Same
      dims/scale (20663×19740, W>H, 16-bit). Layout confirmed identical at native
      res: 4 bright-X corners + 4 mid-side edge tabs (top apex-up tab, bottom
      V-notch, L/R outward arrowheads). The CAG67 templates + fractions
      **converged at iter 0 with zero adaptation**: corner diagonals 25082 px
      (std ≤0.8, ≈ CAG67's 25055 → same camera), corner angle 89.999°±0.001°,
      mid-side dist 19438/19467 px (std ≤1.4), mid-side angle 89.884°±0.005° (the
      same systematic ~0.12° tab asymmetry CAG67 had, 89.853°), corner↔mid PP
      agree ~18 px, PP std ~1 px. Scores: corners 0.81–0.92, mid-sides 0.86–0.95.
      0 flags, 5/5 OK. Corner contrast varies (TL bright, TR faint) but NCC
      handles it. See `workspace/hap_eval_CAG4054/iteration_log.md`.

## Session 17 — MAP extras (MAP1716 + MAP3194, 5 + 5 frames)

- [x] Full pipeline. MAP family but **8-bit** (the Session-10 MAP was 16-bit
      wide-aspect). MAP1716 is 12236×14616 — **portrait** (taller than wide),
      unusual for the library; MAP3194 is 8999×9133, near-square at ~half the
      pixel count. Characterize each separately; do not assume the Session-10 MAP
      template (or one MAP template) covers these. Only 5 frames each, so lean on
      visual spot-checks.
      DONE: **both are the MAP family** — 4 mid-side long thin BLACK `+` crosses
      (long arm ⟂ edge reaching rebate, short arm ∥ edge) + a central `+` PP mark
      (not a fiducial), **NO corner marks** (chamfered/plain, verified). The
      Session-10 `cross_projection` (line-projection after `blackhat:25`) method
      applies to both; fractions had to be recentred per film (Session-10 values
      mis-centred).
      **MAP3194 CONVERGED** (`config_MAP3194.json`): recentred fractions + a tight
      per-label LEFT window (half 110) to reject a false bright column over the
      dark vegetated left side. Opposing distances **L–R 7596 ± 4.3 px** (0.13 %),
      **T–B 7611 ± 1.3 px**, angle **89.871° ± 0.014°** (~0.13° off-square,
      systematic like Session-10 MAP). Left mark score 0.30 (intrinsically faint
      over vegetation; geometry authoritative). 0 outlier frames, 5/5 marks
      on-junction in closeups.
      **MAP1716 PARKED as a blocker** (see `BLOCKERS.md`): 8-bit **portrait**,
      **under-exposed** (median 16–41), grainy, with a bottom **data strip** (so
      image mid-height ≈ 0.44 of the TIFF). Long arms detectable (top_x std
      16 px) but each opposing distance depends on the **short-arm junction
      coordinate**, which sits below the grain/under-exposure noise floor over
      terrain — **±40 px even by eye**. Three methods (cross_projection;
      offset-band dark-mask; directional line-SE blackhat) all leave
      opposing-distance spread ~100–400 px (best distA std 104, distB std 33) vs
      MAP3194's 1–4 px. Same root cause as the MAP451 blocker but at n=5, so it's
      intrinsic mark faintness, not sample size. Best-effort coords + closeups
      recorded (`workspace/build_map1716.py`).

## Session 18 — S113 (5 frames)

- [x] Full pipeline. **New family S.** RGB 8-bit, 20832×19447 (~1.2 GB) — first
      colour set outside AUSC. Start from the Session-6 green-channel→gray
      reduction and re-validate the channel choice before templating; then
      characterize the mark layout.
      DONE: **channel→gray = RED, not green** — re-validation shows the reticles
      are printed strongest in the red record (~2× green contrast on all 4
      corners; tabs similar). Green (Session-6 default) is wrong for S113.
      Layout = **8 marks: 4 corner crosshair-in-circle RETICLES + 4 mid-side
      triangular EDGE TABS** (the CAGC19/CAC2635 family, but a distinct camera —
      diagonal 24621 px). Constellation offset right of frame centre
      (PP ≈ (0.499, 0.534)); left tab sits amid the instrument-dial cluster.
      Shared reticle chip + 4 per-position tab chips (RED, raw NCC), windows
      corner 380 / mid-side 320. **CONVERGED at iter 0, 0 flags, 5/5 OK:**
      corner diagonals 24621/24622 px (std ≤1.5), corner angle 89.999°±0.001°,
      mid-side dist 18996/19017 px (std ≤1.0), mid-side angle 89.984°±0.002°,
      corner↔mid-side PP agree ~8 px, scores 0.94–1.00 corners / 0.87–1.00
      mid-sides. See `workspace/hap_eval_S113/characterization.md` +
      `iteration_log.md`.

## Session 19 — SOC (SOC305 + SOC694, 5 + 5 frames)

- [x] Full pipeline. **New family SOC.** RGB. **SOC694 is the first 16-bit RGB
      set and the largest frame in the whole library (~2.4 GB each,
      21289×19870)** — process strictly one frame at a time and downsample for
      coarse localization. SOC305 is 8-bit RGB (~1.2 GB, 20601×19302); the
      differing bit depth suggests 305 and 694 may be different cameras — check
      before sharing a template. Reuse the Session-6 channel→gray finding as a
      starting point, re-validate.

  **DONE (Session 19):** SOC305 and SOC694 are **DIFFERENT cameras** (the
  bit-depth tell held, cf. CAGC Session 9). Both **CONVERGED at iter 0, 0 flags,
  5/5 OK**; configs `workspace/config_SOC305.json` / `config_SOC694.json`,
  outputs in `workspace/hap_eval_SOC305/` and `workspace/hap_eval_SOC694/`
  (`characterization.md` + `iteration_log.md` in each).
  - **SOC305** (8-bit RGB, ~19302×20601): **4 mid-side concentric-ring BULLSEYE
    targets, NO corner marks** (AUSC142 layout family). Channel **GREEN** (rings
    high-contrast on black rebate; green sharp). Constellation shifted inboard on
    the left (left ring x-frac 0.088, instrument-dial + sprocket margin). Shared
    ring template, raw NCC. Scores 0.70–0.81 (unimodal). Opposing dist A (L–R)
    18296.7 ± 1.5 px, B (T–B) 18298.2 ± 1.9 px, angle 89.998° ± 0.001°, PP std
    ~7–8 px. Mid-side distance is the sole geometric authority.
  - **SOC694** (16-bit RGB, ~19891×21309, ~2.4 GB): **4 corner crosshair-in-circle
    RETICLES, NO mid-side fiducials** (film-edge notches are not marks; left
    margin = altimeter/clock dials + ASO logo). Channel **RED** (reticles
    strongest in red, p99 R/G/B 64/48/35, S113-consistent). Constellation shifted
    inboard on the left (left reticles x-frac ~0.117). Shared reticle template
    (synthetic-aligned centre), raw NCC. Scores 0.98–1.00 (**highest of any
    set**). Opposing diag A (TL–BR) 25125.3 ± 4.4 px, B (TR–BL) 25133.2 ± 3.4 px,
    angle 89.997° ± 0.002°, PP std ~5–6 px.
  - **Memory:** SOC694 processed strictly one 2.4 GB frame at a time, freed
    between frames; whole run peaked at **6.1 GB RSS**. Coarse mark-localization
    on a ×4 downsample.

## Session 20 — Phase 2 report (single report, all sets)

- [x] Write `docs/hap-frames-fiducial-report-phase2.md` (same structure as
      Session 5: per-set characteristics, iteration narrative, metrics tables +
      QC plots, problem frames, process assessment) across **every set in this
      phase** — AUSC, CAC60, CAG67, CAGC, MAP (Sessions 6–10), plus the
      CAC/CAG/MAP extras and the new CAB/CAE/S/SOC families (Sessions 13–19).
      Note the SVY skip (Session 11). Record all guideline amendments the new
      formats forced: RGB channel→gray reduction, 2.3–2.4 GB frame memory
      handling, 16-bit RGB, wide-aspect / portrait / half-res MAP layouts, and
      the CAB/CAE/S/SOC camera characterizations. Commit + push to Gitea.
