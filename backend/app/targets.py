"""Turns a request into a folder: a bundled demo or a public GitHub repo."""
import re
import subprocess
import tempfile
from pathlib import Path

from . import config

DEMOS = {"demo": "demo.json", "demo-refuse": "refuse.json"}
REPO = re.compile(r"https://github\.com/[\w.-]+/[\w.-]+/?")


def resolve(project: str) -> Path:
    if project in DEMOS:
        return config.ROOT / project
    if not REPO.fullmatch(project):
        raise ValueError("Use a demo name or a https://github.com/owner/repo link")
    if config.SANDBOX != "docker":
        raise ValueError("Repo links need the Docker sandbox")
    folder = Path(tempfile.mkdtemp()) / "repo"
    subprocess.run(["git", "clone", "--depth", "1", "-c", "core.symlinks=false",
                    project, str(folder)], check=True, capture_output=True, timeout=90)
    return folder
