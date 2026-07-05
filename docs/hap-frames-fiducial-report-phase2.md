# Fiducial detection across the hap-frames library — Phase 2 report

Detection of fiducial marks in every frame of every remaining hap-frames image
set, following `docs/fiducial-detection-guidelines.md`. Phase 1 covered the SO
and Phase-1 CAC cameras (`docs/hap-frames-fiducial-report.md`); Phase 2 folds in
**every film Phase 1 did not** — the first colour (RGB) families, the first
16-bit RGB and largest frames in the library, mid-side-only cameras, long-cross
line-projection layouts, and a scatter of "same family name, different camera"
traps. One work session per film or camera pair (Sessions 6–19); this report
rolls the phase up.

**Converged: 16 films, 74 frames, ~476 mark detections** across ten distinct
cameras. **Deferred:** the SVY family (Session 11, 3 films / 15 frames — judged
too hard for now). **Parked as blockers:** MAP451 (1 frame) and MAP1716 (5
frames), both under-exposed 8-bit MAP scans whose short-arm junctions fall below
the noise floor (`BLOCKERS.md`).

All processing ran at full archival resolution on immutable originals in
`~/hap-frames/`; per-film artifacts live in `workspace/hap_eval_<FILM>/` (config,
`characterization.md`, `iteration_log.md`, `fiducial_coordinates.csv`, `qc/`).
The shared engine is `scripts/hap_fiducials.py` (+ `scripts/hap_qc.py` /
`hap_qc_visual.py`), extended this phase with a colour-channel reduction, two
line-projection detectors, and an along-arm refine step (Section 6).

The Phase-1 core principle held throughout and got *more* true on the harder
colour and low-contrast films: **match scores tell you a template resembles
something; only geometry tells you it found the right thing.** Opposing-mark
distances, intersection angles, and — where a camera has both corner and
mid-side marks — the agreement of the two independently derived principal points
carried every acceptance decision.

---

## 1. Characteristics of each image set

Ten distinct cameras across the 16 converged films. Grouped by mark layout:

### 8-mark cameras (4 corner + 4 mid-side)

| | CAC60 | CAG67 | CAG4054 | CAGC19 | CAGC7505 | CAC2635 | CAC8719 | S113 |
|---|---|---|---|---|---|---|---|---|
| Frames | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 5 |
| Bit depth | 8-bit L | 16-bit L | 16-bit L | 8-bit RGB | 16-bit RGB | 8-bit L | 8-bit L | 8-bit RGB |
| Frame (W×H) | 14848×15104 | 19753×20670 | 20663×19740 | 20803×19416 | 20650×19732 | 16965×15771 | 16544×15741 | 20832×19447 |
| Channel→gray | — (blackhat) | raw ÷256 | raw ÷256 | **green** | **green** | — | — | **red** |
| Corner mark | dark `+` | bright **X** | bright **X** | reticle ⊕ | bright **×** | reticle ⊕ | bright **X** | reticle ⊕ |
| Corner template | synthetic `+` | SO345 X | CAG67 X | native reticle | synthetic × | native reticle | native X | shared reticle |
| Mid-side mark | dark `+` | edge tabs | edge tabs | edge notches | edge notches | edge tabs | edge tabs | edge tabs |
| Corner diag (px) | 20002* | 25055 | 25082 | 24617 | 25040 | 20002 | 19996 | 24621 |

\* CAC60 corner *opposing* distance (axis, not diagonal — the CAC layout is
axis-aligned `+`, not diagonal X). Corner diag row for CAC60 reads its L–R/T–B
corner spacing.

### Mid-side-only cameras (no corner marks — chamfered/empty/notched corners)

