"""
Registry of every model the CLI can talk to, plus a small factory.
Add a new model by adding one entry to MODEL_REGISTRY - nothing else
needs to change.
"""

from dataclasses import dataclass
from typing import Callable

from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_google_genai import ChatGoogleGenerativeAI


@dataclass(frozen=True)
class ModelSpec:
    provider: str
    factory: Callable[[], object]
    input_cost_per_1m: float
    output_cost_per_1m: float
    cached_input_cost_per_1m: float = None


MODEL_REGISTRY: dict[str, ModelSpec] = {
    "gpt-4o": ModelSpec("OpenAI", lambda: ChatOpenAI(model="gpt-4o"), 2.50, 10.00, 0.15),
    "gpt-4o-mini": ModelSpec("OpenAI", lambda: ChatOpenAI(model="gpt-4o-mini"), 0.15, 0.60, 0.15),
    "gpt-5.5": ModelSpec("OpenAI", lambda: ChatOpenAI(model="gpt-5.5"), 5.00, 15.00, 0.15),
    "sonnet": ModelSpec("Anthropic", lambda: ChatAnthropic(model="claude-sonnet-4-6"), 3.00, 15.00, 0.15),
    "haiku": ModelSpec("Anthropic", lambda: ChatAnthropic(model="claude-haiku-4-5-20251001"), 0.25, 1.25, 0.15),
    "gemini-1.5-pro": ModelSpec("Google", lambda: ChatGoogleGenerativeAI(model="gemini-1.5-pro"), 1.25, 5.00, 0.15),
}

DEFAULT_MODEL = "gpt-4o-mini"

DEFAULT_BUDGET: dict = {
    "total_spent": 0.0,
    "budget_limit": 5.00,
    "accumulated_tokens": 0,
}


def get_model(model_name: str):
    """Build a fresh chat client for `model_name`. Raises ValueError if unknown."""
    spec = MODEL_REGISTRY.get(model_name)
    if spec is None:
        available = ", ".join(sorted(MODEL_REGISTRY))
        raise ValueError(f"Unsupported model: '{model_name}'. Available: {available}")
    return spec.factory()


def list_models() -> list[tuple[str, str]]:
    return [(alias, spec.provider) for alias, spec in MODEL_REGISTRY.items()]


def is_valid_model(model_name: str) -> bool:
    return model_name in MODEL_REGISTRY

def get_model_cost_spec(model_name: str) -> ModelSpec:
    """Helper to return pricing specs for cost aggregation calculations."""
    spec = MODEL_REGISTRY.get(model_name)
    if spec is None:
        available = ", ".join(sorted(MODEL_REGISTRY))
        raise ValueError(f"Unsupported model: '{model_name}'. Available: {available}")
    return spec