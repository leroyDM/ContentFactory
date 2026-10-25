"""
LLM Client

Current Provider:
    Ollama
"""

from ai_software_company.config import OllamaConfig
from ai_software_company.providers.base import ChatMessage, ChatRequest
from ai_software_company.providers.ollama import OllamaProvider


class LLMClient:

    def __init__(self, provider=None):
        self.provider = provider or OllamaProvider(OllamaConfig(num_predict=1536))
        self.model = 'qwen3:8b'

    def generate(self, prompt: str) -> str:

        response = self.provider.chat(ChatRequest((ChatMessage('user',prompt),),think=False))
        if response.truncated:
            raise ValueError('Research draft was truncated; split the research task.')
        return response.content