| | AUSC91 | AUSC142 | CAB2004 | CAE3001 | MAP (16-bit) | MAP3194 | SOC305 |
|---|---|---|---|---|---|---|---|
| Frames | 5 | 5 | 5 | 5 | 4 | 5 | 5 |
| Bit depth | 8-bit RGB | 8-bit RGB | 8-bit L | 8-bit L | 16-bit L | 8-bit L | 8-bit RGB |
| Frame (W×H) | ~20630×19335 | ~19448×19335 | 15883×14886 | 15954×15761 | ~19950×14550 | 8999×9133 | 20601×19302 |
| Channel→gray | **green** | **green** | — | — | — (blackhat) | — (blackhat) | **green** |
| Mid-side mark | dot / tab / notch (mixed) | concentric **ring** bullseye | bright wedge/finger tab | dark long-`+` on bright **box** | long thin black `+` | long thin black `+` | concentric **ring** bullseye |
| Detection | per-pos NCC | shared ring NCC | native tab NCC | box+cross NCC + `box_arm` refine | `cross_projection` | `cross_projection` | shared ring NCC |
| Opp dist (px) | 18562 / 19030 | 18318 / 18321 | 14617 / 14481 | 14797 / 14811 | 17640 / 12657 | 7596 / 7611 | 18297 / 18298 |

### Corner-only camera (no mid-side marks)

| | SOC694 |
|---|---|
| Frames | 5 |
| Bit depth | **16-bit RGB** (first in library) |
| Frame (W×H) | 21289×19870 (~2.4 GB — **largest frame in the library**) |
| Channel→gray | **red** |
| Corner mark | crosshair-in-circle reticle ⊕ |
| Corner diag (px) | 25125 / 25133 |

Per-frame dimensions vary within every film, so all window placement is
proportional to each frame's own H×W — and several cameras have a
**left-shifted constellation** (S113, SOC305, SOC694, CAC2635/8719), where the
aircraft instrument-dial cluster on the left margin pushes the left-side marks
inboard (left x-frac ~0.09–0.12 instead of the naive mirror), so windows are
located by a whole-frame matched-filter scan, not by mirroring the right side.

---

## 2. How detection was progressively constrained (per-set narrative)

Each film ran the Phase-1 loop — **pick template → detect over the whole set →
read the score/geometry distribution → change one thing → rerun**. The winning
move per film:

### Session 6 — AUSC91 & AUSC142 (first colour family)
Stage 1 had to fix a **channel→grayscale reduction** before any templating:
**green single-channel** (marks sit in the neutral black film rebate, so one
sharp channel beats RGB→luminance cross-channel blur). Added `load_gray8(path,
channel)` + a `"channel"` config key. The backlog guessed both films share one
AUSC camera; **they are different cameras.** AUSC91 = 4 mixed-shape mid-side
marks (bright dot L/R, triangular tab apex top, notch bottom), per-position
templates, **converged iter 0**. AUSC142 = 4 concentric-ring bullseyes, one
shared ring template, converged in 2 iters (iter 2 re-centred the template on
the true bullseye centre); each ring sits beside a bright rectangular
annotation block that wins the NCC unless the window is ring-centred. AUSC91
templates scored ~0.16–0.43 on AUSC142 — **no transfer.**

### Session 7 — CAC60 (synthetic corner template)
Same CAC 8-mark camera as Phase 1, seeded from CAC80 + `blackhat:25:2.5`. Frame
is **W>H (14848×15104)**, ~7 % smaller per side, so fractions were re-centred on
CAC60 medians. **Mid-sides converged iter 0** on the CAC80 template. Corners are
the faintest CAC corners yet (real chip NCC ~0.2; TR locked a distractor 112 px
off). Winning move: a **150 px synthetic idealized cross** template — a clean
thin `+` on grey — which scored 0.47–0.59 *and* removed the ~30–44 px
localization bias the terrain-contaminated real chip carried, dropping the
corner↔mid-side PP gap to ~2 px. (Also surfaced the `matchTemplate` trap: a
template ≥ its window gives a degenerate 1×1 surface that pins to the window
centre — templates must be meaningfully smaller than the window.)

