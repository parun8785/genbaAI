import os
from typing import Any


class AIAdapter:
    def __init__(self, provider: str | None = None):
        self.provider = provider or os.getenv("AI_PROVIDER", "mock")

    def embed(self, text: str) -> list[float]:
        if self.provider == "azure-openai":
            return [0.1] * 1536
        return [0.1] * 1536

    def complete(self, prompt: str) -> str:
        if self.provider == "azure-openai":
            return f"Azure OpenAI response for: {prompt[:80]}"
        return f"Mock response for: {prompt[:80]}"
