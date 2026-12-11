<div align="center">

# Signal Brief (信号早报)

**Zero-server-cost, 30-minute real-time bilingual (CN/EN) AI news terminal, global multi-asset technicals workbench, dual-host podcast & 7-tool public Remote MCP server**

[![Live Demo EN](https://img.shields.io/badge/Live_Demo-English_UI-0F4C81?style=for-the-badge)](https://signal-brief-e8i.pages.dev/?lang=en)
[![Live Demo CN](https://img.shields.io/badge/中文版-signal--brief--e8i.pages.dev-1D4ED8?style=for-the-badge)](https://signal-brief-e8i.pages.dev/)
[![Use this template](https://img.shields.io/badge/Self--Host_in_3_Min-Use_This_Template-16A34A?style=for-the-badge)](https://github.com/ChengTang1205/signal-brief/generate)
[![Remote MCP](https://img.shields.io/badge/Remote_MCP-7_Read--Only_Tools-7C3AED?style=for-the-badge)](https://signal-brief-mcp.signal-brief-ctang.workers.dev/)
[![MCP Registry](https://img.shields.io/badge/Official_MCP_Registry-Listed-111827?style=for-the-badge)](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.ChengTang1205/signal-brief)
[![Signal Brief MCP connector](https://glama.ai/mcp/connectors/io.github.ChengTang1205/signal-brief/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.ChengTang1205/signal-brief)
[![Apple Podcasts](https://img.shields.io/badge/Apple_Podcasts-Live-9333EA?style=for-the-badge)](https://podcasts.apple.com/hk/podcast/id6845326834)
[![License: MIT](https://img.shields.io/badge/License-MIT-B45309?style=for-the-badge)](./LICENSE)

[简体中文](./README.md) · [English](./README_EN.md) · [45 Core Assets (EN)](https://signal-brief-e8i.pages.dev/en/asset/) · [30 Entity Timelines](https://signal-brief-e8i.pages.dev/entity/) · [Architecture Blog](https://signal-brief-e8i.pages.dev/blog/zero-cost-serverless-finance-terminal-en.html) · [Live SVG Widgets](https://signal-brief-e8i.pages.dev/widgets/) · [llms.txt](https://signal-brief-e8i.pages.dev/llms.txt)

<br />

[![Signal Brief Live Global Markets & AI Pulse](https://signal-brief-e8i.pages.dev/widgets/pulse.svg)](https://signal-brief-e8i.pages.dev/?lang=en)

<sub>↑ Auto-updated every 30 minutes — <a href="https://signal-brief-e8i.pages.dev/widgets/">Embed this live SVG pulse card into your GitHub Profile, blog, or Obsidian in 1 line</a></sub>

<br />

<img src="./docs/screenshots/desktop-flagship.png" alt="Signal Brief Desktop Flagship UI" width="880" />

</div>

---

## Screenshots

<table>
  <tr>
    <td width="76%" valign="top">
      <img src="./docs/screenshots/asset-intelligence-drawer.png" alt="Slide-Over Asset Intelligence Drawer with 8 timeframes, benchmark compare overlay and technicals" />
      <p align="center"><sub><strong>Slide-Over Asset Intelligence Drawer</strong>: <code>1M–MAX</code> charts, normalized benchmark compare (Alpha), <code>MA20/50/200</code>, <code>RSI(14)</code>, <code>MACD</code>, AI attribution & matched news</sub></p>
    </td>
    <td width="24%" valign="top" align="center">
      <img src="./docs/screenshots/mobile-reading.png" alt="Responsive Mobile Reading View" width="165" />
      <p align="center"><sub><strong>Zero-Overflow Mobile View</strong>: Cross-lingual bars & audio dock</sub></p>
    </td>
  </tr>
</table>

---

## What Is Signal Brief?

**Signal Brief** aggregates **116 curated Chinese & English first-hand sources** (including **12 Tier-1 deep essay & research blogs** such as SemiAnalysis, Stratechery, Simon Willison, Ahead of AI, Import AI, Pragmatic Engineer, Benedict Evans, Cloudflare Blog, Martin Fowler & Marginal Revolution, plus **GitHub Trending** and **HuggingFace Daily Papers**) across **13 verticals** every **30 minutes** on a **\$0 serverless stack** (GitHub Actions + Cloudflare Pages / 4 Workers / D1 / KV / Workers AI).

### Key Capabilities
- **Cross-Lingual Deduplication & Perspective Contrast**: Collapses duplicate CN + EN coverage (~50% noise reduction), visualizes **Ground News**-style `Global vs CN` coverage bars, and renders **Semafor**-style 2-column `Why It Matters | Viewpoints` splits.
- **45-Asset Real-Time Global Markets + Market Heatmap & Global Ticker Search**: 60-second Cloudflare Edge Worker tracks 45 core assets across 6 tabs + Macro Pulse (10Y-3M spread, VIX, Crypto Fear & Greed) + a **1-click 45-Asset Market Heatmap** (breadth bar, Top 4 Gainers/Losers, sector averages). Built-in global search lets users look up **any** US/HK/A-Share stock, ETF, index, or crypto, pin it to a zero-login **`Custom Watchlist`**, and generate a **1-click AI Daily Portfolio Brief**.
- **Slide-Over Asset Intelligence Drawer (Compare Mode + Technicals)**: Click any ticker for an instant slide-over with **8 chart timeframes (`1M–MAX`)**, **Compare Mode normalized relative-return (%) overlay** (e.g. `NVDA vs S&P 500`, `Tencent vs HSI` with live Alpha spread & dual hover crosshair), `MA20` overlay, 52-week range percentile, 6-period return strip (`1W/1M/3M/6M/YTD/1Y`), technical dashboard (`MA20/50/200`, `RSI(14)`, `MACD`, 20d volatility), 1-click streaming AI attribution, TradingView / Yahoo Finance links, and matched news.
- **Flagship Editorial UI (Zero "AI-Slop")**: Combines Yahoo Finance / Bloomberg structural clarity with Financial Times hairline restraint, real news photography, Axios Top-5 Must-Read bar, Particle 3-tab Reader Sheet, Settings popover (Crisp White / Warm Paper / Dark, Heiti / Songti, International vs CN market colors), and a **zero-login `SB1-...` Cross-Device Sync Code**.
- **Zero-Redirect Streaming AI Q&A & Dual-Host Podcast MP3**: Powered by Cloudflare Workers AI + 24h KV cache; synthesizes a daily 2-host neural podcast MP3 with an Apple Podcasts / Xiaoyuzhou compliant `podcast.xml`.
- **Full Distribution & SEO Engine**: Cloudflare D1 + Resend daily newsletter, Telegram breaking alerts + morning MP3 push, 1080px browser-rendered editorial PNG share cards, 1-click Obsidian export, RSS feeds, and static SEO `/daily/`, `/weekly/`, `/topic/` pages with `sitemap.xml`.

---

## Shareable Live Compare Mode Links

- AI Chip Leaders (1Y): [NVDA vs TSM vs AVGO ↗](https://signal-brief-e8i.pages.dev/?compare=NVDA,TSM,AVGO&range=1Y&lang=en)
- China Tech Leaders (1Y): [Tencent vs Alibaba vs PDD ↗](https://signal-brief-e8i.pages.dev/?compare=0700.HK,9988.HK,PDD&range=1Y&lang=en)
- Macro Hedges (1Y): [Gold vs Bitcoin vs S&P 500 ↗](https://signal-brief-e8i.pages.dev/?compare=GC=F,BTC-USD,^GSPC&range=1Y&lang=en)

---

## Connect to Your AI Assistant (Agent Skill, Remote MCP & Local Stdio)

### 1. Install as an Agent Skill (Claude Code / Cursor / Codex / Antigravity)
```bash
npx skills add ChengTang1205/signal-brief
```

### 2. Zero-Auth Remote MCP Server (7 Read-Only Tools, Zero API Key)

Connect Claude Desktop, Cursor, Windsurf, OpenClaw, or any MCP client directly to Signal Brief's live 116-source news feed, 45-asset quotes, global ticker search, and technical indicators:

```json
{
  "mcpServers": {
    "signal-brief": {
      "url": "https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp"
    }
  }
}
```

### 3. Local Zero-Dependency Stdio MCP / Docker
```bash
npx -y github:ChengTang1205/signal-brief

# Or run via Docker
docker build -t signal-brief-mcp https://github.com/ChengTang1205/signal-brief.git
docker run -i --rm signal-brief-mcp
```

### 4. Productivity Integrations (`integrations/`)
- **Raycast Script Command** (`integrations/raycast/signal-brief.sh`): Type `sb NVDA` or `sb 0700.HK` for instant price, MA/RSI/MACD & matched headlines.
- **Obsidian Daily Brief Sync** (`integrations/obsidian/sync_daily_brief.py`): Sync today's digest, market snapshot & Top 15 stories into your Obsidian Vault in 1 command.

Available read-only tools:
- `get_top_signals` — Deduplicated multi-source news signals across 13 verticals
- `search_signals` — Bilingual keyword search with automatic CN/EN synonym expansion
- `get_market_and_risk_pulse` — Live 45-asset global market pulse, macro spread/VIX/F&G, and risk temperature
- `search_market_ticker` — Search any global stock, ETF, index, or crypto by CN/EN name or ticker
- `get_asset_technicals` — Live price, 52W percentile, YTD/1Y returns, MA20/50/200, RSI(14), MACD, volatility & matched news
- `get_entity_timeline` — 7-day chronological story arc for any entity
- `get_catalyst_calendar` — Upcoming macro, policy, earnings, and tech catalysts

---

## Quick Start (Local)

```bash
git clone https://github.com/ChengTang1205/signal-brief.git
cd signal-brief
pip install opencc-python-reimplemented edge-tts
python3 brief_runner/daily_brief.py --no-seen --no-translate --app-dir dist -o dist/full.html
python3 -m http.server 8000 -d dist
```

For self-hosting, set the `SITE_BASE_URL` Actions variable to your own public site URL. Leave `PODCAST_ARCHIVE_ORIGIN` empty for the first release. Once your first episode is live, you can set it to the full URL of the directory containing your published `podcast.xml`. The build can then restore earlier recordings if its cache is lost.

If a mirror serves your audio, set `PODCAST_MEDIA_BASE_URL` to its deployment root, including any subpath. The mirror should serve the same `data/archive/podcast/` files and return HTTP 206 for MP3 byte-range requests. The show page and RSS address continue to use `SITE_BASE_URL`.

The first successful recording from 08:00 Hong Kong time becomes that day’s episode. Its RSS title, notes and audio URL stay fixed as the news site updates. The legacy `data/daily_brief.mp3` URL always serves the latest available recording.

## License

MIT License — see [LICENSE](./LICENSE).
