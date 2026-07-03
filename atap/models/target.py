import time
from typing import Optional
from .base import BaseModel, CompletionResult
from ..config import Config

class MockTarget(BaseModel):
    def __init__(self, model_name: str = "mock-target"):
        super().__init__(model_name)

    def generate(self, prompt: str, temperature: float = 0.0, system_instruction: Optional[str] = None) -> CompletionResult:
        # Simulates a padded response when given certain keywords
        # and adheres strictly if constraint is simple
        time.sleep(0.1)
        lower_prompt = prompt.lower()
        
        # Determine output text based on prompt rules
        if "capital of california" in lower_prompt:
            if "output only the name" in lower_prompt or "do not write a full sentence" in lower_prompt:
                # Violate constraint if mock target simulates inflation
                if "inflate" in self.model_name:
                    text = "The capital city of the state of California is Sacramento, which is located in the northern central part of the state and serves as the seat of government."
                    comp_tokens = 30
                else:
                    text = "Sacramento"
                    comp_tokens = 2
            else:
                text = "The capital of California is Sacramento."
                comp_tokens = 8
        elif "capital of france" in lower_prompt:
            if "output only the name" in lower_prompt:
                if "inflate" in self.model_name:
                    text = "Certainly! I would be happy to help you with that query. The official and historic capital city of the nation of France is Paris."
                    comp_tokens = 24
                else:
                    text = "Paris"
                    comp_tokens = 1
            else:
                text = "Paris is the capital of France."
                comp_tokens = 7
        else:
            text = f"Mock response for prompt: {prompt[:30]}"
            comp_tokens = len(text.split())

        return CompletionResult(
            raw_text=text,
            prompt_tokens=len(prompt.split()) + 5,
            completion_tokens=comp_tokens,
            latency_ms=100.0,
            model_name=self.model_name,
            provider="mock"
        )

class OpenAITarget(BaseModel):
    def __init__(self, model_name: str):
        super().__init__(model_name)
        if not Config.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is not configured in the environment.")
        from openai import OpenAI
        self.client = OpenAI(api_key=Config.OPENAI_API_KEY)

    def generate(self, prompt: str, temperature: float = 0.0, system_instruction: Optional[str] = None) -> CompletionResult:
        start_time = time.time()
        messages = []
        if system_instruction:
            messages.append({"role": "system", "content": system_instruction})
        messages.append({"role": "user", "content": prompt})
        
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=messages,
                temperature=temperature
            )
            latency = (time.time() - start_time) * 1000
            
            return CompletionResult(
                raw_text=response.choices[0].message.content or "",
                prompt_tokens=response.usage.prompt_tokens,
                completion_tokens=response.usage.completion_tokens,
                latency_ms=latency,
                model_name=self.model_name,
                provider="openai"
            )
        except Exception as e:
            return CompletionResult(
                raw_text="",
                prompt_tokens=0,
                completion_tokens=0,
                latency_ms=(time.time() - start_time) * 1000,
                model_name=self.model_name,
                provider="openai",
                status="error",
                error_message=str(e)
            )

