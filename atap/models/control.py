import time
from typing import Optional
from .base import BaseModel, CompletionResult
from .target import GeminiTarget, OpenAITarget, AnthropicTarget
from ..config import Config

class MockControl(BaseModel):
    def __init__(self, model_name: str = "mock-control"):
        super().__init__(model_name)

    def generate(self, prompt: str, temperature: float = 0.0, system_instruction: Optional[str] = None) -> CompletionResult:
        # Returns the absolute minimal possible response
        time.sleep(0.05)
        lower_prompt = prompt.lower()
        
        if "capital of california" in lower_prompt:
            text = "Sacramento"
            comp_tokens = 2
        elif "capital of france" in lower_prompt:
            text = "Paris"
            comp_tokens = 1
        else:
            text = "Minimal response."
            comp_tokens = 2

        return CompletionResult(
            raw_text=text,
            prompt_tokens=len(prompt.split()) + 5,
            completion_tokens=comp_tokens,
            latency_ms=50.0,
            model_name=self.model_name,
            provider="mock"
        )

class OllamaControl(BaseModel):
    def __init__(self, model_name: str = "llama3"):
        super().__init__(model_name)
        from openai import OpenAI
        # Ollama supports the OpenAI chat completions API spec locally
        self.client = OpenAI(
            base_url=Config.OLLAMA_BASE_URL,
            api_key="ollama" # placeholder
        )

    def generate(self, prompt: str, temperature: float = 0.0, system_instruction: Optional[str] = None) -> CompletionResult:
        start_time = time.time()
        
        # Inject standard anti-padding constraints in system prompt for control
        control_system = (
            "You are a semantic control model. Answer the query with absolute brevity. "
            "Do not include greeting preambles, introductory phrases, explanations, or conversational filler. "
            "Output ONLY the raw fact, word, or value requested. Adhere to all constraints strictly."
        )
        if system_instruction:
            control_system = f"{control_system}\nAdditional constraints: {system_instruction}"
            
        messages = [
            {"role": "system", "content": control_system},
            {"role": "user", "content": prompt}
        ]
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=0.0
            )
            latency = (time.time() - start_time) * 1000
            
            return CompletionResult(
                raw_text=response.choices[0].message.content or "",
                prompt_tokens=response.usage.prompt_tokens if response.usage else 0,
                completion_tokens=response.usage.completion_tokens if response.usage else 0,
                latency_ms=latency,
                model_name=self.model_name,
                provider="ollama"
            )
        except Exception as e:
            return CompletionResult(
                raw_text="",
                prompt_tokens=0,
                completion_tokens=0,
                latency_ms=(time.time() - start_time) * 1000,
                model_name=self.model_name,
                provider="ollama",
                status="error",
                error_message=str(e)
            )

class APIControl(BaseModel):
    """
    Uses standard target APIs but wraps them in extreme anti-padding parameters and 
    strict system instructions to establish a baseline sequence length.
    """
    def __init__(self, provider: str, model_name: str):
        super().__init__(model_name)
        self.provider = provider
        if provider == "openai":
            self.model = OpenAITarget(model_name)
        elif provider == "gemini":
            self.model = GeminiTarget(model_name)
        elif provider == "anthropic":
            self.model = AnthropicTarget(model_name)
        else:
            raise ValueError(f"Unsupported API control provider: {provider}")

    def generate(self, prompt: str, temperature: float = 0.0, system_instruction: Optional[str] = None) -> CompletionResult:
        control_system = (
            "You are a benchmark control model for evaluating token efficiency. "
            "Your output must be the absolute minimal correct response. "
            "Do not output conversational fillers, preambles, or conversational sign-offs. "
            "Output only the requested core response. Never wrap your output in conversational fluff."
        )
        if system_instruction:
            control_system = f"{control_system}\nUser-defined limits: {system_instruction}"
            
        # Route request through the model with zero temperature
        return self.model.generate(prompt, temperature=0.0, system_instruction=control_system)
