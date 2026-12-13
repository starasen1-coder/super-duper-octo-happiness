# Agent failover / quota resilience

## Purpose

The project now has a small provider-failover layer for long-running agent/LLM work. It keeps the same request payload and moves to the next configured provider when the current provider reports a rate limit, exhausted quota, capacity failure, or transient upstream failure.

This is **not** an unlimited-access mechanism and does not bypass quotas, billing limits, authentication, or provider terms. Continuous operation is possible only while at least one configured provider remains available and authorized.

## Routing

```text
primary
  |
  | 429 / quota / 5xx / capacity / auth-not-usable
  v
backup-1
  |
  v
backup-2
  |
  v
local model (optional)
```

The request/context is passed unchanged to the next provider. A normal client error such as malformed input is not hidden by failover.

## Integration rule

The existing `proxy_server.py` remains the MT5/LLM boundary. The failover package is deliberately independent so it can first be tested without changing trading behavior. Provider-specific adapters should be added at that boundary, with secrets supplied only through the runtime environment.

## Recommended provider chain

Use different providers/accounts rather than multiple keys from one exhausted account when the goal is resilience. A local OpenAI-compatible endpoint can be the final fallback if one is available.

## Verification

Run:

```bash
pytest -q tests/test_agent_failover.py
```

The tests verify quota failover, preservation of the original request, non-retryable error handling, and exhaustion of the complete chain.
