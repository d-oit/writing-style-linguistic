#!/usr/bin/env python3
"""Check that every double-quoted string in the given Markdown files occurs
verbatim in the source named next to it.

Usage:
    python3 scripts/check_quotes.py FILE [FILE ...] --sources FILE_OR_DIR [FILE_OR_DIR ...] [--sources ...]

--sources accepts several paths after one flag and also repeated flags. Put
the files to check BEFORE --sources (or between repeated --sources flags):
paths after --sources are always read as sources, never as files to check,
so a shell glob that expands after --sources can no longer silently turn
files to check into sources.

- Text inside inline code spans (`...`) and fenced code blocks is skipped.
- A quotation wrapped across lines is checked as one string with the line
  break read as a space; source files are matched as written, so joining two
  separate source lines with punctuation still fails.
- Only straight double quotes (") are checked.
- Each quoted string is checked with an exact, case-sensitive substring search.
  The source named on the line where the quotation starts (or ends, when the
  quotation wraps) is the only source the quotation may match:
    * PASS: it occurs in one of the source files named on those lines.
    * MISATTRIBUTED: it occurs in another supplied source, but not in any
      source named on those lines.
    * UNATTRIBUTED: no source file is named on those lines.
    * MISSING: it occurs in no supplied source at all.
- The exit code is 1 if any quotation is MISSING, MISATTRIBUTED or UNATTRIBUTED.
- Files being checked are never used as sources, even when they sit inside a
  --sources directory.
- An ellipsis (… or ...) splits a quote into spans; every span must occur in
  order within the named source.
- Exit code 0 when every quote resolves in the source named next to it.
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
    parser.add_argument("--sources", action="append", nargs="+", default=[], type=Path,
                        help="source file(s) or directory(ies); several paths per flag and "
                             "repeated flags are both accepted. Put the files to check "
                             "before --sources so they are not read as sources")
    parser.add_argument("files", nargs="+", type=Path, help="Markdown files to check "
                                                             "(place them before --sources)")
    args = parser.parse_args()

    checked_paths = {path.resolve() for path in args.files if path.is_file()}
    source_files = collect_sources([p for group in args.sources for p in group], checked_paths)
    if not source_files:
        print("No source files found", file=sys.stderr)
        return 1
    texts = [(p, p.read_text(encoding="utf-8")) for p in source_files]
    source_names = sorted({p.name for p in source_files})
    by_name: dict[str, list[tuple[Path, str]]] = {}
    for p, text in texts:
        by_name.setdefault(p.name, []).append((p, text))

    failures = 0
    checked = 0
    for path in args.files:
        if not path.is_file():
            print(f"MISSING_FILE {path}")
            failures += 1
            continue
        raw_lines: dict[int, str] = {}
        lines: list[tuple[int, str]] = []
        in_fence = False
        for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if raw.strip().startswith("```"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            raw_lines[lineno] = raw
            lines.append((lineno, strip_code(raw)))
        # Join lines so a quotation wrapped across a line is checked whole.
        joined = "\n".join(line for _, line in lines)
        starts: list[tuple[int, int]] = []
        offset = 0
        for lineno, line in lines:
            starts.append((offset, lineno))
            offset += len(line) + 1
        for match in QUOTED.finditer(joined):
            quote = re.sub(r"\s*\n\s*", " ", match.group(1))
            if not re.search(r"[A-Za-z]", quote):
                continue
            checked += 1
            start_line = next(ln for off, ln in reversed(starts) if off <= match.start())
            end_pos = max(match.start(), match.end() - 1)
            end_line = next(ln for off, ln in reversed(starts) if off <= end_pos)
            span_raw = "\n".join(raw_lines.get(ln, "") for ln in range(start_line, end_line + 1))
            named = [name for name in source_names if name in span_raw]
            elsewhere = find_quote(quote, texts)
            if named:
                named_texts = [item for name in named for item in by_name[name]]
                if find_quote(quote, named_texts) is not None:
                    continue
                if elsewhere is not None:
                    print(f'MISATTRIBUTED {path}:{start_line}: "{quote}" named '
                          f'{", ".join(named)}; found in {elsewhere[0].name}:{elsewhere[1]}')
                else:
                    print(f'MISSING {path}:{start_line}: "{quote}" named '
                          f'{", ".join(named)}; not found in any supplied source')
            elif elsewhere is not None:
                print(f'UNATTRIBUTED {path}:{start_line}: "{quote}" '
                      f'found in {elsewhere[0].name}:{elsewhere[1]}; name the source next to the quotation')
            else:
                print(f'MISSING {path}:{start_line}: "{quote}"')
            failures += 1
    if failures:
        print(f"{checked - failures} passed, {failures} failed")
        return 1
    print(f"{checked} passed, 0 failed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
