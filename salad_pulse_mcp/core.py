"""Thin layer over the public SAL'AD PULSE REST API. The MCP server never touches any database:
every tool call is one read-only HTTP request."""
import os
from typing import Any, Optional
from urllib.parse import quote

import httpx

API_BASE = os.environ.get("PULSE_API_BASE", "https://pulse.babayoga.pro").rstrip("/")
USER_AGENT = "salad-pulse-mcp/0.1"

ERRORS = {
    404: "Not found. Check the asset id (use list_assets to see valid ids).",
    422: "Invalid request parameters.",
    429: "Rate limit reached. Wait a little and try again.",
}


class ApiError(Exception):
    pass


def clean(d: dict) -> dict:
    return {k: v for k, v in d.items() if v is not None and v != ""}


def slim_coin(c: dict, full: bool = False) -> dict:
    """Compact asset record for LLM context: no logos, no sparklines unless asked."""
    out = {k: c.get(k) for k in ("id", "symbol", "name", "rank", "sector", "price", "chg_1h", "chg_24h", "chg_7d",
                                 "mcap", "vol_24h", "mentions_1h", "mentions_24h") if k in c}
    idx = c.get("idx") or {}
    out["idx"] = idx if full else {k: idx.get(k) for k in ("discussion", "sentiment", "social_momentum", "market_heat") if k in idx}
    if full and "spark_7d" in c:
        out["spark_7d"] = c["spark_7d"]
    return out


async def get(path: str, params: Optional[dict] = None, client: Optional[httpx.AsyncClient] = None) -> Any:
    url = API_BASE + path
    try:
        if client is not None:
            r = await client.get(url, params=clean(params or {}))
        else:
            async with httpx.AsyncClient(timeout=45, headers={"User-Agent": USER_AGENT}) as cl:
                r = await cl.get(url, params=clean(params or {}))
    except httpx.HTTPError as e:
        raise ApiError("Cannot reach the SAL'AD PULSE API: %s" % e.__class__.__name__)
    if r.status_code >= 400:
        raise ApiError("HTTP %s. %s" % (r.status_code, ERRORS.get(r.status_code, r.text[:200])))
    return r.json()


def seg(value: str) -> str:
    return quote(str(value), safe="")
