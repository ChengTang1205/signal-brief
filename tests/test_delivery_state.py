import json
import subprocess
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "brief_runner"))
from delivery_state import DeliveryState
from push_webhook import delivery_mode, select_breaking_events


class DeliveryStateTests(unittest.TestCase):
    def test_cold_read_and_ambiguous_send_are_not_retried(self):
        with TemporaryDirectory() as t:
            f = Path(t) / "delivery.json"
            state = DeliveryState(f)
            calls = []
            def provider():
                self.assertTrue(f.exists())  # recorded before the provider is called
                self.assertEqual(len(json.loads(f.read_text())["claims"]), 1)
                calls.append(True)
                return False, "unknown:transport"
            self.assertEqual(state.attempt("telegram_morning", "2026-12-11", provider), "unknown_kept_claim")
            self.assertEqual(DeliveryState(f).attempt("telegram_morning", "2026-12-11", provider), "already_claimed")
            self.assertEqual(calls, [True])

    def test_rejected_delivery_can_retry_but_unpersisted_claim_cannot_send(self):
        with TemporaryDirectory() as t:
            f = Path(t) / "delivery.json"
            state = DeliveryState(f)
            self.assertEqual(state.attempt("feishu_morning", "stamp", lambda: (False, "rejected:http_429")), "provider_rejected")
            self.assertEqual(DeliveryState(f).attempt("feishu_morning", "stamp", lambda: (True, "accepted")), "sent")
            with patch.object(state, "_persist", side_effect=OSError("push rejected")):
                with self.assertRaises(OSError):
                    state.attempt("telegram_morning", "other", lambda: self.fail("must not send"))

    def test_git_claim_prevents_same_second_concurrent_delivery(self):
        with TemporaryDirectory() as t:
            root = Path(t)
            remote, seed = root / "remote.git", root / "seed"
            def git(cwd, *args):
                subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)
            git(root, "init", "--bare", str(remote))
            git(root, "init", "-b", "delivery-state", str(seed))
            git(seed, "remote", "add", "origin", str(remote))
            (seed / "delivery.json").write_text('{"version":1,"claims":{}}')
            git(seed, "add", "delivery.json")
            git(seed, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.test",
                "commit", "-m", "Initialize")
            git(seed, "push", "origin", "HEAD:refs/heads/delivery-state")
            def load(name):
                path = root / name
                git(root, "clone", "-b", "delivery-state", str(remote), str(path))
                return DeliveryState(path / "delivery.json", git_backed=True)
            first, stale = load("first"), load("stale")
            def must_not_send():
                self.fail("stale or already-claimed checkout attempted provider send")
            with patch("delivery_state.time.time", return_value=1700000000):
                self.assertEqual(first.attempt("telegram_morning", "stamp", lambda: (True, "accepted")), "sent")
                with self.assertRaises(subprocess.CalledProcessError):
                    stale.attempt("telegram_morning", "stamp", must_not_send)
                self.assertEqual(load("clean").attempt("telegram_morning", "stamp", must_not_send), "already_claimed")

    def test_window_and_published_health(self):
        clock = datetime(2026, 12, 11, 9, 15, tzinfo=timezone(timedelta(hours=8)))
        edition = {"date": "2026-12-11", "generated_ts": clock.timestamp() - 600, "events": [{}],
                   "publication_health": {"archive_eligible": True}, "dated_edition_available": True}
        self.assertEqual(delivery_mode(edition, clock), (True, True))
        self.assertEqual(delivery_mode({**edition, "date": "2026-12-10"}, clock), (False, False))
        self.assertEqual(delivery_mode({**edition, "dated_edition_available": False}, clock), (False, False))
        noon = clock.replace(hour=12)
        self.assertEqual(delivery_mode({**edition, "generated_ts": noon.timestamp()}, noon), (False, True))

    def test_breaking_fingerprint_survives_changed_cluster_id(self):
        with TemporaryDirectory() as t:
            ledger = DeliveryState(Path(t) / "delivery.json")
            ledger.attempt("telegram_breaking", "same-story", lambda: (True, "accepted"))
            with patch("push_webhook.time.time", return_value=100):
                self.assertEqual(select_breaking_events({"events": [
                    {"id": "new-cluster", "event_fingerprint": "same-story", "published_ts": 99, "unique_sources": 4},
                ]}, ledger), [])


if __name__ == "__main__":
    unittest.main()
