"""Writes the PR description or the stop note. Opens a PR only when asked."""
import os
import subprocess
import tempfile
from pathlib import Path

from .. import store
from ..events import emit


def _cmd(cwd, *args):
    r = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"{' '.join(args[:2])} failed: {r.stderr.strip()[-200:]}")
    return r.stdout.strip()


def open_pull_request(state, body) -> str:
    """Commit in a separate git worktree, so your checkout is never touched."""
    project = state["project"].resolve()
    repo = Path(_cmd(project, "git", "rev-parse", "--show-toplevel"))
    base = os.getenv("FAILED_BRANCH") or _cmd(repo, "git", "branch", "--show-current")
    branch = f"agentic-fix/{state['run_id']}"
    tree = Path(tempfile.mkdtemp()) / "tree"
    _cmd(repo, "git", "worktree", "add", "-b", branch, str(tree), "HEAD")
    try:
        for path, content in state["changed"].items():
            (tree / project.relative_to(repo) / path).write_text(content, encoding="utf-8")
        _cmd(tree, "git", "commit", "-am", f"fix: {state['cause'][:60]}")
        _cmd(tree, "git", "push", "-u", "origin", branch)
        return _cmd(tree, "gh", "pr", "create", "--base", base, "--head", branch,
                    "--title", "PatchProof fix", "--body", body)
    finally:
        _cmd(repo, "git", "worktree", "remove", "--force", str(tree))


def publisher(state):
    run_id = state["run_id"]
    if state.get("stop_reason"):
        note = f"# Stopped\n\n{state['stop_reason']}\n\n{state.get('cause', '')}"
        emit(run_id, "publisher", "Wrote a stop note", status="stopped", note=note)
        return {}
    status = "fixed" if state["proof"].startswith("proven") else "review"
    note = (f"# PatchProof fix\n\n## Cause\n{state['cause']}\n\n## Risk\n{state['risk']}/100\n\n"
            f"## Proof\n{state['proof']}\n\nA human must review before merging.")
    emit(run_id, "publisher", "Wrote the PR description", status=status, note=note)
    if store.load(run_id).get("publish"):
        url = open_pull_request(state, note)
        emit(run_id, "publisher", "Opened a pull request", pr_url=url)
    return {}
