# Fiducial template library

Reusable fiducial-mark templates and detection recipes, one directory per image
set, produced by the hap-frames fiducial-detection work (see
`docs/hap-frames-fiducial-report.md`). Each set directory is a self-contained
hypothesis for detecting that camera's marks: the template chip(s) plus a
`manifest.json` recording exactly how they were used.

## Layout

```
fiducial_templates/
  README.md
  <SET>/
    manifest.json          # the detection recipe (see schema below)
    <corner_template>.tif  # template chip(s), in the manifest's preprocess space
    <midside_template>.tif
```

Current sets:

| Set | Camera | Marks | Corner tpl | Mid-side tpl | Preprocess |
|-----|--------|-------|-----------|--------------|------------|
| `SO345` | SO | 4 corner | `corner_xcross.tif` (+ `_hr8`) | — | `raw` |
| `CAC88` | CAC | 4 corner + 4 mid | `corner_plus.tif` | `midside_plus.tif` | `blackhat:25` |
| `CAC80` | CAC | 4 corner + 4 mid | `corner_plus.tif` | `midside_plus.tif` | `blackhat:25:2.5` |
| `CAC81` | CAC | 4 corner + 4 mid | `corner_plus.tif` | `midside_plus.tif` | `blackhat:25:2.5` |

The three CAC sets are the **same camera**; their templates are interchangeable
hypotheses. In practice the clean-film CAC88 / grain-tuned CAC80 templates are
the best starting point for a new CAC film (CAC81 reused CAC80's directly).

## `manifest.json` schema

```jsonc
{
  "set": "CAC88",
  "camera": "CAC",
  "mark_form": "dark axis-aligned + cross",
  "polarity": "dark-on-light",
  "preprocess": "blackhat:25",      // pass verbatim to hap_fiducials preprocess
  "subpixel": true,
  "reject_threshold": 0.12,          // absolute NCC floor
  "reject_mode": "absolute_floor",
  "marks": {
    "corner":  { "count": 4, "template": "corner_plus.tif",
                 "window_half": 180, "expected_fractions": { "corner_tl": [fy,fx], ... } },
    "midside": { "count": 4, "template": "midside_plus.tif",
                 "window_half": 180, "expected_fractions": { "midside_left": [fy,fx], ... } }
  },
  "notes": "..."
}
```

- **Templates are in the manifest's preprocess space.** A `blackhat:*` template
  is bright-on-dark; it will only correlate against a frame that has been put
  through the *same* preprocess. Always match the preprocess string.
- **`expected_fractions`** are `[y_fraction, x_fraction]` of each frame's own
  H×W (positions are computed per-frame, since scan crops vary). They are
  starting centres; re-centre on the new film's robust medians once detected.
- **`window_half`** is the half-size (px) of the square search window around each
  expected centre. Tighter resists sliding but must exceed the new film's
  per-frame translation (CAC81 needed 220 for that reason).

## Reusing a template set on a new film

Per `docs/fiducial-detection-guidelines.md`, **nothing transfers without
re-validation.** The recipe below is a hypothesis, not an answer:

1. Copy a manifest's `preprocess`, `template`(s), `window_half` and
   `expected_fractions` into a new `workspace/config_<NEWSET>.json`.
2. Run `scripts/hap_fiducials.py` over the new frames; read the score **and**
   geometry distributions (`scripts/hap_qc.py`).
3. If corner/mid-side opposing distances are constant and the two principal
   points agree, keep it. Otherwise iterate: re-extract templates from a clean
   new-film frame (in the same preprocess space), adjust the pre-blur for grain,
   re-centre fractions, re-tune windows — one change at a time.

The match score alone is not sufficient; geometry (constant opposing distances,
90° angles, agreeing principal points) is the acceptance test — increasingly so
on grainy film where scores are mediocre even for correct detections.
