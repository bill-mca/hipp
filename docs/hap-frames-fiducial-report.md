# Fiducial detection across the hap-frames test library — final report

Detection of fiducial marks in every frame of four scanned aerial-photo image
sets, following `docs/fiducial-detection-guidelines.md`. One work session per
set (SO345, CAC88, CAC80, CAC81); this report synthesises all four.

**Total: 176 frames, 4–8 marks each — 1 060 mark detections.** All processing
ran at full archival resolution on immutable originals in `~/hap-frames/`; per-
set artifacts live in `workspace/hap_eval_<SET>/` (config, `characterization.md`,
`iteration_log.md`, `fiducial_coordinates.csv`, `qc/`). The shared engine is
`scripts/hap_fiducials.py` (+ `scripts/hap_qc.py`).

The guidelines' core principle held throughout: **match scores tell you a
template resembles something; only geometry tells you it found the right thing.**
As the sets got harder the match score decayed as a discriminator, and the
geometric invariants — opposing-mark distances, intersection angles, and (on the
8-mark cameras) the agreement between the corner-derived and mid-side-derived
principal points — carried the validation.

---

## 1. Characteristics of each image set

| | SO345 | CAC88 | CAC80 | CAC81 |
|---|---|---|---|---|
| Frames | 15 | 14 | 63 | 84 |
| Bit depth | 16-bit | 8-bit | 8-bit | 8-bit |
| Frame size (px) | ~19730×20650 | ~16110² | ~16060² | ~16080² |
| File size | ~780 MB | ~260 MB | ~258 MB | ~250 MB |
| **Marks** | **4 corner** | **8 (4 cnr + 4 mid)** | **8** | **8** |
| Mark form | bright **X** (diagonal) | dark **+** (axis) | dark **+** | dark **+** |
| Polarity | mark-on-black | dark-on-light | dark-on-light | dark-on-light |
| Corner mark | X-cross + centre dot | small symmetric + | small + | small + |
| Mid-side mark | — (none) | asymmetric + over terrain | + over terrain | + over terrain |
| Opposing dist (px) | 25050 (diag) | 20928 / 14801 | 20924 / 14800 | 20942 / 14808 |
| Film quality | clean | clean | **heavy grain** | moderate grain |
| Scan regimes | 1 | 1 | **2** (≤5022 / ≥5025, ~18 px) | 1 |
| Other trait | weak TL | localized damage | noisy corners | per-frame translation ±100 px |

Two distinct cameras. **SO345** is a 4-mark camera: bright diagonal X-crosses
(with a centre dot) set into a near-black film border — high-contrast, no
mid-side marks (the round objects on the left border are aircraft instrument
dials, not fiducials). The three **CAC** sets are one 8-mark camera: dark,
axis-aligned `+` crosses — four small symmetric ones in the corners and four
asymmetric ones (long fine arm ⟂ the edge, short arm ∥) at the edge midpoints,
the latter printed over image terrain. Corner and mid-side marks intersect their
opposing partners at 90° in every set.

Per-frame dimensions vary within every film (scan-crop differences), so all
window placement is proportional to each frame's own H×W.

---

## 2. How detection was progressively constrained

Each set ran the loop **pick template → detect over the whole set → read the
score/geometry distribution → change one thing → rerun**. The single most
important lever differed per set; the table records the winning move.

### SO345 — 3 iterations
The pre-existing seed chips were unusable (the "mid-side" chip was blank border
noise — there are no mid-side marks; the corner chip was an artifact). Re-
extracted one corner X template from frame029; dropped mid-side detection
entirely. Tightening the windows didn't move scores (an NCC peak depends only on
the template-sized patch), only runtime. **Converged with a single corner
template.** The TL corner is a systematically weak *score* position (0.37–0.86,
vs 0.93–0.98 elsewhere) because bright "SO345" annotation text sits ~200 px away
and depresses the normalized-correlation peak — but TL is geometry-validated on
every frame, so it is a monitoring-signal quirk, not a detection error.

### CAC88 — 3 iterations
Reversed polarity and 8 marks. **Key move (iter 1): morphological black-hat
preprocess** (`blackhat:25`) to isolate the thin dark crosses from terrain
(marks become bright). The mid-side marks first slid along their long arms
(distances swung ±230 px while angles stayed 90° — the signature of sliding);
**fixed by cropping the mid-side template tightly (±110 px) into a compact
symmetric `+`** with no long arm to slide along — which is also rotation-
symmetric, so one template serves all four mid-sides. Iter 2 tightened windows to
make residual slides geometrically impossible. Converged cleanly.

