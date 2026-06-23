import os

def get_engineer_info_context(root_dir: str) -> str:
    """
    Checks for the presence of engineer_info.md.
    Returns its contents if present, or an instruction directive for creation if missing.
    """
    target_path = os.path.join(os.path.abspath(root_dir), "engineer_info.md")
    
    if os.path.exists(target_path):
        try:
            with open(target_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return f"""### PROJECT SPECIFIC GUIDELINES (from engineer_info.md)
{content}
"""
        except Exception as e:
            return f"\n⚠️ Warning: Found engineer_info.md but could not read it: {str(e)}\n"
            
    else:
        # File doesn't exist yet! We instruct the agent that it has permission to generate it.
        return """### PROJECT SPECIFIC GUIDELINES
⚠️ The 'engineer_info.md' file is currently MISSING from this workspace root.
Rule: If the user asks you to modify code, or if you discover important project characteristics (like tech stack, test frameworks, or build steps), you must initialize a new 'engineer_info.md' file using your file writing tools. This file will serve as a permanent structural guide for future development turns.
"""