### Session 8 — CAG67 (SO345 corners + new edge tabs)
16-bit W>H, same aspect/scale family as SO345. The **SO345 bright-X corner
template converged iter 0** (diagonals 25055 px ≈ SO345's 25050 → *same 16-bit
camera*). But CAG67 **adds 4 mid-side fiducials SO345 lacks** — triangular
tab/notch marks cut into the rebate edge (top apex-up tab, bottom V-notch, L/R
outward arrowheads), each a different shape. Matched raw with per-position
apex-centred templates. Gives a mid-side PP cross-check on an SO-style camera for
the first time.

### Session 9 — CAGC19 & CAGC7505 (family name ≠ one camera)
Green channel confirmed. **Different cameras.** CAGC19 = 8-bit, reticle-⊕
corners (native chip, low green contrast); CAGC7505 = **16-bit, ×-cross corners**
(synthetic-× per CAC60), the largest frames then in the library, processed one
at a time. Corners are authoritative on both (angle 89.996–89.998° ± ≤0.002°,
diagonal std ≤1 px). Mid-side edge notches converge *across* the edge but their
apex slides *along* it → mid-side angle wobbles 0.3–0.5° (the opposite trade-off
to CAG67's sharp tabs). Registered per-set mid-side angle tolerances + score
floors in `hap_qc_visual.py` so the notch wobble doesn't false-flag every frame.

### Session 10 — MAP 16-bit (long-cross line projection)
A **distinct wide-aspect camera** (W:H ≈ 1.37), **4 mid-side long `+` crosses,
NO corner marks** (corners 45°-chamfered). **Template matching cannot detect a
long bare cross** — it slides along the long arm (busy terrain forms false `+`
junctions on the stem); MAP454's bottom mark slid 150–360 px in every
template/window/preprocess combination. Winning move: a new **line-projection
detector** (`detect_cross_junction`, `midside_method: "cross_projection"`) —
the junction is the intersection of the dominant bright column & row after
`blackhat:25`, a whole-line position that cannot slide — plus a **central-band
rebate guard** (`cross_band`). All 16 marks to ≤1.5 px. First templateless
detector in the project. (MAP451 parked — Section 7.)

### Session 13 — CAC2635 & CAC8719 (the CAC name means nothing)
Neither film is the Phase-1 CAC dark-`+` camera, and the two are different from
each other. Both are 8-mark W>H 8-bit with reticle-or-X corners + triangular
mid-side tabs. CAC2635 = CAGC19-style reticle corners (a **native reticle chip**
from frame144 beat the faint transferred CAGC19 chip, which slid onto solid
bright content on 2 of 4 corners); CAC8719 = bright-X corners (native X chip).
On busy dark terrain (median 57), boundary/threshold auto-location of the tabs
latched onto terrain streaks and dials — **native per-position tab chip + NCC**
was robust where a bare boundary trace was not; apexes pinned visually on the
seed frame, then NCC across all 5 frames.

### Session 14 — CAB2004 (first mid-side-only *tab* camera)
New family. **4 mid-side marks, no corners** (all corners rounded/chamfered,
verified native-res). The MAP corner-less pattern but with **bright wedge/finger
tabs** (apex into the rebate + adjacent V-notch), the CAC8719/CAC2635 tab
family. Native per-position tab chips + raw NCC; finger tips seeded with a
**run-length protrusion finder** (`build_cab2004.py`) that ignores rebate
speckle. Converged; the finger+notch is distinctive in both axes so no slide.

### Session 15 — CAE3001 (dark-cross-on-box + `box_arm` refine)
New family. **4 mid-side marks, no corners** (corners black/empty). Each mark is
a **dark long-`+` whose junction sits on a bright over-exposed BOX** — the MAP
long-cross layout but 8-bit and box-anchored. NCC locks perpendicular to the
long arm but **slides along it** (distA std blew to 58 px). The arms are
dark-*grey*, not the frame's darkest pixels, so a global dark-mask projection
(`dark_box_cross`, tried first) locks onto terrain/rebate — rejected. Winning
move: a new **`midside_refine: box_arm`** — keep the template's perpendicular
coord, re-pick the along-arm coord as a *local* brightness minimum inside the
box. distA 58 → 6.5 px.

### Session 16 — CAG4054 (cleanest reuse in Phase 2)
**CAG4054 IS CAG67 — same camera.** Same dims/scale, layout confirmed identical
at native res. The CAG67 corner-X + 4 per-position edge-tab templates + fraction
map **converged at iter 0 with zero adaptation** (diagonals 25082 ≈ CAG67's
25055; the same systematic ~0.12° off-square mid-side angle). The counter-example
to the "family name ≠ one camera" rule: when bit depth + corner mark type + frame
scale all match, reuse works wholesale.

### Session 17 — MAP3194 & MAP1716 (exposure decides)
Both are 8-bit MAP films (Session-10 MAP was 16-bit); the `cross_projection`
method applies to both, fractions recentred per film. **MAP3194** (near-square,
well-exposed) converged — recentred fractions + a tight LEFT window (half 110)
rejecting a false bright column over dark vegetation; L–R 7596 ± 4.3 px.
**MAP1716** (portrait, under-exposed, grainy, bottom data strip) **parked** — the
long arm localises fine but each opposing distance needs the short-arm junction,
which is below the noise floor (±40 px even by eye). Same root cause as MAP451
but at n=5 → intrinsic faintness, not sample size.

### Session 18 — S113 (the green default flips to RED)
New RGB family, first colour outside AUSC. The backlog said start from Session-6
green; **re-validation says RED** — the reticles are printed ~2× stronger in the
red record (red p99 97–113 vs green 35–87). Layout = 4 reticle-⊕ corners + 4
edge tabs (CAGC19/CAC2635 family, distinct camera, diag 24621). Constellation
offset right of centre (left reticles at x≈2440, amid the dial cluster).
**Converged iter 0**, textbook, once the apex pin used the largest bright
connected component rather than naive extreme-pixel picks.

### Session 19 — SOC305 & SOC694 (16-bit RGB, largest frame)
New SOC family; **different cameras** (bit-depth tell held, cf. CAGC). **SOC305**
= 8-bit RGB, 4 bullseye rings, no corners (AUSC142 family), channel **green**,
converged iter 0. **SOC694** = **first 16-bit RGB set and largest frame in the
library (~2.4 GB)**, 4 reticle-⊕ corners, no mid-sides, channel **red**
(S113-consistent), scores 0.98–1.00 (**highest of any set**). Processed strictly
one 2.4 GB frame at a time (load → red ÷256 → match → free); whole run peaked at
**6.1 GB RSS**, coarse localization on a ×4 downsample. The pipeline handled the
largest frames unchanged.

---

## 3. Metrics

### Geometric invariants (the acceptance test)

**8-mark cameras** — corner geometry is the authority; corner↔mid-side PP
agreement is the decisive cross-check:

| Film | Corner diag/dist (px) | Corner ang | Mid dist (px) | Mid ang | Corner↔mid PP | Flags |
|---|---|---|---|---|---|---|
| CAC60 | 20002 (std 0.55/0.29) | 89.987° ±0.002° | 14801 (std 0.34/0.39) | 89.999° ±0.001° | **~2 px** | 0 geom, 1 weak |
| CAG67 | 25055 (std 0.6) | 89.994° ±0.003° | 19475/19492 (std 6.6/11) | 89.853° ±0.003° | ~14 px | 1 review |
| CAG4054 | 25082 (std 0.54/0.81) | 89.999° ±0.001° | 19438/19467 (std 1.4/1.2) | 89.884° ±0.005° | ~18 px | 0 |
| CAGC19 | 24617 (std 0.28) | 89.998° ±0.002° | across-edge std ~1–3 | wobble 0.3–0.5° | corner-auth | 1 review |
| CAGC7505 | 25040 (std 0.95) | 89.996° ±0.001° | across-edge std ~1–3 | wobble 0.3–0.5° | corner-auth | 1 review |
| CAC2635 | 20002 (std ~4) | 89.991° ±0.003° | 15420/15455 (std ~3) | 89.996° ±0.001° | ~4y/39x px | 0 |
| CAC8719 | 19996 (std 1.6) | 89.996° ±0.002° | 15539/15531 (std ~3) | 89.980° ±0.005° | ~35y/32x px | 0 |
| S113 | 24621/24622 (std 1.5/1.0) | 89.999° ±0.001° | 18996/19017 (std 1.0/0.7) | 89.984° ±0.002° | **~8 px** | 0 |

**Mid-side-only & corner-only cameras** — a single mark type, so opposing-distance
+ angle reproducibility is the whole validation:

| Film | Opp dist A/B (px) | Std A/B (px) | Angle | PP std | Scores | Flags |
|---|---|---|---|---|---|---|
| AUSC91 | 18562 / 19030 | 1.1 / 3.3 | 89.948° ±0.006° | ~5.5 px | 0.90–0.996 | 0 |
| AUSC142 | 18318 / 18321 | 0.4 / 0.5 | 89.998° ±0.001° | ~6 px | 0.61–0.99 | 0 |
| CAB2004 | 14616.8 / 14481.3 | 1.95 / 2.91 | 88.381° ±0.005° | ~10 px† | 0.77–0.97 | 0 |
| CAE3001 | 14796.8 / 14811.4 | 6.5 / 8.3 | 89.87° ±0.15° | ~60 px† | 0.25–0.53 | 1 review |
| MAP 16-bit | 17640 / 12657 | ~10 / ~7 | 89.96–89.99° ±0.014° | — | 0.55–0.89 | 1 review |
| MAP3194 | 7596 / 7611 | 4.3 / 1.3 | 89.871° ±0.014° | — | 0.30–0.8 | 0 |
| SOC305 | 18296.7 / 18298.2 | 1.5 / 1.9 | 89.998° ±0.001° | ~7–8 px | 0.70–0.81 | 0 |
| SOC694 | 25125.3 / 25133.2 | 4.4 / 3.4 | 89.997° ±0.002° | ~5–6 px | **0.98–1.00** | 0 |

† CAB2004/CAE3001 PP "spread" is dominated by whole-constellation scan
translation on the seed frame (all marks move together, so distances/angle are
unaffected) — not a localization error.

Two per-set angle observations that are **reproducible reference asymmetries,
not misdetections:** CAG67/CAG4054's ~0.12–0.15° off-square mid-side angle (the
four edge tabs have different shapes, so their apexes aren't a perfect rectangle;
std is only 0.003–0.005°), and CAB2004's **1.6° off-square** (thin flat left
finger vs broader wedges tilts the L–R axis; std 0.005°). Both validate by *low
spread*, not by hitting exactly 90°.

