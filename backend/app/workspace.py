"""Disposable copies of the target project. The original is never tested or edited."""
import difflib
import shutil
import tempfile
from pathlib import Path

from . import config

IGNORE = shutil.ignore_patterns(".git", ".env", ".venv", "__pycache__", "runs")


def fresh_copy(project: Path) -> Path:
    work = Path(tempfile.mkdtemp(prefix="patchproof-")) / "work"
    shutil.copytree(project, work, symlinks=True, ignore=IGNORE)
    return work


def list_files(project: Path) -> list:
    found = []
    for folder in (config.SOURCE_DIR, config.TEST_DIR):
        for p in sorted((project / folder).rglob("*.py")):
            if not p.is_symlink():
                found.append(p.relative_to(project).as_posix())
    return found


def read(project: Path, path: str) -> str:
    if path not in list_files(project):      # only listed files can be read
        return f"No such file: {path}"
    return (project / path).read_text(encoding="utf-8")[:8000]


def diff(originals: dict, changed: dict) -> str:
    lines = []
    for path, new in changed.items():
        lines += difflib.unified_diff(
            originals[path].splitlines(), new.splitlines(),
            f"a/{path}", f"b/{path}", lineterm="")
    return "\n".join(lines)
