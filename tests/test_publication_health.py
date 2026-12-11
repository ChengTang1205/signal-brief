import json
import sys
import time
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "brief_runner"))
import brief_enhancers as b
import daily_brief as d
from publication_health import PublicationBlocked, assess_publication


def feed(name, *, ok=True, cached=False):
    return dict(name=name, ok=ok, cached=cached)


class PublicationHealthTests(unittest.TestCase):
    def test_outage_leaves_previous_latest_intact(self):
        with TemporaryDirectory() as t:
            p = Path(t)
            cfg = p / "feeds.json"
            cfg.write_text(json.dumps({"feeds": [{"name": "fixture", "category": "finance"}]}))
            app = p / "dist"
            (app / "data").mkdir(parents=True)
            live = app / "data/latest.json"
            live.write_text('{"known_good":true}')
            with (
                patch.object(d, "_fetch_one_feed", return_value=("fixture", "finance", [], "timeout", 1)),
                patch.object(d, "fetch_market_ticker", return_value=[]),
                patch.object(d, "generate_daily_audio_mp3") as audio,
            ):
                with self.assertRaises(PublicationBlocked):
                    d.run_brief(cfg, p / "brief.html", app_dir=app, use_seen=False, translate=False,
                                feed_cache_path=p / "cache.json")
                audio.assert_not_called()
            self.assertEqual(live.read_text(), '{"known_good":true}')

    def test_mark_partial_and_refuse_stale_only(self):
        rows = [feed("one"), feed("two"), feed("three", cached=True)]
        self.assertEqual(assess_publication(rows, [{"sources": ["one", "three"]}]), {
            "status": "degraded", "fresh_feeds": 2, "cached_feeds": 1,
            "failed_feeds": 0, "fresh_events": 1, "archive_eligible": False,
        })
        with self.assertRaises(PublicationBlocked):
            assess_publication(rows, [{"sources": ["three"]}])
        self.assertTrue(assess_publication([feed("one")], [{"source": "one"}])["archive_eligible"])

    def test_market_last_good_uses_original_times(self):
        with TemporaryDirectory() as t:
            path = Path(t) / "market.json"
            symbol = b._MARKET_SYMBOLS[0][0]
            now = int(time.time())
            path.write_text(json.dumps({symbol: {
                "symbol": symbol, "price": 100, "ts": now - 1800,
                "fetched_at": now - 1800, "observed_at": now - 2000,
            }}))
            with patch.object(b.subprocess, "check_output", side_effect=TimeoutError()):
                row, = b.fetch_market_ticker(path)
            self.assertTrue(row["stale"])
            self.assertEqual(row["fetched_at"], now - 1800)
            self.assertEqual(row["observed_at"], now - 2000)


if __name__ == "__main__":
    unittest.main()
