# How fiducial template matching works

HIPP locates fiducial markers using **OpenCV template matching**. A template is a
small grayscale crop of a fiducial marker; the code slides it across the photo and
reports where it correlates best. It is *not* a binary mask that is overlaid — it is
a pattern correlator that finds where the template's light/dark structure recurs in
the image.

## The core operation

The heart of the detection is `match_template` in
[`hipp/core/core.py`](../hipp/core/core.py):

```python
result = cv2.matchTemplate(image_array, template_array, cv2.TM_CCOEFF_NORMED)
location = np.where(result == result.max())
match_location = (location[0][0], location[1][0])
quality_score = result.max()
```

- `TM_CCOEFF_NORMED` computes **normalized cross-correlation** at every position the
  template can occupy, producing a score from roughly -1 to 1 (1 = perfect match).
  The normalization makes it robust to overall brightness/contrast differences, so it
  matches the *pattern* rather than absolute pixel values.
- `result.max()` is the best-matching location → the detected fiducial.
- The peak value becomes the **quality score**, used downstream to discard bad
  detections.

## Where templates come from

Templates are not hardcoded — you build them from one of your own scans by cropping
around a fiducial you click on (`create_fiducial_template`, and the four-marker
`create_midside_fiducial_proxies_template`, which saves `L.tif`, `T.tif`, `R.tif`,
`B.tif`). Because all images in a set share the same camera, the fiducials look
identical, so one set of templates matches the whole set.

## Search windows

To avoid slow, false-positive-prone full-frame searches, the image is divided into
**windows** where fiducials are expected (`define_midside_windows`,
`define_corner_windows`). Each template only searches its own window slice
(`slice_image_frame`, `detect_fiducials`). The match location is found relative to
the slice, then the window's top-left offset is added back to recover full-image
coordinates.

## Two passes: coarse, then subpixel

1. **Coarse match** on the full-resolution image finds each fiducial roughly
   (`detect_fiducials` / `detect_fiducial_proxies`).
2. **Subpixel refinement** (`detect_subpixel_fiducial_coordinates`) crops a patch
   around the coarse hit, upsamples it by `factor=8`, and matches again against a
   high-resolution template (`detect_high_res_fiducial`). Dividing the new match
   location back down by 8 yields a fractional-pixel ("subpixel") coordinate. This
   precision matters because the fiducial coordinates define the camera geometry.

## What the matches feed into

The detected fiducials are used to compute the **principal point** (optical center),
taken as the midpoint of diametrically opposed markers
(`eval_and_compute_principal_point`, `compute_principal_point_from_proxies`). The
quality scores act as a filter: `nan_low_scoring_fiducial_matches` replaces any
detection scoring more than a threshold below the image-set median with `np.nan`, so
a single bad match does not corrupt the result.

## Mental model

```
template (small crop of a fiducial)  ──►  cv2.matchTemplate slides it
                                          over a search window
                                              │
                                              ▼
                                   correlation score at every position
                                              │
                                       pick the peak  ──►  (location, score)
                                              │
                              coarse hit ─► upsample 8× ─► match again ─► subpixel coord
```
