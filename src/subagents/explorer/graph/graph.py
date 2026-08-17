from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage, SystemMessage
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import InMemorySaver

from src.utils.model_selection import get_model, DEFAULT_MODEL
from src.subagents.explorer.tools.tool_list import explorer_tool_list


class SubagentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], add_messages]


def _call_subagent_model(state, config=None):
    model_name = (config or {}).get("configurable", {}).get("model_name", DEFAULT_MODEL)
    model = get_model(model_name).bind_tools(explorer_tool_list)
    response = model.invoke(state["messages"])
    return {"messages": [response]}


def _subagent_router(state):
    last_message = state["messages"][-1]
    tool_calls = getattr(last_message, "tool_calls", None)
    return "tools" if tool_calls else END


# No human_gate node here: every tool in explorer_tool_list is read-only
# (see subagent_tools.py), so there is nothing in this graph that
# requires approval. It runs to completion unattended, the way Claude
# Code's Task tool does for its explore subagent.
_workflow = StateGraph(SubagentState)
_workflow.add_node("agent", _call_subagent_model)
_workflow.add_node("tools", ToolNode(explorer_tool_list))

_workflow.add_edge(START, "agent")
_workflow.add_conditional_edges("agent", _subagent_router, {"tools": "tools", END: END})
_workflow.add_edge("tools", "agent")

# InMemorySaver, not the main app's SQLite/DBCheckpointSaver: a subagent
# run is disposable scratch work. It does not need to survive a CLI
# restart, and giving it its own saver instance (rather than sharing the
# parent's) is what keeps its thread fully isolated, per your choice.
subagent_app = _workflow.compile(checkpointer=InMemorySaver())