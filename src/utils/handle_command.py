import cmd
import os
from langchain_core.messages import SystemMessage
from src.agent import agent_app
from src.utils.model_selection import list_models, is_valid_model, DEFAULT_MODEL


def handle_command(
    typer,
    command: str,
    state: dict,
    system_prompt: SystemMessage,
    config: dict = None
) -> bool:
    """
    Returns True if command was handled.
    Returns False if input should go to LLM.
    """

    cmd = command.strip().lower()
    parts = cmd.split()
    base = parts[0] if parts else ""

    if base == "/help":
        typer.echo("""
Available Commands:
  /help              Show commands
  /clear             Clear chat history
  /history           Show conversation history
  /context           Show current context
  /model             Show current model
  /model list        List available models
  /model <name>      Switch model (e.g. /model sonnet)
  /exit              Exit session
""")
        
        return True

    if base == "/clear":
        # 1. Fetch current state to find existing messages
        current_state = agent_app.get_state(config)
        messages = current_state.values.get("messages", [])

        if messages:
            # 2. In LangGraph, to delete messages, pass a payload mapping the unique
            # message IDs to a RemoveMessage event structure or empty payloads.
            # Alternately, the safest standard way to hard-reset a thread checkpoint
            # is to overwrite the state directly with an update:
            agent_app.update_state(
                config,
                {"messages": [system_prompt]},
                as_node="__start__",  # Truncates history back to base inputs
            )

        typer.secho(
            "Conversation history reset back to system defaults.",
            fg=typer.colors.GREEN,
        )
        return True

    if base == "/history":
        typer.echo("\n--- Conversation History ---\n")

        # Pull the accurate historical record directly from the graph checkpoint memory
        current_state = agent_app.get_state(config)
        messages = current_state.values.get("messages", [])

        # Filter out system message so we only show the dialog
        chat_messages = [m for m in messages if not isinstance(m, SystemMessage)]

        if not chat_messages:
            typer.echo("[No conversation history yet]")
        else:
            for msg in chat_messages:
                role = msg.__class__.__name__.replace("Message", "")
                # Skip printing long, ugly raw strings if a tool/AI response payload is empty
                content = getattr(msg, "content", "") or ""
                if content:
                    typer.echo(f"[{role}]: {content}\n")
        return True

    if base == "/context":
        # Display the operational context strings currently injected into the System Prompt
        current_state = agent_app.get_state(config)
        total_messages = len(current_state.values.get("messages", []))
        current_model = config.get("configurable", {}).get("model_name", DEFAULT_MODEL)

        typer.echo(f"Active Thread Messages in Memory: {total_messages}")
        typer.echo(f"Active Model: {current_model}")
        typer.echo("\n--- Loaded System Prompt Baseline ---")
        typer.echo(system_prompt.content)
        return True
    
    if base == "/model":
        return _handle_model_command(typer, parts, config)
    
    if base in ["/exit", "/quit", "/q"]:
        typer.echo("Goodbye!")
        state["exit"] = True
        return True

    typer.secho(f"Unknown command: {base}. Type /help for a list.", fg=typer.colors.RED)
    return False


def _handle_model_command(typer, parts: list[str], config: dict) -> bool:
    configurable = config.setdefault("configurable", {})

    # `/model` alone -> show current
    if len(parts) == 1:
        current = configurable.get("model_name", DEFAULT_MODEL)
        typer.secho(f"Current model: {current}", fg=typer.colors.CYAN)
        return True

    arg = parts[1]

    if arg == "list":
        typer.echo("\nAvailable models:\n")
        for alias, provider in list_models():
            typer.echo(f"  {alias:<18} ({provider})")
        typer.echo("")
        return True

    if not is_valid_model(arg):
        typer.secho(
            f"Unknown model '{arg}'. Run /model list to see options.",
            fg=typer.colors.RED,
        )
        return True

    # Mutate CONFIG in place -- main.py and agent.py both hold a reference
    # to the same dict, so this is visible immediately on the next turn.
    configurable["model_name"] = arg
    typer.secho(f"Switched to model: {arg}", fg=typer.colors.GREEN)
    return True
