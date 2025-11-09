from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, Dict, List


class Step(Protocol):
    name: str

    def run(self, context: Dict[str, Any]) -> None:  # may mutate context
        ...


@dataclass
class Pipeline:
    steps: List[Step] = field(default_factory=list)

    def add(self, step: Step) -> "Pipeline":
        self.steps.append(step)
        return self

    def execute(self, context: Dict[str, Any] | None = None) -> Dict[str, Any]:
        ctx: Dict[str, Any] = {} if context is None else dict(context)
        history: List[str] = []
        for step in self.steps:
            history.append(step.name)
            try:
                step.run(ctx)
            except Exception as e:
                ctx.setdefault("errors", []).append({"step": step.name, "error": str(e)})
                ctx["failed_step"] = step.name
                break
        ctx["history"] = history
        return ctx