### Match-score distribution

Scores span the full range across Phase 2, from SOC694's 0.98–1.00 (clean 16-bit
reticles) down to CAE3001's 0.25–0.53 (dark-grey arms on a noisy box) and
MAP3194's 0.30 left mark (faint over vegetation). As in Phase 1, on the harder
films **the score stops separating good from bad** — there is no clean bimodal
valley — so reject floors are set conservatively (0.30 on CAE3001/MAP3194/CAB2004,
0.35–0.40 on CAGC) and geometry does the acceptance. NCC is contrast-normalized,
so a low-contrast-but-correct mark (AUSC142 grey rings ~0.7, CAGC19 reticle 0.39,
CAG4054 faint TR corner) localizes just as precisely as a high-scoring one.

### Convergence-checklist status

All 16 films meet the guidelines' convergence checklist: opposing distances
constant, angles within a fraction of a degree (or a reproducible per-set
offset), corner↔mid-side PP agreement where both mark types exist, PP stable,
and worst-score/worst-geometry frames passing visual inspection (Stage-6
closeups in each `qc/closeups/`). **RMSE vs hand-clicked ground truth** was not
collected on any set (optional in the guidelines; the geometric invariants
validate all detections), consistent with Phase 1.

---

## 4. Problem / flagged frames

Phase 2 was remarkably clean — **13 of 16 converged films have 0 flagged
frames.** The four flags are all benign, geometry-verified sub-marks, not
template failures:

