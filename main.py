import typer, os
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.types import Command

from src.ui.cli import ui
from src.ui.splash import print_splash
from src.utils.indexer import generate_repo_map
from src.utils.info_manager import get_engineer_info_context
from src.utils.handle_command import handle_command
from src.ui.render_todos import render_todos
from src.agent import agent_app
from importlib.resources import files

from src.utils.model_selection import DEFAULT_MODEL, DEFAULT_BUDGET

def load_prompt(name: str, **kwargs) -> str:
    template = (
        files("src.prompts")
        .joinpath(f"{name}.md")
        .read_text(encoding="utf-8")
    )

    return template.format(**kwargs)

app = typer.Typer()

THREAD_ID = "cli-session"  # one thread per CLI run; swap for a uuid if you
                            # want multiple concurrent sessions on disk later
CONFIG = {"configurable": {"thread_id": THREAD_ID, "model_name": DEFAULT_MODEL}}


def run_agent_turn(user_text: str, system_prompt: SystemMessage, current_budget: dict) -> None:
    """
    Streams one full agent turn, handling any number of interrupts along
    the way (a single turn can hit human_gate more than once if the agent
    makes multiple tool calls across loop iterations).
    """
    
    inputs = {
        "messages": [system_prompt, HumanMessage(content=user_text)],
        "budget": current_budget
    }

    while True:
        printer = None
        pending_interrupt = None

        for mode, chunk in agent_app.stream(
            inputs, config=CONFIG, stream_mode=["messages", "updates"]
        ):
            if mode == "messages":
                message_chunk, metadata = chunk
                
                # This drops raw ToolMessage, HumanMessage, and SystemMessage payloads from rendering.
                if message_chunk.__class__.__name__ != "AIMessageChunk":
                    continue
                
                token = getattr(message_chunk, "content", "") or ""
                # Tool-call deltas arrive with empty .content; skip those,
                # only stream actual text tokens.
                if token:
                    if printer is None:
                        printer = ui.agent_turn().__enter__()
                    printer.write(printer.buffer + token)

            elif mode == "updates":
                if "__interrupt__" in chunk:
                    pending_interrupt = chunk["__interrupt__"][0]
                # Tool execution results land here as the "tools" node's
                # update, e.g. chunk == {"tools": {"messages": [ToolMessage(...)]}}
                if "tools" in chunk:
                    for m in chunk["tools"].get("messages", []):
                        t_name = getattr(m, "name", "tool")
                        # Don't dump the raw string contents if it's a huge file read!
                        if t_name in {"read_file", "list_files"}:
                            ui.console.print(f"[green]✓ Calling tool:[/green] {t_name}")
                        else:
                            ui.print_tool_result(t_name, "Operation complete.")

        if printer is not None:
            printer.finish()

        if pending_interrupt is None:
            # Turn is fully done -- no more tool calls pending approval.
            current_state = agent_app.get_state(CONFIG)
            render_todos(current_state.values.get("todos", []))
            break

        tool_calls = pending_interrupt.value.get("tool_calls", [])
        approved_all = True
        for tc in tool_calls:
            danger = tc["name"] not in {"read_file", "list_files", "search"}
            if not ui.request_approval(tc["name"], tc.get("args", {}), danger=danger):
                approved_all = False
                # Don't break: still show every pending tool call to the
                # user even if an earlier one was denied, so they see the
                # full picture of what was queued up.

        resume_value = "approve" if approved_all else "reject"
        # Re-invoke the stream with Command(resume=...) to continue past
        # the interrupt. We loop the outer `while True` because resuming
        # itself returns a fresh stream that may hit another interrupt.
        inputs = Command(resume=resume_value)


@app.command()
def chat():
    """Start an interactive chat session."""
    ui.print_banner()

    state = {"exit": False}
    
    cwd = os.getcwd()
    repo_map = generate_repo_map(cwd)
    engineer_info = get_engineer_info_context(cwd)
    
    print_splash(
        cwd=cwd,
        model_name=CONFIG["configurable"]["model_name"],
        thread_id=THREAD_ID,
    )
    
    # Define our invariant system instructions
    system_prompt = SystemMessage(
        content=load_prompt(
            "software_engineer",
            cwd=cwd,
            repo_map=repo_map,
            engineer_info=engineer_info
        )
    )
    
    state = {"exit": False}

    while True:
        user_prompt = ui.get_user_input()
        
        # 1. Get the current budget from the graph before starting the turn
        current_snapshot = agent_app.get_state(CONFIG)
        current_budget = current_snapshot.values.get("budget") or dict(DEFAULT_BUDGET)
        
        # 2. Block inputs right here if the graph states you're over budget
        if current_budget["total_spent"] >= current_budget["budget_limit"]:
            print("⚠️ Budget exceeded! Use /budget to increase it.")
            continue

        if user_prompt.startswith("/"):
            handle_command(typer, user_prompt, state, system_prompt, CONFIG)
            if state.get("exit"):
                break
            continue

        if not user_prompt.strip():
            continue

        try:
            run_agent_turn(user_prompt, system_prompt, current_budget)
        except Exception as e:
            ui.print_error(f"An error occurred: {e}")

        ui.print_separator()


if __name__ == "__main__":
    app()