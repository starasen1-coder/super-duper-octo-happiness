"""Provider failover for long-running agent/LLM jobs.

The router never bypasses provider limits. It moves a request to the next
configured provider when the current provider reports a capacity/rate-limit
or transient service failure. Non-retryable request errors are raised.
"""
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Provider:
    name: str
    call: Callable[[dict[str, Any]], Any]


class ProviderError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


FAILOVER_CODES = {"401", "403", "404", "429", "500", "502", "503", "504"}
FAILOVER_MARKERS = (
    "quota exceeded",
    "insufficient_quota",
    "daily quota",
    "monthly quota",
    "quota_exceeded",
    "rate limit",
    "rate_limit",
    "tokens per day",
    "resource exhausted",
    "billing hard limit",
    "credit balance",
    "capacity",
)


def is_failover_error(error: ProviderError) -> bool:
    if error.code in FAILOVER_CODES:
        return True
    text = error.message.lower()
    return any(marker in text for marker in FAILOVER_MARKERS)


class FailoverRouter:
    """Try providers in order and continue on provider-level failures.

    The payload is passed unchanged to every provider. This makes the router
    suitable for agent tasks where the next provider must receive the same
    request/context rather than a new task.
    """

    def __init__(self, providers: list[Provider]):
        if not providers:
            raise ValueError("at least one provider is required")
        self.providers = providers
        self.last_provider: str | None = None

    def run(self, payload: dict[str, Any]) -> Any:
        last_error: ProviderError | None = None
        for provider in self.providers:
            try:
                result = provider.call(payload)
                self.last_provider = provider.name
                return result
            except ProviderError as error:
                last_error = error
                if not is_failover_error(error):
                    raise
        assert last_error is not None
        raise last_error
