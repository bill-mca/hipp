# CAC81 — image-set characterization (Stage 1)

## Set
- 84 frames: 5001–5095 with gaps at 5010→5018, 5040→5043, 5067→5070
  (`~/hap-frames/CAC/CAC81/`).
- Format: single-page **8-bit** grayscale TIFF, ~240–261 MB each.
- Pixel dimensions vary more than the other CAC sets: ~16052×16055 up to
  16118×16120 (a ~68 px spread), with **notable per-frame translation** of the
  image content (marks shift ±~100 px frame-to-frame at fixed fractional
  position). This drives the window-sizing choice below.

## Same camera as CAC88 / CAC80
- **Identical layout: 8 marks — 4 corner + 4 mid-side, dark `+` crosses on light
  film**; corner = small symmetric `+`, mid-side = asymmetric `+` over terrain.
  Same black-hat + pre-blur detection strategy. **Seeded from CAC80** (its
  `blackhat:25:2.5` preprocess and compact templates) and re-validated.

## Where CAC81 sits between CAC80 and CAC88
- **Grain:** moderate — cleaner than CAC80, grainier than CAC88. The CAC80
  pre-blur (`blackhat:25:2.5`) is the right preprocess; the CAC80 compact
  templates score **better** on CAC81 than templates re-extracted from CAC81
  (0.64–0.76 vs 0.55), so the CAC80 templates were kept.
- **Single scan-scale regime.** Unlike CAC80 (two regimes), every frame block
  has consistent mark distances (corner ~20942, mid-side ~14808 px). The
  frame-number gaps do **not** correspond to scale steps.
- **Per-frame translation + dimension variation** is the distinctive CAC81
  trait: marks move ±~100 px, so windows must stay **moderately wide**
  (corner half=220, mid-side half=180). Tighter windows (160) drop marks on the
  translated/smaller-crop frames (e.g. 5006–5008, 5018, which are ~60–80 px
  smaller crops — correctly detected only with the wider window). Because of
  this, **geometry (opposing distances / angles), not absolute pixel position,
  is the outlier criterion** — position-vs-median flags the smaller crops
  spuriously; their geometry is in fact perfect.

## Detection outcome (see iteration_log.md)
- **60 / 84 frames converge to CAC88 quality:** corner opposing distance
  20942/20938 px (std ~2.8/3.0), mid-side 14806/14812 px (std ~2.0/2.2),
  intersection angles 90° ± 0.002–0.004°.
- **Corner & mid-side principal points agree to ~5–6 px** across the whole set.
- **Weak position = the top/bottom mid-side** (the V-oriented `+` whose long arm
  runs over dense/busy terrain). It slips on ~15 frames, almost always with a
  **low score (<0.40)** — caught by the rejection threshold and recoverable from
  the symmetric layout (the other three mid-sides + four corners fully constrain
  the geometry).

## Distractors / damage
- Busy terrain under the top/bottom mid-side marks (the slip cause).
- **frame5026 is catastrophic** (severe damage/misscan: every mark in the noise
  floor, all distances off 500–970 px) — an individual problem frame.
- Annotation text near the top-left corner (as the other CAC sets).

## Implication for detection
- Preprocess `blackhat:25:2.5`; CAC80 compact templates; windows corner=220 /
  mid-side=180; fractions median-centred; geometry + PP-agreement acceptance;
  reject threshold 0.30 with symmetry recovery for rejected (slipped) mid-sides.
