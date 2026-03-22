"""CLI interface for Agent Trace Viewer."""
from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table
from rich.tree import Tree

from .loader import load_trace
from .pricing import cost_summary, estimate_cost
from .analyzers import find_waste, total_waste_cost

app = typer.Typer(help="Agent Trace Viewer — local-first mission telemetry CLI")
console = Console()

STATUS_COLORS = {"success": "green", "retry": "yellow", "failure": "red"}


def _add_step_to_tree(tree_node: Tree, step, trace) -> None:
    cost = step.cost_usd if step.cost_usd is not None else estimate_cost(
        step.model, step.prompt_tokens, step.completion_tokens
    )
    color = STATUS_COLORS.get(step.status, "white")
    label = (
        f"[bold]{step.id[:12]}[/bold] "
        f"[cyan]{step.agent_role}[/cyan] "
        f"[dim]{step.model}[/dim] "
        f"[{color}]{step.status}[/{color}] "
        f"${cost:.4f} "
        f"[dim]{step.duration_ms}ms[/dim]"
    )
    child_node = tree_node.add(label)
    for child in trace.children_of(step.id):
        _add_step_to_tree(child_node, child, trace)


@app.command()
def tree(mission_file: str = typer.Argument(..., help="Path to mission trace JSON")) -> None:
    """Display hierarchical trace tree."""
    trace = load_trace(mission_file)
    root = Tree(f"[bold magenta]{trace.mission_name}[/bold magenta] ({trace.mission_id})")
    for step in trace.root_steps():
        _add_step_to_tree(root, step, trace)
    console.print(root)


@app.command()
def cost(mission_file: str = typer.Argument(..., help="Path to mission trace JSON")) -> None:
    """Show cost breakdown by agent role and model."""
    trace = load_trace(mission_file)
    summary = cost_summary(trace)

    table_role = Table(title="Cost by Agent Role")
    table_role.add_column("Role", style="cyan")
    table_role.add_column("Steps", justify="right")
    table_role.add_column("Total Tokens", justify="right")
    table_role.add_column("Cost (USD)", justify="right", style="green")

    for role, data in sorted(summary["by_role"].items()):
        table_role.add_row(role, str(data["steps"]), f"{data['total_tokens']:,}", f"${data['total_cost']:.4f}")
    table_role.add_section()
    table_role.add_row("[bold]Total[/bold]", "", "", f"[bold]${summary['grand_total']:.4f}[/bold]")
    console.print(table_role)
    console.print()

    table_model = Table(title="Cost by Model")
    table_model.add_column("Model", style="cyan")
    table_model.add_column("Steps", justify="right")
    table_model.add_column("Total Tokens", justify="right")
    table_model.add_column("Cost (USD)", justify="right", style="green")

    for model, data in sorted(summary["by_model"].items()):
        table_model.add_row(model, str(data["steps"]), f"{data['total_tokens']:,}", f"${data['total_cost']:.4f}")
    table_model.add_section()
    table_model.add_row("[bold]Total[/bold]", "", "", f"[bold]${summary['grand_total']:.4f}[/bold]")
    console.print(table_model)


@app.command()
def highlights(mission_file: str = typer.Argument(..., help="Path to mission trace JSON")) -> None:
    """Show waste highlights: retries, failures, orphans."""
    trace = load_trace(mission_file)
    waste = find_waste(trace)

    if not waste:
        console.print("[green]No waste detected — clean mission![/green]")
        return

    table = Table(title="Waste Highlights")
    table.add_column("Type", style="bold")
    table.add_column("Step ID")
    table.add_column("Agent Role", style="cyan")
    table.add_column("Model", style="dim")
    table.add_column("Cost (USD)", justify="right", style="red")
    table.add_column("Notes")

    type_colors = {"retry": "yellow", "failure": "red", "orphan": "magenta"}
    for h in waste:
        color = type_colors.get(h["type"], "white")
        table.add_row(
            f"[{color}]{h['type']}[/{color}]",
            h["step_id"][:12], h["agent_role"], h["model"],
            f"${h['cost_usd']:.4f}", h["notes"],
        )

    table.add_section()
    total = total_waste_cost(waste)
    table.add_row("[bold]Total waste[/bold]", "", "", "", f"[bold red]${total:.4f}[/bold red]", "")
    console.print(table)


@app.command()
def html(
    mission_file: str = typer.Argument(..., help="Path to mission trace JSON"),
    output: str = typer.Option("report.html", "--output", "-o", help="Output HTML file"),
) -> None:
    """Generate static HTML report."""
    from jinja2 import Environment, FileSystemLoader

    trace = load_trace(mission_file)
    summary = cost_summary(trace)
    waste = find_waste(trace)
    waste_total = total_waste_cost(waste)

    def build_tree_data(step):
        c = step.cost_usd if step.cost_usd is not None else estimate_cost(
            step.model, step.prompt_tokens, step.completion_tokens
        )
        return {
            "id": step.id, "agent_role": step.agent_role, "model": step.model,
            "status": step.status, "cost_usd": c, "duration_ms": step.duration_ms,
            "notes": step.notes,
            "children": [build_tree_data(ch) for ch in trace.children_of(step.id)],
        }

    tree_data = [build_tree_data(s) for s in trace.root_steps()]
    templates_dir = Path(__file__).parent / "templates"
    env = Environment(loader=FileSystemLoader(str(templates_dir)))
    template = env.get_template("report.html.j2")

    html_content = template.render(
        trace=trace, tree_data=tree_data, summary=summary,
        waste=waste, waste_total=waste_total,
    )
    with open(output, "w") as f:
        f.write(html_content)
    console.print(f"[green]Report written to {output}[/green]")


if __name__ == "__main__":
    app()