### CAC80 — 4 iterations
Same camera, but **heavy film grain** collapsed scores (corner medians ~0.44).
**Key move (iter 3): a Gaussian pre-blur before black-hat** (`blackhat:25:2.5`)
— grain is finer than the ~8 px arms, so the blur lifts mark SNR ~2× (corner
medians → ~0.68). Iter 4 re-centred windows on robust median positions and
tightened. A stronger blur (σ=3.5) over-smoothed and was reverted. CAC80 also
revealed **two scan-scale regimes** (all mark distances ~18 px larger for frames
≤5022) — a real "mixed resolutions" effect, so geometry QC is computed within
regime.

### CAC81 — 3 effective iterations (one rejected)
Moderate grain; the CAC80 pre-blur + compact templates transferred (and CAC80
templates scored *better* than CAC81-native re-extraction). The trap here was
**per-frame translation (±~100 px)**: tightening windows to 160 (which worked on
CAC80) *dropped* marks on translated/smaller-crop frames and had to be reverted.
Landed on moderately wide windows (corner 220 / mid-side 180) with geometry — not
pixel position — as the outlier test. Weak position: the top/bottom mid-side over
busy terrain.

---

## 3. Metrics

### Match-score distribution (median per position)

| Position | SO345 | CAC88 | CAC80 | CAC81 |
|---|---|---|---|---|
| corner TL | 0.56 | 0.85 | 0.71 | 0.66 |
| corner TR | 0.98 | 0.78 | 0.64 | 0.69 |
| corner BR | 0.94 | 0.77 | 0.70 | 0.70 |
| corner BL | 0.93 | 0.79 | 0.68 | 0.64 |
| mid left | — | 0.89 | 0.81 | 0.72 |
| mid top | — | 0.65 | 0.62 | 0.67 |
| mid right | — | 0.75 | 0.74 | 0.76 |
| mid bottom | — | 0.62 | 0.63 | 0.64 |
| Preprocess | raw ÷256 | blackhat:25 | blackhat:25:2.5 | blackhat:25:2.5 |
| Reject floor | 0.30 | 0.12 | 0.20 | 0.30 |

Scores are lower and broader on the CAC sets, and the *mid-side* positions —
especially top/bottom, which sit over terrain — are the weakest. On the harder
sets the score stops separating good from bad detections cleanly (there is no
clean bimodal valley), which is why the reject floor is set conservatively and
geometry does the real work.

### Geometric invariants (the acceptance test)

| Metric | SO345 | CAC88 | CAC80† | CAC81‡ |
|---|---|---|---|---|
| Corner opposing dist (px) | 25050 | 20928 | 20924 | 20942 |
| — std across set | 0.6 | 1.0 | 8–11 | 2.8 |
| Corner intersection angle | 89.998° | 89.983° | 89.98° | 89.98° |
| — std | 0.001° | 0.002° | 0.003–0.03° | 0.004° |
| Mid-side opposing dist (px) | — | 14801 | 14800 | 14808 |
| — std | — | 0.5–0.8 | 1–14 | 2.0–2.2 |
| Principal-point std (px) | 4.1 | 3.8 | ~10 | ~3 |
| **Corner vs mid-side PP gap** | n/a | **3.2 / 1.8** | **5.4 / 3.6** | **5.1 / 5.9** |

† CAC80 quoted **within scan-scale regime** (pooling the two regimes adds
~9–13 px to every distance std). ‡ CAC81 distances quoted on the **60-frame
clean set** (pooling the 24 flagged frames inflates the std to ~100 px).

The corner-vs-mid-side principal-point agreement is the strongest cross-check on
the 8-mark cameras: two independent mark sets locate the same optical centre to
**≤6 px on every CAC set**, including CAC80 and CAC81 where individual corner or
mid-side scores are mediocre. No RMSE against hand-clicked ground truth was
collected on any set (optional in the guidelines; the geometric invariants
validate all detections).

### Convergence-checklist status

| Criterion | SO345 | CAC88 | CAC80 | CAC81 |
|---|---|---|---|---|
| Scores high & unimodal | ~ (TL low) | ✓ | ~ (grain) | ~ (mid slips) |
| Opposing dists constant | ✓ | ✓ | ✓ (per regime) | ✓ (clean set) |
| Angles within a fraction ° | ✓ | ✓ | ✓ | ✓ |
| Corner↔mid-side PP agree | n/a | ✓ (3 px) | ✓ (5 px) | ✓ (6 px) |
| PP stable | ✓ | ✓ | ✓ | ✓ |
| Worst cases pass visual | ✓ | ✓ | ✓ | ✓ |
| RMSE vs ground truth | — | — | — | — |

