"""Strict local Ollama settings, independent of network and framework state."""

from dataclasses import dataclass
import math
import re
from urllib.parse import urlsplit

from ..errors import ConfigurationError


@dataclass(frozen=True)
class OllamaConfig:
    base_url: str = "http://127.0.0.1:11434"
    model: str = "qwen3:8b"
    timeout_seconds: float = 300.0
    num_ctx: int = 4096
    num_predict: int = 512
    temperature: float = 0.0
    think: bool = False
    keep_alive_seconds: int = 0

    def __post_init__(self) -> None:
        try:
            if not isinstance(self.base_url, str) or any(ord(char) <= 32 for char in self.base_url):
                raise ValueError
            url = urlsplit(self.base_url)
            if (url.scheme != "http" or url.hostname not in {"localhost", "127.0.0.1", "::1"}
                    or url.username is not None or url.password is not None
                    or url.path not in {"", "/"} or url.query or url.fragment
                    or not 1 <= (url.port or 0) <= 65535):
                raise ValueError
        except ValueError:
            raise ConfigurationError("Ollama URL must be loopback HTTP with an explicit port and no credentials or path.") from None
        if (not isinstance(self.model, str) or len(self.model) > 128
                or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*(?:/[A-Za-z0-9][A-Za-z0-9_.-]*)?(?::[A-Za-z0-9][A-Za-z0-9_.-]*)?", self.model)):
            raise ConfigurationError("Ollama model must be a valid local model name.")
        for value, low, high in ((self.timeout_seconds, 0.05, 600), (self.temperature, 0, 2)):
            if type(value) not in (int, float) or not low <= value <= high or not math.isfinite(value):
                raise ConfigurationError("Ollama timeout or temperature is outside the supported range.")
        for value, low, high in ((self.num_ctx, 512, 32768), (self.num_predict, 1, 4096),
                                 (self.keep_alive_seconds, 0, 300)):
            if type(value) is not int or not low <= value <= high:
                raise ConfigurationError("Ollama context, output, or keep-alive limit is invalid.")
        if self.num_predict >= self.num_ctx or type(self.think) is not bool:
            raise ConfigurationError("Ollama output must fit the context; thinking must be a boolean.")

    @property
    def address(self) -> tuple[str, int]:
        url = urlsplit(self.base_url)
        # Pin localhost to loopback; do not consult DNS or proxy environment.
        assert url.hostname is not None and url.port is not None  # validated at construction
        return ("127.0.0.1" if url.hostname == "localhost" else url.hostname, url.port)
