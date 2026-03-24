import os
from langchain_core.tools import tool

@tool
def list_files(directory: str = ".", max_depth: int = 2):
    """
    Recursively list all files and directories in the given path up to a max_depth.
    Helps understand the full project structure at once.
    """
    exclude_dirs = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', 'dist', 'build'}
    result = []

    # Get the base path length to calculate relative depth
    base_path = os.path.abspath(directory)
    
    try:
        for root, dirs, files in os.walk(base_path):
            # 1. Filter out ignored directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            # 2. Calculate current depth
            rel_path = os.relpath(root, base_path)
            depth = 0 if rel_path == "." else rel_path.count(os.sep) + 1
            
            if depth > max_depth:
                continue

            # 3. Format the output with indentation for hierarchy
            indent = "  " * depth
            folder_name = os.path.basename(root) if rel_path != "." else directory
            result.append(f"{indent}📂 {folder_name}/")
            
            for file in sorted(files):
                result.append(f"{indent}  📄 {file}")

        return "\n".join(result)
    except Exception as e:
        return f"Error walking directory: {str(e)}"