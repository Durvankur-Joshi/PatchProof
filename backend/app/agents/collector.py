from ..events import emit
from ..guard import find_injection
from ..sandbox import get_sandbox
from ..workspace import fresh_copy, list_files, read


def collector(state):
    """Run the tests, then run again to rule out a flaky failure."""
    run_id, project = state["run_id"], state["project"]
    emit(run_id, "collector", "Running the tests")
    sandbox = get_sandbox()
    code, log = sandbox.run(fresh_copy(project))
    if code == 0:
        return {"log": log, "stop_reason": "Tests already pass"}
    if code != 1 and "Error" not in log:
        return {"log": log, "stop_reason": f"Could not run the tests (exit {code})"}
    if sandbox.run(fresh_copy(project))[0] == 0:
        return {"log": log, "stop_reason": "Flaky test: passed on the second run"}
    warnings = find_injection("test output", log)
    for path in list_files(project):
        warnings += find_injection(path, read(project, path))
    emit(run_id, "collector", "Failure reproduced twice", before=log, warnings=warnings)
    return {"log": log, "attempt": 0, "feedback": ""}
