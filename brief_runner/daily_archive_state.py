"""Carry public, dated editions across clean builds using the Git archive branch."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import xml.etree.ElementTree as ET
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from brief_seo import get_site_base_url


INDEX = "daily/_index.json"
DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
HKT = timezone(timedelta(hours=8))
TIMELINE_FIELDS = (
    "id", "title", "title_zh", "lang", "category", "source", "sources", "unique_sources", "count",
    "signal_score", "sentiment", "trend_tag", "impact_zh", "angles_zh", "bullets_zh", "entities",
    "published_ts", "url", "snippet", "snippet_zh",
)


def timeline_path(stamp: str) -> str:
    return f"timeline/{stamp}.json"


def calendar_window(stamp: str) -> set[str]:
    today = date.fromisoformat(stamp)
    return {(today - timedelta(days=i)).isoformat() for i in range(7)}


def _copy_timeline(state: Path, app: Path, stamp: str) -> None:
    for dt in sorted(calendar_window(stamp)):
        source = state / timeline_path(dt)
        if not source.is_file():
            continue
        row = json.loads(source.read_bytes())
        if row.get("date") != dt or not isinstance(row.get("events"), list):
            raise ValueError(f"Invalid retained timeline for {dt}")
        target = app / "data" / timeline_path(dt)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def read_index(root: Path) -> dict[str, dict]:
    entries = json.loads((root / INDEX).read_bytes())
    if not isinstance(entries, dict):
        raise ValueError("Daily archive index must be an object")
    for stamp, row in entries.items():
        if not DATE_PATTERN.fullmatch(stamp) or date.fromisoformat(stamp).isoformat() != stamp:
            raise ValueError(f"Invalid archive date: {stamp!r}")
        if not isinstance(row, dict) or row.get("date") != stamp:
            raise ValueError(f"Invalid archive metadata for {stamp}")
    return entries


def edition_paths(stamp: str) -> tuple[str, str, str]:
    return f"daily/{stamp}.html", f"en/daily/{stamp}.html", f"og/daily/{stamp}.png"


def validate_editions(root: Path, entries: dict[str, dict]) -> None:
    for stamp in entries:
        for name in edition_paths(stamp):
            path = root / name
            if any(p.is_symlink() for p in (path, *path.parents) if p != root and p.is_relative_to(root)):
                raise ValueError(f"Unexpected archive symlink: {name}")
            with path.open("rb") as file:
                prefix = file.read(64)
            if name.endswith(".png") and not prefix.startswith(PNG_MAGIC):
                raise ValueError(f"{name} is not a PNG")
            if name.endswith(".html") and not prefix.lstrip().lower().startswith(b"<!doctype html"):
                raise ValueError(f"{name} is not an edition HTML document")


def restore(state: Path, app: Path, *, today: str | None = None) -> None:
    """Restore only indexed public assets, without touching the rolling JSON cache."""
    entries = read_index(state)
    validate_editions(state, entries)
    files = [INDEX] + [name for stamp in sorted(entries) for name in edition_paths(stamp)]
    for name in files:
        target = app / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(state / name, target)
    _copy_timeline(state, app, today or datetime.now(HKT).date().isoformat())


def save(state: Path, app: Path) -> None:
    """Check the deploy output and add only new editions to the archive branch."""
    previous = read_index(state)
    entries = read_index(app)
    if not all(entries.get(stamp) == row for stamp, row in previous.items()):
        raise ValueError("Build dropped or changed previously archived metadata")
    latest = json.loads((app / "data/latest.json").read_bytes())
    quality = latest.get("publication_health")
    events = latest.get("events")
    if not isinstance(events, list) or not events or not isinstance(quality, dict) or quality.get("status") not in {"healthy", "degraded"} or not quality.get("fresh_events"):
        raise ValueError("Build has no publishable freshly corroborated events")
    recent = json.loads((app / "data/dates.json").read_bytes())
    if not isinstance(recent, list) or not recent or not all(isinstance(d, str) and DATE_PATTERN.fullmatch(d) for d in recent) or latest.get("date") not in recent:
        raise ValueError("Build emitted an invalid rolling date list")
    window = calendar_window(latest["date"])
    qualified = {}
    for stamp in recent:
        payload = json.loads((app / "data/archive" / f"{stamp}.json").read_bytes())
        if payload.get("date") != stamp:
            raise ValueError("Rolling edition date mismatch")
        if (payload.get("publication_health") or {}).get("archive_eligible") is True and payload.get("events"):
            qualified[stamp] = payload
    new_allowed = set(qualified)
    if not new_allowed <= set(entries) or set(entries) - set(previous) - new_allowed:
        raise ValueError("Build would drop a qualified edition or freeze an unqualified edition")
    validate_editions(app, entries)
    sitemap = ET.parse(app / "sitemap.xml")
    tag = "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
    links = {el.text for el in sitemap.iter(tag)}
    base = get_site_base_url()
    if any(f"{base}/{name}" not in links for stamp in entries for name in edition_paths(stamp)[:2]):
        raise ValueError("Sitemap dropped archived edition URLs")
    new_dates = sorted(set(entries) - set(previous))
    for stamp in new_dates:
        for name in edition_paths(stamp):
            target = state / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(app / name, target)
    if new_dates:
        (state / INDEX).write_text(json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for stamp in sorted(window.intersection(qualified)):
        target = state / timeline_path(stamp)
        if not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            payload = qualified[stamp]
            summary = {
                "date": stamp, "generated_at": payload.get("generated_at"),
                "events": [{k: row[k] for k in TIMELINE_FIELDS if k in row} for row in payload["events"]],
            }
            target.write_text(json.dumps(summary, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    for old in (state / "timeline").glob("????-??-??.json"):
        if old.stem not in window:
            old.unlink()
    _copy_timeline(state, app, latest["date"])
    latest["dated_edition_available"] = latest["date"] in entries
    (app / "data/latest.json").write_text(json.dumps(latest, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("restore", "save"))
    parser.add_argument("--state-dir", type=Path, required=True)
    parser.add_argument("--app-dir", type=Path, default=Path("dist"))
    args = parser.parse_args()
    (restore if args.action == "restore" else save)(args.state_dir, args.app_dir)


if __name__ == "__main__":
    main()
