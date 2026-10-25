"""Bounded local Ollama text adapter using only Python's standard library."""

import http.client
import json
import socket
from threading import Event, Timer
from time import monotonic

from .base import ChatRequest, ChatResponse, ProviderCapabilities, valid_text
from .errors import ProviderError, ProviderErrorCode as Code
from .settings import OllamaConfig

MAX_RESPONSE_BYTES = 1048576


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError
        result[key] = value
    return result


class OllamaProvider:
    def __init__(self, config: OllamaConfig = OllamaConfig()) -> None:
        if not isinstance(config, OllamaConfig):
            raise TypeError("OllamaProvider requires OllamaConfig.")
        self.config = config

    def _post(self, path: str, payload: dict[str, object]) -> dict[str, object]:
        host, port = self.config.address
        connection = http.client.HTTPConnection(host, port, timeout=self.config.timeout_seconds)
        expired = Event()
        timer = None
        started = monotonic()
        try:
            connection.connect()
            remaining = self.config.timeout_seconds - (monotonic() - started)
            if remaining <= 0:
                raise ProviderError(Code.TIMEOUT)
            connected_socket = connection.sock

            def interrupt() -> None:
                expired.set()
                try:
                    connected_socket.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

            # Interrupt even slow-dripping headers/body; socket inactivity timeout
            # alone would let a peer extend a request indefinitely.
            timer = Timer(remaining, interrupt)
            timer.daemon = True
            timer.start()
            connection.request("POST", path, body=json.dumps(payload, ensure_ascii=True).encode("ascii"),
                               headers={"Content-Type": "application/json", "Accept": "application/json"})
            response = connection.getresponse()
            if response.status != 200:
                code = {404: Code.MODEL_NOT_FOUND, 408: Code.TIMEOUT, 429: Code.BUSY,
                        503: Code.BUSY, 504: Code.TIMEOUT}.get(response.status)
                raise ProviderError(code or (Code.SERVER_ERROR if response.status >= 500 else Code.REJECTED))
            if response.getheader("Content-Encoding", "identity").lower() != "identity":
                raise ProviderError(Code.INVALID_RESPONSE)
            data = response.read(MAX_RESPONSE_BYTES + 1)
            if expired.is_set() or monotonic() - started >= self.config.timeout_seconds:
                raise ProviderError(Code.TIMEOUT)
            if len(data) > MAX_RESPONSE_BYTES:
                raise ProviderError(Code.INVALID_RESPONSE)
            result = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object,
                                parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
            if not isinstance(result, dict) or "error" in result:
                raise ProviderError(Code.INVALID_RESPONSE)
            return result
        except ProviderError:
            if expired.is_set():
                raise ProviderError(Code.TIMEOUT) from None
            raise
        except TimeoutError:
            raise ProviderError(Code.TIMEOUT) from None
        except (OSError, http.client.HTTPException):
            raise ProviderError(Code.TIMEOUT if expired.is_set() else Code.UNAVAILABLE) from None
        except (ValueError, UnicodeError, RecursionError):
            raise ProviderError(Code.TIMEOUT if expired.is_set() else Code.INVALID_RESPONSE) from None
        finally:
            if timer is not None:
                timer.cancel()
                timer.join()
            connection.close()

    def capabilities(self) -> ProviderCapabilities:
        raw = self._post("/api/show", {"model": self.config.model})
        if raw.get("remote_model") or raw.get("remote_host"):
            raise ProviderError(Code.UNSUPPORTED)
        capabilities = raw.get("capabilities")
        if (not isinstance(capabilities, list) or len(capabilities) > 64
                or any(not valid_text(item, 64) for item in capabilities)
                or len(set(capabilities)) != len(capabilities)):
            raise ProviderError(Code.INVALID_RESPONSE)
        return ProviderCapabilities("ollama", self.config.model, tuple(capabilities),
                                    "completion" in capabilities, "thinking" in capabilities)

    def chat(self, request: ChatRequest) -> ChatResponse:
        if not isinstance(request, ChatRequest):
            raise ProviderError(Code.INVALID_REQUEST)
        capabilities = self.capabilities()
        think = self.config.think if request.think is None else request.think
        if not capabilities.text_chat or (think and not capabilities.thinking):
            raise ProviderError(Code.UNSUPPORTED)
        payload = {
            "model": self.config.model,
            "messages": [{"role": message.role, "content": message.content} for message in request.messages],
            "stream": False, "think": think, "truncate": False, "shift": False,
            "keep_alive": self.config.keep_alive_seconds,
            "options": {"num_ctx": self.config.num_ctx, "num_predict": min(self.config.num_predict, request.max_output_tokens or self.config.num_predict),
                        "temperature": self.config.temperature},
        }
        if request.json_mode:
            payload['format'] = 'json'
        if request.json_schema is not None:
            payload['format'] = json.loads(request.json_schema)
        raw = self._post("/api/chat", payload)
        message = raw.get("message")
        model = raw.get("model")
        # Ollama may expand an implicit latest tag. Never silently accept another model.
        expected_models = {self.config.model}
        if ":" not in self.config.model:
            expected_models.add(self.config.model + ":latest")
        if (not isinstance(model, str) or model not in expected_models or raw.get("done") is not True
                or not isinstance(message, dict) or message.get("role") != "assistant"
                or raw.get("done_reason") not in ("stop", "length")):
            raise ProviderError(Code.INVALID_RESPONSE)
        if message.get("tool_calls") or message.get("images"):
            raise ProviderError(Code.UNSUPPORTED)
        content, thinking = message.get("content"), message.get("thinking", "")
        truncated = raw["done_reason"] == "length"
        if (not valid_text(content, MAX_RESPONSE_BYTES, empty=truncated)
                or not valid_text(thinking, MAX_RESPONSE_BYTES, empty=True)):
            raise ProviderError(Code.INVALID_RESPONSE)
        counts = [raw.get("prompt_eval_count"), raw.get("eval_count")]
        if any(value is not None and (type(value) is not int or not 0 <= value <= 2**63 - 1) for value in counts):
            raise ProviderError(Code.INVALID_RESPONSE)
        return ChatResponse("ollama", model, content, thinking, raw["done_reason"], *counts)
