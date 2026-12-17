"""Check group membership on small, fixed sets of archived titles.

Run against the installed package from a checkout with
    python examples/verify_groups.py
No network, configuration, or third-party runtime dependencies are needed.
"""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

from signal_brief_dedup import group_headlines


FIXTURE = Path(__file__).resolve().parents[1] / "tests/fixtures/dedup_top10_2026_12.json"

# One label per row in concatenated archive-rank order. These are editorial
# expectations for the examples in the lab, not labels for the full news feed.
CASES = (
    ("Revenue", "2026-12-08", ("3",), "ABCDEFGHIJKLMN"),
    ("Merger", "2026-12-08", ("2",), "AAAAAAA"),
    ("Markets", "2026-12-09", ("8",), "ABCDDEEFG"),
    ("Products", "2026-12-09", ("6", "7", "110", "240"), "AAAAABBBBBC"),
)


def pairs(groups):
    return {frozenset(pair) for group in groups for pair in combinations(group, 2)}


def check(archive, day, ranks, labels):
    rows = [archive[day]["ranks"][rank]["titles"] for rank in ranks]
    titles = [title for row in rows for title in row]
    if len(set(titles)) != len(labels) or len(titles) != len(labels):
        raise ValueError("This fixture needs one unique title per label.")
    expected = pairs([[title for title, group in zip(titles, labels) if group == label]
                      for label in sorted(set(labels))])
    groups = group_headlines(titles)
    if Counter(t for group in groups for t in group) != Counter(titles):
        raise ValueError("Replay duplicated or dropped a headline.")
    predicted = pairs(groups)
    return len(titles), len(groups), len(predicted - expected), len(expected - predicted)


def main():
    archive = json.loads(FIXTURE.read_text(encoding="utf-8"))
    print("case      titles groups false_merges missed_pairs")
    failed = False
    for name, day, ranks, labels in CASES:
        count, n, extra, missed = check(archive, day, ranks, labels)
        print(f"{name:9} {count:6} {n:6} {extra:12} {missed:12}")
        failed |= bool(extra or missed)

    # A counterexample from another day, deliberately outside the four checks.
    batch = archive["2026-12-10"]["ranks"]
    titles = batch["6"]["titles"] + batch["24"]["titles"]
    groups = group_headlines(titles)
    print("Dec 10 boundary case (input rows, one-based):",
          [[titles.index(t) + 1 for t in group] for group in groups])
    print("Review row 3:", titles[2])
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
