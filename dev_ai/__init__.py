"""dev-ai: AI-powered CLI assistant for developers."""

__version__ = "0.3.0"

__all__ = [
    "__version__",
    "ask_llm",
    "config",
]

from dev_ai import (
    client,  # noqa: F401
    config,  # noqa: F401
)

ask_llm = client.ask_llm
