# Signal Brief · 信号早报

[简体中文](./README.md) · **English** · [MIT](./LICENSE)

**One headline says 14.6%. Another says 5.9%. Are they measuring the same period?**

Signal Brief uses Python to group Chinese and English RSS headlines by story. Compare headlines, check the original sources or publish your own digest.

- **Read** · [Compare the two mining difficulty headlines](https://signal-brief-e8i.pages.dev/en/stories/2026-12-29/ev_art_7daffca852da/?utm_source=github_readme) · [Read today’s briefing](https://signal-brief-e8i.pages.dev/en/live/?utm_source=github_readme)
- **Try** · [Replay 14 separate revenue reports and 7 headlines about one merger in Python](#run-the-example) · [Group your own headlines](https://signal-brief-e8i.pages.dev/en/lab/play/?mode=own&utm_source=github_readme)
- **Build** · [Publish a website and RSS feed in three steps](#publish-your-first-edition) · [Preview locally](#quick-start-local)

## Publish your first edition

A free GitHub account is enough. Both the repository and the site will be public. GitHub Actions installs the translation tools. You can skip Cloudflare, email delivery and model API keys.

1. [Create a repository from the template](https://github.com/ChengTang1205/signal-brief/generate). Choose **Public** and name it something like `my-brief`.
   - **Default feeds** · Continue to step 2.
   - **Custom feeds** · [Open the AI and development preset](https://signal-brief-e8i.pages.dev/builder/?lang=en&preset=ai&utm_source=github_readme), adjust sources and keywords, then select **Preview my front page**. Download `feeds.json`, replace `brief_runner/feeds.json` in your new repository and commit to the default branch. Keep private URLs, sensitive keywords and secrets out of the file.
2. In your new repository, open **Settings → Pages**. Under **Build and deployment → Source**, choose **GitHub Actions**. The workflow is already included.
3. Open **Actions → Build & Deploy Signal Brief → Run workflow**. Run it on the default branch, then open the URL in the successful `deploy` job.

For RSS, append `rss.xml` to the site URL. For a project site, keep the repository name in the path, as in `https://YOUR-ACCOUNT.github.io/my-brief/rss.xml`. [Change feeds or troubleshoot deployment](#customize-your-site).

**Check the run summary.** **Verified publication** links to the home page and RSS feed after the reader loads and the published RSS matches the build. **Build only** means no publication target is configured. Follow the Pages settings link and rerun, or configure both Cloudflare Pages secrets and set `SITE_BASE_URL` to the public site address.

The build keeps the previous release if too many English headlines are missing. The summary identifies affected rows by their zero-based index in `data/latest.json`. For `model-unavailable`, check the local model installation. For `fact-or-quality-check`, compare the source amounts and percentages with the translation. Short financial headlines get an extra local attempt if the subject, action and amount can all be checked. No additional API key is needed.

## See how grouping works

Choose **Edit these headlines in the lab** below a story’s source list. Run the original pair, then change a place or company name and rerun it. The browser compares the original wording, so headlines in different languages may land in separate groups.

[Try the latest edition](https://signal-brief-e8i.pages.dev/en/lab/play/?sample=edition&utm_source=github_readme_demo_en). Compare browser and Python groupings for four original headlines, two publishers per story. Save the headlines and the engine in one folder, then run `python3 signal-brief-dedup.zip --file headlines.txt` offline. The sample changes with each edition. If there are too few sources, use the archived examples below.

[Try deduplication · 6 headlines, 2 groups](https://signal-brief-e8i.pages.dev/en/lab/play/?sample=quick&utm_source=github_readme_demo_en). The preview groups reports about Nano Banana 3 (lines 1, 3 and 5) and Gemini Minis (lines 2, 4 and 6). [Try your own headlines](https://signal-brief-e8i.pages.dev/en/lab/play/?mode=own&utm_source=github_readme) locally in the browser or [run the archived examples in Python](#run-the-example).

[<img src="./docs/media/dedup-en.gif" width="720" alt="Replay of two archived samples. Fourteen revenue reports stay separate and seven headlines about one merger form one group." />](https://signal-brief-e8i.pages.dev/en/lab/play/?sample=merger&utm_source=github_readme)

In the archive, similar wording put 14 companies in one group. The Python replay separates them and keeps seven reports about one merger together. [Inspect the source headlines](https://signal-brief-e8i.pages.dev/en/lab/dedup/revenue/?utm_source=github_readme) or [replay the merger](https://signal-brief-e8i.pages.dev/en/lab/dedup/merger/?utm_source=github_readme). These examples illustrate the rules on fixed samples.

[Check eight earnings headline pairs](docs/audits/financial-headlines.md) · [Follow channels and keywords](https://signal-brief-e8i.pages.dev/en/live/?cat=following&utm_source=github_readme)

Choose **Follow story** in the reader to prioritize updates on this device. Follow or unfollow directly on a comparison page. My Brief keeps the saved link even when a group splits or the current edition has no clear match. Favorite channels, keywords and watchlist symbols shape up to five personal picks. Use RSS, calendar reminders or the Mandarin podcast while email delivery is waitlisted.

## Run the example

With Git and Python 3.10+ you can check all four samples without an API key or a package install.

```sh
git clone --depth 1 https://github.com/ChengTang1205/signal-brief.git
cd signal-brief
python3 -m examples.verify_groups
```

Look for `Revenue` with 14 titles in 14 groups and `Merger` with 7 titles in 1 group. The last line flags an ambiguous headline for review.

[Python API and CLI](docs/dedup-python.md) · [Grouping code](./brief_runner/news_dedup_engine.py) · [Regression tests](./tests/test_news_dedup_engine.py) · [Report a grouping mistake](https://github.com/ChengTang1205/signal-brief/issues/new?template=dedup.yml)

**Star this repository** to find the examples and the publishing template again.

## Read or publish a briefing

**[Read today’s briefing](https://signal-brief-e8i.pages.dev/en/live/?utm_source=github_readme)** · [Compare coverage](https://signal-brief-e8i.pages.dev/en/stories/?utm_source=github_readme) · [Build your own feed](https://signal-brief-e8i.pages.dev/builder/?lang=en&utm_source=github_readme) · [Explore market tools](https://signal-brief-e8i.pages.dev/tools/?lang=en&utm_source=github_readme)

[Get one comparison a day by RSS](https://signal-brief-e8i.pages.dev/en/stories/daily.xml) · [Explore the project](https://signal-brief-e8i.pages.dev/en/open-source/?utm_source=github_readme) · [Build an AI research digest](https://signal-brief-e8i.pages.dev/en/guides/research/?utm_source=github_readme) · [Publish with GitHub Actions](https://signal-brief-e8i.pages.dev/en/guides/actions/?utm_source=github_readme)

### Group your own headlines

[Try 2–100 headlines in your browser](https://signal-brief-e8i.pages.dev/en/lab/play/?utm_source=github_readme). Paste one per line and export the groups. Your text stays on your device. The browser uses simpler rules than the Python package, so the results may differ.

**[Install the Python package](docs/dedup-python.md)** · Python 3.10+ · No runtime dependencies. Start with a UTF-8 file containing one headline per line.

```sh
python -m pip install https://github.com/ChengTang1205/signal-brief/releases/download/v1.5.0/signal_brief_dedup-0.1.2-py3-none-any.whl
signal-brief-dedup headlines.txt
```

<details>
<summary>Run the example ZIP or explore more cases</summary>

[Download the Python examples](https://signal-brief-e8i.pages.dev/lab/dedup/signal-brief-dedup.zip) and run these commands in your downloads folder with Python 3.10 or later. They use the standard library and require no API key.

```bash
python3 signal-brief-dedup.zip --example revenue
python3 signal-brief-dedup.zip --example merger
```

[How grouping works](https://signal-brief-e8i.pages.dev/en/guides/dedup/?utm_source=github_readme) · [Product launches and a review](https://signal-brief-e8i.pages.dev/en/lab/dedup/models/?utm_source=github_readme) · [Market alerts](https://signal-brief-e8i.pages.dev/en/lab/dedup/markets/?utm_source=github_readme) · [Interactive tour](https://signal-brief-e8i.pages.dev/en/tour/?utm_source=github_readme)

A [separate audit](./docs/audits/2026-12-dedup.md) measured incorrect pairings on a fixed sample of 91 pairs and found 56 before the change and 0 after. [See the tests](./tests/test_news_dedup_engine.py).

</details>

### Same story or two?

[Make four editorial calls](https://signal-brief-e8i.pages.dev/en/lab/quiz/?utm_source=github_readme), then compare them with the Python replay. Would you group a product announcement and a hands-on review together?

### Automate a digest with n8n

[Download three n8n workflows](https://signal-brief-e8i.pages.dev/en/n8n/?utm_source=github_readme) · [Setup and JSON files](integrations/n8n/)

Preview AI headlines, company alerts or arXiv abstracts before you connect your own Telegram bot. All imports start inactive.

**[v1.5.0](https://github.com/ChengTang1205/signal-brief/releases/tag/v1.5.0)** · The public site covers **120 sources in 13 sections** on a 30-minute schedule. [Compare NVIDIA, TSMC and Broadcom](https://signal-brief-e8i.pages.dev/compare/nvda-vs-tsm-vs-avgo/?range=1Y&lang=en&utm_source=github_readme) · [Preview an AI reading list](https://signal-brief-e8i.pages.dev/builder/?preset=ai&lang=en&utm_source=github_readme) · [English hub](https://signal-brief-e8i.pages.dev/en/?utm_source=github_readme) · [Apple Podcasts](https://podcasts.apple.com/hk/podcast/id6845326834)

### Customize your site

- **Change the sources.** [Download a feed configuration](https://signal-brief-e8i.pages.dev/builder/?lang=en&utm_source=github_readme), replace `brief_runner/feeds.json` in your repository and commit it to the default branch. Keep private feed URLs and credentials out of public files.
- **Check a skipped deployment.** If `build` succeeds but `deploy` is skipped, check the Pages source in [step 2](#publish-your-first-edition) and start a new run. [Full setup and troubleshooting guide](https://signal-brief-e8i.pages.dev/en/guides/actions/?utm_source=github_readme)
- **Add delivery or AI summaries.** A manual run publishes the site and previews messages in the logs. The workflow is scheduled every 30 minutes. Scheduled runs send messages only after you configure a channel. [Optional services and delivery](#hosting-and-delivery)

Each story has a bilingual permalink and links to its sources. The 20 comparison pages use daily closes from shared trading dates and show the data date. Missing prices stay unavailable. Set `SIGNAL_COMPARE_SNAPSHOTS=1` to include price snapshots in local builds. Preset links omit custom feeds and keywords.

<img src="./docs/screenshots/desktop-flagship.png" alt="Signal Brief Desktop Flagship UI" width="880" />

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

## 20 Stock, ETF & Crypto Comparison Pages + Tools

- AI & Semis: [NVDA vs AMD ↗](https://signal-brief-e8i.pages.dev/compare/nvda-vs-amd/?lang=en&utm_source=github_readme) · [NVDA vs TSM vs AVGO ↗](https://signal-brief-e8i.pages.dev/compare/nvda-vs-tsm-vs-avgo/?lang=en&utm_source=github_readme) · [TSM vs ASML ↗](https://signal-brief-e8i.pages.dev/compare/tsm-vs-asml/?lang=en&utm_source=github_readme)
- ETFs & Mega-Caps: [SPY vs QQQ ↗](https://signal-brief-e8i.pages.dev/compare/spy-vs-qqq/?lang=en&utm_source=github_readme) · [QQQ vs VOO ↗](https://signal-brief-e8i.pages.dev/compare/qqq-vs-voo/?lang=en&utm_source=github_readme) · [AAPL vs MSFT ↗](https://signal-brief-e8i.pages.dev/compare/aapl-vs-msft/?lang=en&utm_source=github_readme) · [TSLA vs BYD ↗](https://signal-brief-e8i.pages.dev/compare/tsla-vs-byd/?lang=en&utm_source=github_readme)
- China/HK & Macro: [Tencent vs Alibaba ↗](https://signal-brief-e8i.pages.dev/compare/0700-hk-vs-9988-hk/?lang=en&utm_source=github_readme) · [Bitcoin vs Gold ↗](https://signal-brief-e8i.pages.dev/compare/btc-vs-gold/?lang=en&utm_source=github_readme) · [S&P 500 vs Hang Seng ↗](https://signal-brief-e8i.pages.dev/compare/gspc-vs-hsi/?lang=en&utm_source=github_readme)
- Zero-account retention: installable **PWA** + one-click **08:30 daily calendar reminder (`.ics`)** + [all 20 comparisons & DCA/compound calculators ↗](https://signal-brief-e8i.pages.dev/tools/?lang=en&utm_source=github_readme)

---

## Connect to Your AI Assistant (Agent Skill, Remote MCP & Local Stdio)

### 1. Install as an Agent Skill (Claude Code / Cursor / Codex / Antigravity)
```bash
npx skills add ChengTang1205/signal-brief
```

### 2. Zero-Auth Remote MCP Server (7 Read-Only Tools, Zero API Key)

Connect Claude Desktop, Cursor, Windsurf, OpenClaw, or any MCP client directly to Signal Brief's live 120-source news feed, 45-asset quotes, global ticker search, and technical indicators:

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

To read on your computer, you can skip creating a GitHub repository and publishing a site. Use Git, Python 3.12 and `curl` in a macOS or Linux terminal. Fetching feeds requires an internet connection.

```bash
git clone https://github.com/ChengTang1205/signal-brief.git
cd signal-brief
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install opencc-python-reimplemented
SITE_BASE_URL=http://127.0.0.1:8000 python3 brief_runner/daily_brief.py --no-seen --no-translate --app-dir dist -o brief_today.html
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open the [local reader](http://127.0.0.1:8000/) or [RSS feed](http://127.0.0.1:8000/rss.xml). The `--no-translate` flag keeps the original text. Press `Ctrl+C` to stop the server.

This setup skips the optional podcast dependency. If you see `No module named 'edge_tts'`, the site and RSS feed still work. To enable podcasts, install `edge-tts`. It sends the script to an online speech service.

For **translation in both directions**, stop the server and run these commands in the same terminal. The two empty values ignore any existing model keys for this build only. The first run downloads and caches the models using `curl`. If the English-to-Chinese model is unavailable, the app may try an online translator. Check names and figures against the originals.

```bash
python3 -m pip install ctranslate2 sentencepiece
GEMINI_API_KEY='' DEEPSEEK_API_KEY='' SITE_BASE_URL=http://127.0.0.1:8000 \
  python3 brief_runner/daily_brief.py --no-seen --app-dir dist -o brief_today.html
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

## Hosting and delivery

For the site, RSS and basic translation, [follow the three steps above](#publish-your-first-edition) and leave all optional settings empty. GitHub Pages derives the site URL, including the project path. For Cloudflare Pages or another custom host, set the Actions variable `SITE_BASE_URL` to the full public URL.

Configure optional repository secrets in **Settings → Secrets and variables → Actions**. For AI summaries and enhanced translation, set `GEMINI_API_KEY` or `DEEPSEEK_API_KEY` after checking your provider’s quota. To override the default Gemini model, set the `GEMINI_MODEL` variable.

To publish to Cloudflare Pages as well, set `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`. If your project or branch differs from `signal-brief` or `main`, update `--project-name` and `--branch` in the [workflow](.github/workflows/update-brief.yml) first.

Set the Actions variable `INDEXNOW_ENABLED=true` to opt into IndexNow. GitHub Pages derives the address automatically. For Cloudflare, configure `SITE_BASE_URL`. The optional `INDEXNOW_KEY` is a public verification string. The workflow checks the sitemap before deployment and verifies the live files before notifying IndexNow in batches of 300. It skips notifications if verification fails. Losing the checkpoint cache triggers a full batched submission. Submit `sitemap.xml` separately in Google Search Console.

For delivery, use `FEISHU_WEBHOOK_URL`, `WECOM_WEBHOOK_URL` or both `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Scheduled builds that reach the morning step between 08:20 and 08:45 Hong Kong time attempt delivery. Telegram also receives breaking alerts. To preview without sending, run `SITE_BASE_URL=http://localhost:8000 python3 brief_runner/push_webhook.py --dry-run --data dist/data/latest.json`.

The static site works without Workers. To enable optional services, configure each Worker separately from GitHub Actions.

- Replace the example URLs in each `wrangler.toml`. Set `SITE_BASE_URL` to your site including the project path. Set `EXTRA_ALLOWED_ORIGINS` to the browser origin, such as `https://example.github.io`. Separate multiple origins with commas.
- Deploy quotes first. Set the MCP Worker's `QUOTES_API_BASE` to your quotes host and point its `QUOTES_SERVICE` binding to that service.
- For scheduled email, set `FROM_EMAIL` on the subscription Worker and provide `SIGNAL_SUBSCRIBE_URL` (e.g. `https://mail.example.org/subscribe`) or override the unsubscribe origin with `SUBSCRIBE_ORIGIN` (e.g. `https://mail.example.org`). Self-hosted sites skip scheduled email until the unsubscribe origin is available.

Set your HTTPS endpoints in Actions variables. Use `SIGNAL_AI_URL` ending in `/ask`, `SIGNAL_SUBSCRIBE_URL` ending in `/subscribe`, `SIGNAL_PULSE_URL` ending in `/pulse`, `SIGNAL_QUOTES_BASE` for the quotes host, and `SIGNAL_MCP_URL` ending in `/mcp`.

Leave `PODCAST_ARCHIVE_ORIGIN` empty for the first release. Once your first episode is live, you can set it to the full URL of the directory containing your published `podcast.xml`. The build can then restore earlier recordings if its cache is lost.

If a mirror serves your audio, set `PODCAST_MEDIA_BASE_URL` to its deployment root, including any subpath. The mirror should serve the same `data/archive/podcast/` files and return HTTP 206 for MP3 byte-range requests. The show page and RSS address continue to use `SITE_BASE_URL`.

The first successful recording from 08:00 Hong Kong time becomes that day’s episode. Its RSS title, notes and audio URL stay fixed as the news site updates. The legacy `data/daily_brief.mp3` URL always serves the latest available recording.

## MCP directories

[![Remote MCP](https://img.shields.io/badge/Remote_MCP-7_Read--Only_Tools-7C3AED?style=for-the-badge)](https://signal-brief-mcp.signal-brief-ctang.workers.dev/)
[![MCP Registry](https://img.shields.io/badge/Official_MCP_Registry-Listed-111827?style=for-the-badge)](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.ChengTang1205/signal-brief)
[![Signal Brief MCP connector](https://glama.ai/mcp/connectors/io.github.ChengTang1205/signal-brief/badges/score.svg)](https://glama.ai/mcp/connectors/io.github.ChengTang1205/signal-brief)

## License

MIT License — see [LICENSE](./LICENSE).
