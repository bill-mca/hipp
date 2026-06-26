"""main.py -- Fiducial Studio FastAPI backend.

Run from the repo root, inside the HIPP venv:
    .venv/bin/uvicorn fidstudio.backend.main:app --reload --port 8000

All heavy pixels stay here: the browser only ever receives downsampled previews
and small full-res crops. See fidstudio/README.md.
"""
import json
import os

import cv2
import numpy as np
from fastapi import FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse

from . import cache, detect, export as export_mod, imagesets, jobs, workspace
from .schemas import (CleanParams, EvaluateRequest, ExportRequest, ScanRequest,
                      TemplatePreviewRequest, TestRequest)

app = FastAPI(title="Fiducial Studio")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],          # single local user, dev tool
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["X-Meta"],
)


def _meta_response(png: bytes, meta: dict):
    return Response(content=png, media_type="image/png",
                    headers={"X-Meta": json.dumps(meta), "Cache-Control": "no-cache"})


def _clean_from_query(clahe_clip, clahe_tile, stretch_lo, stretch_hi):
    th, tw = (int(x) for x in clahe_tile.split(",")) if clahe_tile else (8, 8)
    return CleanParams(clahe_clip=clahe_clip, clahe_tile=[th, tw],
                       stretch=[stretch_lo, stretch_hi]).as_dict()


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/imagesets")
def list_imagesets():
    return {"imagesets": imagesets.discover()}


@app.post("/api/imagesets/scan")
def scan(req: ScanRequest):
    try:
        return imagesets.scan_dir(req.dir)
    except FileNotFoundError as e:
        raise HTTPException(404, str(e))


@app.get("/api/frame/{fid}/preview")
def frame_preview(
    fid: str,
    width: int = 2000,
    clean: bool = True,
    clahe_clip: float = 2.0,
    clahe_tile: str = "8,8",
    stretch_lo: float = 0.1,
    stretch_hi: float = 99.9,
):
    try:
        path = imagesets.path_for(fid)
    except KeyError:
        raise HTTPException(404, "unknown frame id")
    params = _clean_from_query(clahe_clip, clahe_tile, stretch_lo, stretch_hi)
    png, meta = cache.preview_png(path, params, width=width, do_clean=clean)
    return _meta_response(png, meta)


@app.get("/api/frame/{fid}/crop")
def frame_crop(
    fid: str,
    cx: float,
    cy: float,
    half: int = 700,
    clean: bool = True,
    clahe_clip: float = 2.0,
    clahe_tile: str = "8,8",
    stretch_lo: float = 0.1,
    stretch_hi: float = 99.9,
):
    try:
        path = imagesets.path_for(fid)
    except KeyError:
        raise HTTPException(404, "unknown frame id")
    params = _clean_from_query(clahe_clip, clahe_tile, stretch_lo, stretch_hi)
    png, meta = cache.crop_png(path, params, cx, cy, half, do_clean=clean)
    return _meta_response(png, meta)


# --------------------------------------------------------------------------- #
# templates: live preview + on-the-spot test
# --------------------------------------------------------------------------- #
@app.post("/api/template/preview")
def template_preview(req: TemplatePreviewRequest):
    try:
        ref_path = imagesets.path_for(req.reference_id)
    except KeyError:
        raise HTTPException(404, "unknown reference frame")
    ref = cache.get_clean(ref_path, req.clean.as_dict())
    tpl, _origin = detect.build_template_patch(ref, req.box, req.proc.model_dump())
    if tpl.size == 0:
        raise HTTPException(400, "empty template box")
    ok, buf = cv2.imencode(".png", np.asarray(tpl))
    meta = {"width": int(tpl.shape[1]), "height": int(tpl.shape[0])}
    return _meta_response(buf.tobytes(), meta)


def _frames_from_ids(ids):
    frames = []
    for fid in ids:
        try:
            p = imagesets.path_for(fid)
        except KeyError:
            raise HTTPException(404, f"unknown frame {fid}")
        frames.append({"id": fid, "name": os.path.basename(p), "path": p})
    return frames


@app.post("/api/template/test")
def template_test(req: TestRequest):
    ts = req.template_set.model_dump()
    if not ts["fiducials"]:
        raise HTTPException(400, "no fiducials defined")
    frames = _frames_from_ids(req.frame_ids)
    return detect.run_test(ts, frames)


# --------------------------------------------------------------------------- #
# full cohort evaluation (background job) + history
# --------------------------------------------------------------------------- #
@app.post("/api/evaluate")
def evaluate(req: EvaluateRequest):
    ts = req.template_set.model_dump()
    if not ts["fiducials"]:
        raise HTTPException(400, "no fiducials defined")
    if req.frame_ids:
        frames = _frames_from_ids(req.frame_ids)
    else:
        info = imagesets.scan_dir(ts["imageset_dir"])
        frames = [{"id": f["id"], "name": f["name"], "path": f["path"]} for f in info["frames"]]
    jid = jobs.start(ts, frames, req.label or "attempt", downsample=req.downsample)
    return {"job_id": jid}


@app.get("/api/jobs/{jid}")
def job_state(jid: str):
    s = jobs.state(jid)
    if s is None:
        raise HTTPException(404, "unknown job")
    return s


@app.get("/api/jobs/{jid}/events")
async def job_events(jid: str):
    return StreamingResponse(jobs.events(jid), media_type="text/event-stream")


@app.get("/api/attempts")
def list_attempts(imageset_id: str):
    return {"attempts": workspace.list_for(imageset_id)}


@app.get("/api/attempts/{aid}/overlay/{name}")
def attempt_overlay(aid: str, name: str, iset: str):
    p = workspace.overlay_path(iset, aid, name)
    if not os.path.exists(p):
        raise HTTPException(404, "overlay not found")
    return FileResponse(p, media_type="image/png")


@app.post("/api/attempts/{aid}/winner")
def attempt_winner(aid: str):
    try:
        a = workspace.find(aid)
    except KeyError:
        raise HTTPException(404, "unknown attempt")
    return workspace.set_winner(a["template_set"]["imageset_id"], aid)


@app.post("/api/attempts/{aid}/export")
def attempt_export(aid: str, req: ExportRequest):
    try:
        a = workspace.find(aid)
    except KeyError:
        raise HTTPException(404, "unknown attempt")
    written, config_path = export_mod.export_attempt(a, req.out_dir)
    if req.winner:
        workspace.set_winner(a["template_set"]["imageset_id"], aid)
    return {"written": written, "config": config_path}
