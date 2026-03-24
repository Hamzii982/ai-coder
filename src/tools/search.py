import os
from langchain_core.tools import tool

@tool
def grep_search(query: str, root_dir: str = ".", include_extensions: str = ".py,.js,.ts,.md,.txt"):
    """
    Search for any text string across all files in the project (like grep).
    Returns the file path, line number, and the actual line of text.
    Use this to find usages of variables, constants, or specific strings.
    """
    results = []
    # Convert comma-separated string to a tuple for endswith()
    ext_tuple = tuple(ext.strip() for ext in include_extensions.split(","))
    exclude_dirs = {'.git', 'node_modules', '__pycache__', 'venv', 'dist', 'build'}

    try:
        for root, dirs, files in os.walk(root_dir):
            # Prune excluded directories
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            
            for file in files:
                if not file.endswith(ext_tuple):
                    continue
                
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                        for i, line in enumerate(f, 1):
                            if query.lower() in line.lower():
                                clean_line = line.strip()
                                results.append(f"{path}:{i}: {clean_line}")
                                
                                # Safety: stop if we find too many results to prevent context overflow
                                if len(results) > 50:
                                    return "\n".join(results) + "\n... (too many results, please narrow your search)"
                except Exception:
                    continue

        if not results:
            return f"No occurrences of '{query}' found."
        
        return "\n".join(results)
    except Exception as e:
        return f"Error during search: {str(e)}"