from src.utils.model_selection import get_model, DEFAULT_MODEL
from src.tools.tool_list import tool_list
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import trim_messages
from dotenv import load_dotenv

load_dotenv()

_model_cache: dict[str, object] = {}


def _get_bound_model(model_name: str):
    if model_name not in _model_cache:
        _model_cache[model_name] = get_model(model_name).bind_tools(tool_list)
    return _model_cache[model_name]

model = get_model("gpt-4o-mini").bind_tools(tool_list)

def call_model(state, config: RunnableConfig = None):
    messages = state['messages']
    # Keep the system prompt and the last 10-20 messages
    
    model_name = config.get("configurable", {}).get("model_name", DEFAULT_MODEL)
    model = _get_bound_model(model_name)
    
    trimmed_messages = trim_messages(
        messages,
        max_tokens=100000, # Leave room for the response
        strategy="last",
        token_counter=len, # Or use a proper tiktoken counter
        include_system=True # Don't lose your rules!
    )
    response = model.invoke(trimmed_messages)
    # We return a list to update the 'messages' in our state
    return {"messages": [response]}