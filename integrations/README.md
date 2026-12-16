# Productivity Integrations (Raycast & Obsidian)

Zero-dependency scripts to pull Signal Brief's live 116-source news & global stock technicals straight into your daily workflow — no API keys required.

## 1. Raycast Script Command (`raycast/signal-brief.sh`)

Instant live stock quote + technicals (`MA20/50/200`, `RSI(14)`, `MACD`, 52W range) + matched today's news right from Raycast on macOS.

1. Open **Raycast → Settings → Extensions → Script Commands → Add Directories**.
2. Select `integrations/raycast` (or copy `signal-brief.sh` into your scripts folder and run `chmod +x signal-brief.sh`).
3. Trigger **`Signal Brief`** in Raycast:
   - Pass any ticker (`NVDA`, `0700.HK`, `600519`, `BTC-USD`) for live technical diagnostics + news.
   - Leave empty for today's Top 5 global signals.

## 2. Obsidian Daily Brief Sync (`obsidian/sync_daily_brief.py`)

Saves today's Signal Brief digest, key market snapshot, and Top 15 stories with YAML frontmatter and entity tags straight into your Obsidian Vault:

```bash
python3 integrations/obsidian/sync_daily_brief.py --vault ~/Documents/ObsidianVault
```

Tip: Run it via macOS `cron` or `launchd` at `08:30` daily so your morning brief is already waiting inside Obsidian when you open your laptop.

## [n8n](n8n/)

[中文下载](https://signal-brief-e8i.pages.dev/n8n/) · [English downloads](https://signal-brief-e8i.pages.dev/en/n8n/) · AI news, company watchlists and arXiv reading lists for Telegram. Delivery is disabled by default.
