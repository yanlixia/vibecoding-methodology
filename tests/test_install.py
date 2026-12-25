from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.install import (
    COPY_MARKER,
    InstallError,
    install_claude_alias,
    install_skill,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_SOURCE = REPO_ROOT / "skills" / "vibecoding-kickoff"


class InstallTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.source = self.root / "source" / "vibecoding-kickoff"
        shutil.copytree(SKILL_SOURCE, self.source)
        self.target_root = self.root / "skills"

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_symlink_install_is_idempotent(self) -> None:
        first = install_skill(self.source, self.target_root, copy_mode=False)
        second = install_skill(self.source, self.target_root, copy_mode=False)

        target = self.target_root / "vibecoding-kickoff"
        self.assertEqual(first["mode"], "symlink")
        self.assertEqual(second["mode"], "symlink")
        self.assertTrue(target.is_symlink())
        self.assertEqual(target.resolve(), self.source.resolve())
        self.assertTrue((target / "SKILL.md").is_file())

    def test_copy_install_tracks_managed_updates(self) -> None:
        install_skill(self.source, self.target_root, copy_mode=True)
        target = self.target_root / "vibecoding-kickoff"
        self.assertFalse(target.is_symlink())
        self.assertTrue((target / COPY_MARKER).is_file())

        (target / "stale.txt").write_text("stale\n", encoding="utf-8")
        result = install_skill(self.source, self.target_root, copy_mode=True)

        self.assertEqual(result["mode"], "copy")
        self.assertFalse((target / "stale.txt").exists())
        self.assertTrue((target / "SKILL.md").is_file())

    def test_unmanaged_install_requires_force_and_is_backed_up(self) -> None:
        target = self.target_root / "vibecoding-kickoff"
        target.mkdir(parents=True)
        sentinel = target / "user-file.txt"
        sentinel.write_text("keep me\n", encoding="utf-8")

        with self.assertRaises(InstallError):
            install_skill(self.source, self.target_root, copy_mode=True)

        result = install_skill(
            self.source,
            self.target_root,
            copy_mode=True,
            force=True,
        )
        backups = list(self.target_root.glob("vibecoding-kickoff.backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(Path(result["backup"]).resolve(), backups[0].resolve())
        self.assertTrue((backups[0] / "user-file.txt").is_file())
        self.assertTrue((target / "SKILL.md").is_file())

    def test_claude_alias_points_to_installed_skill(self) -> None:
        result = install_skill(self.source, self.target_root, copy_mode=False)
        claude_skills = self.root / ".claude" / "skills"
        claude_skills.mkdir(parents=True)

        with patch("scripts.install.Path.home", return_value=self.root):
            alias = install_claude_alias(Path(result["target"]))

        self.assertIsNotNone(alias)
        alias_path = Path(alias["target"])
        self.assertTrue(alias_path.is_symlink())
        self.assertEqual(alias_path.resolve(), Path(result["target"]).resolve())


if __name__ == "__main__":
    unittest.main()
