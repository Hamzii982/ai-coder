import os
from langchain_core.tools import tool

@tool
def create_directory(path: str) -> str:
    """
    Create a directory recursively.

    Parameters:
    - path: Directory path to create.
    """
    try:
        resolved_path = os.path.abspath(path)

        if os.path.exists(resolved_path):
            return f"Directory '{path}' already exists."

        os.makedirs(resolved_path, exist_ok=True)

        return f"Successfully created directory '{path}'."

    except Exception as e:
        return f"Error creating directory: {str(e)}"