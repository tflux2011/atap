import os
from dotenv import load_dotenv

# Load environmental variables from standard paths
load_dotenv()

class Config:
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # Optional endpoint overrides for local models / custom routing
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    CONTROL_MODEL_NAME = os.getenv("CONTROL_MODEL_NAME", "mock")  # 'mock', 'ollama', or a lightweight API model
