"""Run without the web app (used by GitHub Actions)."""
import sys

from . import config, store
from .graph import new_run, run_graph

if __name__ == "__main__":
    args = sys.argv[1:]
    folder = next((a for a in args if not a.startswith("--")), "demo")
    run_id = new_run(folder, publish="--publish" in args)
    run_graph(run_id, config.ROOT / folder)
    run = store.load(run_id)
    print(run["status"], run["pr_url"], "\n" + run["note"])
    sys.exit(0 if run["status"] in ("fixed", "review") else 1)
