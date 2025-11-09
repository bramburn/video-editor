"""OpenAI client wrapper with optional cost tracking.
Avoids importing the SDK at module import time.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from src.config.settings import get_settings
from src.utils.cost_tracker import CostTracker


class OpenAIClient:
    def __init__(self, api_key: Optional[str] = None, *, cost_tracker: Optional[CostTracker] = None) -> None:
        settings = get_settings()
        self.api_key = api_key or settings.openai_api_key
        self.cost_tracker = cost_tracker
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is missing. See .env.example")

    def chat(self, *, model: str, messages: List[Dict[str, str]], **kwargs: Any) -> Any:
        """Create a chat completion.
        Relies on the `openai` package if available. Raises ImportError if not installed.
        """
        try:
            from openai import OpenAI  # type: ignore
        except Exception as e:
            raise ImportError("openai SDK not installed. Install with `uv add openai`.") from e

        # Extract optional pricing before calling the SDK so we don't pass unknown kwargs to OpenAI
        prompt_cost = kwargs.pop("prompt_cost_per_1k", None)
        completion_cost = kwargs.pop("completion_cost_per_1k", None)

        client = OpenAI(api_key=self.api_key)
        resp = client.chat.completions.create(model=model, messages=messages, **kwargs)

        # Optional cost tracking (caller must provide pricing)
        if self.cost_tracker is not None:
            usage = getattr(resp, "usage", None)
            if usage is not None:
                prompt_tokens = getattr(usage, "prompt_tokens", 0)
                completion_tokens = getattr(usage, "completion_tokens", 0)
                if isinstance(prompt_cost, (int, float)) and isinstance(completion_cost, (int, float)):
                    self.cost_tracker.log_openai_usage(
                        model=model,
                        prompt_tokens=prompt_tokens,
                        completion_tokens=completion_tokens,
                        prompt_cost_per_1k=float(prompt_cost),
                        completion_cost_per_1k=float(completion_cost),
                    )
        return resp


__all__ = ["OpenAIClient"]

