import json
from langchain_core.messages import ToolMessage


def sync_todos_node(state):
    """
    Runs immediately after the 'tools' node. Scans the most recent batch
    of ToolMessages for a todo_write result and, if found, merges it into
    state["todos"].

    This exists because ToolNode itself only knows how to append a
    ToolMessage to `messages` -- it has no concept of also updating an
    unrelated state field. Keeping that translation here, in a dedicated
    node, means ToolNode stays the stock LangGraph prebuilt and we don't
    have to hand-roll tool dispatch just to support one stateful tool.
    """
    messages = state["messages"]

    # Walk backwards through the most recent ToolMessages (there can be
    # several if the model made multiple tool calls in one turn).
    for message in reversed(messages):
        if not isinstance(message, ToolMessage):
            break  # we've walked past the latest batch of tool results

        if message.name != "todo_write":
            continue

        try:
            payload = json.loads(message.content)
            todos = payload.get("todos")
            if isinstance(todos, list):
                return {"todos": todos}
        except (json.JSONDecodeError, AttributeError):
            # todo_write returned an error string, not JSON -- nothing to
            # merge, the model will see the error and retry.
            pass

    return {}