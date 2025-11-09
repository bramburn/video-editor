from __future__ import annotations

import types
import sys

from src.api_clients.openai_client import OpenAIClient
from src.utils.cost_tracker import CostTracker


class _Usage:
    def __init__(self, prompt_tokens: int, completion_tokens: int):
        self.prompt_tokens = prompt_tokens
        self.completion_tokens = completion_tokens


class _Resp:
    def __init__(self):
        self.usage = _Usage(2000, 0)


class _ChatCompletions:
    def create(self, **kwargs):
        return _Resp()


class _Chat:
    def __init__(self):
        self.completions = _ChatCompletions()


class _FakeOpenAI:
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key
        self.chat = _Chat()


def test_openai_client_cost_tracking(monkeypatch):
    # Inject a fake openai module
    fake_mod = types.ModuleType("openai")
    fake_mod.OpenAI = _FakeOpenAI  # type: ignore[attr-defined]
    sys.modules["openai"] = fake_mod

    ct = CostTracker(daily_budget_usd=0.5)
    client = OpenAIClient(api_key="x", cost_tracker=ct)

    # Provide pricing but do not pass to OpenAI SDK via kwargs (client strips them)
    client.chat(
        model="gpt-test",
        messages=[],
        prompt_cost_per_1k=0.5,
        completion_cost_per_1k=0.5,
    )

    report = ct.get_daily_report()
    assert report["usd_total"] >= 1.0
    assert report["budget_exceeded"] is True

