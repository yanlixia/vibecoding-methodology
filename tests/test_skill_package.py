from __future__ import annotations

import re
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = REPO_ROOT / "skills" / "vibecoding-kickoff"
SKILL_MD = SKILL_ROOT / "SKILL.md"


class SkillPackageTests(unittest.TestCase):
    def test_frontmatter_and_name(self) -> None:
        text = SKILL_MD.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\n"))
        frontmatter = text.split("---", 2)[1]
        self.assertIn("name: vibecoding-kickoff", frontmatter)
        self.assertRegex(frontmatter, r"description: .{20,}")
        self.assertNotIn("[TODO", text)

    def test_local_links_resolve(self) -> None:
        text = SKILL_MD.read_text(encoding="utf-8")
        links = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
        for link in links:
            if "://" in link or link.startswith("#"):
                continue
            self.assertTrue(
                (SKILL_ROOT / link).exists(),
                msg=f"Broken local link: {link}",
            )

    def test_required_resources_exist(self) -> None:
        required = [
            "agents/openai.yaml",
            "assets/delivery-contract.md",
            "references/repo-integration.md",
            "references/evidence-model.md",
            "references/failure-modes.md",
        ]
        for relative in required:
            self.assertTrue((SKILL_ROOT / relative).is_file(), msg=relative)

    def test_openai_yaml_mentions_skill(self) -> None:
        text = (SKILL_ROOT / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "Vibecoding Kickoff"', text)
        self.assertIn("$vibecoding-kickoff", text)

    def test_no_machine_specific_paths_or_tokens(self) -> None:
        for path in SKILL_ROOT.rglob("*"):
            if not path.is_file():
                continue
            if path.name == ".DS_Store" or "__pycache__" in path.parts:
                continue
            try:
                text = path.read_text(encoding="utf-8")
            except UnicodeDecodeError as exc:
                self.fail(f"Unexpected binary file in skill package: {path} ({exc})")
            self.assertNotIn("/Users/", text, msg=str(path))
            self.assertNotIn("ghp_", text, msg=str(path))
            self.assertNotIn("glpat-", text, msg=str(path))


if __name__ == "__main__":
    unittest.main()
