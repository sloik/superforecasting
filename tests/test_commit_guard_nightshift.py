"""Exercise the local hooks and hosted index check in isolated Git repositories."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _ledger_guard import setUpModule, tearDownModule  # noqa: F401,E402


REPO_ROOT = Path(__file__).resolve().parents[1]
HOOK_SOURCE = REPO_ROOT / "tools" / "hooks" / "pre-commit"
INDEX_CHECK = Path("tools/check_tracked_paths.py")
INSTALLER = REPO_ROOT / "tools" / "install-hooks.sh"


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def _fixture_repo() -> tempfile.TemporaryDirectory[str]:
    fixture = tempfile.TemporaryDirectory()
    root = Path(fixture.name)
    _git(root, "init", "-q", "-b", "main").check_returncode()
    _git(root, "config", "user.email", "hook-test@example.test").check_returncode()
    _git(root, "config", "user.name", "Hook Test").check_returncode()
    (root / INDEX_CHECK).parent.mkdir()
    shutil.copy2(REPO_ROOT / INDEX_CHECK, root / INDEX_CHECK)
    source = root / "tools" / "hooks" / "pre-commit"
    source.parent.mkdir()
    shutil.copy2(HOOK_SOURCE, source)
    subprocess.run([INSTALLER], cwd=root, check=True, capture_output=True, text=True)
    return fixture


class CommitGuardNightshiftTests(unittest.TestCase):
    def test_private_nightshift_payload_is_refused_by_hook_and_index_check(self) -> None:
        with _fixture_repo() as fixture:
            root = Path(fixture)
            payload = root / ".nightshift" / "internal résumé.txt"
            payload.parent.mkdir()
            payload.write_text("synthetic private data\n", encoding="utf-8")
            _git(root, "add", "-f", str(payload)).check_returncode()

            committed = _git(root, "commit", "-m", "release managed kit")
            checked = subprocess.run(
                [sys.executable, INDEX_CHECK], cwd=root, capture_output=True, text=True,
            )

            self.assertNotEqual(committed.returncode, 0)
            self.assertEqual(checked.returncode, 1)
            for result in (committed, checked):
                self.assertIn("private tooling paths", result.stderr)
                self.assertIn(".nightshift", result.stderr)

    def test_ordinary_workflow_and_unstaged_private_files_allow_commit(self) -> None:
        with _fixture_repo() as fixture:
            root = Path(fixture)
            workflow = root / ".github" / "workflows" / "tests.yml"
            workflow.parent.mkdir(parents=True)
            workflow.write_text("name: tests\n")
            (root / ".nightshift").mkdir()
            (root / ".nightshift" / "local.md").write_text("synthetic local file\n")
            _git(root, "add", str(workflow)).check_returncode()
            committed = _git(root, "commit", "-m", "add public workflow")
            self.assertEqual(committed.returncode, 0, committed.stderr)

    def test_index_check_refuses_an_unreadable_index(self) -> None:
        with _fixture_repo() as fixture:
            root = Path(fixture)
            (root / ".git" / "index").write_text("invalid index")
            checked = subprocess.run(
                [sys.executable, INDEX_CHECK], cwd=root, capture_output=True, text=True,
            )
            self.assertEqual(checked.returncode, 1)
            self.assertIn("could not read the Git index", checked.stderr)

    def test_index_check_covers_the_root_from_a_subdirectory(self) -> None:
        with _fixture_repo() as fixture:
            root = Path(fixture)
            private = root / "data" / "synthetic.jsonl"
            private.parent.mkdir()
            private.write_text("{}\n")
            _git(root, "add", str(private)).check_returncode()
            checked = subprocess.run(
                [sys.executable, root / INDEX_CHECK], cwd=root / "tools",
                capture_output=True, text=True,
            )
            self.assertEqual(checked.returncode, 1)
            self.assertIn("data/synthetic.jsonl", checked.stderr)

    def test_shared_hook_works_in_an_older_linked_worktree(self) -> None:
        with _fixture_repo() as fixture:
            root = Path(fixture)
            _git(root, "commit", "--allow-empty", "-m", "old revision").check_returncode()
            old = root / "old-worktree"
            _git(root, "worktree", "add", "--detach", str(old)).check_returncode()
            self.assertFalse((old / INDEX_CHECK).exists())
            _git(old, "commit", "--allow-empty", "-m", "old worktree commit").check_returncode()
            (old / "TODO.md").write_text("synthetic private file\n")
            _git(old, "add", "TODO.md").check_returncode()
            result = _git(old, "commit", "-m", "old worktree refusal")
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("private tooling paths", result.stderr)

    def test_installer_enables_existing_identical_hooks(self) -> None:
        with _fixture_repo() as fixture:
            root = Path(fixture)
            source = root / "tools" / "hooks" / "pre-commit"
            targets = [root / ".git" / "hooks" / name for name in ("pre-commit", "commit-msg")]
            for path in targets:
                path.chmod(0o644)
            result = subprocess.run([INSTALLER], cwd=root, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            for path in targets:
                self.assertTrue(path.stat().st_mode & 0o100, path)
                self.assertEqual(path.read_bytes(), source.read_bytes())

    def test_still_rejects_other_private_paths(self) -> None:
        with _fixture_repo() as fixture:
            root = Path(fixture)
            private = root / ".argo" / "private.txt"
            private.parent.mkdir()
            private.write_text("private\n", encoding="utf-8")
            _git(root, "add", "-f", ".argo/private.txt").check_returncode()

            committed = _git(root, "commit", "-m", "attempt private commit")

            self.assertNotEqual(committed.returncode, 0)
            self.assertIn("private tooling paths", committed.stderr)

    def test_optional_local_gate_can_refuse_without_disabling_public_guard(self) -> None:
        with _fixture_repo() as fixture:
            root = Path(fixture)
            gate = root / '.nightshift/hooks/pre-commit'
            gate.parent.mkdir(parents=True)
            gate.write_text('#!/bin/sh\necho local-gate-refused >&2\nexit 17\n')
            gate.chmod(0o755)
            public = root / 'public.txt'
            public.write_text('public fixture\n')
            _git(root, 'add', 'public.txt').check_returncode()
            result = _git(root, 'commit', '-m', 'exercise composed gate')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('local-gate-refused', result.stderr)
            gate.write_text('#!/bin/sh\nexit 0\n')
            private = root / '.argo/private.txt'
            private.parent.mkdir()
            private.write_text('private fixture\n')
            _git(root, 'add', '-f', '.argo/private.txt').check_returncode()
            result = _git(root, 'commit', '-m', 'exercise public guard')
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('private tooling paths', result.stderr)
