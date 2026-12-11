"""Persist the published daily pages separately from the rolling input cache."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import tempfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from brief_seo import get_site_base_url


INDEX = "daily/_index.json"
DATE_PATTERN = re.compile(r"\d{4}-\d{2}-\d{2}")
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _index_dates(contents: bytes) -> set[str]:
    records = json.loads(contents)
    if not isinstance(records, dict):
        raise ValueError("Daily archive index must be an object")
    for stamp, record in records.items():
        if not DATE_PATTERN.fullmatch(stamp) or date.fromisoformat(stamp).isoformat() != stamp:
            raise ValueError(f"Invalid daily archive date: {stamp!r}")
        if not isinstance(record, dict) or record.get("date") != stamp:
            raise ValueError(f"Invalid metadata for {stamp}")
    return set(records)


def _paths(stamps: set[str]) -> set[str]:
    return {INDEX} | {
        path for stamp in stamps
        for path in (f"daily/{stamp}.html", f"en/daily/{stamp}.html", f"og/daily/{stamp}.png")
    }


def _check_asset(name: str, prefix: bytes) -> None:
    if name.endswith(".png") and not prefix.startswith(PNG_MAGIC):
        raise ValueError(f"{name} is not a PNG")
    if name.endswith(".html") and not prefix.lstrip().lower().startswith(b"<!doctype html"):
        raise ValueError(f"{name} is not an edition HTML document")


def restore(app_dir: Path, snapshot: Path) -> None:
    """Check all members before restoring the exact indexed set; do not extract arbitrary paths."""
    with ZipFile(snapshot) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or INDEX not in names:
            raise ValueError("Snapshot contains duplicate entries or no index")
        stamps = _index_dates(archive.read(INDEX))
        if set(names) != _paths(stamps):
            raise ValueError("Snapshot does not contain exactly the complete indexed editions")
        app_dir.mkdir(parents=True, exist_ok=True)
        # Don't touch the output directory if a member is corrupt or missing.
        with tempfile.TemporaryDirectory(dir=app_dir.parent) as stage:
            staged = Path(stage)
            for name in sorted(names):
                target = staged / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(name) as source, target.open("wb") as dest:
                    prefix = source.read(64)
                    _check_asset(name, prefix)
                    dest.write(prefix)
                    shutil.copyfileobj(source, dest)
            for name in sorted(names):
                target = app_dir / name
                target.parent.mkdir(parents=True, exist_ok=True)
                (staged / name).replace(target)


def save(app_dir: Path, snapshot: Path, *, previous: Path | None = None) -> None:
    """Validate the generated publication before advancing the durable snapshot."""
    stamps = _index_dates((app_dir / INDEX).read_bytes())
    if not stamps:
        raise ValueError("Build generated an empty daily archive")
    if previous:
        with ZipFile(previous) as archive:
            previous_stamps = _index_dates(archive.read(INDEX))
        if not previous_stamps <= stamps:
            raise ValueError("Build dropped previously archived dates")
    live_dates = _live_dates(app_dir)
    if not live_dates or not set(live_dates) <= stamps:
        raise ValueError("Build did not generate all recent daily editions")
    tree = ET.parse(app_dir / "sitemap.xml")
    tag = "{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
    links = {el.text for el in tree.iter(tag)}
    site_base = get_site_base_url()
    html = {f"{site_base}/{name}" for name in _paths(stamps) if name.endswith(".html")}
    if not html <= links:
        raise ValueError("Sitemap dropped archived edition URLs")
    with tempfile.TemporaryDirectory(dir=snapshot.parent) as stage:
        candidate = Path(stage) / snapshot.name
        with ZipFile(candidate, "w", compression=ZIP_DEFLATED) as archive:
            for name in sorted(_paths(stamps)):
                path = app_dir / name
                with path.open("rb") as source:
                    _check_asset(name, source.read(64))
                archive.write(path, name)
        candidate.replace(snapshot)


def _live_dates(app_dir: Path) -> list[str]:
    dates = json.loads((app_dir / "data" / "dates.json").read_text(encoding="utf-8"))
    if not isinstance(dates, list) or not all(isinstance(stamp, str) for stamp in dates):
        raise ValueError("Invalid recent date list")
    return dates


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("restore", "save", "init"))
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--app-dir", type=Path, default=Path("dist"))
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()
    if args.action == "restore":
        restore(args.app_dir, args.snapshot)
    elif args.action == "save":
        save(args.app_dir, args.snapshot, previous=args.previous)
    else:
        # Deliberate, one-time provisioning; never bootstrap on a restore failure.
        with ZipFile(args.snapshot, "x", compression=ZIP_DEFLATED) as archive:
            archive.writestr(INDEX, "{}")


if __name__ == "__main__":
    main()
