import os
from langchain_core.tools import tool

@tool
def edit_file_lines(path: str, start_line: int, end_line: int, replacement_code: str) -> str:
    """
    Modifies a file by replacing a specific range of line numbers with new code.
    This is the most reliable way to edit files and prevents indentation or string matching errors.
    
    Parameters:
    - path: The relative or absolute path to the file.
    - start_line: The line number where the replacement should start (inclusive, 1-indexed).
    - end_line: The line number where the replacement should end (inclusive, 1-indexed).
    - replacement_code: The new code to insert in place of those lines.
    """
    try:
        resolved_path = os.path.abspath(path)
        
        if not os.path.exists(resolved_path):
            return f"Error: File '{path}' not found at '{resolved_path}'."
            
        with open(resolved_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        total_lines = len(lines)
        
        # Guardrails for line boundary safety
        if start_line < 1 or start_line > total_lines or end_line < 1 or end_line > total_lines:
            return f"Error: Line range {start_line}-{end_line} is out of bounds for file with {total_lines} lines."
            
        if start_line > end_line:
            return f"Error: start_line ({start_line}) cannot be greater than end_line ({end_line})."

        # Separate the file content chunks
        # Remember that line numbers are 1-indexed, but Python lists are 0-indexed
        content_before = lines[:start_line - 1]
        content_after = lines[end_line:]
        
        # Ensure the replacement code handles line endings cleanly
        if replacement_code and not replacement_code.endswith('\n'):
            replacement_code += '\n'

        # Reconstruct the file contents
        new_content = "".join(content_before) + replacement_code + "".join(content_after)
        
        with open(resolved_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
            
        return f"Successfully updated '{path}' from line {start_line} to {end_line}."

    except Exception as e:
        return f"Error editing file lines: {str(e)}"