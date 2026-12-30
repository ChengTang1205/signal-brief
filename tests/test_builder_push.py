import os
import subprocess
import textwrap
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from brief_runner import push_webhook


class SelfHostingTests(unittest.TestCase):
    def test_pages_address_keeps_project_paths_and_respects_overrides(self):
        workflow = Path(__file__).resolve().parents[1] / ".github/workflows/update-brief.yml"
        source = workflow.read_text(encoding="utf-8")
        start = source.index('          site="$CONFIGURED_URL"')
        end = source.index("\n\n", start)
        script = textwrap.dedent(source[start:end])
        for repo, override, expected in [
            ("My-Brief", "", "https://example.github.io/My-Brief"),
            ("Example.github.io", "", "https://example.github.io"),
            ("My-Brief", "https://news.example.org/en/", "https://news.example.org/en"),
        ]:
            with self.subTest(repo=repo, override=override), TemporaryDirectory() as folder:
                env_file = Path(folder) / "env"
                outputs = Path(folder) / "outputs"
                subprocess.run(
                    ["bash", "-eu", "-c", script],
                    env={
                        "PATH": os.environ["PATH"], "GITHUB_REPOSITORY": f"Example/{repo}",
                        "GITHUB_REPOSITORY_OWNER": "Example", "GITHUB_ENV": str(env_file), "GITHUB_OUTPUT": str(outputs),
                        "CONFIGURED_URL": override, "status": "404",
                    },
                    check=True,
                )
                self.assertEqual(outputs.read_text().strip(), f"site_url={expected}")
                self.assertEqual(env_file.read_text().strip(), f"SITE_BASE_URL={expected}")

    def test_digest_links_use_configured_project_site(self):
        payload = {"date": "2026-12-13", "events": [], "feeds_ok": 3}
        base = "https://example.github.io/my-brief"
        with patch.dict(os.environ, SITE_BASE_URL=base + "/"):
            _, keyboard = push_webhook.build_telegram_morning_html(payload)
            _, lines = push_webhook.build_digest_lines(payload)
        buttons = [button for row in keyboard["inline_keyboard"] for button in row]
        self.assertTrue(all(button["url"].startswith(base + "/") for button in buttons))
        self.assertIn(base + "/daily/2026-12-13.html", lines[-1])
