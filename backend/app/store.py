"""Run state in Redis, shared by the API and the worker. memory:// is for tests."""
import json
import time

from . import config


class MemoryRedis:
    def __init__(self):
        self.data = {}

    def get(self, k):
        return self.data.get(k)

    def set(self, k, v):
        self.data[k] = v

    def delete(self, k):
        self.data.pop(k, None)

    def incr(self, k):
        self.data[k] = int(self.data.get(k, 0)) + 1
        return self.data[k]

    def lpush(self, k, v):
        self.data.setdefault(k, []).insert(0, v)

    def lrange(self, k, a, b):
        return self.data.get(k, [])[a: b + 1]


if config.REDIS_URL.startswith("memory"):
    db = MemoryRedis()
else:
    import redis
    db = redis.Redis.from_url(config.REDIS_URL, decode_responses=True)


def save(run: dict):
    db.set(f"run:{run['id']}", json.dumps(run))


def load(run_id: str):
    raw = db.get(f"run:{run_id}")
    return json.loads(raw) if raw else None


def add(run: dict):
    save(run)
    db.lpush("runs", run["id"])


def recent(limit=30):
    return [r for r in (load(i) for i in db.lrange("runs", 0, limit - 1)) if r]


def _today():
    return "llm:" + time.strftime("%Y-%m-%d", time.gmtime())


def count_request():
    db.incr(_today())


def requests_today() -> int:
    return int(db.get(_today()) or 0)


def stop_requested() -> bool:
    return db.get("stop") == "1"


def set_stop(on: bool):
    db.set("stop", "1") if on else db.delete("stop")
