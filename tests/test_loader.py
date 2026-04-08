import json
import pytest
from trace_viewer.loader import load_trace
from trace_viewer.models import MissionTrace

def test_load_trace(tmp_path):
    trace_data = {
        "mission_id": "m-123",
        "mission_name": "Test Mission",
        "created_at": "2026-04-06T00:00:00Z",
        "steps": [
            {
                "id": "s-1",
                "agent_role": "executor",
                "model": "gpt-5.4-mini",
                "prompt_tokens": 100,
                "completion_tokens": 50,
                "status": "success",
                "timestamp": "2026-04-06T00:01:00Z",
                "duration_ms": 1500
            }
        ]
    }
    p = tmp_path / "trace.json"
    p.write_text(json.dumps(trace_data))
    
    trace = load_trace(str(p))
    assert isinstance(trace, MissionTrace)
    assert trace.mission_id == "m-123"
    assert len(trace.steps) == 1
    assert trace.steps[0].id == "s-1"