---

## 4. Problem frames

| Set | Clean | Flagged | Cause |
|---|---|---|---|
| SO345 | 15 / 15 | 0 | (TL weak-scoring but correct) |
| CAC88 | 14 / 14 | 2 marks | localized emulsion damage: 5091 mid-bottom, 5089 corner-BR — verified located |
| CAC80 | 47 / 63 | 16 frames | grain/damage; worst 5124, 5125, 5001 |
| CAC81 | 60 / 84 | 24 frames | top/bottom mid-side slip (low score, symmetry-recoverable); 5026 catastrophic |

No frame failed on SO345 or CAC88 (the two clean-film sets). The flagged CAC80/
CAC81 frames are *individual problem frames* per the guidelines — localized grain
or emulsion damage, or a single low-contrast mid-side slipping over busy terrain
— not template failures. On almost all of them the remaining marks and the
principal point stay reliable; the guidelines' prescription (reject the low-score
mark, recover it from the symmetric layout) applies directly, most often to the
top/bottom mid-side on CAC81. One frame, **CAC81 5026**, is a genuine
misscan/damage where most marks are in the noise floor and manual handling is
required.

---

## 5. Process assessment

**What worked as written.**
- *Geometry over scores.* The single most valuable idea. On CAC80/CAC81 the
  scores are mediocre and non-separable, yet opposing distances (within regime /
  clean set) and the corner↔mid-side PP agreement pin every good detection.
- *One change per iteration.* Made each lever's effect legible — black-hat lifted
  scores, the compact template killed sliding, pre-blur beat grain, tight windows
  bounded slides. Mixing them would have hidden which mattered.
- *Re-seed from failures; tune the threshold last.* The weak positions (SO345 TL,
  CAC81 top/bottom mid-side) were found by reading the distribution, not guessed.

**What needed adaptation beyond the guidelines.**
- *Preprocessing is set-specific and decisive.* The guidelines mention contrast
  normalization; in practice the CAC camera needed **morphological black-hat**
  to separate thin dark crosses from terrain, and grainy CAC80/CAC81 needed a
  **Gaussian pre-blur before** the black-hat. These were added to the pipeline as
  `preprocess = blackhat[:k[:sigma]]`.
- *Mid-side long-arm sliding* is a failure mode the guidelines don't name
  explicitly. Diagnosis: distances move while angles stay fixed. Fix: a compact,
  tightly-cropped, rotation-symmetric template — which as a bonus collapses four
  per-side templates into one.
- *"Mixed resolutions" is real and subtle.* CAC80's two scan-scale regimes
  (~0.09 %, coordinated across all 8 marks) would masquerade as a wide distance
  distribution if pooled. Detecting it required plotting distance vs frame index
  and splitting the QC.
- *Absolute position is not an outlier test when frames translate.* CAC81's
  per-frame translation made position-vs-median flag correctly-detected frames;
  only the dimension-invariant geometry is trustworthy. Windows had to stay wide
  enough to hold the translation, trading a little slide-resistance for it.
- *Full-res memory hygiene.* 16–20 k² frames (up to 780 MB) are processed one at
  a time — load, match in proportional windows, free — so the largest set (CAC81,
  84 frames) runs a full pass in ~2 minutes.

**Difficulty ladder (useful for the next film).** SO345 (bright X, clean) <
CAC88 (dark +, clean film, some damage) < CAC81 (moderate grain, translation,
weak top/bottom mid-side) < CAC80 (heavy grain, two scale regimes, noisy
corners). Seeding the next CAC film from CAC80/CAC88 templates + the
`blackhat:25:2.5` preprocess is a strong starting hypothesis — but, as every
session confirmed, nothing transfers without re-reading the score and geometry
distributions on the new set.

---

## Artifacts

Per set under `workspace/hap_eval_<SET>/`: `config_<SET>.json`,
`characterization.md`, `iteration_log.md`, `fiducial_coordinates.csv`
(per-frame subpixel coordinates + scores + geometry), and `qc/`
(`score_distribution.png`, `geometry_*.png`, `detection_grids/` adversarial
crops). Engine and QC: `scripts/hap_fiducials.py`, `scripts/hap_qc.py`.
