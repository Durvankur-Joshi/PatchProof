"""Runs pytest inside a container with no network."""
import os
import subprocess
import sys
import uuid
from pathlib import Path

from . import config

PYTEST = ["-m", "pytest", "-q", "-p", "no:cacheprovider"]


class DockerSandbox:
    def run(self, project: Path, target: str = config.TEST_DIR):
        name = f"patchproof-{uuid.uuid4().hex[:8]}"
        cmd = ["docker", "run", "--rm", "--name", name, "--network", "none",
               "--memory", "1g", "--cpus", "1", "--pids-limit", "256",
               "--cap-drop", "ALL", "-e", "PYTHONDONTWRITEBYTECODE=1",
               "-v", f"{project.resolve()}:/work", "-w", "/work"]
        if hasattr(os, "getuid"):
            cmd += ["--user", f"{os.getuid()}:{os.getgid()}"]
        cmd += [config.IMAGE, "python", *PYTEST, target]
        try:
            return _run(cmd)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "kill", name], capture_output=True)
            return 124, "Tests timed out"


class LocalSandbox:
    """NOT isolated. Only for your own demo code while developing."""

    def run(self, project: Path, target: str = config.TEST_DIR):
        env = {k: v for k, v in os.environ.items()
               if not any(w in k for w in ("KEY", "TOKEN", "SECRET"))}
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        try:
            return _run([sys.executable, *PYTEST, target], cwd=project, env=env)
        except subprocess.TimeoutExpired:
            return 124, "Tests timed out"


def _run(cmd, **kwargs):
    r = subprocess.run(cmd, capture_output=True, text=True,
                       timeout=config.TEST_TIMEOUT, **kwargs)
    return r.returncode, (r.stdout + r.stderr)[-6000:]


def get_sandbox():
    return LocalSandbox() if config.SANDBOX == "local" else DockerSandbox()
