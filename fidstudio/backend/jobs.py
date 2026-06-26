"""jobs.py -- in-process background evaluation jobs (single local user, no queue).

A job runs detect.run_full_eval on a worker thread, streams progress, and on
completion finalizes the attempt (result + overlays) in the workspace. The job id
IS the attempt id, so "Full evaluate" and "save to history" are one action.
"""
import asyncio
import os
import threading
import traceback

from . import detect, workspace

_JOBS: dict[str, dict] = {}
_lock = threading.Lock()


def start(template_set, frames, label, downsample=None):
    """Create the attempt + launch the worker thread. Returns the job/attempt id."""
    attempt = workspace.create(template_set, label or "attempt")
    jid = attempt["id"]
    with _lock:
        _JOBS[jid] = {"status": "running", "done": 0, "total": len(frames),
                      "error": None, "result": None, "attempt": attempt}

    def progress(done, total, _name):
        with _lock:
            _JOBS[jid]["done"] = done
            _JOBS[jid]["total"] = total

    def work():
        try:
            outdir = os.path.join(workspace.attempt_dir(template_set["imageset_id"], jid), "overlays")
            result = detect.run_full_eval(template_set, frames, outdir, progress=progress, downsample=downsample)
            attempt2 = workspace.finalize(attempt, result)
            with _lock:
                _JOBS[jid]["result"] = attempt2["result"]
                _JOBS[jid]["status"] = "done"
        except Exception as e:
            traceback.print_exc()
            with _lock:
                _JOBS[jid]["error"] = str(e)
                _JOBS[jid]["status"] = "error"

    threading.Thread(target=work, daemon=True).start()
    return jid


def state(jid):
    with _lock:
        j = _JOBS.get(jid)
        if not j:
            return None
        return {"status": j["status"], "done": j["done"], "total": j["total"],
                "result": j["result"], "error": j["error"]}


async def events(jid):
    """SSE generator yielding job progress until the job settles."""
    while True:
        s = state(jid)
        if s is None:
            yield 'data: {"status":"unknown"}\n\n'
            return
        import json
        yield f"data: {json.dumps(s)}\n\n"
        if s["status"] in ("done", "error"):
            return
        await asyncio.sleep(0.4)
