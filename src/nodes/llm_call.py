from src.utils.model_selection import get_model, DEFAULT_MODEL, get_model_cost_spec, DEFAULT_BUDGET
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

def call_model(state, config: RunnableConfig = None):
    messages = state['messages']
    
    model_name = config.get("configurable", {}).get("model_name", DEFAULT_MODEL) if config else DEFAULT_MODEL
    model = _get_bound_model(model_name)
    
    spec = get_model_cost_spec(model_name)
    
    # Safely extract old state tracking limits
    current_budget = state.get("budget") or dict(DEFAULT_BUDGET)
    
    trimmed_messages = trim_messages(
        messages,
        max_tokens=100000, 
        strategy="last",
        token_counter=model, 
        include_system=True 
    )
    response = model.invoke(trimmed_messages)
    
    usage_metadata = getattr(response, "usage_metadata", None) or {}
    meta = getattr(response, "response_metadata", None) or {}
    token_usage = meta.get("token_usage") or meta.get("usage") or {}

    prompt_tokens = (
        usage_metadata.get("input_tokens")
        or token_usage.get("prompt_tokens")
        or token_usage.get("input_tokens")
        or 0
    )
    completion_tokens = (
        usage_metadata.get("output_tokens")
        or token_usage.get("completion_tokens")
        or token_usage.get("output_tokens")
        or 0
    )
    
    cache_read_tokens = usage_metadata.get("input_token_details", {}).get("cache_read", 0)
    fresh_input_tokens = prompt_tokens - cache_read_tokens
    
    total_turn_tokens = prompt_tokens + completion_tokens
    
    turn_cost = (
        (fresh_input_tokens / 1_000_000) * spec.input_cost_per_1m
        + (cache_read_tokens / 1_000_000) * spec.cached_input_cost_per_1m
        + (completion_tokens / 1_000_000) * spec.output_cost_per_1m
    )
    
    # Build a clean copy of the updated budget map to prevent mutating state in-place
    updated_budget = dict(current_budget)
    updated_budget["total_spent"] = current_budget.get("total_spent", 0.0) + turn_cost
    updated_budget["accumulated_tokens"] = current_budget.get("accumulated_tokens", 0) + total_turn_tokens
    updated_budget["last_turn_cost"] = turn_cost

    return {
        "messages": [response],
        "budget": updated_budget
    }