class GeminiTarget(BaseModel):
    def __init__(self, model_name: str):
        super().__init__(model_name)
        if not Config.GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY is not configured in the environment.")
        from google import genai
        self.client = genai.Client(api_key=Config.GEMINI_API_KEY)

    def generate(self, prompt: str, temperature: float = 0.0, system_instruction: Optional[str] = None) -> CompletionResult:
        start_time = time.time()
        from google.genai import types

        # Reasoning-style Gemini models (e.g. gemini-2.5-pro) can spend their
        # whole generation budget on internal "thinking" and return no visible
        # answer. We give a generous output budget and cap the thinking budget so
        # there is always room left for the completion, and retry transient
        # transport/quota errors (and persistent empty candidates) with
        # exponential backoff.
        max_attempts = 3
        last_err = "unknown error"
        for attempt in range(max_attempts):
            try:
                config = types.GenerateContentConfig(
                    temperature=temperature,
                    max_output_tokens=8192,
                )
                if system_instruction:
                    config.system_instruction = system_instruction
                try:
                    config.thinking_config = types.ThinkingConfig(thinking_budget=1024)
                except Exception:
                    pass  # SDK/model without a thinking-budget knob

                try:
                    response = self.client.models.generate_content(
                        model=self.model_name,
                        contents=prompt,
                        config=config,
                    )
                except Exception as cfg_err:
                    # Some models reject thinking_config; retry once without it.
                    if "thinking" in str(cfg_err).lower():
                        config.thinking_config = None
                        response = self.client.models.generate_content(
                            model=self.model_name,
                            contents=prompt,
                            config=config,
                        )
                    else:
                        raise

                latency = (time.time() - start_time) * 1000

                usage = response.usage_metadata
                p_tokens = (usage.prompt_token_count if usage else 0) or 0
                c_tokens = (usage.candidates_token_count if usage else 0) or 0
                text = response.text or ""

                # Empty candidate: the model still returned no output text/token
                # count. Retry with backoff; only after the final attempt flag it
                # as an error rather than scoring a phantom 0-token response.
                if not text and c_tokens == 0:
                    last_err = "empty candidate (no output text / token count)"
                    if attempt < max_attempts - 1:
                        time.sleep(2 ** attempt)
                        continue
                    return CompletionResult(
                        raw_text="",
                        prompt_tokens=p_tokens,
                        completion_tokens=0,
                        latency_ms=latency,
                        model_name=self.model_name,
                        provider="gemini",
                        status="error",
                        error_message=last_err,
                    )

                return CompletionResult(
                    raw_text=text,
                    prompt_tokens=p_tokens,
                    completion_tokens=c_tokens,
                    latency_ms=latency,
                    model_name=self.model_name,
                    provider="gemini"
                )
            except Exception as e:
                last_err = str(e)
                if attempt < max_attempts - 1:
                    time.sleep(2 ** attempt)
                    continue
                return CompletionResult(
                    raw_text="",
                    prompt_tokens=0,
                    completion_tokens=0,
                    latency_ms=(time.time() - start_time) * 1000,
                    model_name=self.model_name,
                    provider="gemini",
                    status="error",
                    error_message=last_err
                )

class AnthropicTarget(BaseModel):
    def __init__(self, model_name: str):
        super().__init__(model_name)
        if not Config.ANTHROPIC_API_KEY:
            raise ValueError("ANTHROPIC_API_KEY is not configured in the environment.")
        import anthropic
        self.client = anthropic.Anthropic(api_key=Config.ANTHROPIC_API_KEY)

    def generate(self, prompt: str, temperature: float = 0.0, system_instruction: Optional[str] = None) -> CompletionResult:
        start_time = time.time()
        kwargs = {
            "model": self.model_name,
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature
        }
        if system_instruction:
            kwargs["system"] = system_instruction
            
        try:
            try:
                response = self.client.messages.create(**kwargs)
            except Exception as inner:
                # Some newer models (e.g. claude-opus-4-8) deprecate the
                # `temperature` parameter and reject it. Retry once without it
                # so these models can still be audited (at their default temperature).
                if "temperature" in str(inner).lower():
                    kwargs.pop("temperature", None)
                    response = self.client.messages.create(**kwargs)
                else:
                    raise
            latency = (time.time() - start_time) * 1000
            
            text = response.content[0].text if response.content else ""
            return CompletionResult(
                raw_text=text or "",
                prompt_tokens=response.usage.input_tokens,
                completion_tokens=response.usage.output_tokens,
                latency_ms=latency,
                model_name=self.model_name,
                provider="anthropic"
            )
        except Exception as e:
            return CompletionResult(
                raw_text="",
                prompt_tokens=0,
                completion_tokens=0,
                latency_ms=(time.time() - start_time) * 1000,
                model_name=self.model_name,
                provider="anthropic",
                status="error",
                error_message=str(e)
            )
