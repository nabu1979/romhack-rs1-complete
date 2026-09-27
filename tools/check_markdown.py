#!/usr/bin/env python3
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
FENCE_RE = re.compile(r"^( {0,3})(`{3,}|~{3,})(.*)$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
CONFLICT_START_RE = re.compile(r"^<<<<<<<(?: |$)")
CONFLICT_END_RE = re.compile(r"^>>>>>>>(?: |$)")


def normalize_link_target(raw: str) -> str | None:
    target = raw.strip()
    if not target:
        return None

    if target.startswith("<") and ">" in target:
        target = target[1 : target.index(">")]
    else:
        match = re.match(r"([^\s]+)(?:\s+[\"'].*)?$", target)
        if match:
            target = match.group(1)

    target = unquote(target)
    parsed = urlparse(target)

    if parsed.scheme or target.startswith("#") or target.startswith("/"):
        return None

    return parsed.path or None


def is_inside_repo(path: Path) -> bool:
    try:
        path.relative_to(ROOT)
        return True
    except ValueError:
        return False


def check_file(path: Path) -> list[str]:
    issues: list[str] = []
    rel = path.relative_to(ROOT).as_posix()
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    fence_char: str | None = None
    fence_len = 0
    fence_line = 0

    for line_no, line in enumerate(lines, 1):
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(2)
            char = marker[0]

            if fence_char is None:
                fence_char = char
                fence_len = len(marker)
                fence_line = line_no
            elif char == fence_char and len(marker) >= fence_len and not fence.group(3).strip():
                fence_char = None
                fence_len = 0
                fence_line = 0
            continue

        if fence_char is None and (
            CONFLICT_START_RE.match(line) or CONFLICT_END_RE.match(line)
        ):
            issues.append(f"{rel}:{line_no}: unresolved merge-conflict marker")

    if fence_char is not None:
        issues.append(f"{rel}:{fence_line}: unclosed fenced code block")

    in_fence = False
    active_char: str | None = None
    active_len = 0

    for line_no, line in enumerate(lines, 1):
        fence = FENCE_RE.match(line)
        if fence:
            marker = fence.group(2)
            char = marker[0]

            if not in_fence:
                in_fence = True
                active_char = char
                active_len = len(marker)
            elif (
                char == active_char
                and len(marker) >= active_len
                and not fence.group(3).strip()
            ):
                in_fence = False
                active_char = None
                active_len = 0
            continue

        if in_fence:
            continue

        for match in LINK_RE.finditer(line):
            raw_target = match.group(1)
            target = normalize_link_target(raw_target)
            if target is None:
                continue

            resolved = (path.parent / target).resolve()

            if not is_inside_repo(resolved):
                issues.append(
                    f"{rel}:{line_no}: local link escapes repository: {raw_target}"
                )
            elif not resolved.exists():
                issues.append(f"{rel}:{line_no}: broken local link: {raw_target}")

    return issues


def main() -> int:
    files = sorted(
        path
        for path in ROOT.glob("**/*.md")
        if path.is_file() and ".git" not in path.parts
    )
    issues: list[str] = []

    for path in files:
        try:
            issues.extend(check_file(path))
        except UnicodeDecodeError as exc:
            rel = path.relative_to(ROOT).as_posix()
            issues.append(f"{rel}: not valid UTF-8: {exc}")

    print(f"Checked {len(files)} Markdown files.")

    if not issues:
        print("Markdown structural check: PASS")
        return 0

    print(f"Markdown structural check: FAIL ({len(issues)} issue(s))")
    for issue in issues:
        print(f"::error::{issue}")

    return 1


if __name__ == "__main__":
    sys.exit(main())
