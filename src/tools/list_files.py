import os
from langchain_core.tools import tool

@tool
def list_files(path: str = ".") -> str:
    """
    List all files and directories in the given path recursively to understand the project structure.
    """
    try:
        # Resolve to an absolute path based on where the CLI was opened
        target_dir = os.path.abspath(path)
        
        if not os.path.exists(target_dir):
            return f"Error: The directory path '{path}' (resolved to '{target_dir}') does not exist."
            
        if not os.path.isdir(target_dir):
            return f"Error: The path '{path}' is a file, not a directory. Use read_file instead."

        output = []
        output.append(f"Directory listing for: {target_dir}\n")
        
        # Walk through the directory structures
        for root, dirs, files in os.walk(target_dir):
            # Ignore annoying dependency/system folders to save context window space
            dirs[:] = [d for d in dirs if d not in ['.git', 'node_modules', '__pycache__', '.venv']]
            
            for file in files:
                rel_path = os.path.relpath(os.path.join(root, file), target_dir)
                output.append(f"- {rel_path}")
                
        if len(output) == 1:
            return f"The directory '{target_dir}' is empty."
            
        return "\n".join(output)

    except Exception as e:
        return f"Error listing files in '{path}': {str(e)}"