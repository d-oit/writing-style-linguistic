#!/usr/bin/env python3
"""Check that every double-quoted string in the given Markdown files occurs
verbatim in at least one of the supplied source files.

Usage:
    python3 scripts/check_quotes.py --sources FILE_OR_DIR [--sources ...] FILE [FILE ...]

- Text inside inline code spans (`...`) and fenced code blocks is skipped.
- A quotation wrapped across lines is checked as one string with the line
  break read as a space; source files are matched as written, so joining two
  separate source lines with punctuation still fails.
- Only straight double quotes (") are checked.
- Each quoted string is checked with an exact, case-sensitive substring search
  against the source files. Files being checked are never used as sources,
  even when they sit inside a --sources directory.
- An ellipsis (… or ...) splits a quote into spans; every span must occur in
  order within one source file.
- Exit code 0 when every quote resolves, 1 otherwise.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CODE_SPAN = re.compile(r"`+[^`]*`+")
QUOTED = re.compile(r'"([^"]+)"')
ELLIPSIS = re.compile(r"…|\.\.\.")


def collect_sources(paths: list[Path], excluded: set[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files.extend(sorted(p for p in path.rglob("*")
                                if p.is_file() and p.suffix in {".md", ".txt"}
                                and p.resolve() not in excluded))
        elif path.is_file():
            if path.resolve() not in excluded:
                files.append(path)
        else:
            print(f"WARN source not found: {path}", file=sys.stderr)
    return files


def strip_code(line: str) -> str:
    return CODE_SPAN.sub("", line)


def find_quote(quote: str, texts: list[tuple[Path, str]]) -> tuple[Path, int] | None:
    spans = [span.strip() for span in ELLIPSIS.split(quote) if span.strip()]
    if not spans:
        return None
    for path, text in texts:
        pos = 0
        first_line = None
        for span in spans:
            idx = text.find(span, pos)
            if idx == -1:
                break
            if first_line is None:
                first_line = text.count("\n", 0, idx) + 1
            pos = idx + len(span)
        else:
            return path, first_line or 1
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", action="append", default=[], type=Path,
                        help="source file or directory (repeatable)")
    parser.add_argument("files", nargs="+", type=Path, help="Markdown files to check")
    args = parser.parse_args()

    checked_paths = {path.resolve() for path in args.files if path.is_file()}
    source_files = collect_sources(args.sources, checked_paths)
    if not source_files:
        print("No source files found", file=sys.stderr)
        return 1
    texts = [(p, p.read_text(encoding="utf-8")) for p in source_files]

    failures = 0
    checked = 0
    for path in args.files:
        if not path.is_file():
            print(f"MISSING_FILE {path}")
            failures += 1
            continue
        lines = []
        in_fence = False
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if raw.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            lines.append((lineno, strip_code(raw)))
        # Join lines so a quotation wrapped across a source line is checked whole.
        joined = "\n".join(line for _, line in lines)
        starts = []
        offset = 0
        for lineno, line in lines:
            starts.append((offset, lineno))
            offset += len(line) + 1
        for match in QUOTED.finditer(joined):
            quote = re.sub(r"\s*\n\s*", " ", match.group(1))
            if not re.search(r"[A-Za-z]", quote):
                continue
            lineno = next(ln for off, ln in reversed(starts) if off <= match.start())
            checked += 1
            if find_quote(quote, texts) is None:
                print(f'MISSING {path}:{lineno}: "{quote}"')
                failures += 1
    if failures:
        print(f"{checked - failures} passed, {failures} failed")
        return 1
    print(f"{checked} passed, 0 failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
