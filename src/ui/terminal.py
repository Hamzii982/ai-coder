# src/ui/terminal.py
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.text import Text
from threading import Lock

class TerminalUI:
    def __init__(self):
        self.console = Console()
        self.status = "Idle"
        self.lock = Lock()
        self.live_obj = None

    def set_status(self, text: str):
        with self.lock:
            self.status = text

    def render(self):
        return Panel(
            Text(self.status, style="bold cyan"),
            title="Agent Status",
            border_style="blue"
        )

    def start(self):
        self.live_obj = Live(
            self.render(),
            refresh_per_second=10,
            console=self.console
        )
        self.live_obj.__enter__()

    def stop(self):
        if self.live_obj:
            self.live_obj.__exit__(None, None, None)
            self.live_obj = None

    def update(self):
        if self.live_obj:
            self.live_obj.update(self.render())