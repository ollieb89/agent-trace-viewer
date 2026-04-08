from trace_viewer.analyzers import find_waste
from trace_viewer.models import MissionTrace, TraceStep

def test_find_waste():
    trace = MissionTrace(
        mission_id="m-1", mission_name="Test", created_at="now",
        steps=[
            TraceStep(
                id="s-1", agent_role="dev", model="gpt-5.4-mini",
                prompt_tokens=100, completion_tokens=50,
                status="retry", timestamp="now", duration_ms=100,
                notes="Network error"
            ),
            TraceStep(
                id="s-2", agent_role="dev", model="gpt-5.4-mini",
                prompt_tokens=100, completion_tokens=50,
                status="failure", timestamp="now", duration_ms=100
            )
        ]
    )
    waste = find_waste(trace)
    assert len(waste) == 2
    assert waste[0]["type"] == "retry"
    assert waste[1]["type"] == "failure"
