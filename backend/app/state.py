"""The state LangGraph passes from agent to agent."""
from typing import TypedDict


class State(TypedDict, total=False):
    run_id: str
    project: str         # folder being repaired
    log: str             # failing test output
    cause: str
    edits: list
    originals: dict
    changed: dict
    feedback: str
    attempt: int
    risk: int
    proof: str
    passed: bool
    stop_reason: str     # set by any agent to end the run
