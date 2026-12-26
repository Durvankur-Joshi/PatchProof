"""Records what each agent does, so the UI can show it live."""
import time

from . import store
from .guard.secrets import redact


class Stopped(Exception):
    pass


def emit(run_id: str, agent: str, message: str, **updates):
    run = store.load(run_id)
    message = redact(message)[:500]
    run["events"].append({"time": time.time(), "agent": agent, "message": message})
    run["active"] = agent
    for key, value in updates.items():
        run[key] = redact(value) if isinstance(value, str) else value
    store.save(run)


def check_stop():
    if store.stop_requested():
        raise Stopped("Stopped by the kill switch")
