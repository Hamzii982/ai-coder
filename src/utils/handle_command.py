import cmd
import os
from langchain_core.messages import SystemMessage, AIMessage
from src.agent import agent_app
from src.utils.model_selection import list_models, is_valid_model, DEFAULT_MODEL, get_model_cost_spec
from src.ui.render_todos import render_todos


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
    # 1. Fetch current live limits directly from the graph checkpointer memory
    current_graph_state = agent_app.get_state(config)
    graph_budget = current_graph_state.values.get("budget") or {
        "total_spent": 0.0,
        "budget_limit": 5.00,
        "accumulated_tokens": 0
    }

    # Check hard-cap before routing prompts
    cmd_strip = command.strip()
    if not cmd_strip.startswith("/") and graph_budget["total_spent"] >= graph_budget["budget_limit"]:
        typer.secho(
            f"\n⚠️  BUDGET EXCEEDED! Limit: ${graph_budget['budget_limit']:.2f} | Spent: ${graph_budget['total_spent']:.4f}",
            fg=typer.colors.RED, bold=True
        )
        typer.echo("Prompt blocked. Increase your balance threshold via: `/budget <amount>`")
        return True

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
  /status            Show usage token cost calculations & budget caps
  /budget <amount>   Modify maximum expenditure ceiling threshold
  /exit              Exit session
  /todos             Show current todo list
""")
        
        return True
    
    if base == "/status":
        # 1. Fetch the absolute latest verified graph snapshot from the checkpointer
        current_graph_state = agent_app.get_state(config)
        
        # 2. Extract the budget key that our `call_model` node is actively populating
        b = current_graph_state.values.get("budget") or {
            "total_spent": 0.0,
            "budget_limit": 5.00,
            "accumulated_tokens": 0
        }
        
        remaining = max(0.0, b["budget_limit"] - b["total_spent"])
        
        typer.echo("\n--- 📊 CLI OPERATIONAL FINANCES ---")
        typer.echo(f"  • Current Active Model : {config.get('configurable', {}).get('model_name', DEFAULT_MODEL)}")
        typer.echo(f"  • Cumulative Expenses  : ${b['total_spent']:.4f}")
        typer.echo(f"  • Account Limit Cap    : ${b['budget_limit']:.2f}")
        typer.echo(f"  • Safe Remaining Funds : ${remaining:.4f}")
        typer.echo(f"  • Session Total Tokens : {b['accumulated_tokens']:,} tokens\n")
        return True

    if base == "/budget":
        if len(parts) < 2:
            typer.secho("❌ Missing parameter. Usage: /budget <numeric_amount>", fg=typer.colors.RED)
            return True
        try:
            amount = float(parts[1])
            state["budget"]["budget_limit"] = amount
            typer.secho(f"✅ Budget limit successfully configured to: ${amount:.2f}", fg=typer.colors.GREEN)
        except ValueError:
            typer.secho("❌ Invalid numerical amount format. e.g. `/budget 10.00`", fg=typer.colors.RED)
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
    
    if base == "/todos":
        current_state = agent_app.get_state(config)
        todos = current_state.values.get("todos", [])
        if not todos:
            typer.echo("No tasks tracked yet.")
        else:
            render_todos(todos)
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