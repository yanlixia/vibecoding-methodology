#!/usr/bin/env python3
"""Install the portable vibecoding-kickoff skill for common coding agents."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from datetime import datetime
from pathlib import Path

SKILL_NAME = "vibecoding-kickoff"
COPY_MARKER = ".vibecoding-install.json"
IGNORE_PATTERNS = ("__pycache__", "*.pyc", ".DS_Store")


class InstallError(RuntimeError):
    """Raised when an existing path cannot be replaced safely."""


def _unique_backup_path(target: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    candidate = target.parent / f"{target.name}.backup-{stamp}"
    index = 1
    while candidate.exists() or candidate.is_symlink():
        candidate = target.parent / f"{target.name}.backup-{stamp}-{index}"
        index += 1
    return candidate


def _is_managed_copy(target: Path) -> bool:
    return target.is_dir() and (target / COPY_MARKER).is_file()


def _backup(target: Path) -> Path:
    backup = _unique_backup_path(target)
    shutil.move(str(target), str(backup))
    return backup


def _remove_existing(target: Path, *, force: bool) -> Path | None:
    if not target.exists() and not target.is_symlink():
        return None

    if target.is_symlink():
        target.unlink()
        return None

    if _is_managed_copy(target):
        shutil.rmtree(target)
        return None

    if not force:
        raise InstallError(
            f"{target} already exists and is not managed by this installer. "
            "Re-run with --force to back it up and replace it."
        )

    return _backup(target)


def _copy_tree(source: Path, target: Path, *, installed_from: Path) -> None:
    shutil.copytree(
        source,
        target,
        ignore=shutil.ignore_patterns(*IGNORE_PATTERNS),
    )
    marker = {
        "managed_by": "vibecoding-methodology",
        "source": str(installed_from.resolve()),
    }
    (target / COPY_MARKER).write_text(
        json.dumps(marker, ensure_ascii=True, indent=2) + "\n",
        encoding="utf-8",
    )


def install_skill(
    source: Path,
    target_root: Path,
    *,
    copy_mode: bool,
    force: bool = False,
) -> dict[str, str | Path | None]:
    """Install or update one skill directory and return a short result summary."""
    source = source.resolve()
    target_root = target_root.expanduser().resolve()
    target = target_root / SKILL_NAME

    if not (source / "SKILL.md").is_file():
        raise InstallError(f"Source skill not found: {source}")

    if target.is_symlink() and target.resolve() == source:
        return {"target": target, "mode": "symlink", "backup": None}

    backup = _remove_existing(target, force=force)
    target_root.mkdir(parents=True, exist_ok=True)

    if copy_mode:
        _copy_tree(source, target, installed_from=source)
        return {"target": target, "mode": "copy", "backup": backup}

    try:
        target.symlink_to(source, target_is_directory=True)
        return {"target": target, "mode": "symlink", "backup": backup}
    except OSError as exc:
        if os.name == "nt":
            _copy_tree(source, target, installed_from=source)
            return {"target": target, "mode": "copy", "backup": backup}
        raise InstallError(f"Could not create symlink at {target}: {exc}") from exc


def install_claude_alias(
    installed_target: Path,
    *,
    force: bool = False,
) -> dict[str, str | Path | None] | None:
    """Mirror the installed skill into ~/.claude/skills when that directory exists."""
    claude_skills = Path.home() / ".claude" / "skills"
    if not claude_skills.is_dir():
        return None

    destination = claude_skills / SKILL_NAME
    installed_resolved = installed_target.resolve()
    if destination.is_symlink() and destination.resolve() == installed_resolved:
        return {"target": destination, "mode": "symlink", "backup": None}
    if destination.exists() and destination.resolve() == installed_resolved:
        return {"target": destination, "mode": "already-installed", "backup": None}

    if destination.exists() or destination.is_symlink():
        _remove_existing(destination, force=force)

    try:
        destination.symlink_to(installed_resolved, target_is_directory=True)
        return {"target": destination, "mode": "symlink", "backup": None}
    except OSError:
        _copy_tree(installed_resolved, destination, installed_from=installed_resolved)
        return {"target": destination, "mode": "copy", "backup": None}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Install vibecoding-kickoff into a shared skills directory.",
    )
    parser.add_argument(
        "--target",
        type=Path,
        default=Path.home() / ".agents" / "skills",
        help="skills parent directory (default: ~/.agents/skills)",
    )
    parser.add_argument(
        "--copy",
        action="store_true",
        help="copy files instead of creating a symlink",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="back up an unmanaged existing install and replace it",
    )
    parser.add_argument(
        "--no-claude",
        action="store_true",
        help="do not mirror the skill into ~/.claude/skills",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo_root = Path(__file__).resolve().parents[1]
    source = repo_root / "skills" / SKILL_NAME
    copy_mode = args.copy or os.name == "nt"

    try:
        result = install_skill(
            source,
            args.target,
            copy_mode=copy_mode,
            force=args.force,
        )
    except InstallError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    print(f"installed {result['target']} ({result['mode']})")
    if result["backup"]:
        print(f"backup: {result['backup']}")

    if not args.no_claude:
        try:
            claude_result = install_claude_alias(
                Path(result["target"]),
                force=args.force,
            )
        except InstallError as exc:
            print(f"warning: Claude alias skipped: {exc}", file=sys.stderr)
            claude_result = None
        if claude_result:
            print(
                f"Claude alias: {claude_result['target']} "
                f"({claude_result['mode']})"
            )

    print("next: python3 scripts/enable_repo.py /path/to/repo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
