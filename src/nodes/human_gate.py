from langchain_core.messages import ToolMessage
from langgraph.types import interrupt

def human_gate_node(state):
    """
    Pauses the graph and hands control back to the caller (main.py) whenever
    the last AI message contains tool calls. Resumed via:

        agent_app.invoke(Command(resume="approve"), config=config)
        agent_app.invoke(Command(resume="reject"), config=config)

    Deliberately contains NO print()/input() -- this node has to work the
    same way whether it's driven by the CLI, a test, or a future web/API
    frontend. All rendering and prompting belongs in main.py / ui.py.
    """
    last_message = state["messages"][-1]

    tool_calls = getattr(last_message, "tool_calls", None)

    if not tool_calls:
        return state

    # This call PAUSES execution here. Whatever payload is passed gets
    # surfaced to the caller as the interrupt's `.value`, so the CLI knows
    # exactly what it's approving without re-deriving it from state.
    decision = interrupt({"tool_calls": tool_calls})

    if decision != "approve":
        # Create a ToolMessage for EVERY tool call OpenAI tried to make
        rejection_messages = [
            ToolMessage(
                content="Tool execution rejected/cancelled by user.",
                tool_call_id=tc["id"]
            )
            for tc in tool_calls
        ]
        
        return {
            "messages": rejection_messages, # LangGraph will append these automatically
            "rejected": True,
        }

    return {"rejected": False}