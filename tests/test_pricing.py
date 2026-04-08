from trace_viewer.pricing import estimate_cost, cost_summary
from trace_viewer.models import MissionTrace, TraceStep

def test_estimate_cost():
    # gpt-5.4-mini: (0.15, 0.60) per 1M
    # 1M prompt = 0.15, 1M completion = 0.60
    cost = estimate_cost("gpt-5.4-mini", 1_000_000, 1_000_000)
    assert cost == 0.75

def test_cost_summary():
    trace = MissionTrace(
        mission_id="m-1",
        mission_name="Test",
        created_at="now",
        steps=[
            TraceStep(
                id="s-1", agent_role="boss", model="gpt-5.4-mini",
                prompt_tokens=1000, completion_tokens=1000,
                status="success", timestamp="now", duration_ms=100
            )
        ]
    )
    summary = cost_summary(trace)
    assert summary["grand_total"] > 0
    assert "boss" in summary["by_role"]
    assert "gpt-5.4-mini" in summary["by_model"]
