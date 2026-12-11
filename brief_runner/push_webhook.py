#!/usr/bin/env python3
"""Zero-dep Multi-Channel Distribution Pusher: Telegram Channel (Text + MP3 Audio + Breaking Alerts),
Feishu (飞书) & WeCom (企业微信).

Environment variables (all optional; unconfigured channels gracefully skip):
  - TELEGRAM_BOT_TOKEN   : Bot token from @BotFather
  - TELEGRAM_CHAT_ID     : Target channel/group ID (e.g. @signal_brief_cn or -100xxxxxxxxxx)
  - FEISHU_WEBHOOK_URL   : Feishu custom bot webhook
  - WECOM_WEBHOOK_URL    : WeCom custom bot webhook
  - SITE_BASE_URL        : Canonical site base URL (default: https://signal-brief-e8i.pages.dev)
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import time
import urllib.request
import urllib.error
from datetime import datetime, timedelta, timezone
import uuid
from pathlib import Path
from tempfile import NamedTemporaryFile

from delivery_state import DeliveryState

DEFAULT_SITE_URL = "https://signal-brief-e8i.pages.dev"
PREVIEW_URL = "https://signal-brief-subscribe.signal-brief-ctang.workers.dev/preview"


def _site_base() -> str:
    return (os.environ.get("SITE_BASE_URL", "") or DEFAULT_SITE_URL).strip().rstrip("/") or DEFAULT_SITE_URL


def _esc(val: object) -> str:
    return html.escape(str(val if val is not None else ""), quote=True)


def _provider_reply(response, provider: str) -> tuple[bool, str]:
    try:
        payload = json.load(response)
        if provider == "telegram":
            ok = payload.get("ok")
            return (True, "accepted") if ok is True else (False, "rejected:provider") if ok is False else (False, "unknown:reply")
        code = payload.get("code", payload.get("StatusCode")) if provider == "feishu" else payload.get("errcode")
        return ((True, "accepted") if code == 0 else (False, "rejected:provider")
                if code is not None else (False, "unknown:reply"))
    except (TypeError, ValueError, AttributeError):
        return False, "unknown:reply"


def _http_failure(exc: Exception) -> tuple[bool, str]:
    if isinstance(exc, urllib.error.HTTPError) and 400 <= exc.code < 500 and exc.code not in {408, 409}:
        return False, f"rejected:http_{exc.code}"
    return False, "unknown:transport"


def _post_json(url: str, body: dict, timeout: int = 15, *, provider: str = "telegram") -> tuple[bool, str]:
    req = urllib.request.Request(
        url,
        data=json.dumps(body, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return _provider_reply(resp, provider)
    except Exception as exc:
        return _http_failure(exc)


def _post_multipart(url: str, fields: dict[str, str], file_field: str, file_path: Path, mime: str, timeout: int = 45) -> tuple[bool, str]:
    boundary = f"----SignalBrief{uuid.uuid4().hex}"
    chunks: list[bytes] = []
    for k, v in fields.items():
        chunks.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{k}"\r\n\r\n'
            f"{v}\r\n".encode("utf-8")
        )
    file_bytes = file_path.read_bytes()
    chunks.append(
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="{file_field}"; filename="{file_path.name}"\r\n'
        f"Content-Type: {mime}\r\n\r\n".encode("utf-8")
    )
    chunks.append(file_bytes)
    chunks.append(f"\r\n--{boundary}--\r\n".encode("utf-8"))
    body = b"".join(chunks)

    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return _provider_reply(resp, "telegram")
    except Exception as exc:
        return _http_failure(exc)


# ---- Feishu & WeCom Markdown Morning Brief ----

def build_digest_lines(payload: dict, top_n: int = 8) -> tuple[str, list[str]]:
    site = _site_base()
    gen = payload.get("generated_at", "")
    date_str = payload.get("date", "")
    dig = payload.get("daily_digest") or {}
    headline = dig.get("headline") or "今日全球高信号热点早报"
    summary = dig.get("summary") or ""

    lines = []
    if summary:
        lines.append(f"🧠 **60 秒全局总览**：{summary}\n")
    lines.append("📌 **今日重点热点**")
    for idx, ev in enumerate(payload.get("events", [])[:top_n], 1):
        title = ev.get("title_zh") or ev.get("title", "")
        src = ev.get("source", "")
        hot = f" 🔥{ev['count']}篇" if ev.get("count", 1) >= 2 else ""
        imp = ev.get("impact_zh") or ""
        lines.append(f"{idx}. [{title}]({ev.get('url', site)})（{src}{hot}）")
        if imp:
            lines.append(f"   > 💡 {imp}")

    cal = (payload.get("upcoming_calendar") or [])[:3]
    if cal:
        lines.append("\n📅 **近期重磅催化**")
        for c in cal:
            lines.append(f"- 【{c.get('date', '近期')} · {c.get('tag', '焦点')}】{c.get('title', '')}")

    lines.append(f"\n👉 [打开完整双语交互早报]({site}/) ｜ [📚 今日静态日刊]({site}/daily/{date_str}.html)")
    return f"⚡ 信号早报 · {gen} | {headline}", lines


def push_feishu(url: str, title: str, lines: list[str]) -> tuple[bool, str]:
    card = {
        "msg_type": "interactive",
        "card": {
            "header": {"title": {"tag": "plain_text", "content": title}, "template": "blue"},
            "elements": [{"tag": "markdown", "content": "\n".join(lines)}],
        },
    }
    return _post_json(url, card, provider="feishu")


def push_wecom(url: str, title: str, lines: list[str]) -> tuple[bool, str]:
    body = {"msgtype": "markdown", "markdown": {"content": f"### {title}\n\n" + "\n".join(lines)}}
    return _post_json(url, body, provider="wecom")


# ---- Telegram Channel Morning Digest, MP3 Audio & Breaking Multi-Source Alerts ----

def build_telegram_morning_html(payload: dict, top_n: int = 8) -> tuple[str, dict]:
    site = _site_base()
    gen = payload.get("generated_at", "")
    date_str = payload.get("date", "")
    dig = payload.get("daily_digest") or {}
    headline = dig.get("headline") or "今日全球高信号热点早报"
    summary = dig.get("summary") or ""
    mkt = (payload.get("market_ticker") or [])[:4]

    parts = [
        f"⚡ <b>信号早报 · {_esc(date_str or gen)}</b>",
        f"<b>{_esc(headline)}</b>",
    ]
    if mkt:
        mkt_str = " ｜ ".join(
            f"{_esc(m.get('label'))} {'▲' if float(m.get('pct', 0)) >= 0 else '▼'}{abs(float(m.get('pct', 0))):.2f}%"
            for m in mkt
        )
        parts.append(f"<code>{mkt_str}</code>")
    if summary:
        parts.append(f"\n🧠 <b>AI 主编 60 秒总览</b>\n{_esc(summary)}")

    parts.append("\n🔥 <b>今日高信号必读</b>")
    for idx, ev in enumerate((payload.get("events") or [])[:top_n], 1):
        title = (ev.get("title_zh") or ev.get("title") or "").strip()
        src = ev.get("source", "")
        hot = f" 🔥{ev['count']}篇" if int(ev.get("count", 1) or 1) >= 2 else ""
        url = ev.get("url") or site
        line = f'{idx}. <a href="{_esc(url)}">{_esc(title)}</a> <i>（{_esc(src)}{_esc(hot)}）</i>'
        imp = (ev.get("impact_zh") or "").strip()
        if imp:
            line += f"\n   💡 {_esc(imp)}"
        parts.append(line)

    cal = (payload.get("upcoming_calendar") or [])[:3]
    if cal:
        parts.append("\n📅 <b>近期重磅催化日程</b>")
        for c in cal:
            parts.append(f"• <b>[{_esc(c.get('date', '近期'))} · {_esc(c.get('tag', '焦点'))}]</b> {_esc(c.get('title', ''))}")

    parts.append(f"\n📡 {payload.get('feeds_ok', 102)} 源实时双语 · 站内 AI 流式追问 · 每日 08:00 邮件晨报")
    text = "\n".join(parts)[:3950]

    keyboard = {
        "inline_keyboard": [
            [
                {"text": "⚡ 打开信号早报交互版", "url": f"{site}/"},
                {"text": "📚 今日静态日刊", "url": f"{site}/daily/{date_str}.html" if date_str else f"{site}/daily/"},
            ],
            [
                {"text": "📬 预览每日邮件晨报", "url": PREVIEW_URL},
            ],
        ]
    }
    return text, keyboard


def build_telegram_breaking_html(ev: dict) -> tuple[str, dict]:
    site = _site_base()
    title = (ev.get("title_zh") or ev.get("title") or "").strip()
    src = ev.get("source", "")
    cnt = int(ev.get("count", 1) or 1)
    uniq = int(ev.get("unique_sources", 1) or 1)
    imp = (ev.get("impact_zh") or "").strip()
    ang = (ev.get("angles_zh") or "").strip()
    url = ev.get("url") or site

    parts = [
        f"🚨 <b>突发多源共振 · 🔥 {cnt} 篇 / {uniq} 源交叉验证</b>",
        f'<b><a href="{_esc(url)}">{_esc(title)}</a></b>',
        f"<i>首发/代表源：{_esc(src)} · 推荐分 {float(ev.get('signal_score', 0)):.1f}</i>",
    ]
    if imp:
        parts.append(f"\n💡 <b>核心影响：</b>{_esc(imp)}")
    if ang:
        parts.append(f"⚖️ <b>多源视角：</b>{_esc(ang)}")

    keyboard = {
        "inline_keyboard": [
            [
                {"text": "📖 站内速读 & AI 深度追问", "url": f"{site}/"},
                {"text": "↗ 阅读原文", "url": url},
            ]
        ]
    }
    return "\n".join(parts)[:3800], keyboard


def push_telegram_message(token: str, chat_id: str, html_text: str, reply_markup: dict | None = None) -> tuple[bool, str]:
    api = f"https://api.telegram.org/bot{token}/sendMessage"
    body: dict = {
        "chat_id": chat_id,
        "text": html_text,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    if reply_markup:
        body["reply_markup"] = reply_markup
    return _post_json(api, body)


def push_telegram_audio(token: str, chat_id: str, audio_path: Path, payload: dict) -> tuple[bool, str]:
    date_str = payload.get("date", "")
    if payload.get("audio_date", date_str) != date_str:
        return False, "rejected:audio_not_ready"
    if not audio_path.exists() or audio_path.stat().st_size < 4096:
        return False, "rejected:audio_missing"
    dig = payload.get("daily_digest") or {}
    hl = (dig.get("headline") or "今日全球高信号语音早报").strip()
    title = payload.get("audio_title") or f"信号早报 {date_str} · {hl[:40]}"
    api = f"https://api.telegram.org/bot{token}/sendAudio"
    fields = {
        "chat_id": chat_id,
        "title": title,
        "performer": "信号早报 AI 主播",
        "caption": f"🎧 {_esc(title)}",
        "parse_mode": "HTML",
    }
    return _post_multipart(api, fields, "audio", audio_path, "audio/mpeg")


def select_breaking_events(payload: dict, ledger: DeliveryState, max_per_run: int = 2) -> list[dict]:
    now = time.time()
    picks = []
    for ev in payload.get("events") or []:
        eid = str(ev.get("id") or "")
        identity = str(ev.get("event_fingerprint") or eid)
        if not eid or ledger.key("telegram_breaking", identity) in ledger.claims:
            continue
        pub_ts = float(ev.get("published_ts") or 0)
        if not 0 <= now - pub_ts <= 4 * 3600:
            continue
        uniq = int(ev.get("unique_sources", 1) or 1)
        sig = float(ev.get("signal_score", 0) or 0)
        if uniq >= 4 or (uniq >= 3 and sig >= 8.5):
            picks.append(ev)
            if len(picks) >= max_per_run:
                break
    return picks


def delivery_mode(payload: dict, clock: datetime) -> tuple[bool, bool]:
    quality = payload.get("publication_health") or {}
    stamp = clock.date().isoformat()
    age = clock.timestamp() - float(payload.get("generated_ts") or 0)
    ready = (stamp == payload.get("date") and -120 <= age <= 5400 and bool(payload.get("events"))
             and quality.get("archive_eligible") is True
             and payload.get("dated_edition_available") is True)
    minute = 60 * clock.hour + clock.minute
    return ready and 500 <= minute < 720, ready


def download_published(path: str, limit: int, *, media_type: str) -> bytes:
    url = f"{_site_base()}/{path}"
    req = urllib.request.Request(url, headers={"Cache-Control": "no-cache"})
    with urllib.request.urlopen(req, timeout=20) as response:
        if not response.headers.get_content_type().startswith(media_type):
            raise ValueError("Unexpected response format for published edition")
        data = response.read(limit + 1)
        if len(data) > limit:
            raise ValueError("Published edition exceeds delivery size limit")
        return data


def main() -> int:
    p = argparse.ArgumentParser(description="Push the published, current Daily Signal Brief.")
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--data", help="Path to latest.json, for local runs")
    source.add_argument("--from-published-site", action="store_true")
    p.add_argument("--mode", choices=["morning", "breaking", "all"], default="all")
    p.add_argument("--audio", help="Optional path for today's Telegram audio")
    p.add_argument("--state", type=Path, required=True, help="Path to the versioned dispatch ledger")
    p.add_argument("--git-backed", action="store_true", help="Push each claim before attempting delivery")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if args.from_published_site and not (args.git_backed or args.dry_run):
        p.error("Published delivery requires a durable Git ledger")

    tg_token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    tg_chat = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    feishu = os.environ.get("FEISHU_WEBHOOK_URL", "").strip()
    wecom = os.environ.get("WECOM_WEBHOOK_URL", "").strip()
    if not (args.dry_run or (tg_token and tg_chat) or feishu or wecom):
        print("No notification channels configured")
        return 0

    clock = datetime.now(timezone(timedelta(hours=8)))
    payload = (json.loads(download_published(f"data/latest.json?dispatch={int(clock.timestamp())}", 8 * 1024**2, media_type="application/json"))
               if args.from_published_site else json.loads(Path(args.data).read_bytes()))
    morning, breaking = delivery_mode(payload, clock)
    ledger = DeliveryState(args.state, git_backed=args.git_backed)
    morning = morning and args.mode in {"morning", "all"}
    breaking = breaking and args.mode in {"breaking", "all"}
    if not morning and not breaking:
        print("Published edition not ready/current or outside delivery window; no messages attempted")
        return 0
    if args.dry_run:
        print(f"Delivery preview: {payload['date']} morning={morning}, breaking={breaking}")
        return 0

    failures = []
    def send(channel, identity, callback):
        status = ledger.attempt(channel, identity, callback)
        print(f"[push_webhook] {channel}: {status}")
        if status in {"provider_rejected", "unknown_kept_claim"}:
            failures.append(status)

    if morning:
        date = payload["date"]
        if tg_token and tg_chat:
            tg_html, tg_kb = build_telegram_morning_html(payload)
            send("telegram_morning", date, lambda: push_telegram_message(tg_token, tg_chat, tg_html, tg_kb))
            if payload.get("audio_date") == date and ledger.key("telegram_audio", date) not in ledger.claims:
                if args.audio:
                    send("telegram_audio", date, lambda: push_telegram_audio(tg_token, tg_chat, Path(args.audio), payload))
                elif args.from_published_site:
                    try:
                        audio_route = str(payload.get("audio_mp3") or "").removeprefix("./")
                        if not re.fullmatch(r"data/archive/podcast/\d{4}-\d{2}-\d{2}-[0-9a-f]{64}\.mp3", audio_route):
                            raise ValueError("Missing immutable public audio path")
                        mp3 = download_published(audio_route, 25 * 1024**2, media_type="audio/")
                        if not hashlib.sha256(mp3).hexdigest() == Path(audio_route).stem.split("-", 3)[-1]:
                            raise ValueError("Published audio does not match its immutable path")
                        with NamedTemporaryFile(suffix=".mp3") as f:
                            f.write(mp3)
                            f.flush()
                            send("telegram_audio", date, lambda: push_telegram_audio(tg_token, tg_chat, Path(f.name), payload))
                    except (ValueError, urllib.error.URLError, TimeoutError) as exc:
                        # No provider attempt: the next eligible run may fetch it.
                        print(f"::warning::Published audio unavailable ({type(exc).__name__}); no send attempted")
        if feishu or wecom:
            title, lines = build_digest_lines(payload)
            if feishu:
                send("feishu_morning", date, lambda: push_feishu(feishu, title, lines))
            if wecom:
                send("wecom_morning", date, lambda: push_wecom(wecom, title, lines))

    if breaking and tg_token and tg_chat:
        for ev in select_breaking_events(payload, ledger):
            html_text, kb = build_telegram_breaking_html(ev)
            identity = str(ev.get("event_fingerprint") or ev["id"])
            send("telegram_breaking", identity, lambda: push_telegram_message(tg_token, tg_chat, html_text, kb))

    if failures:
        print("::warning::One or more notification deliveries failed or are unconfirmed; see ledger policy")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
