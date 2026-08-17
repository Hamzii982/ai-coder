"""
Renders the agent's todo list using Rich. Designed to live in ui.py
alongside your existing console/print_tool_result helpers, or as a
standalone module imported from there -- whichever matches your layout.

Uses rich.console.Console directly rather than assuming a specific
print_* helper signature, since I don't have ui.py's exact API. Swap
`console` for `ui.console` if ui.py already exposes one.
"""
from rich.console import Console
from rich.table import Table

console = Console()

STATUS_STYLES = {
    "completed": ("[green]\u2713[/green]", "dim strike"),
    "in_progress": ("[yellow]\u25cf[/yellow]", "bold yellow"),
    "pending": ("[grey50]\u25cb[/grey50]", "grey50"),
}


def render_todos(todos: list[dict]) -> None:
    """
    Prints the current todo list as a compact Rich table.

    Silently does nothing if the list is empty -- callers don't need to
    check emptiness themselves before calling this (e.g. after every
    agent turn, even on turns that never touched todo_write).
    """
    if not todos:
        return

    table = Table(show_header=False, box=None, padding=(0, 1, 0, 0))
    table.add_column("status", width=2)
    table.add_column("content")

    for item in todos:
        status = item.get("status", "pending")
        content = item.get("content", "")
        marker, style = STATUS_STYLES.get(status, STATUS_STYLES["pending"])
        table.add_row(marker, f"[{style}]{content}[/{style}]")

    console.print(table)


def todos_summary_line(todos: list[dict]) -> str:
    """
    One-line summary for contexts where a full table is too much
    (e.g. a status bar). Not used by default -- available if needed.
    """
    if not todos:
        return ""
    done = sum(1 for t in todos if t.get("status") == "completed")
    total = len(todos)
    return f"Tasks: {done}/{total} complete"