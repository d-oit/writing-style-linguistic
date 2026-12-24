#!/usr/bin/env python3
"""Print exact, case-sensitive counts and sentence-length figures per source file.

Usage:
    python3 scripts/measure_text.py --sources FILE_OR_DIR [FILE_OR_DIR ...] [--sources ...] \
        [--term TERM [TERM ...]] [--term ...] [--body] [--sentence-lengths]

- Each --term is counted as a whole word (token), case-sensitively, in every
  source file: the word `if` is counted, but the `if` inside `identify` is
  not, and the capital `I` inside `Internal` or `It` is not the word `I`.
  Counts are whole-word counts, never raw substring counts; verbatim
  substring matching belongs to scripts/check_quotes.py (quotation gate).
- --body counts terms over the body only, skipping the same scaffolding
  lines that --sentence-lengths skips (lines starting with '#',
  'Provenance:', 'Register:' or 'English variety:', and greeting/sign-off
  lines). Without --body, terms are counted over the whole file as given, so
  pass cleaned sources or use --body when files carry metadata headers.
- --sentence-lengths counts the words in each sentence of the body of every
  source (same scaffolding lines skipped).
- --sources and --term each accept several values after one flag and also
  repeated flags; both forms are equivalent.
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


def body_lines(text: str) -> list[str]:
    """Lines of the body: metadata headers, greetings and sign-offs removed."""
    lines: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith(SKIP_PREFIXES):
            continue
        if GREETINGS.match(stripped) or stripped in SIGNOFFS:
            continue
        lines.append(line)
    return lines


def body_sentences(text: str) -> list[str]:
    sentences: list[str] = []
    for line in body_lines(text):
        sentences.extend(s.strip() for s in SENTENCE.split(line.strip()) if s.strip())
    return sentences


def count_term(text: str, term: str) -> int:
    """Count whole-word, case-sensitive occurrences of term in text.

    The term must appear as a standalone token: `if` does not match the
    `if` inside `identify`, and `I` does not match the capital letter
    inside `Internal` or `It`.
    """
    pattern = re.compile(r"(?<!\w)" + re.escape(term) + r"(?!\w)")
    return len(pattern.findall(text))


def flatten(groups: list[list]) -> list:
    return [item for group in groups for item in group]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", action="append", nargs="+", default=[], type=Path,
                        help="source file(s) or directory(ies); several paths per flag "
                             "and repeated flags are both accepted")
    parser.add_argument("--term", action="append", nargs="+", default=[],
                        help="word(s) to count as whole words, case-sensitively; "
                             "several terms per flag and repeated flags are both accepted")
    parser.add_argument("--body", action="store_true",
                        help="count terms over the body only, skipping metadata headers, "
                             "greetings and sign-offs")
    parser.add_argument("--sentence-lengths", action="store_true",
                        help="print sentence count, min, median and max words per source")
    args = parser.parse_args()
    files = collect_sources(flatten(args.sources))
    terms = flatten(args.term)
    if not files:
        print("No source files found", file=sys.stderr)
        return 1

    for path in files:
        text = path.read_text(encoding="utf-8")
        if args.body:
            text = "\n".join(body_lines(text))
        parts = [f"{path.name}:"]
        for term in terms:
            parts.append(f"{term!r} = {count_term(text, term)}")
        if terms:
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
