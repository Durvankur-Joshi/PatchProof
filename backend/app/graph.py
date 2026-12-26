"""The orchestrator: a LangGraph graph that decides which agent works next."""
import time
import uuid

from langgraph.graph import END, START, StateGraph

from . import config, store
from .agents.collector import collector
from .agents.diagnoser import diagnoser
from .agents.gatekeeper import gatekeeper
from .agents.publisher import publisher
from .agents.repairer import repairer
from .events import Stopped, emit
from .llm import LLMError
from .state import State


def _next(success):
    def route(state):
        if state.get("stop_reason"):
            return "publisher"
        return success if state.get("passed", True) else "diagnoser"
    return route


def build_graph():
    g = StateGraph(State)
    for name, agent in [("collector", collector), ("diagnoser", diagnoser),
                        ("gatekeeper", gatekeeper), ("repairer", repairer),
                        ("publisher", publisher)]:
        g.add_node(name, agent)
    g.add_edge(START, "collector")
    g.add_conditional_edges("collector", lambda s: "publisher" if s.get("stop_reason")
                            else "diagnoser", ["diagnoser", "publisher"])
    g.add_conditional_edges("diagnoser", lambda s: "publisher" if s.get("stop_reason")
                            else "gatekeeper", ["gatekeeper", "publisher"])
    g.add_conditional_edges("gatekeeper", _next("repairer"),
                            ["repairer", "diagnoser", "publisher"])
    g.add_conditional_edges("repairer", _next("publisher"), ["diagnoser", "publisher"])
    g.add_edge("publisher", END)
    return g.compile()


def new_run(project: str, fixture: str = "", publish: bool = False) -> str:
    run_id = time.strftime("%Y%m%d-%H%M%S-") + uuid.uuid4().hex[:4]
    store.add({"id": run_id, "project": project, "fixture": fixture, "publish": publish,
               "status": "queued", "active": "", "created": time.time(), "attempts": 0,
               "events": [], "warnings": [], "cause": "", "diff": "", "risk": None,
               "proof": "", "before": "", "after": "", "note": "", "pr_url": ""})
    return run_id


def run_graph(run_id: str, folder):
    emit(run_id, "orchestrator", "Run started", status="running")
    try:
        build_graph().invoke({"run_id": run_id, "project": folder})
    except Stopped as err:
        emit(run_id, "orchestrator", str(err), status="killed")
    except Exception as err:            # a crash must show in the UI
        emit(run_id, "orchestrator", f"Error: {err}", status="error")
    emit(run_id, "orchestrator", "Run finished", active="")
