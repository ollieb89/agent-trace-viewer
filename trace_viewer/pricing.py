"""Cost estimation for model usage."""
from __future__ import annotations
from .models import MissionTrace, TraceStep

# (input_per_1M, output_per_1M)
MODEL_PRICING: dict[str, tuple[float, float]] = {
    "claude-sonnet": (3.00, 15.00),
    "claude-haiku": (0.25, 1.25),
    "claude-opus": (15.00, 75.00),
    "gemini-2.5-flash": (0.075, 0.30),
    "gpt-5.4-mini": (0.15, 0.60),
}
DEFAULT_PRICING = (1.00, 3.00)


def estimate_cost(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    inp, out = MODEL_PRICING.get(model, DEFAULT_PRICING)
    return (prompt_tokens * inp + completion_tokens * out) / 1_000_000


def _resolved_cost(step: TraceStep) -> float:
    if step.cost_usd is not None:
        return float(step.cost_usd)
    return estimate_cost(step.model, step.prompt_tokens, step.completion_tokens)


def cost_summary(trace: MissionTrace) -> dict:
    """Return {"by_role": {...}, "by_model": {...}, "grand_total": float}."""
    by_role: dict[str, dict] = {}
    by_model: dict[str, dict] = {}
    grand_total = 0.0

    for step in trace.steps:
        cost = _resolved_cost(step)
        tokens = step.prompt_tokens + step.completion_tokens

        for key, bucket in [(step.agent_role, by_role), (step.model, by_model)]:
            if key not in bucket:
                bucket[key] = {"steps": 0, "total_tokens": 0, "total_cost": 0.0}
            bucket[key]["steps"] += 1
            bucket[key]["total_tokens"] += tokens
            bucket[key]["total_cost"] += cost

        grand_total += cost

    return {"by_role": by_role, "by_model": by_model, "grand_total": grand_total}
