from langchain_core.tools import tool

@tool
def read_file(path: str, start_line: int = 1, end_line: int = 100):
    """
    Read a specific file from the local filesystem. 
    Returns the content with line numbers for precise editing.
    """
    try:
        with open(path, 'r') as f:
            lines = f.readlines()
            # Slice the lines based on the requested range
            selected_lines = lines[start_line-1 : end_line]
            
            # Format with line numbers so Claude can use them for str_replace
            content = "".join([f"{i+start_line}: {line}" for i, line in enumerate(selected_lines)])
            return content
    except FileNotFoundError:
        return f"Error: File '{path}' not found."
    except Exception as e:
        return f"Error: {str(e)}"