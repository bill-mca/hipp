"""schemas.py -- pydantic request/response models for the Fiducial Studio API."""
from typing import Literal, Optional

from pydantic import BaseModel, Field


class CleanParams(BaseModel):
    """CLAHE + linear-stretch parameters. These clean BOTH the template and the
    search frames, so they are a per-template-set global (not per-fiducial)."""
    clahe_clip: float = 2.0
    clahe_tile: list[int] = Field(default_factory=lambda: [8, 8])
    stretch: list[float] = Field(default_factory=lambda: [0.1, 99.9])

    def as_dict(self):
        return {"clahe_clip": self.clahe_clip, "clahe_tile": self.clahe_tile, "stretch": self.stretch}


class ScanRequest(BaseModel):
    dir: str


class ProcessingParams(BaseModel):
    """Per-fiducial, template-only post-processing (does NOT touch search frames)."""
    threshold: Optional[dict] = None       # {"mode":"manual","level":128} | {"mode":"otsu"}
    morph: Optional[dict] = None           # {"op":"close|open|dilate|erode","ksize":3,"iter":1,"fill_holes":bool}
    invert: bool = False
    masks: list[dict] = Field(default_factory=list)  # [{"x0","y0","x1","y1"}] rects in template px to zero


class Fiducial(BaseModel):
    name: str                              # tl|tr|br|bl|left|top|right|bottom
    group: Literal["corner", "midside"]
    center: list[float]                    # [x, y] full-res fiducial point (the cross)
    box: list[int]                         # [x0, y0, x1, y1] full-res template extent
    proc: ProcessingParams = Field(default_factory=ProcessingParams)


class TemplateSet(BaseModel):
    imageset_id: str
    imageset_dir: str
    reference_id: str
    fiducials: list[Fiducial] = Field(default_factory=list)
    clean: CleanParams = Field(default_factory=CleanParams)
    midside_template: Literal["strip", "box"] = "box"
    position_reject_px: int = 150
    search_margin_px: Optional[int] = None


class TemplatePreviewRequest(BaseModel):
    reference_id: str
    box: list[int]
    clean: CleanParams = Field(default_factory=CleanParams)
    proc: ProcessingParams = Field(default_factory=ProcessingParams)


class TestRequest(BaseModel):
    template_set: TemplateSet
    frame_ids: list[str]                   # held-out frames to score against


class EvaluateRequest(BaseModel):
    template_set: TemplateSet
    frame_ids: Optional[list[str]] = None  # None -> all frames in the imageset
    downsample: Optional[int] = None       # optional width to score at (resolution-agnostic path)
    label: Optional[str] = None            # attempt label for history


class ExportRequest(BaseModel):
    out_dir: str
    winner: bool = True
