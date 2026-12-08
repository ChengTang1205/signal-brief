<div align="center">

# ⚡ Signal Brief (信号早报)

**Zero-server-cost, 30-minute real-time bilingual (CN/EN) AI news terminal, dual-host podcast & public Remote MCP server**

[![Live Demo](https://img.shields.io/badge/⚡_Live_Demo-signal--brief--e8i.pages.dev-0284c7?style=for-the-badge)](https://signal-brief-e8i.pages.dev/)
[![Remote MCP](https://img.shields.io/badge/🔌_Remote_MCP-5_Read--Only_Tools-7c3aed?style=for-the-badge)](https://signal-brief-mcp.signal-brief-ctang.workers.dev/)
[![Podcast RSS](https://img.shields.io/badge/🎙️_AI_Podcast-podcast.xml-059669?style=for-the-badge)](https://signal-brief-e8i.pages.dev/podcast.xml)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)](./LICENSE)

[简体中文](./README.md) · [English](./README_EN.md)

</div>

---

## What Is Signal Brief?

**Signal Brief** aggregates **104 curated Chinese & English first-hand sources** across **13 verticals** (Macro Finance, AI Tech, EV & Autonomy, Dev/Sec, Startups, World, Science, Crypto, CN Business, Gadgets, Gaming, Health, Sports — plus **GitHub Trending** and **HuggingFace Daily Papers**) every **30 minutes** on a **\$0 serverless stack** (GitHub Actions + Cloudflare Pages / Workers / D1 / KV / Workers AI).

### Key Capabilities
- **Cross-Lingual Event Deduplication & Noise Filtering**: Collapses duplicate CN + EN coverage of the same story (~50% noise reduction), blocks promo/hiring fluff, and scores each cluster transparently (`Signal = Resonance × Authority × Keywords × Freshness`).
- **Multi-Source Perspective Contrast**: Automatically surfaces a 1-line comparison of how Western and Chinese/industry outlets frame the same breaking event.
- **Zero-Redirect Streaming AI Q&A + Chief Editor Timeline Chat**: Powered by Cloudflare Workers AI + 24h shared KV cache — ask follow-up questions inside any article drawer or chat across the entire channel/day timeline.
- **Dual-Host Conversational AI Podcast MP3**: Synthesizes a daily 2-host neural audio briefing (pure Python MPEG frame join, zero `ffmpeg`) with an Apple Podcasts / Xiaoyuzhou compliant `podcast.xml` and `1400×1400` square cover.
- **3 Professional Views**: Switch seamlessly between **Magazine**, **7×24 Wire Timeline**, and **Multi-Channel Bento Grid** (`⌘K` command palette, `J/K` navigation, Dark / Sepia / Light themes).
- **Global Risk Pulse & 7-Day Entity Story Arcs**: Live 9-asset market ticker, 0–100 Risk Temperature Gauge, Cross-Domain Convergence badges, trend lifecycle tags (`Burst` / `Rising` / `Sustained`), boolean watch syntax (`keyword`, `+must`, `!mute`) with Spotlight highlights, and 1-click **Obsidian** export.
- **Full Distribution & SEO Engine**: Cloudflare D1 + Resend daily email newsletter (`08:00 GMT+8`), Telegram breaking alerts + morning MP3 push, Featured/Full/Per-Channel RSS, and static SEO `/daily/`, `/weekly/`, `/topic/` pages with JSON-LD & `sitemap.xml`.

---

## 🔌 Public Read-Only Remote MCP Server

Connect Claude Desktop, Cursor, OpenClaw, or any MCP client directly to Signal Brief's live 104-source deduplicated intelligence feed — no API key required:

```json
{
  "mcpServers": {
    "signal-brief": {
      "url": "https://signal-brief-mcp.signal-brief-ctang.workers.dev/mcp"
    }
  }
}
```

Available read-only tools: `get_top_signals`, `search_signals`, `get_market_and_risk_pulse`, `get_entity_timeline`, `get_catalyst_calendar`.

---

## 🚀 Quick Start (Local)

```bash
git clone https://github.com/ChengTang1205/signal-brief.git
cd signal-brief
pip install opencc-python-reimplemented edge-tts
python3 brief_runner/daily_brief.py --no-seen --no-translate --app-dir dist -o dist/full.html
python3 -m http.server 8000 -d dist
```

## License

MIT License — see [LICENSE](./LICENSE).
