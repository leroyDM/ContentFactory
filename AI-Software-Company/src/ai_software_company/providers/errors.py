"""Stable failure codes and fixed messages; never include remote error bodies."""

from enum import StrEnum

from ..errors import CompanyError


class ProviderErrorCode(StrEnum):
    INVALID_REQUEST = "invalid_request"
    UNAVAILABLE = "unavailable"
    TIMEOUT = "timeout"
    MODEL_NOT_FOUND = "model_not_found"
    REJECTED = "rejected"
    BUSY = "busy"
    SERVER_ERROR = "server_error"
    INVALID_RESPONSE = "invalid_response"
    UNSUPPORTED = "unsupported"


_MESSAGES = {
    ProviderErrorCode.INVALID_REQUEST: "Request must contain bounded, nonempty UTF-8 text messages.",
    ProviderErrorCode.UNAVAILABLE: "Local Ollama is unreachable; start the service and check its port.",
    ProviderErrorCode.TIMEOUT: "Provider request timed out; check local model resources and timeout settings.",
    ProviderErrorCode.MODEL_NOT_FOUND: "Configured model or API endpoint was not found; check the local model installation.",
    ProviderErrorCode.REJECTED: "Provider rejected the request; check model settings and context capacity.",
    ProviderErrorCode.BUSY: "Provider is busy; try again later.",
    ProviderErrorCode.SERVER_ERROR: "Provider failed internally; inspect the local Ollama service.",
    ProviderErrorCode.INVALID_RESPONSE: "Provider returned an invalid, incomplete, or oversized response.",
    ProviderErrorCode.UNSUPPORTED: "The requested model or response capability is unsupported by this local text adapter.",
}


class ProviderError(CompanyError):
    """A safe failure with advisory retryability; the adapter never retries itself."""

    def __init__(self, code: ProviderErrorCode) -> None:
        self.code = code
        self.retryable = code in {ProviderErrorCode.UNAVAILABLE, ProviderErrorCode.TIMEOUT,
                                 ProviderErrorCode.BUSY, ProviderErrorCode.SERVER_ERROR}
        super().__init__(_MESSAGES[code])
