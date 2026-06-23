import difflib
from rich.syntax import Syntax
from rich.console import Console

def print_file_diff(filename: str, old_content: str, new_content: str, console: Console):
    """Generates and prints a beautiful git-style diff to the terminal."""
    
    # Split content into lines for difflib
    old_lines = old_content.splitlines(keepends=True)
    new_lines = new_content.splitlines(keepends=True)
    
    # Generate unified diff lines
    diff = difflib.unified_diff(
        old_lines,
        new_lines,
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}"
    )
    
    diff_text = "".join(diff)
    
    if not diff_text.strip():
        console.print(f"[yellow]No visible changes detected in {filename}.[/yellow]")
        return

    # Use Rich's Syntax highligher with the 'diff' lexer for instant git styling
    syntax_diff = Syntax(diff_text, "diff", theme="ansi_dark", line_numbers=False)
    
    console.print(f"\n[bold blue]Proposed Changes for: {filename}[/bold blue]")
    console.print("─" * 40)
    console.print(syntax_diff)
    console.print("─" * 40 + "\n")