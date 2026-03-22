# Agent Trace Viewer

Local-first CLI for viewing and analyzing agent mission telemetry.

## Install

```bash
pip install -e .
```

## Commands

### Tree View
Hierarchical trace with status coloring and costs:
```bash
trace tree sample_mission.json
```

### Cost Breakdown
Cost grouped by agent role and model:
```bash
trace cost sample_mission.json
```

### Waste Highlights
Detect retries, failures, and orphaned steps:
```bash
trace highlights sample_mission.json
```

### HTML Report
Generate a self-contained static HTML report:
```bash
trace html sample_mission.json --output report.html
```

## JSON Format

See `sample_mission.json` for the expected trace format. Each trace has:
- `mission_id`, `mission_name`, `created_at`
- `steps[]` — each with `id`, `agent_role`, `model`, `prompt_tokens`, `completion_tokens`, `status`, `timestamp`, `duration_ms`, and optional `parent_id`, `cost_usd`, `notes`
