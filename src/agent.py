from typing import Annotated, Sequence, TypedDict
from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from src.nodes.llm_call import call_model
from src.tools.tool_list import tool_list

class AgentState(TypedDict):
    # add_messages means new messages are appended, not overwritten
    messages: Annotated[Sequence[BaseMessage], add_messages]
    

# 1. Initialize the Graph
workflow = StateGraph(AgentState)

# 2. Add the Nodes
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(tool_list))

# 3. Set the Entry Point
workflow.add_edge(START, "agent")

# 4. Add Conditional Logic
# If the LLM says "Use a tool", go to 'tools'. If it says "I'm done", go to END.
workflow.add_conditional_edges(
    "agent",
    tools_condition, 
)

# 5. Loop back from tools to the agent
workflow.add_edge("tools", "agent")

# 6. Compile
agent_app = workflow.compile()