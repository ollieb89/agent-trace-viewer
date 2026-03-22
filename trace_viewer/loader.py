import json
from pathlib import Path

from .models import MissionTrace, TraceStep


def load_trace(path: str) -> MissionTrace:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    steps: list[TraceStep] = []
    for raw in data.get("steps", []):
        steps.append(
            TraceStep(
                id=raw["id"],
                parent_id=raw.get("parent_id"),
                agent_role=raw["agent_role"],
                model=raw["model"],
                prompt_tokens=raw["prompt_tokens"],
                completion_tokens=raw["completion_tokens"],
                cost_usd=raw.get("cost_usd"),
                status=raw["status"],
                timestamp=raw["timestamp"],
                duration_ms=raw["duration_ms"],
                notes=raw.get("notes"),
            )
        )

    return MissionTrace(
        mission_id=data["mission_id"],
        mission_name=data["mission_name"],
        created_at=data["created_at"],
        steps=steps,
    )


def find_trace(mission_id: str, traces_dir: str = "~/.agent-traces") -> Path:
    directory = Path(traces_dir).expanduser()
    candidate = directory / f"{mission_id}.json"
    if candidate.exists():
        return candidate
    raise FileNotFoundError(f"Mission trace not found for {mission_id} in {directory}")
