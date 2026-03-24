import os
from langchain_core.tools import tool

@tool
def replace_str(path: str, old_text: str, new_text: str):
    """
    Surgically replace a specific block of text in a file with new text.
    The 'old_text' must match the file content EXACTLY (including spaces and newlines).
    If the 'old_text' appears multiple times, the tool will fail for safety.
    """
    if not os.path.exists(path):
        return f"Error: File '{path}' does not exist."

    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 1. Safety Check: Exact Match
        occurrence_count = content.count(old_text)
        
        if occurrence_count == 0:
            return (
                f"Error: Could not find the exact text in {path}. "
                "Make sure your indentation and newlines match what you saw in 'read_file'."
            )
        
        # 2. Safety Check: Ambiguity
        if occurrence_count > 1:
            return (
                f"Error: The text you provided appears {occurrence_count} times in the file. "
                "Please include more surrounding lines in 'old_text' to make it unique."
            )

        # 3. Perform the replacement
        new_content = content.replace(old_text, new_text)

        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)

        return f"SUCCESS: Updated {path}. Please run tests now to verify the change."

    except Exception as e:
        return f"Error applying replacement: {str(e)}"