import asyncio

import httpx

from salad_pulse_mcp import core, server


def fake(handler):
    transport = httpx.MockTransport(handler)
    real = httpx.AsyncClient

    class Client(real):
        def __init__(self, *a, **k):
            super().__init__(transport=transport)

    return Client


def run(coro):
    return asyncio.run(coro)


def test_slim_coin_drops_heavy_fields():
    c = {"id": "bitcoin", "symbol": "BTC", "logo": "/x.webp", "spark_7d": [1, 2], "idx": {"discussion": 90, "fomo": 3}}
    s = core.slim_coin(c)
    assert "logo" not in s and "spark_7d" not in s and s["idx"] == {"discussion": 90}
    assert core.slim_coin(c, full=True)["idx"]["fomo"] == 3


def test_list_assets_caps_limit_and_slims(monkeypatch):
    seen = {}

    def handler(req):
        seen["q"] = dict(req.url.params)
        return httpx.Response(200, json=[{"id": "a", "symbol": "A", "logo": "/l", "idx": {"discussion": 1}}])

    monkeypatch.setattr(httpx, "AsyncClient", fake(handler))
    out = run(server.list_assets(limit=9999))
    assert seen["q"]["limit"] == "100" and "logo" not in out[0]


def test_api_error_becomes_value_error(monkeypatch):
    monkeypatch.setattr(httpx, "AsyncClient", fake(lambda r: httpx.Response(404, text="nope")))
    try:
        run(server.get_asset("zzz"))
        assert False
    except ValueError as e:
        assert "Not found" in str(e)


def test_tools_registered():
    names = {t.name for t in run(server.mcp.list_tools())}
    assert {"get_market_overview", "list_assets", "get_asset", "get_index_history"} <= names


def test_candles_next_end(monkeypatch):
    def handler(req):
        return httpx.Response(200, json={"rows": [{"time": 200}, {"time": 100}], "more": True})

    monkeypatch.setattr(httpx, "AsyncClient", fake(handler))
    out = run(server.get_asset_candles("bitcoin", limit=2))
    assert out["next_end"] == 100