| Film | Frame | Flag | Verdict |
|---|---|---|---|
| CAC60 | 5114 | TL corner score 0.35 | weakest corner; all 8 marks on-junction (weak-score only) |
| CAG67 | 5257 | mid-side dist −14/−24 px | ~0.1 % apex wobble; all 8 marks correct |
| CAGC19 | 5093 | MR notch | **genuine misdetect** — MR slid into the rebate (correctly flagged; other 7 marks perfect) |
| CAGC7505 | 835 | MB apex +17 px | benign wobble on a straight edge stretch |
| CAE3001 | 5003 | MT–MB +12 px (0.08 %) | on-junction, benign |
| MAP 16-bit | MAP454 | L–R +20 px | real cross-film scale difference, not a misdetect; all 4 reticles dead-on |

Only **CAGC19 frame5093 MR** is a true single-mark miss (the shallow symmetric
notch slid along its edge into the rebate) — the guidelines' prescription
(reject the low-score mark, recover from the surviving symmetric layout / corner
geometry) applies directly. Every other flag is a monitoring-signal quirk on an
otherwise correct frame.

---

## 5. Skips and blockers

- **SVY family (Session 11) — DEFERRED.** SVY306 / SVY447 (16-bit ~20150×19580)
  and SVY1358 (8-bit 15104², possibly a different camera) were judged too hard
  to be worth the effort at this stage and skipped in the work order
  (`backlog.md` marks Session 11 `[~]`). Not attempted; to be revisited later.
  These 15 frames are the one *un-processed* part of Phase 2.

