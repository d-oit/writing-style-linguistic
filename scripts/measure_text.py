#!/usr/bin/env python3
"""Print exact, case-sensitive counts and sentence-length figures per source file.

Usage:
    python3 scripts/measure_text.py --sources FILE_OR_DIR [--sources ...] \
        [--term TERM ...] [--sentence-lengths]

- Each --term is searched literally (fixed string) and case-sensitively in
  every source file, and the exact count per file is printed.
- --sentence-lengths counts the words in each sentence of the body of every
  source: lines that start with '#', 'Provenance:', 'Register:' or
  'English variety:' are skipped, as are greeting/sign-off lines
  ('Hi ...', 'Hello ...', 'Thanks,', 'Best,', 'Sam').
- Output is one line per source for the terms, then one summary line for the
  sentence lengths (n, min, median, max) per source.
- No model calls, no network, no external packages.
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
from pathlib import Path

SKIP_PREFIXES = ("#", "Provenance:", "Register:", "English variety:")
GREETINGS = re.compile(r"^(Hi|Hello)\b")
SIGNOFFS = {"Thanks,", "Best,", "Sam"}
SENTENCE = re.compile(r"(?<=[.!?])\s+")


def collect_sources(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        if path.is_dir():
            files.extend(sorted(p for p in path.rglob("*")
                                if p.is_file() and p.suffix in {".md", ".txt"}))
        elif path.is_file():
            files.append(path)
        else:
            print(f"WARN source not found: {path}", file=sys.stderr)
    return files


def body_sentences(text: str) -> list[str]:
    sentences: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(SKIP_PREFIXES):
            continue
        if GREETINGS.match(stripped) or stripped in SIGNOFFS:
            continue
        sentences.extend(s.strip() for s in SENTENCE.split(stripped) if s.strip())
    return sentences


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", action="append", default=[], type=Path,
                        help="source file or directory (repeatable)")
    parser.add_argument("--term", action="append", default=[],
                        help="case-sensitive fixed string to count (repeatable)")
    parser.add_argument("--sentence-lengths", action="store_true",
                        help="print sentence count, min, median and max words per source")
    args = parser.parse_args()
    files = collect_sources(args.sources)
    if not files:
        print("No source files found", file=sys.stderr)
        return 1

    for path in files:
        text = path.read_text(encoding="utf-8")
        parts = [f"{path.name}:"]
        for term in args.term:
            parts.append(f"{term!r} = {text.count(term)}")
        if args.term:
            print(" ".join(parts))

    if args.sentence_lengths:
        all_lengths: list[int] = []
        for path in files:
            lengths = [len(s.split()) for s in body_sentences(path.read_text(encoding="utf-8"))]
            all_lengths.extend(lengths)
            if lengths:
                print(f"sentences {path.name}: n={len(lengths)} min={min(lengths)} "
                      f"median={statistics.median(lengths):g} max={max(lengths)}")
            else:
                print(f"sentences {path.name}: n=0")
        if all_lengths:
            print(f"sentences all: n={len(all_lengths)} min={min(all_lengths)} "
                  f"median={statistics.median(all_lengths):g} max={max(all_lengths)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
