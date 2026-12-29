#!/usr/bin/env python3
"""Deploy gate: the changelog must be present, well-formed, and (in CI) new.

  python3 scripts/check_changelog.py               # validate the changelog exists + parses
  python3 scripts/check_changelog.py --require-new # also require a new version vs the last commit
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_site import changelog_file, parse_changelog  # noqa: E402


def _versions(text: str) -> list[str]:
    return [e["version"] for e in parse_changelog(text)]


def _prev_changelog() -> str | None:
    """The changelog the commit before held, in either place."""
    was = []
    for name in ("CHANGELOG.md", "README.md"):
        try:
            was.append(subprocess.run(["git", "show", f"HEAD~1:./{name}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
        except (OSError, subprocess.CalledProcessError):
            pass
    return next((text for text in was if _versions(text)), was[0] if was else None)


def main(argv: list[str]) -> int:
    file = changelog_file(ROOT)
    if not file.exists():
        print("✗ no CHANGELOG.md and no README.md"); return 1
    text = file.read_text(encoding="utf-8")
    versions = _versions(text)
    if not versions:
        print(f"✗ {file.name} has no parseable changelog entries (### vX — date + bullets)"); return 1
    print(f"✓ changelog OK — latest: {versions[0]} ({len(versions)} entries)")

    if "--require-new" in argv:
        prev = _prev_changelog()
        if prev is None:
            print("⚠ no previous changelog (first commit / not a git repo) — skipping new-entry check")
            return 0
        if set(versions) <= set(_versions(prev)):
            print("✗ no NEW changelog entry vs the previous commit — add one before deploying"); return 1
        print("✓ a new changelog entry is present")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
