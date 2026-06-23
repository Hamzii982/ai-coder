from pathlib import Path
from time import sleep

from rich.align import Align
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table
from rich.text import Text


console = Console()


LOGO = r"""
 █████╗ ██╗    ███████╗███╗   ██╗ ██████╗ ██╗███╗   ██╗███████╗███████╗██████╗
██╔══██╗██║    ██╔════╝████╗  ██║██╔════╝ ██║████╗  ██║██╔════╝██╔════╝██╔══██╗
███████║██║    █████╗  ██╔██╗ ██║██║  ███╗██║██╔██╗ ██║█████╗  █████╗  ██████╔╝
██╔══██║██║    ██╔══╝  ██║╚██╗██║██║   ██║██║██║╚██╗██║██╔══╝  ██╔══╝  ██╔══██╗
██║  ██║██║    ███████╗██║ ╚████║╚██████╔╝██║██║ ╚████║███████╗███████╗██║  ██║
╚═╝  ╚═╝╚═╝    ╚══════╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝╚═╝  ╚═══╝╚══════╝╚══════╝╚═╝  ╚═╝
"""


def print_splash(
    cwd: str,
    model_name: str,
    thread_id: str,
):
    """
    Display startup screen similar to modern AI CLIs.
    """

    console.clear()

    logo = Text(LOGO, style="bold cyan")

    console.print()
    console.print(Align.center(logo))

    title = Text(
        "AI Software Engineer CLI",
        style="bold white"
    )

    console.print(Align.center(title))
    console.print()

    info = Table.grid(padding=(0, 2))
    info.add_column(style="cyan", justify="right")
    info.add_column(style="white")

    info.add_row("Model", model_name)
    info.add_row("Thread", thread_id)
    info.add_row("Workspace", str(Path(cwd).resolve()))

    console.print(
        Panel(
            info,
            title="Session",
            border_style="blue",
            padding=(1, 2),
        )
    )

    console.print()

    with Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[bold white]{task.description}"),
        console=console,
        transient=True,
    ) as progress:

        task = progress.add_task(
            "Initializing agent..."
        )
        sleep(0.6)

        progress.update(task, description="Loading tools...")
        sleep(0.5)

        progress.update(task, description="Loading memory...")
        sleep(0.5)

        progress.update(task, description="Preparing workspace...")
        sleep(0.5)

        progress.update(task, description="Starting session...")
        sleep(0.5)

    console.print(
        Panel(
            "[bold green]✓ Agent ready[/bold green]\n"
            "[dim]Type /help for commands.[/dim]",
            border_style="green",
        )
    )

    console.print()