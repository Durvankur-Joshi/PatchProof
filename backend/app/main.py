"""FastAPI: the web UI talks only to this."""
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from . import config, store
from .graph import new_run
from .targets import DEMOS, REPO
from .worker import repair

app = FastAPI(title="PatchProof")
app.add_middleware(CORSMiddleware, allow_origins=[config.FRONTEND_ORIGIN],
                   allow_methods=["GET", "POST"], allow_headers=["Content-Type", "X-Token"])


def auth(x_token: str = Header("")):
    ok = config.API_TOKEN and secrets.compare_digest(x_token.encode(), config.API_TOKEN.encode())
    if not ok:
        raise HTTPException(401, "Wrong or missing access token")


class NewRun(BaseModel):
    project: str
    recorded: bool = False


@app.post("/api/runs", dependencies=[Depends(auth)])
def create(body: NewRun):
    if body.project not in DEMOS and not REPO.fullmatch(body.project):
        raise HTTPException(400, "Use a demo name or a GitHub repo link")
    if store.stop_requested():
        raise HTTPException(409, "The kill switch is on")
    fixture = DEMOS.get(body.project, "") if body.recorded else ""
    run_id = new_run(body.project, fixture)
    repair.delay(run_id)
    return {"id": run_id}


@app.get("/api/runs", dependencies=[Depends(auth)])
def runs():
    keys = ("id", "project", "status", "created")
    return {"runs": [{k: r[k] for k in keys} for r in store.recent()],
            "requests": store.requests_today(), "limit": config.DAILY_LIMIT,
            "stopped": store.stop_requested()}


@app.get("/api/runs/{run_id}", dependencies=[Depends(auth)])
def one(run_id: str):
    run = store.load(run_id)
    if not run:
        raise HTTPException(404, "Run not found")
    return run


@app.post("/api/stop", dependencies=[Depends(auth)])
def stop():
    store.set_stop(True)
    return {"stopped": True}


@app.post("/api/resume", dependencies=[Depends(auth)])
def resume():
    store.set_stop(False)
    return {"stopped": False}
