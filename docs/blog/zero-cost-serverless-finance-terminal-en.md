# How I Built a $0 Serverless Bilingual Finance & AI Terminal on Free Gemini, Cloudflare Pages, 4 Workers, D1, and Remote MCP

> Live English Hub: https://signal-brief-e8i.pages.dev/en/ | 20 Comparisons & Tools: https://signal-brief-e8i.pages.dev/tools/?lang=en | Chinese UI: https://signal-brief-e8i.pages.dev/ | Source Code (MIT): https://github.com/ChengTang1205/signal-brief

Most indie financial news aggregators die from infrastructure drag before they ever reach 100 readers: a rented VPS, a managed database, brittle cron scrapers, paid LLM & market-data APIs, and constant maintenance.

**Signal Brief (`v1.4.0`)** takes the opposite constraint: **truly `$0/mo` with zero always-on servers**. Every 30 minutes, a fully automated pipeline ingests 120 Chinese and English first-hand sources (including NBA & top deep essays), translates and synthesizes bilingual digests on Google AI Studio's free `gemini-3.5-flash-lite` tier, tracks 45+ live global tickers with technical indicators and 20 stock/ETF comparison pages, generates a daily two-host podcast, and exposes a zero-auth 7-tool Remote MCP server — all inside GitHub Actions, Google AI Studio, and Cloudflare's free tier.

## 1. Architecture: Offline Heavy Lifting + Edge Low-Latency Reads

- **GitHub Actions (every 30 min)**: Fetches 120 RSS/Atom/JSON feeds concurrently, compresses ~50% duplicate noise with local semantic + entity-anchor clustering, generates a 55 KB gzip progressive first-paint slice (`latest-top.json`, 83% smaller) + full `latest.json`, 13 vertical RSS feeds, content-addressed daily dual-host MP3 episodes + `podcast.xml`, and 180+ static SEO pages (Git-backed permanent CN/EN daily archives, 45 bilingual asset pages with `hreflang`, 20 `/compare/` pages with Schema.org JSON-LD, 30 hot-entity 7-day timelines, per-page 1200×630 PNG social cards, `llms.txt`, and `sitemap.xml`), then pings **IndexNow** post-deploy.
- **Cloudflare Pages + Installable PWA**: Serves the single-file zero-framework frontend (with progressive hydration, PWA install prompt, and 08:30 daily `.ics` calendar reminder) and static archive directly from the edge.
- **Worker #1 (`signal-brief-quotes`)**: 60s edge-cached quotes for 45 global assets + Macro Pulse (10Y-3M spread, VIX, Crypto Fear & Greed), plus on-demand `1M–MAX` charts, `MA20/50/200`, `RSI(14)`, `MACD`, 52-week percentiles, and global stock/ETF search.
- **Worker #2 (`signal-brief-mcp`)**: Streamable HTTP JSON-RPC 2.0 Remote MCP server connected to the quotes Worker via Cloudflare **Service Binding** (zero public hops). Listed on the Official MCP Registry (`io.github.ChengTang1205/signal-brief`) and Glama (Grade A).
- **Worker #3 (`signal-brief-subscribe` + D1)**: Cookie-free first-party UV, engagement & retention analytics using daily salted SHA-256 hashes alongside newsletter waitlist storage.
- **Worker #4 (`signal-brief-ai-qa` + Workers AI + KV)**: Streaming bilingual (CN/EN) article Q&A, stock move attribution, and custom portfolio briefs backed by a language-scoped 24h KV cache.

## 2. Honest Monthly Cost Breakdown

| Component | Monthly Cost | Notes |
| :--- | :--- | :--- |
| GitHub Actions + GitHub Pages | **$0** | Public repo; incremental runs take ~55–85s |
| Cloudflare Pages + 4 Workers + D1 + KV | **$0** | Free Plan (100k Worker req/day, 5M D1 reads/day) |
| Free Bilingual LLM (Google AI Studio `gemini-3.5-flash-lite`) | **$0** | 7-day incremental cache cuts warm builds to ~5 LLM calls/run; supports DeepSeek/OpenAI APIs + local CTranslate2 offline fallback |
| Edge-TTS Podcast + 55 KB Progressive Bootstrap | **$0** | Dual-host neural TTS + 83% lighter initial JSON payload |

## 3. Five Engineering Lessons Learned

1. **Escaping the "AI-slop UI" look**: Rebuilding around a *Yahoo Finance × Financial Times × Ground News × Semafor* editorial layout (hairline rules, real news photography, cross-lingual source-split bars, and 2-column impact cards) dramatically raised readability.
2. **Immutable podcast audio archives**: Hashing each morning's MP3 into a content-addressed filename and cold-restoring prior episodes guarantees zero broken podcast enclosures.
3. **Durable Git-branch daily archive + structured SEO**: Storing historical editions on an orphan `daily-archive` branch eliminates cache-eviction 404s; pairing that with an `/en/` hub, 20 `/compare/` pages, Schema.org JSON-LD, and slice-accelerated pure-Python 1200×630 PNG OG cards turns daily runs into compounding search equity.
4. **First-party D1 analytics over ad-blocked scripts**: A tiny `sendBeacon('/pulse')` endpoint in D1 tracks accurate new vs. returning UV and tool conversions without third-party trackers or cookies, with `?owner=1` self-muting.
5. **Use Service Bindings between Workers**: Calling the quotes Worker from the MCP Worker over a Service Binding eliminates extra TLS hops.

## 4. Connect to Claude / Cursor in 1 Line (Free, No API Key)

```json
{
  "mcpServers": {
    "signal-brief": {
      "url": "https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp"
    }
  }
}
```
