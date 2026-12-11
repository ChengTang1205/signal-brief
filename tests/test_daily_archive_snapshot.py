import json
import os
import shutil
import sys
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "brief_runner"))
import brief_enhancers as bundle
from daily_archive_snapshot import INDEX, restore, save


SITE = "https://example.test/signal-brief"
START = datetime(2026, 12, 11)
FIRST = START.date().isoformat()
FIRST_ASSETS = [f"daily/{FIRST}.html", f"en/daily/{FIRST}.html", f"og/daily/{FIRST}.png"]


class DailyArchiveSnapshotTests(unittest.TestCase):
    def _build(self, app: Path, day: datetime) -> list[str]:
        stamp = day.date().isoformat()
        payload = {
            "date": stamp,
            "generated_at": f"{stamp} 08:30",
            "daily_digest": {"headline": f"Archived headline {stamp}", "summary": "Fixture"},
            "events": [],
        }
        with (
            patch.object(bundle, "datetime", wraps=datetime) as clock,
            patch.object(bundle, "_make_og_cover_png"),
            patch.object(bundle, "_make_podcast_cover_png"),
            patch.object(bundle, "write_podcast_xml"),
        ):
            clock.now.return_value = day
            return bundle.write_pwa_app_bundle(app, payload, "<html></html>", keep_days=7)

    @patch.dict(os.environ, {"SITE_BASE_URL": SITE, "SIGNAL_PULSE_URL": "", "CF_WEB_ANALYTICS_TOKEN": ""})
    def test_fresh_runs_keep_old_pages_after_rotation_and_cache_miss(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            previous_app = previous_zip = None
            for offset in range(9):
                app = root / f"run{offset}"
                snapshot = root / f"snapshot{offset}.zip"
                if previous_zip:
                    restore(app, previous_zip)
                if previous_app and offset != 8:  # Eighth rollover, then a full cache miss.
                    shutil.copytree(previous_app / "data" / "archive", app / "data" / "archive")
                dates = self._build(app, START + timedelta(days=offset))
                self.assertEqual(len(dates), 1 if offset == 8 else min(offset + 1, 7))
                if offset == 6:
                    baseline = [(app / name).read_bytes() for name in FIRST_ASSETS]
                if offset in (7, 8):
                    self.assertFalse((app / "data" / "archive" / f"{FIRST}.json").exists())
                    self.assertEqual([(app / name).read_bytes() for name in FIRST_ASSETS], baseline)
                    index = json.loads((app / INDEX).read_text())
                    self.assertEqual(index[FIRST]["headline"], f"Archived headline {FIRST}")
                    cn, en = (baseline[i].decode() for i in range(2))
                    self.assertIn(f'rel="canonical" href="{SITE}/{FIRST_ASSETS[0]}"', cn)
                    self.assertIn(f'rel="canonical" href="{SITE}/{FIRST_ASSETS[1]}"', en)
                    self.assertIn(f'hreflang="en" href="{SITE}/{FIRST_ASSETS[1]}"', cn)
                    self.assertIn(f'hreflang="zh-CN" href="{SITE}/{FIRST_ASSETS[0]}"', en)
                    self.assertTrue(baseline[2].startswith(b"\x89PNG\r\n\x1a\n"))
                    for file in ("daily/index.html", "en/daily/index.html", "sitemap.xml"):
                        self.assertIn(FIRST, (app / file).read_text())
                save(app, snapshot, previous=previous_zip)
                with ZipFile(snapshot) as stored:
                    self.assertEqual(len(stored.namelist()), 1 + 3 * (offset + 1))
                    self.assertNotIn("data/latest.json", stored.namelist())
                if previous_app:
                    shutil.rmtree(previous_app)
                    previous_zip.unlink()
                previous_app, previous_zip = app, snapshot

    @patch.dict(os.environ, {"SITE_BASE_URL": SITE})
    def test_save_blocks_truncated_output(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            old = root / "old"
            previous, candidate = root / "previous.zip", root / "candidate.zip"
            self._build(old, START)
            save(old, previous)
            new = root / "new"
            self._build(new, START + timedelta(days=1))
            with self.assertRaisesRegex(ValueError, "dropped previously archived dates"):
                save(new, candidate, previous=previous)
            self.assertFalse(candidate.exists())
            sitemap = old / "sitemap.xml"
            valid_sitemap = sitemap.read_text()
            sitemap.write_text(valid_sitemap.replace(f"{SITE}/{FIRST_ASSETS[1]}", f"{SITE}/missing.html"))
            with self.assertRaisesRegex(ValueError, "Sitemap dropped"):
                save(old, candidate, previous=previous)
            self.assertFalse(candidate.exists())
            sitemap.write_text(valid_sitemap)
            img = old / FIRST_ASSETS[2]
            img.unlink()
            with self.assertRaises(FileNotFoundError):
                save(old, candidate, previous=previous)
            self.assertFalse(candidate.exists())
            self.assertTrue(previous.exists())

    def test_restore_rejects_incomplete_or_unexpected_members(self):
        with TemporaryDirectory() as temp:
            root = Path(temp)
            corrupt = root / "corrupt.zip"
            with ZipFile(corrupt, "w") as archive:
                archive.writestr(INDEX, json.dumps({FIRST: {"date": FIRST}}))
                archive.writestr(FIRST_ASSETS[0], "<!doctype html>")
            with self.assertRaisesRegex(ValueError, "complete indexed editions"):
                restore(root / "dist", corrupt)
            self.assertFalse((root / "dist").exists())

            with ZipFile(corrupt, "w") as archive:
                archive.writestr(INDEX, "{}")
                archive.writestr("data/latest.json", "{}")
            with self.assertRaisesRegex(ValueError, "exactly the complete indexed editions"):
                restore(root / "dist", corrupt)
            self.assertFalse((root / "dist").exists())


if __name__ == "__main__":
    unittest.main()
