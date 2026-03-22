"""Data models for mission traces."""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TraceStep:
    id: str
    agent_role: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    status: str  # success | retry | failure
    timestamp: str
    duration_ms: int
    parent_id: Optional[str] = None
    cost_usd: Optional[float] = None
    notes: Optional[str] = None


@dataclass
class MissionTrace:
    mission_id: str
    mission_name: str
    created_at: str
    steps: list[TraceStep] = field(default_factory=list)

    def root_steps(self) -> list[TraceStep]:
        return [s for s in self.steps if s.parent_id is None]

    def children_of(self, step_id: str) -> list[TraceStep]:
        return [s for s in self.steps if s.parent_id == step_id]

    def step_by_id(self, step_id: str) -> Optional[TraceStep]:
        return next((s for s in self.steps if s.id == step_id), None)
