# CAB2004 — fiducial characterization (Session 14)

**Frames:** 5 (`CAB2004_frame5133/5174/5215/5255/5296`), 8-bit L,
~15883×14886 (W>H), ~236 MB each. GA scan of *Percy Islands, 11th June 1956*;
median gray ~91 (brighter mid-grey terrain, dark rebate ~6). **New family CAB.**

## Camera / layout — mid-side-only, NO corner marks
The backlog seeded this as "8-bit single-channel like CAC, try the CAC dark-`+`
seed." **The CAC dark-`+` seed does not apply.** CAB2004 is a **4-mark,
mid-side-only** camera:

- **Corners: none.** All four image corners are **rounded/chamfered** with **no
  fiducial** — verified at native resolution on all four (plain film base +
  scratches/dust in the rebate, no cross / reticle / dot). Layout-wise this is
  the **MAP pattern** (chamfered corners, mid-side-only), but with tab marks
  instead of MAP's long `+` crosses.
- **Mid-sides: 4 bright wedge/finger tabs** protruding from the image into the
  black rebate — top (apex up), bottom (apex down), left (thin finger, apex
  left), right (apex right), each with an adjacent V-notch. Same **tab family**
  as the CAC8719 / CAC2635 mid-sides, just corner-less. Mid-sides are therefore
  the **sole geometric authority** (no corner cross-check).

## Detection method
- Native **per-position tab chips** (240×240) cut from seed frame5133; the tip
  of each finger was pinned by a **run-length protrusion finder** (extreme edge
  position that begins a solid ≥18 px foreground run, so a real finger counts
  but rebate speckle/scratches do not). `build_cab2004.py`.
- **NCC, raw preprocess**, `midside_window_half=360`, `reject_threshold=0.3`
  (absolute floor). The finger+notch pattern is distinctive in both axes, so
  the match locks well without the slide problem. Reference is the chip centre
  (~finger tip): a fixed common-mode offset that cancels in the cross-frame
  invariants. Windows re-centred to median fractions after the first pass.

## Result — CONVERGED (0 flags, 5/5 OK)
- Scores: ML 0.949, MT 0.880, MR 0.971, MB 0.961 (medians); min 0.766 (MR on
  one frame). Uniformly high, tight.
- Opposing distances: **A (L–R) 14616.8 ± 1.95 px** (range 4.5, 0.013 %),
  **B (T–B) 14481.3 ± 2.91 px** (range 7.7, 0.020 %) — excellent
  reproducibility, the tightest available signal for a corner-less set.
- **Mid-side angle 88.381° ± 0.005°** (range 0.012°). The ~1.6° departure from
  90° is a **reference-point asymmetry**, not a misdetection: the left mark is a
  thin flat finger, the others are broader wedges, so their tip references sit
  at slightly different offsets from each mark's true centre (the L–R axis is
  tilted ~1.5°, left tip ~394 px lower than right). It is **constant across all
  5 frames** (std 0.005°) → reproducible, which is the validator here.
- `pp_y` std 5.2 px; `pp_x` std 58.6 px (range 137). The `pp_x` spread is
  entirely **seed frame5133**, whose whole mark constellation is translated
  ~+130 px in x vs the other four (a scan-framing offset — all four marks shift
  together, so distances/angle are unaffected). The other four frames agree in
  x to ~10 px.

## Notes / reusable findings
- **A family name implies nothing** (standing rule, Sessions 6/9/13): `CAB` is
  not a CAC dark-`+` camera; it is a mid-side-only tab camera.
- **First mid-side-only *tab* camera** in the library. MAP was the only prior
  corner-less set, but it used long `+` crosses (line-projection detector). CAB
  is corner-less with the CAC-style protrusion tabs, detected by native-chip NCC.
- For corner-less tab sets the **finger-tip run-length pin** (`build_cab2004.py`)
  is a clean, speckle-robust way to seed native chips without a corner authority.
- With no corner cross-check, **cross-frame reproducibility of the opposing
  distances is the sole validation** — here it is excellent (≤0.02 %).
