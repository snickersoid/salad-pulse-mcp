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


def _trim(x, n=60):
    """keep answers small for the model context"""
    if isinstance(x, list):
        return [_trim(i, n) for i in x[:n]]
    if isinstance(x, dict):
        return {k: _trim(v, n) for k, v in x.items()}
    return x


@mcp.tool()
@tool
async def get_discussed(period: str = "24h", sort: str | None = None, limit: int = 20, offset: int = 0, q: str | None = None) -> dict:
    """Discussion ranking over a period (1h, 24h, 7d, 30d): who the market talks about most, with mentions, change and sentiment.
    q searches by name or symbol."""
    return _trim(await get("/api/v1/asset/discussed", {"period": period, "sort": sort, "limit": max(1, min(limit, 100)), "offset": offset, "q": q}))


@mcp.tool()
@tool
async def get_asset_hover(asset_ids: str) -> dict:
    """Compact cards for several assets at once (comma separated ids, up to 20): rank, mentions and change, discussion index,
    sentiment, price, market cap."""
    return await get("/api/v1/asset/hover", {"ids": asset_ids})


@mcp.tool()
@tool
async def get_asset_social(asset_id: str, period: str = "24h") -> dict:
    """Social breakdown of one asset: who mentioned it, weight of channels, sentiment and mention dynamics."""
    return _trim(await get("/api/v1/asset/%s/social" % seg(asset_id), {"period": period}))


@mcp.tool()
@tool
async def get_asset_derivatives(asset_id: str) -> dict:
    """Derivatives snapshot for one asset: open interest, funding, long/short ratio, liquidations."""
    return await get("/api/v1/asset/%s/derivs" % seg(asset_id))


@mcp.tool()
@tool
async def get_asset_candles(asset_id: str, timeframe: str = "1h", limit: int = 300, end: int | None = None) -> dict:
    """Price candles (OHLCV). Pass end=<unix time of the oldest row> to page back in history; `more` tells if earlier data exists."""
    d = await get("/api/v1/coins/%s/candles" % seg(asset_id), {"tf": timeframe, "limit": max(1, min(limit, 1000)), "end": end})
    ts = [r.get("time") for r in d.get("rows", []) if r.get("time")]
    if ts and d.get("more"):
        d["next_end"] = min(ts)
    return d


@mcp.tool()
@tool
async def get_l1_networks(hours: int = 24) -> dict:
    """L1 ecosystem tracker: networks (Solana, Ethereum, TON, ...) with tokens, mentions, share of attention, market cap and TVL."""
    return await get("/api/v1/l1/networks", {"hours": max(1, min(hours, 720))})


@mcp.tool()
@tool
async def get_l1_network(key: str, hours: int = 24, include_new_dex_tokens: bool = False) -> dict:
    """One L1 network: summary, ecosystem tokens with mentions and sentiment, on-chain metrics; optionally new DEX tokens."""
    return _trim(await get("/api/v1/l1/net/" + seg(key), {"hours": max(1, min(hours, 720)), "dex": 1 if include_new_dex_tokens else None}), 40)


@mcp.tool()
@tool
async def get_segments() -> dict:
    """Market segments (memes, NFT, mining, AI, L2, ...) with posts in 24h, change, authors and asset counts."""
    return await get("/api/v1/seg")


@mcp.tool()
@tool
async def get_token_sales() -> dict:
    """Token sales and listings tracker: upcoming and recent TGE, exchange listings and raises with stage and mentions."""
    return _trim(await get("/api/v1/ts"), 40)


@mcp.tool()
@tool
async def get_replay(days: int = 7) -> dict:
    """Time machine: daily frames of market attention for the last N days (max 90)."""
    return _trim(await get("/api/v1/replay", {"days": max(1, min(days, 90))}), 40)


@mcp.tool()
@tool
async def get_upcoming_events(limit: int = 20, days: int = 30) -> dict:
    """Upcoming scheduled events (unlocks, listings, releases) sorted by date."""
    return _trim(await get("/api/v1/events/upcoming", {"limit": max(1, min(limit, 100)), "days": max(1, min(days, 365))}))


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
