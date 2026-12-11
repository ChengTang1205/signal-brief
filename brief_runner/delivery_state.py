"""Durable attempt records for providers without a message idempotency API."""

from __future__ import annotations

import hashlib
import json
import subprocess
import time
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4


class DeliveryState:
    def __init__(self, path: Path, *, git_backed: bool = False):
        self.path = path
        self.git_backed = git_backed
        if path.exists():
            stored = json.loads(path.read_bytes())
            if not isinstance(stored, dict) or stored.get("version") != 1 or not isinstance(stored.get("claims"), dict):
                raise ValueError("Invalid delivery ledger; not sending")
            cutoff = int(time.time()) - 3 * 86400
            self.claims = {k: v for k, v in stored["claims"].items() if isinstance(v, int) and v >= cutoff}
        elif git_backed:
            raise ValueError("Missing durable delivery ledger; not sending")
        else:
            self.claims = {}

    @staticmethod
    def key(channel: str, identity: str) -> str:
        return hashlib.sha256(f"signal-brief-delivery-v1|{channel}|{identity}".encode()).hexdigest()

    def _persist(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=self.path.parent, delete=False) as f:
            temp = Path(f.name)
            try:
                f.write((json.dumps({"version": 1, "claims": self.claims}, sort_keys=True) + "\n").encode())
                f.flush()
                temp.replace(self.path)
            finally:
                temp.unlink(missing_ok=True)
        if self.git_backed:
            def git(*args):
                subprocess.run(["git", "-C", str(self.path.parent), *args], check=True,
                               stdout=subprocess.DEVNULL, timeout=35)
            git("add", "--", self.path.name)
            git("-c", "user.name=github-actions[bot]", "-c",
                "user.email=41898282+github-actions[bot]@users.noreply.github.com",
                "commit", "-m", f"Update notification ledger ({uuid4().hex})")
            # The unique commit message prevents two simultaneous claims with
            # identical bytes from sharing a commit ID ("Everything up-to-date").
            # No force: stale or conflicting writers must stop before sending.
            git("-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential",
                "push", "origin", "HEAD:refs/heads/delivery-state")

    def attempt(self, channel: str, identity: str, send) -> str:
        key = self.key(channel, identity)
        if key in self.claims:
            return "already_claimed"
        self.claims[key] = int(time.time())
        self._persist()  # Do not call provider until the claim is pushed.
        ok, detail = send()
        if ok:
            return "sent"
        if detail.startswith("rejected:"):
            del self.claims[key]
            self._persist()
            return "provider_rejected"
        # Transport ambiguity is at-most-once: alert rather than duplicate.
        return "unknown_kept_claim"
