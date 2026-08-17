# src/ui/cli.py

from contextlib import contextmanager
import os

from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.live import Live
from rich.markdown import Markdown
from rich.text import Text
from src.ui.diff import print_file_diff


console = Console()


class AgentPrinter:
    """
    Streams agent tokens to the terminal.
    """

    def __init__(self):
        self.buffer = ""
        # Create a text object initialized with the prefix
        self.text_obj = Text("Assistant: ", style="cyan")

        # Start the Live display rendering loop.
        # auto_refresh=False gives us manual control when write() triggers.
        self.live = Live(self.text_obj, console=console, auto_refresh=False)
        self.live.start()

    def write(self, text: str):
        new_text = text[len(self.buffer):]
        self.buffer = text

        # Append just the new text chunk to our live render object
        self.text_obj.append(new_text, style="default")
        
        # Force the screen to refresh the exact same line
        self.live.refresh()

    def finish(self):
        # Safely shut down the live display engine
        self.live.stop()
        console.print()  # Final clean newline


class CLIUI:
    def __init__(self):
        self.console = console

    def print_banner(self):
        self.console.rule("[bold blue]AI Agent CLI[/bold blue]")

    def get_user_input(self):
        return Prompt.ask("[green]You[/green]")

    def print_error(self, message):
        self.console.print(
            f"[bold red]Error:[/bold red] {message}"
        )

    def print_separator(self):
        self.console.rule()

    def print_tool_result(self, tool_name, result):
        self.console.print(
            f"[yellow]Tool:[/yellow] {tool_name}"
        )
        self.console.print(result)
        self.console.print()

    def request_approval(self, tool, args, danger=False):
        style = "red" if danger else "yellow"

        self.console.print(
            f"\n[{style}]Tool Request[/{style}]"
        )

        self.console.print(
            f"[bold]Tool:[/bold] {tool}"
        )

        self.console.print(
            f"[bold]Arguments:[/bold] {args}"
        )
        
        # --- NEW VISUALIZATION LOGIC ---
        # Intercept tools that modify code files
        if tool in {"edit_file", "create_file"}:
            filepath = args.get("path") or args.get("filename") or args.get("filepath")
            new_content = args.get("content") or args.get("code")
            
            if filepath and os.path.exists(filepath):
                with open(filepath, "r", encoding="utf-8") as f:
                    old_content = f.read()

                # If it's a target line replacement tool, compute the preview content
                if tool == "edit_file_lines":
                    start = args.get("start_line")
                    end = args.get("end_line")
                    repl = args.get("replacement_code", "")
                    
                    lines = old_content.splitlines()
                    # Adjust line numbers to 0-indexed arrays safely
                    if start and end:
                        lines[start-1:end] = [repl]
                    new_content = "\n".join(lines)
                    
                elif tool == "edit_file":
                    old_text = args.get("old_text", "")
                    new_text = args.get("new_text", "")
                    new_content = old_content.replace(old_text, new_text)
                else:
                    new_content = args.get("content") or args.get("code") or ""

                # Render the clean visualization
                print_file_diff(filepath, old_content, new_content, self.console)
        # --------------------------------

        if danger:
            self.console.print(
                "[red]This tool may modify files or execute actions.[/red]"
            )

        return Confirm.ask(
            "Approve this tool call?",
            default=True
        )

    @contextmanager
    def agent_turn(self):
        printer = AgentPrinter()
        yield printer


ui = CLIUI()