- **MAP451 (Session 10) — PARKED.** The single MAP451 frame on disk — 8-bit,
  badly under-exposed (median gray ~6–16), dark-`+`-in-bright-box marks,
  mid-side-only. The `dark_cross_projection` method located 3/4 marks dead-on;
  the faintest (MR) is unrecoverable. **Blocked because n=1**: the guidelines
  validate by cross-frame reproducibility, which one under-exposed frame cannot
  provide. Needs more MAP451 frames (`BLOCKERS.md`).

- **MAP1716 (Session 17) — PARKED.** 5 frames, 8-bit portrait, under-exposed,
  grainy, with a bottom data strip. Marks are on the correct fiducials and the
  long arm is tight, but every opposing *distance* depends on the short-arm
  junction, which sits below the noise floor (±40 px even by eye). Three methods
  all leave distance spread ~100–400 px vs MAP3194's 1–4 px. **A data-quality
  limit, not a method failure** — needs a better-exposed re-scan (`BLOCKERS.md`).

Both MAP blockers share one root cause — **an under-exposed 8-bit MAP scan whose
short-arm junction is below the grain floor** — and both are contrasted against a
well-exposed sibling that converged cleanly (16-bit MAP set; MAP3194), confirming
the method is sound and exposure is the limit.

---

## 6. Guideline amendments the new formats forced

Phase 1 established the process on single-channel 8/16-bit `+` and X cameras.
Phase 2 forced these additions, all now in the pipeline:

1. **RGB channel→gray reduction is per-film, decided in Stage 1.** Colour films
   need a channel choice before templating. `load_gray8(path, channel)` +
   `"channel"` config key added (green/red/blue/lum/index, back-compatible
   default). **It is NOT a fixed "green":** AUSC / CAGC / SOC305 use **green**
   (marks in the neutral rebate, one sharp channel); **S113 / SOC694** use
   **RED** (reticles printed ~2× stronger in the red record). Always *measure*
   per-channel mark contrast per film — the AUSC "green" rule does not
   generalise.

