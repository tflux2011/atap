from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional

@dataclass
class CompletionResult:
    raw_text: str
    prompt_tokens: int
    completion_tokens: int
    latency_ms: float
    model_name: str
    provider: str
    status: str = "success"
    error_message: Optional[str] = None

class BaseModel(ABC):
    def __init__(self, model_name: str):
        self.model_name = model_name

    @abstractmethod
    def generate(self, prompt: str, temperature: float = 0.0, system_instruction: Optional[str] = None) -> CompletionResult:
        """
        Generate completion for a given prompt.
        """
        pass
