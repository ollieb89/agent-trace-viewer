"""Waste and anomaly detection."""
from __future__ import annotations
from .models import MissionTrace
from .pricing import _resolved_cost


def find_waste(trace: MissionTrace) -> list[dict]:
    step_ids = {s.id for s in trace.steps}
    highlights = []

    for step in trace.steps:
        cost = _resolved_cost(step)
        if step.status == "retry":
            highlights.append({"type": "retry", "step_id": step.id, "agent_role": step.agent_role,
                                "model": step.model, "cost_usd": cost, "notes": step.notes or "Retried step"})
        elif step.status == "failure":
            highlights.append({"type": "failure", "step_id": step.id, "agent_role": step.agent_role,
                                "model": step.model, "cost_usd": cost, "notes": step.notes or "Failed step"})
        if step.parent_id and step.parent_id not in step_ids:
            highlights.append({"type": "orphan", "step_id": step.id, "agent_role": step.agent_role,
                                "model": step.model, "cost_usd": cost,
                                "notes": f"Parent {step.parent_id} not found in trace"})
    return highlights


def total_waste_cost(highlights: list[dict]) -> float:
    return sum(h["cost_usd"] for h in highlights)