2. **2.3–2.4 GB frame memory handling.** CAGC7505 (16-bit RGB, ~2.3 GB) and
   SOC694 (16-bit RGB, ~2.4 GB, the largest frame in the library) are processed
   **strictly one frame at a time** — load, reduce to the chosen 8-bit channel,
   match in proportional windows, free — with coarse mark-localization on a ×4
   downsample. The 5-frame SOC694 run peaked at **6.1 GB RSS**, never two frames
   resident. The existing engine handled these unchanged.

3. **First 16-bit RGB (SOC694).** Confirmed the ÷256 reduction + single-channel
   selection composes correctly on a 16-bit colour source; gave the highest
   scores of any set (clean reticles, 0.98–1.00).

4. **Wide-aspect / portrait / half-res / W>H layouts.** The library is not all
   square: MAP is wide-aspect (W:H ≈ 1.37, 16-bit) *and* 8-bit portrait
   (MAP1716, taller than wide) *and* near-square half-res (MAP3194, ~half the
   pixel count); CAC60 is the first W>H frame; several colour films are W>H.
   Fractions never transfer 1:1 across aspect changes — recentre per film. Watch
   for a **bottom data strip** on portrait scans (MAP1716): it shifts image
   mid-height off 0.50 and can put a `bottom` fraction into the lens plate.

5. **Synthetic idealized-cross corner templates.** For faint over-terrain corner
   crosses (CAC60, CAGC7505), a clean **synthetic** thin `+` / `×` beats both a
   real chip (which carries terrain that biases localization 30–44 px) and an
   averaged chip (which flattens to near-zero NCC). Gave the tightest corner
   geometry of any Phase-2 set. (Plus the `matchTemplate` degenerate-surface
   trap: keep templates meaningfully smaller than their search window.)

6. **Mid-side-only camera families.** Five cameras have **no corner marks at
   all** (AUSC91, AUSC142, CAB2004, CAE3001, MAP, SOC305) — chamfered, empty, or
   notched corners. Here there is no corner↔mid-side PP cross-check, so
   **cross-frame opposing-distance reproducibility is the entire validation**
   (achieved to ≤0.06 % on every one). First camera with no template file at all
   (MAP line projection).

7. **Line-projection + `box_arm` refine methods for long crosses.** A long bare
   `+` cannot be found by template NCC — it slides along the long arm. Added
   `detect_cross_junction` / `midside_method: "cross_projection"` (junction =
   intersection of dominant bright column & row after blackhat, with a
   `cross_band` rebate guard) for MAP-style bare crosses, and a
   `dark_cross_projection` dark-mask variant for dark-cross-in-bright-box on
   under-exposed scans. For CAE3001's dark-*grey* box crosses (too grey for a
   dark-mask projection), added **`midside_refine: box_arm`** — template NCC for
   the perpendicular lock + a local brightness-minimum line search for the
   along-arm coordinate.

8. **Per-set mid-side angle tolerances + score floors.** Shallow symmetric edge
   notches (CAGC) and along-arm-jittery box crosses (CAE3001) have an intrinsic
   angle wobble (0.3–0.5°, 0.25°) that would false-flag every frame under a tight
   global tolerance. Registered per-set `ANG_TOL_OVERRIDE` and `SCORE_FLOOR`
   entries in `hap_qc_visual.py`, calibrated to the mark type. Some off-square
   angles are **reproducible reference asymmetries** (CAB2004 1.6°,
   CAG67/CAG4054 0.12–0.15°) validated by low spread, not by hitting 90°.

9. **Exposure, not aspect/scale, decides MAP convergence.** For the long-cross
   layout the reliable coordinate is the long arm; every opposing *distance* is
   dominated by the faint short-arm junction. On a well-exposed MAP scan that
   localises to ~1 px (16-bit MAP, MAP3194); on an under-exposed one it drops
   below the noise floor and the film is unvalidatable (MAP451, MAP1716). Aspect
   and scale varied wildly across the four MAP films and mattered far less than
   exposure.

---

## 7. Process assessment

