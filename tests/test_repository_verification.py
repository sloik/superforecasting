"""Verify the documented entry points using synthetic data."""
from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _ledger_guard import setUpModule, tearDownModule  # noqa: F401,E402


ROOT = Path(__file__).resolve().parents[1]


class PublicDocumentationTests(unittest.TestCase):
    def test_readme_quick_start_uses_its_own_ledger(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        quick_start = readme.split("## Quick start\n", 1)[1]
        _, opening, block = quick_start.partition("```bash\n")
        command, closing, _ = block.partition("\n```\n")
        self.assertTrue(opening and closing, "Quick start should have an executable Bash example")
        with tempfile.TemporaryDirectory() as directory:
            configured_ledger = Path(directory) / "caller-ledger"
            configured_ledger.mkdir()
            env = dict(os.environ, TMPDIR=directory)
            env.pop("FORECAST_LOG", None)
            for configured in (False, True):
                with self.subTest(configured=configured):
                    if configured:
                        # A directory is unusable as a ledger. Any attempt to read it fails.
                        env["FORECAST_LOG"] = str(configured_ledger)
                    result = subprocess.run(
                        ["bash", "-eu", "-o", "pipefail", "-c", command],
                        cwd=ROOT, env=env, capture_output=True, text=True, timeout=30,
                    )
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    self.assertIn("Brier score      : 0.2025", result.stdout)
                    self.assertIn("Mean RPS                    : 0.1300", result.stdout)
                    self.assertEqual(list(Path(directory).iterdir()), [configured_ledger])

    def test_relative_documentation_links_resolve(self):
        docs = [ROOT / name for name in ("README.md", "SKILL.md", "AGENTS.md", "formal/README.md")]
        for directory in ("references", "templates"):
            docs.extend((ROOT / directory).glob("*.md"))
        broken = []
        for doc in docs:
            for link in re.findall(r"\]\(([^\s)]+)\)", doc.read_text(encoding="utf-8")):
                url = urlsplit(link)
                if not url.scheme and not url.netloc and url.path:
                    target = (doc.parent / unquote(url.path)).resolve()
                    if ROOT not in (target, *target.parents) or not target.exists():
                        broken.append((doc.relative_to(ROOT), link))
        self.assertEqual(broken, [])
