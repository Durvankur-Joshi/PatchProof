from pathlib import PurePosixPath

from .. import config


def check_path(path: str) -> list:
    p = PurePosixPath(path)
    ok = (not p.is_absolute() and ".." not in p.parts and "\\" not in path
          and p.parts[:1] == (config.SOURCE_DIR,) and p.suffix == ".py"
          and p.name != "conftest.py" and not p.name.startswith("test_"))
    return [] if ok else [f"Not allowed to edit {path}"]
