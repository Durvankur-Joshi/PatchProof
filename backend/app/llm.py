"""Talks to OpenRouter. FakeLLM replays recorded answers for offline runs."""
import json
import os
from pathlib import Path

import requests

from . import config, store

URL = "https://openrouter.ai/api/v1/chat/completions"


class LLMError(Exception):
    pass


def parse_json(text: str) -> dict:
    start = text.find("{")
    if start < 0:
        raise LLMError("The model did not return JSON")
    try:
        return json.JSONDecoder().raw_decode(text[start:])[0]
    except ValueError as err:
        raise LLMError(f"Bad JSON from the model: {err}") from err


class OpenRouterLLM:
    def __init__(self):
        self.key = os.environ["OPENROUTER_API_KEY"]
        names = (os.getenv("OPENROUTER_MODEL"), os.getenv("OPENROUTER_FALLBACK_MODEL"))
        self.models = [m for m in names if m]
        if not self.models:
            raise LLMError("Set OPENROUTER_MODEL in .env")

    def chat(self, messages: list) -> dict:
        error = None
        for model in self.models:
            try:
                store.count_request()
                r = requests.post(
                    URL, headers={"Authorization": f"Bearer {self.key}"},
                    json={"model": model, "messages": messages, "temperature": 0},
                    timeout=90)
                r.raise_for_status()
                return parse_json(r.json()["choices"][0]["message"]["content"] or "")
            except (requests.RequestException, KeyError, IndexError, ValueError, LLMError) as err:
                error = err
        raise LLMError(f"All models failed: {error}")


class FakeLLM:
    def __init__(self, fixture: Path):
        self.answers = json.loads(fixture.read_text(encoding="utf-8"))

    def chat(self, messages: list) -> dict:
        if not self.answers:
            raise LLMError("No recorded answers left")
        return self.answers.pop(0)


_fakes: dict = {}


def get_llm(run_id: str):
    """One model client per run. A demo run can replay recorded answers."""
    fixture = (store.load(run_id) or {}).get("fixture")
    if not fixture:
        return OpenRouterLLM()
    if run_id not in _fakes:
        _fakes[run_id] = FakeLLM(config.ROOT / "fixtures" / fixture)
    return _fakes[run_id]
