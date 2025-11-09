"""Simple in-memory cost tracker for API usage.
Tracks per-service usage and daily totals. No persistence (sprint scope).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Any
from datetime import datetime, timezone, date

from src.config.settings import get_settings


@dataclass
class DailyTotals:
    date: date
    usd: float = 0.0
    details: Dict[str, float] = field(default_factory=dict)  # service -> usd


class CostTracker:
    def __init__(self, daily_budget_usd: float | None = None) -> None:
        settings = get_settings()
        self.daily_budget = daily_budget_usd if daily_budget_usd is not None else settings.budget_daily_limit
        self._current = DailyTotals(date=datetime.now(timezone.utc).date())

    def _rollover_if_needed(self) -> None:
        today = datetime.now(timezone.utc).date()
        if self._current.date != today:
            self._current = DailyTotals(date=today)

    def _add_cost(self, service: str, usd: float) -> None:
        self._rollover_if_needed()
        self._current.usd += usd
        self._current.details[service] = self._current.details.get(service, 0.0) + usd

    # --- OpenAI helpers ---
    def log_openai_usage(
        self,
        *,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        prompt_cost_per_1k: float,
        completion_cost_per_1k: float,
    ) -> Dict[str, Any]:
        """Log token usage for an OpenAI call and compute USD cost.
        Costs are per-1k-tokens. Caller supplies the pricing to decouple code from pricing changes.
        """
        prompt_cost = (prompt_tokens / 1000.0) * prompt_cost_per_1k
        completion_cost = (completion_tokens / 1000.0) * completion_cost_per_1k
        total = prompt_cost + completion_cost
        self._add_cost("openai", total)
        return {
            "service": "openai",
            "model": model,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "cost_usd": round(total, 6),
            "budget_daily_limit": self.daily_budget,
            "budget_exceeded": self._current.usd > self.daily_budget,
        }

    def get_daily_report(self) -> Dict[str, Any]:
        self._rollover_if_needed()
        return {
            "date": self._current.date.isoformat(),
            "usd_total": round(self._current.usd, 6),
            "by_service": {k: round(v, 6) for k, v in self._current.details.items()},
            "budget_daily_limit": self.daily_budget,
            "budget_exceeded": self._current.usd > self.daily_budget,
        }


__all__ = ["CostTracker"]

