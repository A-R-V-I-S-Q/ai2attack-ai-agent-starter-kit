# Backward-compatibility shim. The project now routes all LLM calls through
# src.llm_client, which chooses Ollama, Claude, or OpenAI based on .env.
from .llm_client import chat

__all__ = ["chat"]
