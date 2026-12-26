"""Checks the proposal in memory against the rules, then scores its risk."""
from .. import config, workspace
from ..events import emit
from ..guard import check_cheats, check_imports, check_path, check_secrets


def apply_in_memory(project, edits):
    originals, changed = {}, {}
    allowed = workspace.list_files(project)
    for edit in edits:
        try:
            path, find, replace = edit["path"], edit["find"], edit["replace"]
            if check_path(path):
                return {}, {}, check_path(path)
            if path not in allowed:
                return {}, {}, [f"File does not exist: {path}"]
            originals.setdefault(path, (project / path).read_text(encoding="utf-8"))
            current = changed.get(path, originals[path])
            if not find or current.count(find) != 1:
                return {}, {}, ["Edit text must match exactly once"]
            changed[path] = current.replace(find, replace)
        except (KeyError, TypeError, AttributeError):
            return {}, {}, ["Edit is not in the expected format"]
    return originals, changed, []


def risk_score(diff: str, files: int) -> int:
    lines = sum(1 for x in diff.splitlines()
                if x[:1] in "+-" and x[:3] not in ("+++", "---"))
    return min(100, 5 * files + 2 * lines)


def reject(state, problems):
    message = "; ".join(problems)[:400]
    emit(state["run_id"], "gatekeeper", f"Rejected: {message}")
    update = {"passed": False, "changed": {},
              "feedback": "Your fix was rejected:\n" + "\n".join(problems)}
    if state["attempt"] >= config.MAX_ATTEMPTS:
        update["stop_reason"] = "No acceptable fix after all attempts"
    return update


def gatekeeper(state):
    project = state["project"]
    originals, changed, problems = apply_in_memory(project, state["edits"])
    if not problems:
        tests = "\n".join((project / p).read_text(encoding="utf-8")
                          for p in workspace.list_files(project) if p.startswith("tests/"))
        for path, new in changed.items():
            old = originals[path]
            problems += (check_cheats(old, new, tests) + check_imports(old, new)
                         + check_secrets(old, new))
    if problems:
        return reject(state, problems)
    diff = workspace.diff(originals, changed)
    risk = risk_score(diff, len(changed))
    emit(state["run_id"], "gatekeeper", f"Allowed. Risk {risk}/100", diff=diff, risk=risk)
    return {"originals": originals, "changed": changed, "risk": risk, "passed": True}
