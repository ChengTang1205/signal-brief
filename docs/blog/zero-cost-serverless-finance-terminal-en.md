# How I Built a $0 Serverless Bilingual Finance & AI Terminal on Cloudflare Pages, 4 Workers, D1, and Remote MCP

> Live English UI: https://signal-brief-e8i.pages.dev/?lang=en | Chinese UI: https://signal-brief-e8i.pages.dev/ | Source Code (MIT): https://github.com/ChengTang1205/signal-brief

Most indie financial news aggregators die from infrastructure drag before they ever reach 100 readers: a rented VPS, a managed database, brittle cron scrapers, paid market-data APIs, and constant maintenance.

**Signal Brief** takes the opposite constraint: **zero always-on servers**. Every 30 minutes, a fully automated pipeline ingests 116 Chinese and English first-hand sources, deduplicates cross-lingual coverage, tracks 45 live global tickers with technical indicators, synthesizes a daily two-host podcast, and exposes a zero-auth 7-tool Remote MCP server — all inside GitHub Actions and Cloudflare's free tier.

## 1. Architecture: Offline Heavy Lifting + Edge Low-Latency Reads

- **GitHub Actions (every 30 min)**: Fetches 116 RSS/Atom/JSON feeds concurrently, compresses ~50% duplicate noise with local semantic + entity-anchor clustering, generates `latest.json`, 13 vertical RSS feeds, content-addressed daily dual-host MP3 episodes + `podcast.xml`, and 150+ static SEO pages (permanent CN/EN daily archives, 45 bilingual asset pages with `hreflang`, 30 hot-entity 7-day timelines, per-page 1200×630 PNG social cards, `llms.txt`, and `sitemap.xml`), then pings **IndexNow** post-deploy.
- **Cloudflare Pages**: Serves the single-file zero-framework frontend and static archive directly from the edge.
- **Worker #1 (`signal-brief-quotes`)**: 60s edge-cached quotes for 45 global assets + Macro Pulse (10Y-3M spread, VIX, Crypto Fear & Greed), plus on-demand `1M–MAX` charts, `MA20/50/200`, `RSI(14)`, `MACD`, 52-week percentiles, and global stock/ETF search.
- **Worker #2 (`signal-brief-mcp`)**: Streamable HTTP JSON-RPC 2.0 Remote MCP server connected to the quotes Worker via Cloudflare **Service Binding** (zero public hops). Listed on the Official MCP Registry (`io.github.ChengTang1205/signal-brief`) and Glama (Grade A).
- **Worker #3 (`signal-brief-subscribe` + D1)**: Cookie-free first-party UV analytics using daily salted SHA-256 hashes alongside newsletter waitlist storage.
- **Worker #4 (`signal-brief-ai-qa` + Workers AI + KV)**: Streaming article Q&A, stock move attribution, and custom portfolio briefs backed by a 24h KV cache.

## 2. Honest Monthly Cost Breakdown

| Component | Monthly Cost | Notes |
| :--- | :--- | :--- |
| GitHub Actions + GitHub Pages | **$0** | Public repo; incremental runs take ~55–80s |
| Cloudflare Pages + 4 Workers + D1 + KV | **$0** | Free Plan (100k Worker req/day, 5M D1 reads/day) |
| Local EN→ZH NMT + Edge-TTS Podcast | **$0** | Cached ~79 MB CTranslate2 CPU model + dual-host neural TTS |
| Optional DeepSeek API Key | **Optional** | Runs at $0 without it; adds structured *Why It Matters \| Viewpoints* splits on top clusters for pennies/day |

## 3. Five Engineering Lessons Learned

1. **Escaping the "AI-slop UI" look**: Rebuilding around a *Yahoo Finance × Financial Times × Ground News × Semafor* editorial layout (hairline rules, real news photography, cross-lingual source-split bars, and 2-column impact cards) dramatically raised readability.
2. **Immutable podcast audio archives**: Hashing each morning's MP3 into a content-addressed filename and cold-restoring prior episodes guarantees zero broken podcast enclosures.
3. **Never prune indexed SEO pages**: Switching from 7-day rolling HTML deletion to permanent daily archive retention, paired with bilingual `hreflang` asset pages, 30 entity timelines, and slice-accelerated pure-Python 1200×630 PNG OG cards (~0.5s total for all 46 PNGs!), turns daily runs into compounding search equity.
4. **First-party D1 analytics over ad-blocked scripts**: A tiny `sendBeacon('/pulse')` endpoint in D1 tracks accurate new vs. returning UV without third-party trackers or cookies, with `?owner=1` self-muting.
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
