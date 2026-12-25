from __future__ import annotations

import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path

from scripts.enable_repo import (
    END_MARKER,
    START_MARKER,
    RepoIntegrationError,
    update_marked_block,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
BLOCK_PATH = REPO_ROOT / "templates" / "repo-agents-block.md"


class EnableRepoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.block = BLOCK_PATH.read_text(encoding="utf-8")

    def test_creates_block_when_file_is_empty(self) -> None:
        updated = update_marked_block(None, self.block)
        self.assertIn(START_MARKER, updated)
        self.assertIn(END_MARKER, updated)
        self.assertTrue(updated.endswith("\n"))

    def test_appends_without_overwriting_existing_content(self) -> None:
        existing = "# Repository Notes\n\nKeep this line.\n"
        updated = update_marked_block(existing, self.block)

        self.assertTrue(updated.startswith("# Repository Notes"))
        self.assertIn("Keep this line.", updated)
        self.assertEqual(updated.count(START_MARKER), 1)

    def test_update_is_idempotent(self) -> None:
        first = update_marked_block("# Notes\n", self.block)
        second = update_marked_block(first, self.block)
        self.assertEqual(first, second)

    def test_replaces_existing_managed_block(self) -> None:
        old = f"{START_MARKER}\nold content\n{END_MARKER}\n"
        updated = update_marked_block(old, self.block)

        self.assertNotIn("old content", updated)
        self.assertEqual(updated.count(START_MARKER), 1)
        self.assertEqual(updated.count(END_MARKER), 1)

    def test_rejects_malformed_markers(self) -> None:
        with self.assertRaises(RepoIntegrationError):
            update_marked_block(f"{START_MARKER}\nonly start\n", self.block)
        with self.assertRaises(RepoIntegrationError):
            update_marked_block(
                f"{END_MARKER}\nbackwards\n{START_MARKER}\n",
                self.block,
            )


class EnableRepoCliTests(unittest.TestCase):
    def test_cli_writes_and_is_idempotent(self) -> None:
        from scripts.enable_repo import main

        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                self.assertEqual(main([str(repo)]), 0)
            agents = repo / "AGENTS.md"
            first = agents.read_text(encoding="utf-8")
            self.assertIn(START_MARKER, first)

            with redirect_stdout(StringIO()), redirect_stderr(StringIO()):
                self.assertEqual(main([str(repo)]), 0)
            self.assertEqual(agents.read_text(encoding="utf-8"), first)

    def test_cli_dry_run_does_not_write(self) -> None:
        from scripts.enable_repo import main

        with tempfile.TemporaryDirectory() as temp_dir:
            repo = Path(temp_dir)
            stdout = StringIO()
            stderr = StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                code = main([str(repo), "--dry-run"])
            self.assertEqual(code, 0)
            self.assertFalse((repo / "AGENTS.md").exists())
            self.assertIn("would create", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
