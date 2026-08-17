from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from src.nodes.llm_call import call_model
from src.nodes.human_gate import human_gate_node
from src.nodes.sync_todos import sync_todos_node
from langgraph.checkpoint.memory import InMemorySaver
from src.tools.tool_list import tool_list

# Define a structured type for your budget dictionary
class BudgetDict(TypedDict):
    total_spent: float
    budget_limit: float
    accumulated_tokens: int

class AgentState(TypedDict):
    # add_messages means new messages are appended, not overwritten
    messages: Annotated[Sequence[BaseMessage], add_messages]
    
    rejected: bool
    
    todos: list[dict]
    
    budget: BudgetDict
    
# --- NEW: Router from Agent to either human_gate, tools, or END ---
def agent_router(state):
    last_message = state["messages"][-1]
    tool_calls = getattr(last_message, "tool_calls", None)

    if not tool_calls:
        return END
    
    budget = state.get("budget") or {}
    if budget.get("total_spent", 0.0) >= budget.get("budget_limit", float("inf")):
        return END

    # Define your whitelist of completely automatic, safe tools
    SAFE_TOOLS = {"read_file", "list_files", "search"}

    # Check if ANY requested tool call requires authorization
    for tc in tool_calls:
        if tc["name"] not in SAFE_TOOLS:
            # Found a dangerous tool (e.g., write_file, execute_command) -> Go to Gate
            return "human_gate"
            
    # All requested tools are safe -> Skip the gate entirely and go straight to execution!
    return "tools"
    
def gate_router(state):
    if state.get("rejected"):
        # User said no -- send control back to the LLM so it can react
        # to the rejection (apologize, try a different approach, ask a
        # clarifying question, etc.) instead of silently ending the turn.
        return "agent"

    return "tools"

# 1. Initialize the Graph
workflow = StateGraph(AgentState)

# 2. Add the Nodes
workflow.add_node("agent", call_model)
workflow.add_node("sync_todos", sync_todos_node)
workflow.add_node("tools", ToolNode(tool_list))
workflow.add_node("human_gate", human_gate_node)

# 3. Set the Entry Point
workflow.add_edge(START, "agent")

# Route conditionally out of the agent based on tool safety profile
workflow.add_conditional_edges(
    "agent",
    agent_router,
    {
        "human_gate": "human_gate",
        "tools": "tools",
        END: END
    }
)

# If the gate passes, go to tools (or back to agent if rejected)
workflow.add_conditional_edges(
    "human_gate",
    gate_router,
    {
        "agent": "agent",
        "tools": "tools"
    }
)

# 4. Loop back from tools to the agent
workflow.add_edge("tools", "sync_todos")
workflow.add_edge("sync_todos", "agent")

# 5. Compile with a checkpointer -- REQUIRED for interrupt()/Command(resume=...)
# to work. Without a checkpointer, the graph has nowhere to persist state
# across the pause, and resuming will raise an error.
#
# InMemorySaver is fine for a single CLI session (state lives only as long
# as the process runs). Swap for SqliteSaver/PostgresSaver if you need
# sessions to survive a restart.
checkpointer = InMemorySaver()
agent_app = workflow.compile(checkpointer=checkpointer)