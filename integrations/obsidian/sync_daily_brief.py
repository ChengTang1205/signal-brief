#!/usr/bin/env python3
"""Sync today's Signal Brief into an Obsidian Vault as a clean Daily Note (zero dependencies).

Usage:
  python3 integrations/obsidian/sync_daily_brief.py --vault ~/Documents/ObsidianVault
  python3 integrations/obsidian/sync_daily_brief.py --vault ~/Documents/ObsidianVault --folder "Daily Brief" --limit 15
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

DEFAULT_FEED_URL = "https://signal-brief-e8i.pages.dev/data/latest.json"
DEFAULT_SITE_URL = "https://signal-brief-e8i.pages.dev"


def fetch_latest_json(url: str) -> dict:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "SignalBrief-Obsidian/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        # Fallback to system curl (uses OS trust store cleanly on macOS)
        raw = subprocess.check_output(["curl", "-sSL", url], timeout=20)
        return json.loads(raw.decode("utf-8"))


def render_obsidian_note(payload: dict, *, limit: int = 15, site_url: str = DEFAULT_SITE_URL) -> str:
    date_str = str(payload.get("date") or datetime.now().strftime("%Y-%m-%d"))
    gen_at = str(payload.get("generated_at") or date_str)
    dig = payload.get("daily_digest") if isinstance(payload.get("daily_digest"), dict) else {}
    headline = str(dig.get("headline") or f"Signal Brief {date_str}").strip()
    summary = str(dig.get("summary") or "").strip()
    rp = payload.get("risk_pulse") if isinstance(payload.get("risk_pulse"), dict) else {}
    mkt = payload.get("market_ticker") or []
    events = (payload.get("events") or [])[:limit]

    key_syms = ["^GSPC", "^IXIC", "^HSI", "000001.SS", "NVDA", "0700.HK", "GC=F", "BTC-USD"]
    by_sym = {str(m.get("symbol") or ""): m for m in mkt if isinstance(m, dict)}
    mkt_rows = []
    for sym in key_syms:
        m = by_sym.get(sym)
        if not m:
            continue
        pct = float(m.get("pct") or 0.0)
        sign = "+" if pct >= 0 else ""
        mkt_rows.append(
            f"| [{m.get('label')} (`{sym}`)]({site_url}/?ticker={sym}) | {m.get('price')} | {sign}{pct:.2f}% |"
        )

    lines = [
        "---",
        f"date: {date_str}",
        f"updated: \"{gen_at}\"",
        f"source: \"{site_url}/\"",
        "tags:",
        "  - signal-brief",
        "  - daily-news",
        "  - markets",
        "---",
        "",
        f"# ⚡ Signal Brief · {date_str}",
        "",
        f"> **{headline}**",
    ]
    if summary:
        lines.extend([">", f"> {summary}"])
    if rp.get("summary"):
        lines.extend(["", f"**Risk Pulse ({rp.get('score', '-')}/100 · {rp.get('label', '')})**: {rp['summary']}"])

    if mkt_rows:
        lines.extend(
            [
                "",
                "## Global Markets Snapshot",
                "",
                "| Asset | Price | Change |",
                "| :--- | ---: | ---: |",
                *mkt_rows,
            ]
        )

    lines.extend(["", f"## Top {len(events)} High-Signal Stories", ""])
    for idx, ev in enumerate(events, 1):
        title = str(ev.get("title_zh") or ev.get("title") or "").strip()
        orig = str(ev.get("title") or "").strip() if (ev.get("lang") == "en" and ev.get("title_zh")) else ""
        src = str(ev.get("source") or "")
        cnt = int(ev.get("count") or 1)
        url = str(ev.get("url") or "")
        imp = str(ev.get("impact_zh") or "").strip()
        ang = str(ev.get("angles_zh") or "").strip()
        ents = [f"#{str(e).replace(' ', '_')}" for e in (ev.get("entities") or [])[:4]]

        lines.append(f"### {idx}. [{title}]({url})")
        meta = f"- **Source**: {src}" + (f" ({cnt} articles corroborated)" if cnt >= 2 else "")
        if ents:
            meta += " · " + " ".join(ents)
        lines.append(meta)
        if orig:
            lines.append(f"- *Original*: {orig}")
        if imp:
            lines.append(f"- **Why It Matters**: {imp}")
        if ang:
            lines.append(f"- **Viewpoints**: {ang}")
        lines.append("")

    lines.extend(
        [
            "---",
            f"- Interactive Terminal: {site_url}/",
            f"- Dual-Host AI Podcast RSS: {site_url}/podcast.xml",
            f"- Permanent Daily Edition: {site_url}/daily/{date_str}.html",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="Sync today's Signal Brief into an Obsidian Vault.")
    ap.add_argument("--vault", required=True, help="Path to your Obsidian Vault directory")
    ap.add_argument("--folder", default="Signal Brief", help="Subfolder inside the vault (default: 'Signal Brief')")
    ap.add_argument("--limit", type=int, default=15, help="Number of top stories to include (default: 15)")
    ap.add_argument("--feed-url", default=DEFAULT_FEED_URL, help="Override latest.json URL")
    args = ap.parse_args()

    payload = fetch_latest_json(args.feed_url)
    date_str = str(payload.get("date") or datetime.now().strftime("%Y-%m-%d"))
    out_dir = Path(args.vault).expanduser().resolve() / args.folder
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"{date_str}.md"
    out_file.write_text(render_obsidian_note(payload, limit=args.limit), encoding="utf-8")
    print(f"Synced Signal Brief ({date_str}) -> {out_file}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
