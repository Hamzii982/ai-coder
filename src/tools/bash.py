import subprocess
from langchain_core.tools import tool

@tool
def execute_bash(command: str):
    """
    Execute a bash command in the local terminal. 
    Use this for running tests, listing files, or executing scripts.
    """
    try:
        # We use a 30-second timeout to prevent hanging the agent
        result = subprocess.run(
            command, shell=True, capture_output=True, text=True, timeout=30
        )
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.returncode
        }
    except Exception as e:
        return f"Error: {str(e)}"
