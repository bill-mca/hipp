# Historical Image Pre-Processing

> **Fork notice:** this is a fork of [friedrichknuth/hipp](https://github.com/friedrichknuth/hipp) by Knuth _et al._ (see [References](#references)). It hosted an experiment in using agents to automate solving internal geometry (fiducial detection, restitution) for Australian HAP (Historical Aerial Photography) imagery.

> **Repo split (2026-07-07):** that experiment outgrew the fork and was split
> out per [RESTRUCTURE.md](./RESTRUCTURE.md). This repo is now an archive plus
> a plain fork of upstream (no upstream lines were ever changed):
>
> - **[agentic-hipp](https://github.com/bill-mca/agentic-hipp)** (né hap-geometry) — the agentic toolkit (`scripts/` → `src/hap/`), solved
>   cameras (`workspace/hap_eval_*` → `cohorts/`, recipes only), docs, and the
>   Ralph loop. Fresh history; `hipp` pinned as a git dependency.
> - **fiducial-studio** — the web app + CLI eval toolkit, extracted from the
>   `fiducial-studio` / `agentic` branches with path-filtered history.
>
> The `GA-hap` branch is preserved as the archive of the sessions that
> produced the cohorts (`progress.md`). Root `fiducial_templates/` was
> absorbed into `agentic-hipp/cohorts/`.

### Features

#### Fiducial Marker Detection 
- OpenCV template matching to detect fiducial marker coordinates.
- Templates provided for common camera's in the [Geoscience Australia collection](https://aerialphotography-geoscience-au.hub.arcgis.com/).
- Focusses on using agents to solve internal geometry.
- Fiducial markers are detected at sub-pixel precision.
- Can detect 4 midside and/or 4 corner fiducials.
- Computes estimated principal point.
- Quality Control:
  - Outputs window image around detected fiducial marker for visual verification.
  - Creates qc plots for fiducial coordinates and intersection angles before and after affine transformation.
  
#### Image Restitution 
- Computes affine transform between calibrated (true) fiducial marker coordinates and detected coordinates
- Affine transforms images
  - Requires minimum of 3 successfully detected fiducial markers to perform restitution
- Crops images about principal point to standard size
- Contrast Limited Adaptive Historgram Equalization (CLAHE) to improve match point detection during SfM processing

### Outputs

Templates and detection recipes for many common camera types used in Geoscience Australia's aerial imagery campaigns now live in [**agentic-hipp**](https://github.com/bill-mca/agentic-hipp)'s `cohorts/` directory (formerly `./fiducial_templates` here).

### Examples

__TO DO__ Create examples of the agentic workflow

### Installation

__TO DO__ Consider moving to UV for package management

```
$ git clone https://github.com/friedrichknuth/hipp.git
$ cd ./hipp
$ conda env create -f environment.yml
$ conda activate hipp
$ pip install -e .
```

### Related software

[Historical Structure from Motion (HSfM)](https://github.com/friedrichknuth/hsfm) [![DOI](https://zenodo.org/badge/202800494.svg)](https://zenodo.org/badge/latestdoi/202800494)

### References

Knuth, F., Shean, D., Bhushan, S., Schwat, E., Alexandrov, O., McNeil, C., Dehecq, A., Florentine, C. and O’Neel, S., 2023. Historical Structure from Motion (HSfM): Automated processing of historical aerial photographs for long-term topographic change analysis. Remote Sensing of Environment, 285, p.113379. [https://doi.org/10.1016/j.rse.2022.113379](https://doi.org/10.1016/j.rse.2022.113379)

Bradski, G. (2000). "The OpenCV Library". Dr. Dobb&#x27;s Journal of Software Tools.
