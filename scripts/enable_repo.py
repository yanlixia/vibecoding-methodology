#!/usr/bin/env python3
"""Add or update the vibecoding-kickoff pointer block in one repository."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from pathlib import Path

START_MARKER = "<!-- vibecoding-kickoff:start -->"
END_MARKER = "<!-- vibecoding-kickoff:end -->"


class RepoIntegrationError(RuntimeError):
    """Raised when an existing managed block is malformed."""


def update_marked_block(existing: str | None, block: str) -> str:
    """Create, append, or replace a single managed block."""
    block = block.rstrip() + "\n"
    if not existing or not existing.strip():
        return block

    start_count = existing.count(START_MARKER)
    end_count = existing.count(END_MARKER)
    if start_count == 0 and end_count == 0:
        return existing.rstrip() + "\n\n" + block

    if start_count != 1 or end_count != 1:
        raise RepoIntegrationError(
            "AGENTS file contains a malformed vibecoding-kickoff marker pair; "
            "fix the markers manually before running this script again."
        )

    start = existing.index(START_MARKER)
    try:
        end_start = existing.index(END_MARKER, start)
    except ValueError as exc:
        raise RepoIntegrationError(
            "vibecoding-kickoff end marker appears before start."
        ) from exc
    end = end_start + len(END_MARKER)

    tail = existing[end:]
    updated = existing[:start] + block.rstrip()
    if tail.startswith("\n"):
        updated += tail
    else:
        updated += "\n" + tail.lstrip("\n")

    if not updated.endswith("\n"):
        updated += "\n"
    return updated


def _atomic_write(target: Path, content: str) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(
        dir=str(target.parent),
        prefix=f".{target.name}.",
        text=True,
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(content)
        if target.exists():
            shutil.copymode(target, temp_name)
        os.replace(temp_name, target)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Install the vibecoding-kickoff pointer block into a repository.",
    )
    parser.add_argument(
        "repo",
        nargs="?",
        default=".",
        type=Path,
        help="repository directory (default: current directory)",
    )
    parser.add_argument(
        "--file",
        default="AGENTS.md",
        help="repository-relative instruction file (default: AGENTS.md)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print the result without writing the file",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo = args.repo.expanduser().resolve()
    if not repo.is_dir():
        print(f"error: repository directory not found: {repo}", file=sys.stderr)
        return 1

    repo_root = Path(__file__).resolve().parents[1]
    block_path = repo_root / "templates" / "repo-agents-block.md"
    block = block_path.read_text(encoding="utf-8")
    if START_MARKER not in block or END_MARKER not in block:
        print(f"error: malformed block template: {block_path}", file=sys.stderr)
        return 1

    target = Path(args.file)
    if not target.is_absolute():
        target = repo / target
    if target.is_symlink():
        print(f"error: refusing to replace symlink: {target}", file=sys.stderr)
        return 1

    existing = target.read_text(encoding="utf-8") if target.exists() else None
    try:
        updated = update_marked_block(existing, block)
    except RepoIntegrationError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    action = "unchanged"
    if existing is None:
        action = "created"
    elif updated != existing:
        action = "updated"

    if args.dry_run:
        print(updated, end="")
        label = {
            "created": "would create",
            "updated": "would update",
            "unchanged": "unchanged",
        }[action]
        print(f"{label}: {target}", file=sys.stderr)
    elif action != "unchanged":
        _atomic_write(target, updated)
        print(f"{action}: {target}")
    else:
        print(f"{action}: {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
