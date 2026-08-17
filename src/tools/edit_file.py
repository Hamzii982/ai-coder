import os
from langchain_core.tools import tool


@tool
def edit_file(path: str, old_text: str, new_text: str) -> str:
    """
    Surgically replace a specific block of text in a file with new text.

    'old_text' must match the file content EXACTLY (including whitespace,
    indentation, and newlines) -- copy it verbatim from a prior read_file
    call. If 'old_text' appears more than once in the file, this tool will
    fail for safety; include more surrounding lines to make it unique.

    Use this for targeted edits to part of a file. To create a new file or
    replace one entirely, use create_file instead.

    Parameters:
    - path: The relative or absolute path to the file.
    - old_text: The exact existing text to find and replace.
    - new_text: The text to replace it with.
    """
    try:
        resolved_path = os.path.abspath(path)

        if not os.path.exists(resolved_path):
            return f"Error: File '{path}' not found at '{resolved_path}'."

        if os.path.isdir(resolved_path):
            return f"Error: '{path}' is a directory, not a file."

        with open(resolved_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Safety check 1: exact match must exist
        occurrence_count = content.count(old_text)

        if occurrence_count == 0:
            return (
                f"Error: Could not find the exact text in '{path}'. "
                "Make sure your indentation, spacing, and newlines match "
                "what read_file returned -- copy old_text verbatim rather "
                "than retyping it."
            )

        # Safety check 2: match must be unique
        if occurrence_count > 1:
            return (
                f"Error: The text you provided appears {occurrence_count} "
                f"times in '{path}'. Include more surrounding lines in "
                "old_text so it uniquely identifies one location."
            )

        # Safety check 3: no-op edit (old_text == new_text)
        if old_text == new_text:
            return (
                "Error: old_text and new_text are identical -- nothing to "
                "change. Did you mean to edit something else?"
            )

        new_content = content.replace(old_text, new_text)

        with open(resolved_path, "w", encoding="utf-8") as f:
            f.write(new_content)

        return f"SUCCESS: Updated '{path}'. Run tests now to verify the change."

    except UnicodeDecodeError:
        return f"Error: '{path}' is not a UTF-8 text file (likely binary)."
    except Exception as e:
        return f"Error editing '{path}': {str(e)}"