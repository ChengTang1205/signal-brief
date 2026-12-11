---
name: signal-brief
description: Query real-time global finance, macro, AI & tech news from 116 CN/EN sources, live 45-asset global market pulse, global stock/ETF search, technical indicators (MA20/50/200, RSI(14), MACD, 52W range, YTD/1Y returns), 7-day entity timelines, and upcoming macro catalysts via Signal Brief's free zero-auth Remote MCP server and JSON endpoints. Use whenever the user asks for today's global market/AI news brief, stock technical analysis, multi-source news synthesis, or macro catalyst schedules.
---

# Signal Brief — Live Global Finance & AI Intelligence Skill

Signal Brief provides free, zero-API-key access to deduplicated bilingual (CN/EN) global news (116 curated sources updated every 30 minutes), live multi-asset market quotes, global stock/ETF technical diagnostics, and 7-day entity timelines.

## Preferred Access: Zero-Auth Remote MCP Server

Endpoint (Streamable HTTP JSON-RPC 2.0):

```text
https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp
```

MCP client configuration (Claude Desktop, Cursor, Windsurf, Cherry Studio, Antigravity):

```json
{
  "mcpServers": {
    "signal-brief": {
      "url": "https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp"
    }
  }
}
```

### 7 Read-Only Tools

1. `get_top_signals` — Top deduplicated signals by vertical (`all`, `finance`, `ai_tech`, `ev_auto`, `dev_sec`, `startup`, `world`, `science`, `crypto`, `cn`, `gadgets`, `gaming`, `health`, `sports`), optional `multi_source_only: true`.
2. `search_signals` — Bilingual keyword search across 550+ live events with automatic CN/EN synonym expansion (`英伟达`/`NVIDIA`/`NVDA`, `美联储`/`Fed`, `比特币`/`BTC`).
3. `get_market_and_risk_pulse` — Live 45-asset global market board, Macro Pulse (US 10Y-3M spread, VIX, Crypto Fear & Greed), Global Risk Temperature (0–100), and daily AI digest.
4. `search_market_ticker` — Search any global US/HK/A-Share stock, ETF, index, commodity, or crypto by CN/EN name or ticker (`AMD`, `拼多多`, `601318`, `0700.HK`, `BTC-USD`).
5. `get_asset_technicals` — Live price, daily %, 52-week range & percentile, multi-horizon returns (`1W/1M/3M/6M/YTD/1Y`), `MA20/50/200`, `RSI(14)`, `MACD(12,26,9)`, 20d annualized volatility, and matched today's news for any global ticker.
6. `get_entity_timeline` — Chronological multi-day coverage (up to 7 days) for any entity (`NVIDIA`, `Fed`, `OpenAI`, `Bitcoin`, `Tesla`, etc.).
7. `get_catalyst_calendar` — Upcoming high-impact macro, policy, earnings, crypto & tech catalysts.

## Direct HTTP Fallback (No MCP Client Needed)

When operating in a shell without a configured MCP client, invoke any tool directly with `curl`:

```bash
# 1. Get live technicals & matched news for NVIDIA (or any ticker like 0700.HK, 600519.SS, BTC-USD)
curl -sS -X POST https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"get_asset_technicals","arguments":{"symbol":"NVDA","include_news":true}}}'

# 2. Get top multi-source global news signals
curl -sS -X POST https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"get_top_signals","arguments":{"category":"all","limit":10,"multi_source_only":true}}}'

# 3. Get live 45-asset market board & global risk pulse
curl -sS -X POST https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp \
  -H "Content-Type: application/json" \
  -d '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_market_and_risk_pulse","arguments":{}}}'
```

## Deep-Links to Include in Responses

Always provide clickable interactive links when presenting results to the user:

- Interactive Brief (EN / ZH): `https://signal-brief-e8i.pages.dev/?lang=en` / `https://signal-brief-e8i.pages.dev/`
- Single-Ticker Technical Drawer: `https://signal-brief-e8i.pages.dev/?ticker=<SYMBOL>&lang=en`
- Multi-Ticker Normalized Compare: `https://signal-brief-e8i.pages.dev/?compare=NVDA,TSM,AVGO&range=1Y&lang=en`
- Machine-Readable Index: `https://signal-brief-e8i.pages.dev/llms.txt`
- Open-Source Repository (MIT): `https://github.com/ChengTang1205/signal-brief`