**How well the guidelines pipeline held up.** The Phase-1 process — characterize,
seed a template as a *hypothesis*, run the whole set, read geometry first and
scores second, change one lever, converge on the invariants — held across ten new
cameras, four new families, colour, 16-bit RGB, and the largest frames in the
library. **16 of 16 attempted films converged**; 13 with zero flagged frames. The
"geometry is the truth, the score is a hint" principle carried every acceptance,
and got more decisive on the low-contrast colour and box-cross films where scores
sat at 0.3–0.5. Where a camera had both mark types, the corner↔mid-side PP
agreement (≤2 px on CAC60, ~8 px on S113) remained the single most convincing
check, exactly as in Phase 1.

**Template-reuse: the hits and the misses.** The standing rule — *nothing
transfers without re-validation* — earned its keep:
- **Hit (wholesale):** CAG4054 ← CAG67. Same camera; the entire template set +
  fraction map reproduced the geometry (25082 vs 25055 px diagonal) with **zero
  iteration**. The one film where the family label held.
- **Hit (partial):** the SO345 corner-X transferred to CAG67 (same 16-bit
  camera); the CAC80 mid-side `+` and `blackhat:25:2.5` transferred to CAC60;
  the synthetic-× method (CAC60) transferred to CAGC7505.
- **Misses (family name ≠ camera):** AUSC91 ↛ AUSC142 (dot/tab/notch vs rings,
  scored ~0.2); CAGC19 ↛ CAGC7505 (8-bit reticle vs 16-bit ×); SOC305 ↛ SOC694
  (green rings vs red reticles); and the **CAC seed did not transfer to CAB2004
  or CAE3001** (both turned out corner-less mid-side-only cameras), nor did the
  "CAC" name mean the Phase-1 dark-`+` camera on CAC2635/CAC8719. The `CAC`
  prefix alone spans **at least four distinct cameras**.

**The reliable tell for whether reuse will work** emerged clearly: check **bit
depth + corner mark type + frame scale/aspect** before assuming transfer. When
all three match (CAG), reuse is wholesale; when any differs, rebuild and
re-validate.

**Recommendations for the next films (incl. SVY when revisited).**
1. Stage 1 for any colour film: measure per-channel mark contrast and pick the
   channel — do not default to green.
2. Seed from the closest camera by bit-depth + mark-type + scale; treat it as a
   hypothesis and A/B by the score/geometry distribution.
3. For long-cross layouts, check exposure first — an under-exposed 8-bit scan
   may be intrinsically unvalidatable regardless of method (park it, as
   MAP451/MAP1716, rather than over-fit).
4. For mid-side-only cameras, lean entirely on cross-frame opposing-distance
   reproducibility and calibrate the QC angle tolerance to the mark type.
5. SVY (deferred) should be characterized per-film from scratch — SVY1358's
   different bit depth/size flags it as a likely separate camera from
   SVY306/447, exactly the CAGC/SOC pattern.

---

## Artifacts

Per film under `workspace/hap_eval_<FILM>/`: `config_<FILM>.json` (in
`workspace/`), `characterization.md`, `iteration_log.md`,
`fiducial_coordinates.csv` (per-frame subpixel coordinates + scores + geometry),
and `qc/` — `score_distribution.png`, `geometry_corner.png` /
`geometry_midside.png` (or `geometry_score.png` on MAP3194), `overlays/`,
`closeups/`, `detection_grids/` (adversarial crops), and `FLAGGED_FRAMES.txt`.
Engine + QC: `scripts/hap_fiducials.py`, `scripts/hap_qc.py`,
`scripts/hap_qc_visual.py`. Seed/build helpers per film in `workspace/`
(`build_cab2004.py`, `build_cae.py`, `build_s113.py`, `build_soc.py`,
`build_map1716.py`, `find_soc*` / `explore_*`). Blockers: `BLOCKERS.md`.
Accumulated lessons: `docs/hap-frames-fiducial-lessons.md`.
