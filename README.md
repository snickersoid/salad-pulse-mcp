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
| `get_service_status` | Freshness and health of the data pipelines |

Resource: `salad-pulse://about`. All index values are on a 0-100 scale. Missing data comes back as `null` or an empty list.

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
