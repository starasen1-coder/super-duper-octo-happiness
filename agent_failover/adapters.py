"""Provider adapters used by the MT5/LLM proxy.

Only configured providers are enabled. Missing credentials are skipped. The
module uses the existing Anthropic SDK and the standard library for
OpenAI-compatible HTTP endpoints so no extra dependency is required.
"""
import json
import os
import urllib.error
import urllib.request
from typing import Any

from anthropic import Anthropic

from .router import Provider, ProviderError


def _http_json(url: str, headers: dict[str, str], body: dict[str, Any], timeout: float = 20.0) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={**headers, "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        raise ProviderError(str(exc.code), raw[:500]) from exc
    except (urllib.error.URLError, TimeoutError) as exc:
        raise ProviderError("503", str(exc)) from exc


def _anthropic_call(system: str, user_json: str) -> str:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        raise ProviderError("404", "ANTHROPIC_API_KEY is not configured")
    client = Anthropic(api_key=key, timeout=20.0, max_retries=0)
    model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
    try:
        msg = client.messages.create(
            model=model,
            max_tokens=300,
            system=system,
            messages=[{"role": "user", "content": user_json}],
        )
    except Exception as exc:
        status = str(getattr(exc, "status_code", "503"))
        raise ProviderError(status, str(exc)) from exc
    return "".join(block.text for block in msg.content if getattr(block, "type", None) == "text")


def _openai_compatible_call(base_url: str, api_key: str, model: str, system: str, user_json: str) -> str:
    data = _http_json(
        base_url.rstrip("/") + "/chat/completions",
        {"Authorization": f"Bearer {api_key}"} if api_key else {},
        {
            "model": model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user_json},
            ],
            "temperature": 0,
            "max_tokens": 300,
        },
    )
    try:
        return str(data["choices"][0]["message"]["content"])
    except (KeyError, IndexError, TypeError) as exc:
        raise ProviderError("502", "invalid provider response") from exc


def build_providers(system: str, user_json: str) -> list[Provider]:
    """Build the ordered chain from AGENT_FAILOVER_PROVIDERS.

    Supported names: anthropic, openai, openrouter, local. A provider with
    missing credentials is omitted rather than causing the whole service to
    fail at startup.
    """
    names = [x.strip().lower() for x in os.getenv("AGENT_FAILOVER_PROVIDERS", "anthropic").split(",") if x.strip()]
    providers: list[Provider] = []

    for name in names:
        if name == "anthropic" and os.getenv("ANTHROPIC_API_KEY"):
            providers.append(Provider("anthropic", lambda _payload, s=system, u=user_json: _anthropic_call(s, u)))
        elif name == "openai" and os.getenv("OPENAI_API_KEY"):
            providers.append(Provider(
                "openai",
                lambda _payload, s=system, u=user_json: _openai_compatible_call(
                    os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
                    os.environ["OPENAI_API_KEY"],
                    os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                    s,
                    u,
                ),
            ))
        elif name == "openrouter" and os.getenv("OPENROUTER_API_KEY"):
            providers.append(Provider(
                "openrouter",
                lambda _payload, s=system, u=user_json: _openai_compatible_call(
                    "https://openrouter.ai/api/v1",
                    os.environ["OPENROUTER_API_KEY"],
                    os.getenv("OPENROUTER_MODEL", "openai/gpt-4o-mini"),
                    s,
                    u,
                ),
            ))
        elif name == "local" and os.getenv("LOCAL_LLM_BASE_URL"):
            providers.append(Provider(
                "local",
                lambda _payload, s=system, u=user_json: _openai_compatible_call(
                    os.environ["LOCAL_LLM_BASE_URL"],
                    os.getenv("LOCAL_LLM_API_KEY", ""),
                    os.getenv("LOCAL_LLM_MODEL", "local-model"),
                    s,
                    u,
                ),
            ))
    return providers
