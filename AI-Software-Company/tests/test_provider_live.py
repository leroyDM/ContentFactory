import pytest

from ai_software_company.providers import ChatMessage, ChatRequest
from ai_software_company.providers.ollama import OllamaProvider
from ai_software_company.providers.settings import OllamaConfig


@pytest.mark.live
def test_real_local_qwen_text_generation():
    provider = OllamaProvider(OllamaConfig(num_predict=16))
    assert provider.capabilities().text_chat
    result = provider.chat(ChatRequest((ChatMessage("user",
        "Output only these five uppercase letters, with no punctuation, quotes, or explanation: READY"),)))
    assert not result.truncated and result.content.strip() == "READY"
