import os
import re
from langchain_core.tools import tool

def clean_llm_code_block(text: str) -> str:
    """
    Cleans up the code block sent by the LLM.
    Removes accidental line number prefixes (e.g., '14: </div>' -> '</div>')
    and normalizes spacing.
    """
    lines = text.splitlines()
    cleaned_lines = []
    
    for line in lines:
        # Regex to strip leading line numbers like "14: " or "105:   " 
        # but avoid stripping actual code that looks like a string match
        cleaned = re.sub(r'^\s*\d+:\s*', '', line)
        cleaned_lines.append(cleaned.rstrip())
        
    return "\n".join(cleaned_lines).strip()

@tool
def modify_file_block(path: str, search_block: str, replace_block: str) -> str:
    """
    Safely modifies a file by searching for a specific anchor code block 
    and replacing it with a new code block.
    
    Parameters:
    - path: The relative or absolute path to the file.
    - search_block: The specific lines of code currently in the file that you want to target.
    - replace_block: The new code lines that should replace the search_block.
    """
    try:
        resolved_path = os.path.abspath(path)
        
        if not os.path.exists(resolved_path):
            return f"Error: File '{path}' not found at '{resolved_path}'."

        with open(resolved_path, 'r', encoding='utf-8') as f:
            file_content = f.read()

        # Clean both blocks to strip any accidental "1: ", "2: " line numbers from the LLM
        clean_search = clean_llm_code_block(search_block)
        clean_replace = clean_llm_code_block(replace_block)

        if not clean_search:
            return "Error: 'search_block' cannot be empty. Give me a unique anchor snippet from the file."

        # Try an exact match first
        if clean_search in file_content:
            updated_content = file_content.replace(clean_search, clean_replace, 1)
            with open(resolved_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            return f"Successfully updated '{path}' by replacing the targeted block."

        # Fallback: Try matching with normalized line gaps/newlines if exact match fails
        normalized_file = "\n".join([l.strip() for l in file_content.splitlines()])
        normalized_search = "\n".join([l.strip() for l in clean_search.splitlines()])
        normalized_replace = "\n".join([l.strip() for l in clean_replace.splitlines()])

        if normalized_search in normalized_file:
            # If it matches when ignoring leading whitespace, do a regex/flexible replacement
            # For simplicity in this tool, let's notify the agent how close it was:
            return (
                f"Error: Found the code block, but indentation or spacing didn't match perfectly.\n"
                f"Make sure your 'search_block' indentation matches the file exactly without your own modifications."
            )

        # If it completely fails to find the block
        return (
            f"Error: Targeted 'search_block' was not found in the file.\n"
            f"Are you sure you copied it correctly from 'read_file'? Remember to omit the line numbers themselves, "
            f"or provide a smaller, highly unique 1-2 line anchor."
        )

    except Exception as e:
        return f"Error modifying file: {str(e)}"