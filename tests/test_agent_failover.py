import pytest

from agent_failover.router import FailoverRouter, Provider, ProviderError


def test_quota_failure_moves_to_next_provider_and_keeps_request():
    calls = []

    def primary(payload):
        calls.append(("primary", payload))
        raise ProviderError("429", "quota exceeded")

    def backup(payload):
        calls.append(("backup", payload))
        return {"provider": "backup", "output": payload["task"]}

    payload = {"task": "continue", "context": [1, 2, 3]}
    result = FailoverRouter([
        Provider("primary", primary),
        Provider("backup", backup),
    ]).run(payload)

    assert result == {"provider": "backup", "output": "continue"}
    assert calls == [("primary", payload), ("backup", payload)]


def test_non_failover_error_is_not_swallowed():
    def primary(_):
        raise ProviderError("400", "invalid request")

    with pytest.raises(ProviderError, match="invalid request"):
        FailoverRouter([Provider("primary", primary)]).run({"task": "x"})


def test_all_providers_exhausted_returns_last_provider_error():
    def first(_):
        raise ProviderError("429", "rate limit")

    def second(_):
        raise ProviderError("503", "capacity unavailable")

    with pytest.raises(ProviderError, match="capacity unavailable"):
        FailoverRouter([
            Provider("first", first),
            Provider("second", second),
        ]).run({"task": "x"})
