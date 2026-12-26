"""Celery worker: runs the agents in the background so the API stays fast."""
from celery import Celery

from . import config, store
from .events import emit
from .graph import run_graph
from .targets import resolve

celery = Celery("patchproof", broker=config.REDIS_URL if not
                config.REDIS_URL.startswith("memory") else "memory://")
celery.conf.task_time_limit = 900
celery.conf.worker_prefetch_multiplier = 1


@celery.task(name="repair")
def repair(run_id: str):
    try:
        folder = resolve(store.load(run_id)["project"])
    except Exception as err:
        emit(run_id, "orchestrator", f"Could not load project: {err}", status="error")
        return
    run_graph(run_id, folder)
