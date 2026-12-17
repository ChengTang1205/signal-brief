"""Group news headlines offline with the Signal Brief event engine."""

from collections.abc import Iterable
from importlib.util import find_spec

if find_spec(f"{__name__}._engine") is not None:
    from ._engine import EventCluster, NewsDeduplicator, NewsItem
else:  # Source checkout. The wheel includes the daily engine as _engine.py.
    from brief_runner.news_dedup_engine import EventCluster, NewsDeduplicator, NewsItem

__all__ = ["group_headlines", "EventCluster", "NewsDeduplicator", "NewsItem"]


def _strings(values: Iterable[str], name: str) -> list[str]:
    if isinstance(values, (str, bytes)):
        raise TypeError(f"{name} must be an iterable of strings, e.g. text.splitlines().")
    result = list(values)
    if not all(isinstance(value, str) for value in result):
        raise TypeError(f"Each item in {name} must be a string.")
    return result


def group_headlines(
    headlines: Iterable[str], *, match_titles: Iterable[str] | None = None
) -> list[list[str]]:
    """Return first-seen groups, trimming headlines and skipping blank lines.

    Supply one match title per original to cluster on your own translations.
    In this mode blank items are invalid and originals are returned unchanged.
    """
    titles = _strings(headlines, "headlines")
    if match_titles is None:
        titles = [title for title in map(str.strip, titles) if title]
        keys = titles
    else:
        keys = _strings(match_titles, "match_titles")
        if len(keys) != len(titles):
            raise ValueError("match_titles and headlines must have the same length.")
        keys = [key.strip() for key in keys]
        if not all(keys) or not all(map(str.strip, titles)):
            raise ValueError("Paired headlines and match_titles must be nonblank.")

    items = [NewsItem(str(i), title, title) for i, title in enumerate(keys)]
    clusters = NewsDeduplicator().cluster(items)
    groups = sorted([int(i) for i in cluster.member_ids] for cluster in clusters)
    return [[titles[i] for i in group] for group in groups]
