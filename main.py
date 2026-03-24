import os
import typer
from typing import Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from src.agent import agent_app
# Assuming your 'app' is a LangGraph or LangChain compiled graph

app = typer.Typer()

@app.command()
def chat(
    prompt: str = typer.Argument(..., help="The task you want the agent to perform"),
    model: str = typer.Option("gpt-4o", "--model", "-m", help="OpenAI model to use")
):
    """
    AI Software Engineer CLI
    """
    # 1. Get current working directory to give the agent context
    cwd = os.getcwd()
    
    # 2. Update System Prompt to be aware of the CURRENT directory
    system_prompt = SystemMessage(content=f"""
    You are an expert software engineer agent. 
    Your current working directory is: {cwd}
    
    Rules:
    1. EXPLORE: Use list_files and read_file before editing.
    2. PLAN: Explain your steps first.
    3. VERIFY: Run tests/linting after edits.
    4. PRECISE: Exact matches for replace_str.
    """)

    user_input = HumanMessage(content=prompt)

    # 3. Invoke the agent
    typer.echo(f"🚀 Working in: {cwd}...")
    try:
        # Note: Ensure your 'app' instance is imported or defined here
        result = agent_app.invoke({"messages": [system_prompt, user_input]})
        typer.echo(result["messages"][-1].content)
    except Exception as e:
        typer.secho(f"Error: {e}", fg=typer.colors.RED)

if __name__ == "__main__":
    app()