# Lessons learned — fiducial detection across the hap-frames library

Practical, transferable takeaways from detecting fiducial marks on 176 full-res
scanned aerial frames across four image sets (SO345, CAC88, CAC80, CAC81). The
formal results are in `docs/hap-frames-fiducial-report.md`; this file is the
"what I'd tell the next person" version — the gotchas, the diagnostics, and the
techniques that generalised.

---

## 1. Geometry is the truth; the score is only a hint

The single most valuable principle, and it got *more* true as the film got
worse. Normalized cross-correlation tells you a template resembles a patch — it
does not tell you the patch is the right fiducial. A wrong match that reproduces
the camera's fixed mark-to-mark geometry on every frame is essentially
impossible, so:

- **Validate with distributions of geometric invariants**, computed on every
  frame: opposing-mark distances, intersection angles, principal-point position.
- On clean film (SO345, CAC88) scores were high and roughly agreed with
  geometry. On grainy film (CAC80) correct marks scored 0.4–0.7 with no clean
  "garbage" mode to threshold against — the score simply stopped discriminating,
  and only geometry could confirm the detections.
- **When both corner and mid-side marks exist, their two independently derived
  principal points must agree.** This turned out to be the most convincing
  single check: on every CAC set the two PPs agreed to ≤6 px even when individual
  mark scores were mediocre. If you only have one mark type (SO345), you lose
  this and lean harder on opposing distances.

**Diagnostic that paid off repeatedly:** plot opposing distance and intersection
angle per frame. Their *pattern* names the failure (next section).

## 2. A field guide to failure signatures

| Symptom | Meaning | Fix that worked |
|---|---|---|
| Distances swing wildly, **angles stay ~90°** | Match is **sliding along a long arm** | Compact, tightly-cropped template with no long arm; tighten window |
| One mark position's score consistently low, geometry fine | Weak/low-contrast mark (contrast, annotation nearby) | Accept it — it's a monitoring quirk, not an error (SO345 TL, CAC88 mid-bottom) |
| Broadly mediocre scores everywhere | Wrong preprocess / template scale / film grain | Change preprocess (below); re-extract template at right scale |
| A step in *all* distances at a frame-index boundary | **Mixed scan resolutions** (two batches) | Split QC by regime; don't pool (CAC80 ≤5022 vs ≥5025) |
| Marks "off" in pixels but distances/angles perfect | **Per-frame translation / crop variation** | Judge outliers by geometry, not absolute position; keep windows wide enough (CAC81) |
| One frame with everything in the noise floor | Genuine damage/misscan | Flag as an individual problem frame; don't re-tune the template for it |

## 3. Preprocessing is set-specific and often decisive

More than templates or windows, **preprocessing was the lever that moved
scores.** The progression across sets:

- **Raw (16→8-bit)** was enough for SO345's bright X-crosses on a black border —
  NCC is contrast-invariant and the marks are extremely distinctive.
- **Morphological black-hat** (`closing − image`, ellipse kernel ≈ mark
  thickness) was essential for the CAC camera's thin *dark* crosses printed over
  terrain: it keeps structures thinner than the kernel (the ~6–8 px arms) and
  suppresses broad terrain. Marks come out bright — so **extract the template in
  the same black-hat space.**
- **Gaussian pre-blur *before* black-hat** (`blackhat:25:2.5`) beat film grain on
  CAC80/CAC81: grain is finer than the arms, so a σ≈2.5 blur suppresses it
  preferentially and roughly doubled corner SNR. σ=3.5 over-smoothed and was
  worse — there's a real optimum near the arm width.

Takeaway: budget iteration for preprocessing on any new film, and re-extract
templates whenever you change it.

## 4. Template design: crop tight, exploit symmetry

- **Tight crops win.** A template that is mostly mark (minimal background)
  correlates more sharply. For the CAC mid-side `+`, cropping tightly around the
  intersection did double duty: it removed the long arm that caused sliding, and
  it made the chip rotation-symmetric so **one compact `+` template covered all
  four mid-sides** (left/right and top/bottom are 90° rotations).
- **Re-seed from failures, not successes.** Optimise the template for the worst
  frame you can still see the mark on, not the prettiest one.
- **Native re-extraction isn't always better.** On CAC81, templates extracted
  from CAC81 scored *worse* than reusing CAC80's — the CAC80 chip happened to be
  cleaner. Always A/B a candidate template by its score/geometry distribution
  rather than assuming "native = best".

## 5. Windows: the tension between sliding and translation

Search windows must be **tight enough to exclude distractors and prevent long
slides, but wide enough to contain the mark given per-frame framing variation.**
These pull in opposite directions:

- CAC80's marks were positionally stable, so half=160 windows were safe and
  killed slides.
- CAC81's frames *translate* ±~100 px, so the same 160 windows dropped marks;
  it needed half=220 (corner) / 180 (mid-side), trading a little slide-resistance
  for translation headroom.

Don't copy a window size between films without checking each film's own
per-frame mark-position spread first. Note also: tightening a window cannot
*raise* an NCC score (the peak value depends only on the template-sized patch) —
it only excludes far-field distractors and speeds things up.

## 6. Scale/crop variation is real — handle it explicitly

Two independent variations bit us:

- **Mixed scan resolutions** (CAC80): a coordinated ~0.09 % difference in *all*
  mark distances between two portions of the roll. Pooled, it looks like a wide,
  alarming distance distribution; split by regime, each part is tight. Detect it
  by plotting distance vs frame index.
- **Per-frame translation + crop size** (CAC81): moves marks in pixels without
  changing mark-to-mark geometry. This breaks any outlier test based on absolute
  pixel position — use geometry, which is invariant to it.

## 7. Process discipline that paid off

- **One change per iteration**, logged at the time (template *or* preprocess
  *or* window), with the resulting median+spread per mark. Reconstructing this
  after the fact is impossible; the `iteration_log.md` files exist because it was
  written live.
- **Adversarial spot-checks, not random ones.** Eyeballing the worst-score and
  worst-geometry frames (plus a couple of controls) at the pixel level caught the
  "confidently wrong" cases and confirmed that low-score-but-correct marks really
  were correct.
- **Tune the rejection threshold last**, once the template is stable, in the
  valley of the final score distribution. On sets with no clean valley (grainy
  film), set a conservative floor and let geometry + symmetry recovery do the
  acceptance — rejected marks can be re-derived from the surviving symmetric
  layout rather than left missing (the CAC81 top/bottom mid-side case).

## 8. Full-resolution engineering notes

- Frames are 16–20 k² px, up to ~780 MB. **Process one frame at a time** — load,
  match in proportional windows, free — so memory stays flat. The 84-frame CAC81
  pass runs in ~2 min this way.
- **Compute windows proportionally to each frame's own H×W**, never a shared
  pixel box — scan crops differ frame to frame within a single film.
- Load 16-bit frames to 8-bit with the same reduction your template chips used
  (÷256 to match `cv2.imread`), or scores silently drift.

## 9. If you're starting the next film tomorrow

1. Inspect a few frames end-to-end: how many marks, corner vs mid-side, shape,
   polarity, distractors (annotations, dials, data strips).
2. Seed templates + preprocess from the closest existing set in
   `fiducial_templates/` (same camera if possible) — but treat it as a
   hypothesis.
3. Run the whole set; **read the geometry distribution first**, the score
   distribution second. Split by regime if distances step with frame index.
4. Iterate one lever at a time — usually preprocess (grain) or template crop
   (sliding) — until opposing distances are constant and the two principal
   points agree.
5. Flag genuine problem frames; don't let a damaged frame drive a template
   change.
