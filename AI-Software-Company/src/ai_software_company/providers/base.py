"""Provider-neutral text contract; providers never execute returned content."""

from dataclasses import dataclass, field
import json
from typing import Protocol, runtime_checkable

from .errors import ProviderError, ProviderErrorCode

MAX_PROMPT_BYTES = 16384


def valid_text(value: object, limit: int, *, empty: bool = False) -> bool:
    if not isinstance(value, str) or (not empty and not value.strip()) or "\x00" in value:
        return False
    try:
        return len(value.encode("utf-8")) <= limit
    except UnicodeError:
        return False


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str = field(repr=False)

    def __post_init__(self) -> None:
        if self.role not in ("system", "user", "assistant") or not valid_text(self.content, MAX_PROMPT_BYTES):
            raise ProviderError(ProviderErrorCode.INVALID_REQUEST)


@dataclass(frozen=True)
class ChatRequest:
    messages: tuple[ChatMessage, ...] = field(repr=False)
    think: bool | None = None
    json_mode: bool = False
    max_output_tokens: int | None = None
    json_schema: str | None = field(default=None,repr=False)

    def __post_init__(self) -> None:
        if (not isinstance(self.messages, tuple) or not 1 <= len(self.messages) <= 64
                or any(not isinstance(item, ChatMessage) for item in self.messages)
                or (self.think is not None and type(self.think) is not bool) or type(self.json_mode) is not bool
                or (self.max_output_tokens is not None and (type(self.max_output_tokens) is not int or not 1 <= self.max_output_tokens <= 4096))):
            raise ProviderError(ProviderErrorCode.INVALID_REQUEST)
        if self.json_schema is not None:
            try:
                if not valid_text(self.json_schema,8192) or json.loads(self.json_schema).get('type') != 'object':
                    raise ValueError
            except (ValueError,AttributeError,RecursionError):
                raise ProviderError(ProviderErrorCode.INVALID_REQUEST) from None
        if (self.messages[-1].role != "user"
                or any(item.role == "system" for item in self.messages[1:])
                or sum(len(item.content.encode("utf-8")) for item in self.messages) > MAX_PROMPT_BYTES):
            raise ProviderError(ProviderErrorCode.INVALID_REQUEST)


@dataclass(frozen=True)
class ProviderCapabilities:
    provider: str
    model: str
    model_capabilities: tuple[str, ...]
    text_chat: bool
    thinking: bool
    tool_calls: bool = False
    streaming: bool = False
    images: bool = False


@dataclass(frozen=True)
class ChatResponse:
    provider: str
    model: str
    content: str = field(repr=False)
    thinking: str = field(default="", repr=False)
    finish_reason: str = "stop"
    input_tokens: int | None = None
    output_tokens: int | None = None

    @property
    def truncated(self) -> bool:
        return self.finish_reason == "length"


@runtime_checkable
class Provider(Protocol):
    def capabilities(self) -> ProviderCapabilities:
        """Inspect model availability and expose only adapter-supported features."""
        ...

    def chat(self, request: ChatRequest) -> ChatResponse:
        """Return text data or raise ProviderError, without implicit retries."""
        ...
