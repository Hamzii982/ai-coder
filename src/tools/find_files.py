import os
import fnmatch
from langchain_core.tools import tool

@tool
def find_files(
    pattern: str,
    root_dir: str = "."
) -> str:
    """
    Find files matching a glob pattern.

    Examples:
    - *.py
    - *.tsx
    - *Controller.php
    - *.test.ts

    Returns matching relative paths.
    """

    exclude_dirs = {
        ".git",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        "dist",
        "build"
    }

    matches = []

    try:
        root_dir = os.path.abspath(root_dir)

        for root, dirs, files in os.walk(root_dir):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            for file in files:
                if fnmatch.fnmatch(file, pattern):
                    rel_path = os.path.relpath(
                        os.path.join(root, file),
                        root_dir
                    )
                    matches.append(rel_path)

        if not matches:
            return f"No files found matching '{pattern}'."

        return "\n".join(sorted(matches))

    except Exception as e:
        return f"Error finding files: {str(e)}"