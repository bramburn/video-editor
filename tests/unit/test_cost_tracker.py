from __future__ import annotations

from src.utils.cost_tracker import CostTracker


def test_cost_tracker_budget_exceeded():
    ct = CostTracker(daily_budget_usd=1.0)
    # First call costs exactly $1.00
    ct.log_openai_usage(
        model="gpt-test",
        prompt_tokens=2000,
        completion_tokens=0,
        prompt_cost_per_1k=0.5,
        completion_cost_per_1k=0.5,
    )
    report = ct.get_daily_report()
    assert report["usd_total"] >= 1.0
    assert report["budget_exceeded"] is False

    # Second call adds $0.05 and should exceed budget
    ct.log_openai_usage(
        model="gpt-test",
        prompt_tokens=0,
        completion_tokens=100,
        prompt_cost_per_1k=0.5,
        completion_cost_per_1k=0.5,
    )
    report2 = ct.get_daily_report()
    assert report2["usd_total"] > 1.0
    assert report2["budget_exceeded"] is True

