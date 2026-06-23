import os
from langchain_core.tools import tool

@tool
def create_file(path: str, content: str = "") -> str:
    """
    Create a new file.

    Parameters:
    - path: File path to create.
    - content: Initial file content.

    Fails if the file already exists.
    """
    try:
        resolved_path = os.path.abspath(path)

        if os.path.exists(resolved_path):
            return f"Error: File '{path}' already exists."

        parent_dir = os.path.dirname(resolved_path)

        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)

        with open(resolved_path, "w", encoding="utf-8") as f:
            f.write(content)

        return f"Successfully created file '{path}'."

    except Exception as e:
        return f"Error creating file: {str(e)}"