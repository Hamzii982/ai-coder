import os

def generate_repo_map(root_dir: str) -> str:
    """
    Scans the workspace directory and builds a clean, lightweight 
    Markdown representation of the project structure to minimize LLM discovery turns.
    """
    try:
        target_dir = os.path.abspath(root_dir)
        if not os.path.exists(target_dir):
            return "Workspace is empty or invalid."

        output = []
        output.append("### CURRENT WORKSPACE PROJECT LAYOUT MAP")
        output.append("```text")
        
        # Define directories to ignore completely to save token overhead
        ignored_dirs = {'.git', 'node_modules', '__pycache__', '.venv', 'venv', 'dist', 'build'}
        
        for root, dirs, files in os.walk(target_dir):
            # Modifying dirs in-place prevents os.walk from entering them
            dirs[:] = [d for d in dirs if d not in ignored_dirs]
            
            # Calculate depth for visual indentation
            level = root.replace(target_dir, '').count(os.sep)
            indent = '  ' * level
            
            folder_name = os.path.basename(root)
            if folder_name and folder_name not in ignored_dirs:
                output.append(f"{indent}📁 {folder_name}/")
                
            sub_indent = '  ' * (level + 1)
            for file in files:
                # Optional: You can append lightweight file sizes here if needed
                output.append(f"{sub_indent}📄 {file}")
                
        output.append("```")
        return "\n".join(output)
        
    except Exception as e:
        return f"Error generating workspace repository layout map: {str(e)}"