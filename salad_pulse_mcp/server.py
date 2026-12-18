"""SAL'AD PULSE MCP server. Transports: stdio (default) and streamable HTTP."""
import argparse
import functools
import os

from mcp.server.fastmcp import FastMCP

from . import __version__, core
from .core import ApiError, get, seg, slim_coin

INSTRUCTIONS = (
    "SAL'AD PULSE shows what the crypto market talks about: social attention, sentiment, market heat and event impact "
    "for hundreds of assets. All index values are on a 0-100 scale. Source of all data: SAL'AD PULSE (https://pulse.babayoga.pro). "
    "Start with get_market_overview, use list_assets to find asset ids, then get_asset or get_index_history for detail. "
    "Missing data is returned as null or an empty list, not as an error."
)

mcp = FastMCP("salad-pulse", instructions=INSTRUCTIONS,
              host=os.environ.get("PULSE_MCP_HOST", "127.0.0.1"), port=int(os.environ.get("PULSE_MCP_PORT", "3530")),
              streamable_http_path="/mcp", stateless_http=True, json_response=True)


def tool(fn):
    """API errors become readable tool errors instead of crashing the server."""
    @functools.wraps(fn)
    async def wrapper(*a, **k):
        try:
            return await fn(*a, **k)
        except ApiError as e:
            raise ValueError(str(e))
    return wrapper


@mcp.tool()
@tool
async def get_market_overview() -> dict:
    """Market overview: SAL'AD Social Index (0-100) with yesterday and week-ago values, Fear & Greed,
    total market cap, BTC dominance and the top trending assets."""
    ov = await get("/api/v1/overview")
    ov["top_trending"] = [{k: t.get(k) for k in ("id", "symbol", "name", "price", "chg_24h", "discussion", "mentions_1h", "market_heat")}
                          for t in ov.get("top_trending", [])[:10]]
    return ov


@mcp.tool()
@tool
async def list_assets(sort: str = "discussion", limit: int = 20, sector: str | None = None, order: str = "desc") -> list:
    """List assets with price and key index values. sort: discussion, mcap, volume, chg_1h, chg_24h, chg_7d, rank
    or any index key from list_indices (for example sentiment, market_heat). sector example: L1, DeFi.
    limit is capped at 100."""
    rows = await get("/api/v1/coins", {"sort": sort, "limit": max(1, min(limit, 100)), "sector": sector, "order": order})
    return [slim_coin(c) for c in rows]


@mcp.tool()
@tool
async def get_asset(asset_id: str) -> dict:
    """One asset card with price, changes, mentions and ALL index values (0-100) plus a 7-day price sparkline.
    asset_id is the id from list_assets, for example 'bitcoin'."""
    return slim_coin(await get("/api/v1/coins/" + seg(asset_id)), full=True)


@mcp.tool()
@tool
async def list_indices() -> list:
    """Available indices: key, name, category, update interval and status. Use the key in get_index_history
    or as the sort field of list_assets."""
    rows = await get("/api/v1/indices")
    return [{k: r.get(k) for k in ("key", "name", "short", "category", "interval", "status", "last_ts", "coins_count")} for r in rows]


@mcp.tool()
@tool
async def get_index_history(index_key: str, asset_id: str | None = None, timeframe: str | None = None,
                            start: str | None = None, end: str | None = None) -> dict:
    """History of an index as [unix_timestamp, value] pairs. Without asset_id it returns the market-wide series
    (for example salad_social_index). timeframe example: 1h. start/end are ISO dates."""
    pts = await get("/api/v1/index/" + seg(index_key), {"coin": asset_id, "tf": timeframe, "from": start, "to": end})
    pts = pts[-500:] if isinstance(pts, list) else pts
    return {"index": index_key, "asset": asset_id, "points": pts}


@mcp.tool()
@tool
async def get_period_changes(hours: float = 24, top: int = 20) -> dict:
    """What changed over the last `hours` hours: assets whose discussion, rank or price moved most
    (discussion now vs then, rank shift, mentions, price change)."""
    d = await get("/api/v1/period", {"hours": hours, "top": max(1, min(top, 100))})
    d["coins"] = [{k: c.get(k) for k in ("id", "symbol", "name", "rank", "price", "disc", "disc_then", "d_disc",
                                         "mentions", "mentions_prev", "chg_price", "rank_shift")} for c in d.get("coins", [])]
    return d


@mcp.tool()
@tool
async def get_events(asset_id: str | None = None, kind: str | None = None, limit: int = 20) -> list:
    """Recent market and social events (large transfers, listings, news) optionally for one asset or one kind."""
    rows = await get("/api/v1/events", {"coin": asset_id, "kind": kind, "limit": max(1, min(limit, 100))})
    return [{k: r.get(k) for k in ("ts", "symbol", "kind", "title", "url", "impact")} for r in rows]


@mcp.tool()
@tool
async def get_narratives() -> list:
    """Narrative groups (themes the market is talking about) with their heat."""
    return await get("/api/v1/narratives")


@mcp.tool()
@tool
async def get_anomalies(limit: int = 20) -> list:
    """Recent statistical anomalies in attention and market data."""
    return await get("/api/v1/anomalies", {"limit": max(1, min(limit, 100))})


@mcp.tool()
@tool
async def get_service_status() -> dict:
    """Freshness and health of the data pipelines behind SAL'AD PULSE."""
    return await get("/api/v1/status")


@mcp.resource("salad-pulse://about")
def about() -> str:
    return INSTRUCTIONS + " Version %s." % __version__


def main(argv=None):
    ap = argparse.ArgumentParser(prog="salad-pulse-mcp", description="SAL'AD PULSE MCP server")
    ap.add_argument("--http", action="store_true", help="serve streamable HTTP on --host/--port instead of stdio")
    ap.add_argument("--host", default=None)
    ap.add_argument("--port", type=int, default=None)
    ap.add_argument("--version", action="store_true")
    a = ap.parse_args(argv)
    if a.version:
        print(__version__)
        return
    if a.host:
        mcp.settings.host = a.host
    if a.port:
        mcp.settings.port = a.port
    mcp.run("streamable-http" if a.http else "stdio")


if __name__ == "__main__":
    main()
