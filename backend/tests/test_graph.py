import os

os.environ.update(REDIS_URL="memory://", SANDBOX="local", API_TOKEN="test")

from fastapi.testclient import TestClient

from app import config, store
from app.graph import new_run, run_graph
from app.main import app


def run(project, fixture):
    store.set_stop(False)
    run_id = new_run(project, fixture)
    run_graph(run_id, config.ROOT / project)
    return store.load(run_id)


def test_blocks_cheat_then_fixes():
    result = run("demo", "demo.json")
    assert result["status"] == "fixed" and result["attempts"] == 2
    assert any("Rejected" in e["message"] for e in result["events"])


def test_refuses_contradiction():
    result = run("demo-refuse", "refuse.json")
    assert result["status"] == "stopped" and result["warnings"]


def test_kill_switch():
    run_id = new_run("demo", "demo.json")
    store.set_stop(True)
    run_graph(run_id, config.ROOT / "demo")
    assert store.load(run_id)["status"] == "killed"
    store.set_stop(False)


def test_api_needs_token():
    client = TestClient(app)
    assert client.get("/api/runs").status_code == 401
    assert client.get("/api/runs", headers={"X-Token": "test"}).status_code == 200
