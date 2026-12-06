#!/usr/bin/env python3
"""Scan the repo for accidental credentials.

From the repo root:

    python3 scripts/secret_scan.py

Exits 0 when no pattern matches. The scan is a fixed list of token shapes
and assignment lines. It does not score entropy, so a novel secret format
can pass.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", ".venv", ".pytest_cache", "__pycache__"}

PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("private_key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\bghp_[A-Za-z0-9]{20,}\b")),
    ("github_pat", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("slack_webhook", re.compile(r"hooks\.slack\.com/services/[A-Za-z0-9+/]{8,}")),
    ("jwt_bearer", re.compile(r"\bBearer\s+eyJ[A-Za-z0-9_\-]{10,}")),
    (
        "credential_assignment",
        re.compile(
            r"(?i)\b(api[_-]?key|secret|password|passwd|access[_-]?token|private[_-]?key)"
            r"\b\s*[:=]\s*['\"][^'\"]{8,}['\"]"
        ),
    ),
    (
        "connection_string",
        re.compile(r"(?i)\b(?:postgres|mysql|mongodb(?:\+srv)?)://[^:\s]+:[^@\s]+@"),
    ),
]


def tracked_files() -> list[Path]:
    found: list[Path] = []
    for path in sorted(ROOT.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.is_file():
            found.append(path)
    return found


def main() -> int:
    hits: list[str] = []
    files = tracked_files()
    for path in files:
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            hits.append(f"{path.relative_to(ROOT)}: binary or non-UTF-8")
            continue
        for name, pattern in PATTERNS:
            for line_no, line in enumerate(text.splitlines(), start=1):
                if pattern.search(line):
                    rel = path.relative_to(ROOT)
                    hits.append(f"{rel}:{line_no}: {name}")
    if hits:
        print("\n".join(hits))
        print(f"{len(hits)} finding(s) in {len(files)} files")
        return 1
    print(f"secret scan clean: {len(files)} files, no matches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
