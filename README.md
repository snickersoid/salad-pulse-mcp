# salad-pulse-mcp

MCP server for **[SAL'AD PULSE](https://pulse.babayoga.pro)**, a free crypto index portal that shows what the market talks about. It gives AI agents (Claude, Cursor, VS Code, ChatGPT API and others) read-only access to social attention, sentiment, market heat and event data for hundreds of assets.

The server is a thin layer over the public REST API ([salad-pulse-api](https://github.com/snickersoid/salad-pulse-api)): it has no database access and no secrets, and every tool call is one HTTP request. Data pipelines and index internals are not part of this repository.

## Tools

| Tool | What it does |
|---|---|
| `get_market_overview` | Social Index (0-100) with yesterday and week-ago values, Fear & Greed, market cap, BTC dominance, trending assets |
| `list_assets` | Assets with price and key index values; sort by discussion, market cap, volume, price change or any index |
| `get_asset` | One asset with all index values and a 7-day price sparkline |
| `list_indices` | Available indices with category, interval and status |
| `get_index_history` | Index history for the market or one asset |
| `get_period_changes` | What moved in the last N hours: discussion, rank shifts, price change |
| `get_events` | Recent events (large transfers, listings, news) |
| `get_narratives` | Themes the market is talking about |
| `get_anomalies` | Recent anomalies in attention and market data |
| `get_discussed` | Discussion ranking for a chosen period, with search |
| `get_asset_hover` | Compact cards for up to 20 assets at once |
| `get_asset_social` | Who mentioned an asset, channel weights, sentiment |
| `get_asset_derivatives` | Derivatives snapshot of an asset |
| `get_asset_candles` | Price candles with pagination |
| `get_l1_networks`, `get_l1_network` | L1 ecosystem tracker: networks, tokens, on-chain metrics, new DEX tokens |
| `get_segments` | Market segments |
| `get_token_sales` | Token sales and listings tracker |
| `get_replay` | Time machine: daily frames of market attention |
| `get_upcoming_events` | Upcoming scheduled events |
| `get_service_status` | Freshness and health of the data pipelines |

Resource: `salad-pulse://about`. All index values are on a 0-100 scale. Missing data comes back as `null` or an empty list.

## Hosted MCP with the full feature set

Besides this open source stdio server, SAL'AD PULSE runs a hosted MCP server at `https://pulse.babayoga.pro/mcp` (Streamable HTTP, `Authorization: Bearer pk_live_...`). It exposes 86 tools that mirror the keyed Data API one to one, with English descriptions written for agent tool selection. Status: closed beta, keys are issued by hand.

- Demo (Free and Basic plans): `get_overview`, `get_rating`, `get_asset`, `get_usage`, up to 100 calls per day. Full set: Pro plan. Every call counts against the plan quota; large answers are trimmed to fit the model context.
- `ask_pulse` (AI analyst with its own quota) is announced as "coming soon" and returns a clear error for now.

```bash
claude mcp add --transport http salad-pulse https://pulse.babayoga.pro/mcp --header "Authorization: Bearer pk_live_YOUR_KEY"
```

<details><summary>All 86 hosted tools</summary>

| Tool | Endpoint under /pro/v1 | Plan | What it does |
|---|---|---|---|
| `get_overview` | `/overview` | Free | Market overview: SAL'AD Social Index (0-100) with yesterday/week-ago values, Fear & Greed, total market cap, BTC dominance, top trending assets |
| `get_rating` | `/rating` | Free | Ranking of assets: sort=discussion (default) or mcap, volume, chg_1h, chg_24h, chg_7d, rank, or any index key |
| `get_discussed` | `/discussed` | Free | Discussion ranking over a chosen period: who the market talks about most, with mention counts, change vs previous period and sentiment |
| `get_bubbles` | `/bubbles` | Basic+ | Bubble-chart data: assets by chosen metric and period |
| `get_heatmap` | `/heatmap` | Basic+ | Heatmap of market attention by asset |
| `get_anomalies` | `/anomalies` | Basic+ | Anomalies: assets with unusual spikes of mentions or sentiment right now |
| `get_derivatives` | `/market/derivatives` | Basic+ | Derivatives overview of the market: open interest, funding, long/short ratio by assets |
| `get_derivatives_series` | `/market/derivatives/series` | Basic+ | Derivatives time series (open interest, funding) for one asset or the market |
| `get_liquidations` | `/market/liquidations` | Basic+ | Liquidations by exchange and side over the window |
| `get_market_flows` | `/market/flows` | Basic+ | Capital flows between segments and assets over the window |
| `get_onchain_flows` | `/market/onchain-flows` | Basic+ | On-chain flows (exchange in/out, stablecoin movements) over the window |
| `get_attention` | `/market/attention` | Basic+ | Attention structure of the market by days |
| `get_languages` | `/market/languages` | Basic+ | Distribution of discussion by language |
| `get_pools` | `/market/pools` | Basic+ | DEX pools activity overview |
| `get_halflife` | `/market/halflife` | Basic+ | Half-life of attention: how fast discussion of assets decays |
| `get_metric` | `/market/metrics` | Basic+ | Time series of any internal metric by name (see the metric list in the docs), market-wide or for one asset |
| `get_metric_latest` | `/market/metrics/latest` | Basic+ | Latest value of a metric for all assets |
| `get_index_meta` | `/market/index-meta` | Basic+ | Index details over the window: components and recent values |
| `get_asset` | `/assets/{asset_id}` | Free | One asset card: price, changes, mentions, ALL index values (0-100), sentiment, 7-day sparkline |
| `get_asset_hover` | `/assets/hover` | Basic+ | Compact hover cards for several assets at once (up to 20 ids, comma separated): rank, mentions 24h and change, discussion index, sentiment, verdict, channels, price, market cap, changes, volume |
| `get_asset_social` | `/assets/{asset_id}/social` | Basic+ | Social breakdown of one asset: who mentioned it, weight of channels, sentiment and mention dynamics for the period |
| `get_asset_derivatives` | `/assets/{asset_id}/derivatives` | Basic+ | Derivatives snapshot for one asset: open interest, funding, long/short ratio, liquidations across exchanges |
| `get_asset_calendar` | `/assets/{asset_id}/calendar` | Basic+ | Nearest scheduled events (unlocks, listings, releases) for one asset |
| `get_asset_events` | `/assets/{asset_id}/events` | Basic+ | Event history and upcoming events of one asset with price/attention impact signals |
| `get_asset_trust` | `/assets/{asset_id}/trust` | Basic+ | Trust and data-health score of one asset: how reliable its social signal is (bots, concentration, freshness) |
| `get_asset_candles` | `/assets/{asset_id}/candles` | Basic+ | Price candles (OHLCV) with pagination: pass end=<unix time of the oldest row> to load earlier history |
| `list_indices` | `/indices` | Free | Registry of all SAL'AD PULSE indices: key, name, category, update interval, status |
| `get_index` | `/indices/{key}` | Basic+ | Time series of an index as [unix_time, value] pairs, market-wide or for one asset (coin) |
| `get_narratives` | `/narratives` | Free | Market narratives (AI, memes, DeFi, RWA...) with strength of discussion, change and leading assets |
| `get_narratives_radar` | `/narratives/radar` | Basic+ | Narrative radar: narratives positioned by strength and momentum over time |
| `get_narratives_emerging` | `/narratives/emerging` | Basic+ | Emerging narratives: new topics that start to gain attention before they hit the ranking |
| `get_narrative` | `/narratives/{key}` | Basic+ | One narrative in detail: dynamics, assets inside, top voices |
| `get_segments` | `/segments` | Free | Market segments (memes, NFT, mining, AI, L2, ...) with posts in 24h, change, authors and asset counts |
| `get_segment` | `/segments/{key}` | Basic+ | One segment in detail: assets, discussion dynamics, leaders |
| `get_token_sales` | `/token-sales` | Basic+ | Token sales and listings tracker: upcoming and recent token sales (TGE, exchange listings, fundraises) with stage, 7d/24h mentions, first-seen time and links |
| `get_l1_networks` | `/l1/networks` | Free | L1 ecosystem tracker: list of networks (Solana, Ethereum, TON, Avalanche, ...) with tokens count, mentions, share of market attention, market cap, TVL and sparkline |
| `get_l1_network` | `/l1/networks/{key}` | Basic+ | One L1 network: summary, tokens of the ecosystem with mentions and sentiment, on-chain metrics and new DEX tokens (dex=1) |
| `get_period` | `/period` | Basic+ | Ranking for an arbitrary period: hours back or a frm/to range (unix time) |
| `get_replay` | `/replay` | Basic+ | Time machine: daily frames of market attention for the last N days or a frm/to range, to replay how the market mood changed |
| `get_events_upcoming` | `/events/upcoming` | Free | Upcoming events (unlocks, listings, releases, conferences) sorted by date with impact signals |
| `get_events_list` | `/events/list` | Basic+ | Events catalogue with filters: group, status and text search q |
| `get_event` | `/events/item/{event_id}` | Basic+ | One scheduled event in detail |
| `get_event_signals` | `/events/item/{event_id}/signals` | Basic+ | Social and price signals around one event |
| `get_events_summary` | `/events/market/summary` | Basic+ | Market events summary: counts and impact by kind over the last days |
| `get_events_feed` | `/events/market/feed` | Basic+ | Feed of market events (listings, hacks, unlocks...) with filters by kind and asset |
| `get_market_event` | `/events/market/item/{event_id}` | Basic+ | One market event with its effect on attention and price |
| `get_listings` | `/events/listings` | Basic+ | Exchange listings and their effect on price and attention |
| `get_hacks` | `/events/hacks` | Basic+ | Hacks and exploits with losses and aftermath |
| `get_hack` | `/events/hacks/{hack_id}` | Basic+ | One hack in detail |
| `get_recent_events` | `/events/recent` | Basic+ | Latest events feed, optionally for one asset or kind |
| `get_memes_summary` | `/memes/summary` | Basic+ | Meme and NFT segment summary |
| `get_memes` | `/memes` | Basic+ | Meme tokens ranking with attention and market data |
| `get_new_tokens` | `/memes/new` | Basic+ | Newly launched DEX tokens in the last hours with liquidity, volume and attention |
| `get_token` | `/memes/token` | Basic+ | One DEX token by chain and contract address |
| `get_token_launches` | `/token-launches` | Basic+ | Token launches and sales: launch rate by chain, funnel, survivors of the first hours and days |
| `get_boosts` | `/memes/boosts` | Basic+ | Boosted (promoted) DEX tokens |
| `get_nft` | `/nft` | Basic+ | NFT collections attention and market overview |
| `get_gifts` | `/gifts` | Basic+ | Telegram gifts market overview |
| `get_noobgems` | `/noobgems` | Basic+ | Early gem candidates list |
| `get_rug_summary` | `/rug/summary` | Basic+ | Rug-pull warning summary |
| `get_rug_tokens` | `/rug/tokens` | Basic+ | Tokens with rug-pull risk scores, filterable by cohort |
| `get_rug_alerts` | `/rug/alerts` | Basic+ | Latest rug-pull alerts |
| `get_rug_token` | `/rug/token` | Basic+ | Rug-pull analysis of one token by chain and address |
| `get_rug_retro` | `/rug/retro` | Basic+ | Retrospective: how past warnings played out |
| `get_prenews_summary` | `/prenews/summary` | Basic+ | Pre-news summary: cases where attention preceded the news |
| `get_prenews_cases` | `/prenews/cases` | Basic+ | Pre-news cases list with filters |
| `get_prenews_case` | `/prenews/case` | Basic+ | One pre-news case |
| `get_trust_scoreboard` | `/trust/scoreboard` | Basic+ | Trust scoreboard: reliability of the social signal across assets |
| `get_trust_health` | `/trust/health` | Basic+ | Data health of the whole system: freshness and coverage of sources |
| `get_people` | `/people` | Basic+ | Opinion leaders and influencers with reach and hit rate |
| `get_person` | `/people/{key}` | Basic+ | One opinion leader: calls, accuracy, topics |
| `get_influencers` | `/influencers` | Basic+ | Influencers ranking |
| `get_predictions` | `/predictions` | Basic+ | Tracked predictions with status and outcome |
| `get_calls` | `/calls` | Basic+ | Calls (buy/sell opinions) of leaders, optionally for one asset |
| `get_calls_candles` | `/calls/candles` | Basic+ | Price candles with calls marked, for charts |
| `get_celebrity` | `/celebrity` | Basic+ | Celebrity crypto cases overview |
| `get_celebrity_case` | `/celebrity/cases/{case_id}` | Basic+ | One celebrity case |
| `get_receipts` | `/receipts` | Basic+ | Receipts: archived proofs of who said what and when |
| `find_receipts` | `/receipts/search` | Basic+ | Search receipts by text s |
| `get_receipt` | `/receipts/{receipt_id}` | Basic+ | One receipt |
| `get_origin` | `/origin` | Basic+ | Origin tracing: where narratives and memes started |
| `trace_origin` | `/origin/trace` | Basic+ | Trace the origin of a topic: s must be narr:<narrative key>, coin:<asset id> or term:<word> |
| `get_widget_data` | `/widgets/{kind}` | Basic+ | Data for embeddable widgets (kind: talk, hot, pulse or bubbles; optional segment, network or coin filters) |
| `get_status` | `/status` | Free | Service status and freshness of data sources |
| `get_usage` | `/usage` | Free | Current plan, remaining quota and usage by day of this key |
| `ask_pulse` | `/ask` | Basic+ | AI analyst (coming soon): ask a question in plain language and get a full market breakdown built from Pulse modules |

</details>

## Install

```bash
pip install .            # from a checkout
salad-pulse-mcp          # stdio (default)
salad-pulse-mcp --http --port 3530   # streamable HTTP on http://127.0.0.1:3530/mcp
```

## Connect

### Claude Code
```bash
claude mcp add salad-pulse -- salad-pulse-mcp
```

### Cursor (`~/.cursor/mcp.json`) and other stdio clients
```json
{ "mcpServers": { "salad-pulse": { "command": "salad-pulse-mcp" } } }
```

### Claude Desktop (`claude_desktop_config.json`)
```json
{ "mcpServers": { "salad-pulse": { "command": "uvx", "args": ["--from", "/path/to/salad-pulse-mcp", "salad-pulse-mcp"] } } }
```

### VS Code (`.vscode/mcp.json`)
```json
{ "servers": { "salad-pulse": { "type": "stdio", "command": "salad-pulse-mcp" } } }
```

## Configuration

| Variable | Default | Meaning |
|---|---|---|
| `PULSE_API_BASE` | `https://pulse.babayoga.pro` | API base URL |
| `PULSE_MCP_HOST` / `PULSE_MCP_PORT` | `127.0.0.1` / `3530` | HTTP mode bind address |

## Example prompts

- "What is the market Social Index today and how does it compare with last week?"
- "Which L1 assets gained the most discussion in the last 24 hours?"
- "Show the sentiment history for SOL over the last week."

## Development

```bash
pip install -e '.[test]'
python -m pytest
```

## Data attribution

Data is provided by SAL'AD PULSE. If you show it to users, please link back to https://pulse.babayoga.pro.

## License

[Apache-2.0](LICENSE)

## Links

- Main site: https://altpulse.pro
- Sandbox (technical, current API base): https://pulse.babayoga.pro
- Source of the portal itself: https://github.com/snickersoid/salad-pulse (private)
