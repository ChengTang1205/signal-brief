"""Fail closed on source outages; keep low-coverage runs out of the permanent archive."""

from __future__ import annotations


class PublicationBlocked(RuntimeError):
    pass


def assess_publication(feed_status: list[dict], events: list[dict]) -> dict:
    fresh_names = {row["name"] for row in feed_status if row["ok"] and not row.get("cached")}
    cached_names = {row["name"] for row in feed_status if row.get("cached")}
    total = len(feed_status)
    fresh_events = sum(bool(fresh_names.intersection(event.get("sources") or [event.get("source")])) for event in events)
    direct = len(fresh_names)
    # A representative whose feed timed out is still freshly corroborated if
    # any direct source took part in the same deduplicated cluster.
    if not total or not fresh_events or direct * 2 < total:
        raise PublicationBlocked(
            f"Publication withheld: fresh feeds={direct}/{total}, cached={len(cached_names)}, "
            f"freshly corroborated events={fresh_events}; previous deployment unchanged"
        )
    return {
        "status": "healthy" if direct == total else "degraded",
        "fresh_feeds": direct,
        "cached_feeds": len(cached_names),
        "failed_feeds": total - direct - len(cached_names),
        "fresh_events": fresh_events,
        "archive_eligible": direct * 5 >= total * 4,
    }
