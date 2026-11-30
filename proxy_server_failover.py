"""Failover-enabled MT5 -> LLM proxy.

Use this entrypoint when continuous provider fallback is required:
    uvicorn proxy_server_failover:app --host 127.0.0.1 --port 8000
"""
import json
import os

from dotenv import load_dotenv
from fastapi import FastAPI
from pydantic import BaseModel

from agent_failover.adapters import build_providers
from agent_failover.router import FailoverRouter, ProviderError

load_dotenv()
app = FastAPI()

SYSTEM = (
    "Ты помощник-фильтр для торгового советника по XAUUSD. "
    "Тебе приходит JSON: сигнал советника (signal), цена, Volume Profile "
    "(poc, vah, val), сессия и последние свечи [open, high, low, close, tick_volume]. "
    "Оцени, стоит ли подтвердить сигнал. Отвечай ТОЛЬКО JSON без пояснений вокруг: "
    '{"bias":"long|short|none","confidence":0.0-1.0,"reason":"коротко"}'
)


class Snapshot(BaseModel):
    symbol: str
    timeframe: str
    session: str = ""
    signal: str = "none"
    price: float
    poc: float | None = None
    vah: float | None = None
    val: float | None = None
    candles: list[list[float]] = []


def _fallback(reason: str) -> dict:
    return {"bias": "none", "confidence": 0.0, "reason": reason}


def _parse(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise ProviderError("502", "provider returned no JSON")
    try:
        data = json.loads(text[start : end + 1])
    except json.JSONDecodeError as exc:
        raise ProviderError("502", "provider returned invalid JSON") from exc
    bias = str(data.get("bias", "none")).lower()
    if bias not in ("long", "short", "none"):
        bias = "none"
    try:
        confidence = max(0.0, min(1.0, float(data.get("confidence", 0))))
    except (TypeError, ValueError):
        confidence = 0.0
    return {"bias": bias, "confidence": confidence, "reason": str(data.get("reason", ""))[:200]}


@app.post("/decide")
def decide(snapshot: Snapshot) -> dict:
    providers = build_providers(SYSTEM, snapshot.model_dump_json())
    if not providers:
        return _fallback("no LLM provider configured")
    try:
        text = FailoverRouter(providers).run(snapshot.model_dump())
        result = _parse(str(text))
    except ProviderError as exc:
        result = _fallback(f"providers exhausted: {exc.code}")
    except Exception as exc:
        result = _fallback(f"failover error: {type(exc).__name__}")
    print(snapshot.symbol, snapshot.timeframe, snapshot.signal, "->", result, flush=True)
    return result


@app.get("/health")
def health() -> dict:
    configured = [x.strip() for x in os.getenv("AGENT_FAILOVER_PROVIDERS", "anthropic").split(",") if x.strip()]
    return {"ok": True, "providers": configured}
