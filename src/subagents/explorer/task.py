import uuid
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from src.subagents.explorer.graph.graph import subagent_app

SUBAGENT_SYSTEM_PROMPT = """You are a focused research subagent operating \
inside a software repository. You were dispatched by a parent agent to \
investigate a specific question or locate specific information.

You have read-only tools: read_file, list_files, grep_search, find_files, \
read_multiple_files, web_search, web_fetch. You cannot edit files, run \
commands, or create anything -- you only investigate and report back.

Be thorough but efficient. When you have enough information to answer \
the task, stop calling tools and write a clear, complete final summary. \
Your final message is the ONLY thing the parent agent will see -- it \
will not see your intermediate tool calls. Include specific file paths, \
line numbers, and concrete findings, not vague descriptions.
"""


@tool
def task(description: str, model_name: str = None) -> str:
    """
    Dispatch a subagent to investigate something, in its own isolated
    context. Use this for open-ended exploration that would otherwise
    burn a lot of your own context window -- e.g. "find where
    authentication is implemented across the codebase" or "research how
    this library's pagination works and summarize the options."

    The subagent has read-only tools (read_file, list_files, grep_search,
    find_files, read_multiple_files, web_search, web_fetch). It cannot
    edit files, run commands, or modify anything. It runs to completion
    on its own and returns a single written summary -- you will not see
    its intermediate steps.

    Use When:
    - You need to search/explore broadly and don't want the intermediate
      grep/read noise to fill up your own context
    - A question requires multiple rounds of searching where you're not
      sure what you're looking for yet
    - You want a research answer (e.g. "how does library X handle Y")
      without doing the search-and-read loop yourself

    Do not use When:
    - You already know exactly which file to read (just use read_file)
    - The task requires editing files or running commands (subagents
      can't do this -- do it yourself)

    Parameters:
    - description: a clear, self-contained description of what to
      investigate. The subagent has no access to your conversation history,
      so include any necessary context directly in this description.
    - model_name: optional override for which model the subagent uses.
      Defaults to the main configured model if omitted.
    """
    if not description or not description.strip():
        return "Error: description must not be empty."

    thread_id = f"subagent-{uuid.uuid4().hex[:8]}"
    config = {"configurable": {"thread_id": thread_id}}
    if model_name:
        config["configurable"]["model_name"] = model_name

    inputs = {
        "messages": [
            SystemMessage(content=SUBAGENT_SYSTEM_PROMPT),
            HumanMessage(content=description.strip()),
        ]
    }

    try:
        final_state = subagent_app.invoke(inputs, config=config)
    except Exception as e:
        return f"Error: subagent failed to complete ({str(e)})."

    messages = final_state.get("messages", [])

    # Walk backwards for the last AIMessage with actual text content --
    # that's the subagent's final summary, not a tool-call-only message.
    for message in reversed(messages):
        if isinstance(message, AIMessage) and getattr(message, "content", ""):
            return message.content

    return "Error: subagent completed but produced no final summary."