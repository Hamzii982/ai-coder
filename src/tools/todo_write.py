import json
from langchain_core.tools import tool

VALID_STATUSES = {"pending", "in_progress", "completed"}


@tool
def todo_write(todos: list[dict]) -> str:
    """
    Create or update the task list for the current request.

    Pass the FULL list every time, not just the items that changed --
    this call replaces the entire list. Each item is a dict with:
    - content: short description of the task (string)
    - status: one of "pending", "in_progress", "completed"

    Exactly one item should be "in_progress" at a time. Mark an item
    "completed" only after its change has been verified.

    Use this for any task with more than one distinct step. Skip it for
    single-step requests.
    """
    if not isinstance(todos, list):
        return "Error: todos must be a list of {content, status} objects."

    if not todos:
        return "Error: todos list is empty. Pass at least one task, or simply don't call todo_write for single-step tasks."

    in_progress_count = 0
    cleaned = []

    for i, item in enumerate(todos):
        if not isinstance(item, dict):
            return f"Error: item {i} is not an object with content/status fields."

        content = item.get("content")
        status = item.get("status")

        if not content or not isinstance(content, str):
            return f"Error: item {i} is missing a valid 'content' string."

        if status not in VALID_STATUSES:
            return (
                f"Error: item {i} has invalid status '{status}'. "
                f"Must be one of: {', '.join(sorted(VALID_STATUSES))}."
            )

        if status == "in_progress":
            in_progress_count += 1

        cleaned.append({"content": content, "status": status})

    if in_progress_count > 1:
        return (
            f"Error: {in_progress_count} items are marked in_progress. "
            "Exactly one task should be in_progress at a time."
        )

    # Encode as JSON in the returned string so the node can parse it back
    # out of the ToolMessage without re-deriving anything from raw text.
    return json.dumps({"todos": cleaned})