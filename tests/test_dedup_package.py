"""Offline checks for the importable API and the UTF-8 command line."""

import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from brief_runner import news_dedup_engine
from brief_runner.lab.replay import group_titles
from signal_brief_dedup import EventCluster, NewsDeduplicator, NewsItem, group_headlines


TITLES = [
    "Google launches Nano Banana 3 image generator",
    "谷歌推出 Nano Banana 3 图像生成模型",
    "Google launches Nano Banana 2 image generator",
]


class PackageTests(unittest.TestCase):
    def test_bilingual_product_versions(self):
        self.assertEqual(group_headlines(iter(TITLES)), [TITLES[:2], TITLES[2:]])

    def test_preserves_group_order_and_repetitions(self):
        a, b, c = TITLES
        self.assertEqual(group_headlines([" ", c, " " + b, a, b]), [[c], [b, a, b]])

    def test_empty_and_invalid_inputs(self):
        self.assertEqual(group_headlines(["", "  "]), [])
        for invalid in ("one title", b"bytes", [None]):
            with self.subTest(invalid=invalid), self.assertRaises(TypeError):
                group_headlines(invalid)

    def test_caller_translations_preserve_originals_and_order(self):
        a, b, c = "  港口因暴风雨暂停运营  ", "Orion opens its Paris office", "Storm closes the port"
        titles = [a, b, c, a]
        translations = ["Port closed by storm", b, c, "Port closed by storm"]
        self.assertEqual(group_headlines([a, c]), [[a.strip()], [c]])
        groups = group_headlines(iter(titles), match_titles=iter(translations))
        self.assertEqual(groups, [[a, c, a], [b]])
        self.assertEqual(group_headlines([], match_titles=[]), [])

    def test_invalid_pairs_do_not_shift_the_alignment(self):
        for invalid in ("one title", b"bytes", [None]):
            with self.subTest(invalid=invalid), self.assertRaises(TypeError):
                group_headlines(["a"], match_titles=invalid)
        for titles, matches in [
            (["a"], []), ([], ["b"]), (["a"], ["b", "c"]),
            (["  "], ["b"]), (["a"], ["\n"]), ([""], [""]),
        ]:
            with self.subTest(titles=titles, matches=matches), self.assertRaises(ValueError):
                group_headlines(titles, match_titles=matches)

    def test_article_ids_and_representative(self):
        items = [NewsItem(key, title, title) for key, title in zip("abc", TITLES)]
        first, second = NewsDeduplicator().cluster(items)
        self.assertIsInstance(first, EventCluster)
        self.assertEqual(first.member_ids, ("a", "b"))
        self.assertIn(first.representative_id, first.member_ids)
        self.assertEqual(second.member_ids, ("c",))

    def test_archive_matches_offline_replay(self):
        path = Path(__file__).parent / "fixtures" / "dedup_top10_2026_12.json"
        for day, data in json.loads(path.read_text(encoding="utf-8")).items():
            with self.subTest(day=day):
                titles = [t for event in data["ranks"].values() for t in event["titles"]]
                self.assertEqual(group_headlines(titles), group_titles(news_dedup_engine, titles))


def run_cli(*args, data=b""):
    return subprocess.run(
        [sys.executable, "-m", "signal_brief_dedup", *args],
        input=data, capture_output=True, env={**os.environ, "PYTHONIOENCODING": "ascii"},
    )


class CommandTests(unittest.TestCase):
    def test_stdin_and_file_match(self):
        data = ("\r\n\r\n".join(TITLES) + "\r\n").encode("utf-8-sig")
        with TemporaryDirectory() as folder:
            path = Path(folder) / "headlines.txt"
            path.write_bytes(data)
            results = [run_cli(data=data), run_cli("-", data=data), run_cli(path)]
        for result in results:
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, b"")
            self.assertEqual(result.stdout, results[0].stdout)
            self.assertEqual(json.loads(result.stdout.decode("utf-8")), [TITLES[:2], TITLES[2:]])

    def test_invalid_input(self):
        with TemporaryDirectory() as folder:
            missing = run_cli(Path(folder) / "missing.txt")
        for result, expected in [
            (missing, b"missing.txt"),
            (run_cli(data=b" \n\t"), b"No headlines"),
            (run_cli(data=b"\xff"), b"UTF-8"),
        ]:
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")
            self.assertIn(expected, result.stderr)
            self.assertNotIn(b"Traceback", result.stderr)


class ReplayMembership(unittest.TestCase):
    def test_archived_groups_by_pair(self):
        from examples.verify_groups import CASES, FIXTURE, check
        archive = json.loads(FIXTURE.read_text(encoding="utf-8"))
        for name, day, ranks, labels in CASES:
            with self.subTest(name=name):
                self.assertEqual(check(archive, day, ranks, labels),
                                 (len(labels), len(set(labels)), 0, 0))
