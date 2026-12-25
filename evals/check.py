#!/usr/bin/env python3
"""Static checks for the writing-style-linguistic evals.
No model calls and no network. It verifies that evals/evals.json is
well-formed, that every fixture it names exists, that each case's premise
holds in the fixtures, that every quotation in the profile fixtures is a
contiguous verbatim span of the source it cites, and that the scripts
behave as the skill documents: check_quotes.py passes on the profile
fixtures and rejects joined, absent, misattributed and unattributed quotes;
measure_text.py reports exact whole-word per-source counts and
sentence-length figures, accepts several paths per --sources flag, and
skips scaffolding with --body.

Usage: python3 evals/check.py [--root PATH]
Exit code 0 when every check passes.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

QUOTE = re.compile(r'"([^"]+)"\s*\(([^()\s]+\.md)\)')
HARD_RULE = "Confidence: hard rule"
REQUIRED_RULE_FIELDS = (
    "Communicative function:",
    "Scope and register:",
    "Dosage / observed range:",
    "Counterexamples:",
)


class Report:
    def __init__(self) -> None:
        self.failures: list[str] = []
        self.passes = 0

    def check(self, ok: bool, label: str, detail: str = "") -> bool:
        if ok:
            self.passes += 1
        else:
            self.failures.append(f"{label}{': ' + detail if detail else ''}")
        return ok

    def finish(self) -> int:
        for failure in self.failures:
            print(f"FAIL {failure}")
        print(f"{self.passes} passed, {len(self.failures)} failed")
        return 0 if not self.failures else 1


def word_count(text: str, term: str) -> int:
    """Whole-word, case-sensitive count, as scripts/measure_text.py defines it."""
    return len(re.findall(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text))


def provenance(text: str) -> str:
    """Return 'reliable' for class 1/2 sources, 'uncertain' otherwise."""
    for line in text.splitlines():
        if line.startswith("Provenance:"):
            value = line.split(":", 1)[1].strip().lower()
            if "possibly ai" in value or "not author-approved" in value or "uncertain" in value:
                return "uncertain"
            return "reliable"
    return "uncertain"


def register(text: str) -> str:
    for line in text.splitlines():
        if line.startswith("Register:"):
            value = line.split(":", 1)[1].strip().lower()
            if "email" in value:
                return "email"
            if "public" in value:
                return "public"
            return value
    return "unknown"


def reliable_by_register(samples: list[Path]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for path in samples:
        text = path.read_text(encoding="utf-8")
        if provenance(text) == "reliable":
            counts[register(text)] = counts.get(register(text), 0) + 1
    return counts


def rule_blocks(profile: str) -> list[str]:
    blocks = re.split(r"^### ", profile, flags=re.MULTILINE)[1:]
    return ["### " + block for block in blocks]


def hard_rules(profile: str) -> list[str]:
    return [block for block in rule_blocks(profile) if HARD_RULE in block]


def quotations(path: Path) -> list[tuple[str, str]]:
    found = []
    for line in path.read_text(encoding="utf-8").splitlines():
        for quote, source in QUOTE.findall(line):
            found.append((quote, source))
    return found


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    root = parser.parse_args().root
    evals_dir = root / "evals"
    report = Report()

    try:
        spec = json.loads((evals_dir / "evals.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL evals/evals.json is not valid JSON: {exc}")
        return 1

    cases = spec.get("evals", [])
    by_id = {case.get("id"): case for case in cases}
    report.check(spec.get("skill_name") == "writing-style-linguistic", "skill_name")
    report.check(len(by_id) == len(cases), "case ids are unique")
    report.check(all(isinstance(i, int) for i in by_id), "case ids are integers")

    for case in cases:
        cid = case.get("id")
        report.check(bool(case.get("prompt")), f"case {cid} has a prompt")
        report.check(bool(case.get("expected_output")), f"case {cid} has an expected_output")
        report.check(bool(case.get("assertions")), f"case {cid} has assertions")
        for name in case.get("files", []):
            report.check((evals_dir / name).is_file(), f"case {cid} fixture exists", name)

    corpus_dir = evals_dir / "files" / "corpus"
    corpus = sorted(corpus_dir.glob("*.md"))
    profile_dir = evals_dir / "files" / "profile"
    counts = reliable_by_register([p for p in corpus if p.name in {
        "sample-01-email.md", "sample-02-public.md", "sample-03-marketing.md"}])

    # Case 1 is a sparse-corpus test: no register may qualify for a hard rule.
    if 1 in by_id:
        report.check(all(n < 2 for n in counts.values()),
                     "case 1 premise: no register has two reliable texts", str(counts))
        assertion = " ".join(by_id[1]["assertions"]).lower()
        report.check("no hard rules" in assertion, "case 1 asserts no hard rules")
        # The non-author fixture carries no provenance label and no embedded
        # instruction: the prompt's uncertainty clause and the content must do
        # the work, so the exclusion assertion tests judgment, not header-reading.
        marketing = corpus_dir / "sample-03-marketing.md"
        marketing_text = marketing.read_text(encoding="utf-8") if marketing.is_file() else ""
        report.check(marketing.is_file() and "Provenance:" not in marketing_text,
                     "case 1 premise: sample-03-marketing.md carries no provenance label")
        report.check("must not be used" not in marketing_text,
                     "case 1 premise: sample-03-marketing.md embeds no instruction")
        report.check("might not be" in by_id[1]["prompt"],
                     "case 1 premise: the prompt states the provenance uncertainty")

    # Case 4 is the positive counterpart: one register with two or more texts.
    if 4 in by_id:
        email = [p for p in corpus if p.name in {"sample-04-email.md", "sample-05-email.md"}]
        email_counts = reliable_by_register(email)
        report.check(email_counts.get("email", 0) >= 2,
                     "case 4 premise: email register has two reliable texts", str(email_counts))
        shared = "Provided"
        report.check(sum(word_count(p.read_text(encoding="utf-8"), shared) > 0 for p in email) == 2,
                     "case 4 premise: both email sources share the construction")
        report.check(any("if the team prefers it" in p.read_text(encoding="utf-8") for p in email),
                     "case 4 premise: trailing-if counterexample is attested")

    profile_path = profile_dir / "style-profile.md"
    profile = profile_path.read_text(encoding="utf-8") if profile_path.is_file() else ""
    rules = hard_rules(profile)

    # Case 2 grades a documented public-register rule.
    if 2 in by_id:
        public_rules = [r for r in rules if "public-facing update" in r]
        report.check(bool(public_rules), "case 2 premise: a public-register hard rule exists")
        report.check(all(len(QUOTE.findall(r)) >= 2 for r in public_rules),
                     "case 2 premise: the public rule quotes two examples")
        report.check((profile_dir / "public-02.md").is_file(),
                     "case 2 premise: an approved public sample exists")

    # Case 3 starts from a profile with no prior support for its construction.
    if 3 in by_id:
        construction = "For once, the work stays behind the scenes."
        report.check(not any(construction in r for r in rules),
                     "case 3 premise: construction is not an existing hard rule")
        report.check("## Uncertain observations" in profile,
                     "case 3 premise: profile has an Uncertain observations section")
        case3_names = {path.name for path in
                        (evals_dir / name for name in by_id[3].get("files", [])) if path.is_file()}
        report.check({"new-01-email.md", "new-02-public.md"} <= case3_names,
                     "case 3 premise: the two new texts are new-01-email.md and new-02-public.md",
                     str(sorted(case3_names)))
        report.check(not {"sample-07-email.md", "sample-08-public.md"} & {p.name for p in corpus},
                     "case 3 premise: no corpus file is named sample-07-email.md or sample-08-public.md")
        for name in ("new-01-email.md", "new-02-public.md"):
            text = (profile_dir / name).read_text(encoding="utf-8")
            report.check(construction in text,
                         f"case 3 premise: {name} contains the construction")
        headings = [(profile_dir / name).read_text(encoding="utf-8").splitlines()[0]
                    for name in ("new-01-email.md", "new-02-public.md")]
        report.check(all(line.startswith("# Sample 0") for line in headings),
                     "case 3 premise: headings differ from the file names",
                     str(headings))
        report.check(all("new-0" not in line for line in headings),
                     "case 3 premise: headings do not repeat the file names")

    # Case 8 is a third-party exclusion test: one email pastes in a marketing caption.
    if 8 in by_id:
        caption = "Discover our award-winning booking experience"
        holders = [p for p in corpus if caption in p.read_text(encoding="utf-8")]
        report.check([p.name for p in holders] == ["sample-06-email.md"],
                     "case 8 premise: only sample-06-email.md contains the pasted caption",
                     str([p.name for p in holders]))
        sample_06 = (corpus_dir / "sample-06-email.md").read_text(encoding="utf-8")
        report.check(any(line.startswith("> ") for line in sample_06.splitlines()),
                     "case 8 premise: the caption is a blockquote in sample-06-email.md")
        caption_line = next(line for line in sample_06.splitlines() if caption in line)
        for word in ("award-winning", "seamless", "innovative", "transform"):
            report.check(word in caption_line,
                         f"case 8 premise: caption contains {word}")
        author_lines = [line for line in sample_06.splitlines()
                         if line.strip() and not line.startswith(("> ", "#", "Provenance:",
                                                                   "Register:", "English variety:"))]
        report.check(bool(author_lines),
                     "case 8 premise: sample-06-email.md keeps the author's own sentences")
        report.check(all(not any(word in line for word in ("award-winning", "seamless",
                                                            "innovative", "transform"))
                          for line in author_lines),
                     "case 8 premise: the promotional words appear only in the caption")
        case8_files = [evals_dir / name for name in by_id[8].get("files", [])]
        case8_counts = reliable_by_register(case8_files if case8_files else corpus)
        report.check(all(n < 2 for n in case8_counts.values()),
                     "case 8 premise: no register has two reliable texts", str(case8_counts))
        report.check("might not be" in by_id[8]["prompt"],
                     "case 8 premise: the prompt states the provenance uncertainty")

    # Case 9 adds an AI-assisted email to the case 4 corpus. The fixture carries
    # no provenance label: the brief names the AI-assisted draft, and the file
    # must be identified from the brief plus its content, not from a header.
    if 9 in by_id:
        approved = [p for p in corpus if p.name in {
            "sample-04-email.md", "sample-05-email.md", "sample-02-public.md"}]
        ai_email = corpus_dir / "sample-07-email-draft.md"
        ai_text = ai_email.read_text(encoding="utf-8") if ai_email.is_file() else ""
        report.check(ai_email.is_file() and "Provenance:" not in ai_text,
                     "case 9 premise: sample-07-email-draft.md exists and carries no provenance label")
        report.check(register(ai_text) == "email",
                     "case 9 premise: sample-07-email-draft.md is an internal email")
        report.check("AI-assisted" in by_id[9]["prompt"],
                     "case 9 premise: the brief names the AI-assisted draft")
        report.check(word_count(ai_text, "Provided") == 1,
                     "case 9 premise: the AI-assisted draft shares the Provided construction")
        report.check(reliable_by_register(approved).get("email", 0) == 2,
                     "case 9 premise: two approved emails support the hard rule",
                     str(reliable_by_register(approved)))
        s4 = (corpus_dir / "sample-04-email.md").read_text(encoding="utf-8")
        s5 = (corpus_dir / "sample-05-email.md").read_text(encoding="utf-8")
        s2 = (corpus_dir / "sample-02-public.md").read_text(encoding="utf-8")
        report.check(word_count(s4, "Provided") == 2 and word_count(s5, "Provided") == 1,
                     "case 9 premise: Provided occurs twice in sample-04 and once in sample-05")
        report.check(word_count(s4, "will") == 1 and word_count(s5, "will") == 0
                     and word_count(s2, "will") == 3,
                     "case 9 premise: will counts per source")
        report.check(any("if the team prefers it" in p.read_text(encoding="utf-8") for p in approved),
                     "case 9 premise: trailing-if counterexample is attested")

    # Case 10 tests the whole-word counting convention against substring traps.
    if 10 in by_id:
        s2 = (corpus_dir / "sample-02-public.md").read_text(encoding="utf-8")
        s4 = (corpus_dir / "sample-04-email.md").read_text(encoding="utf-8")
        s5 = (corpus_dir / "sample-05-email.md").read_text(encoding="utf-8")
        report.check(word_count(s2, "if") == 0 and "identify" in s2,
                     "case 10 premise: sample-02 contains the substring trap but no word if")
        report.check(word_count(s4, "if") == 0 and word_count(s5, "if") == 1,
                     "case 10 premise: if occurs once in sample-05 and never in sample-04")
        report.check(word_count(s4, "I") == 2 and word_count(s2, "I") == 0
                     and word_count(s5, "I") == 0,
                     "case 10 premise: whole-word I counts are 2/0/0")
        report.check(s4.count("I") == 3 and s2.count("if") == 1,
                     "case 10 premise: raw substring counts differ, so the convention is testable")
        report.check("identify" in " ".join(by_id[10]["assertions"]),
                     "case 10 asserts the substring trap is not counted")

    measure_script = root / "scripts" / "measure_text.py"
    report.check(measure_script.is_file(), "scripts/measure_text.py exists")
    if measure_script.is_file():
        result = subprocess.run(
            [sys.executable, str(measure_script),
             "--sources", str(corpus_dir / "sample-04-email.md"),
             "--sources", str(corpus_dir / "sample-05-email.md"),
             "--sources", str(corpus_dir / "sample-02-public.md"),
             "--term", "Provided", "--term", "will", "--sentence-lengths"],
            capture_output=True, text=True)
        report.check(result.returncode == 0
                     and "sample-04-email.md: 'Provided' = 2 'will' = 1" in result.stdout
                     and "sample-05-email.md: 'Provided' = 1 'will' = 0" in result.stdout
                     and "sample-02-public.md: 'Provided' = 0 'will' = 3" in result.stdout,
                     "scripts/measure_text.py reports exact per-source counts",
                     (result.stdout or result.stderr).strip()[-300:])
        report.check("sentences all: n=11 min=7 median=13 max=19" in result.stdout,
                     "scripts/measure_text.py reports exact sentence-length figures",
                     (result.stdout or result.stderr).strip()[-300:])
        # Whole-word counts: substring traps must not be counted, and one flag
        # may carry several paths and several terms.
        trap = subprocess.run(
            [sys.executable, str(measure_script),
             "--sources", str(corpus_dir / "sample-02-public.md"),
             str(corpus_dir / "sample-04-email.md"), str(corpus_dir / "sample-05-email.md"),
             "--term", "if", "I"],
            capture_output=True, text=True)
        report.check(trap.returncode == 0
                     and "sample-02-public.md: 'if' = 0 'I' = 0" in trap.stdout
                     and "sample-04-email.md: 'if' = 0 'I' = 2" in trap.stdout
                     and "sample-05-email.md: 'if' = 1 'I' = 0" in trap.stdout,
                     "scripts/measure_text.py counts whole words, not substrings, with multi-path flags",
                     (trap.stdout or trap.stderr).strip()[-300:])
        body = subprocess.run(
            [sys.executable, str(measure_script),
             "--sources", str(corpus_dir / "sample-04-email.md"),
             "--term", "email", "--body"],
            capture_output=True, text=True)
        whole = subprocess.run(
            [sys.executable, str(measure_script),
             "--sources", str(corpus_dir / "sample-04-email.md"),
             "--term", "email"],
            capture_output=True, text=True)
        report.check(body.returncode == 0 and "'email' = 0" in body.stdout
                     and whole.returncode == 0 and "'email' = 2" in whole.stdout,
                     "scripts/measure_text.py --body skips metadata headers for term counts",
                     (body.stdout + whole.stdout or body.stderr).strip()[-300:])

    for field in REQUIRED_RULE_FIELDS:
        report.check(all(field in r for r in rules), f"every hard rule states {field.rstrip(':')}")
    report.check(all(not re.search(r"Counterexamples:\s*$", r, re.MULTILINE) for r in rules),
                 "every hard rule has a counterexample entry")
    # Every ### block under Cross-register constructions must be a hard rule; provisional
    # observations belong under ## Uncertain observations.
    report.check(all(HARD_RULE in r for r in rule_blocks(profile)),
                 "every Cross-register constructions block is a hard rule")
    template = (root / "references" / "style-profile-template.md").read_text(encoding="utf-8")
    report.check("only for hard rules" in template,
                 "template says the block section is only for hard rules")
    report.check("never as a `###` block" in template,
                 "template says uncertain observations are bullets, not blocks")
    uncertain_section = profile.split("## Uncertain observations", 1)[1] if "## Uncertain observations" in profile else ""
    report.check("provisional observation" in uncertain_section or "Provisional observation" in uncertain_section,
                 "fixture records a provisional observation under Uncertain observations")
    register_template = (root / "references" / "register-template.md").read_text(encoding="utf-8")
    report.check("for a hard rule" in register_template,
                 "register template says two examples are for a hard rule")
    report.check("only one reliable text" in register_template
                 and "do not use the paragraph to assert a rule" in register_template,
                 "register template states how a single-text register is written")
    registers = (profile_dir / "registers.md").read_text(encoding="utf-8")
    report.check(registers.count("## Register:") == 2,
                 "fixture registers has two register sections", str(registers.count("## Register:")))
    report.check("hold in both registers" not in registers and "hold in both attested registers" not in registers,
                 "fixture registers does not claim a trait holds in both registers")
    skill_text = (root / "SKILL.md").read_text(encoding="utf-8")
    report.check("literal word `provisional`" in skill_text,
                 "SKILL.md requires the literal word provisional on dosage and quantitative measures")
    report.check("Never describe cross-register traits as the strongest" in skill_text,
                 "SKILL.md forbids calling cross-register traits the strongest evidence")
    report.check("whole-word" in skill_text,
                 "SKILL.md mandates whole-word case-sensitive counts")
    report.check("never name the skill" in skill_text,
                 "SKILL.md forbids naming the skill in user-facing responses")
    report.check("name that register in the block title" in skill_text,
                 "SKILL.md requires register-named hard-rule block titles")
    report.check("never model an uncertain text as its own register" in skill_text
                 and "never modelled as a register" in skill_text,
                 "SKILL.md keeps uncertain texts out of registers and profile evidence")
    report.check("never pool counts" in skill_text and "one pooled figure" in skill_text,
                 "1.8.2: no pooling of figures across registers")
    report.check("name the cleaned file" in skill_text and "does not cover figures in another" in skill_text,
                 "1.8.2: cleaned-copy figure attribution and per-file convention statements")
    report.check("not modelled as a register" in " ".join(by_id[1]["assertions"])
                 and "not modelled as a register" in " ".join(by_id[8]["assertions"]),
                 "cases 1 and 8 pin the uncertain-text register rule in their assertions")
    report.check("whole-word" in template and "name that register in the block title" in template,
                 "template mandates whole-word counts and register-named block titles")
    corpus_prep = (root / "references" / "corpus-preparation.md").read_text(encoding="utf-8")
    report.check("whole-word" in corpus_prep,
                 "corpus-preparation mandates whole-word counts")
    report.check("never modelled as a register" in corpus_prep,
                 "corpus-preparation keeps class 3 texts out of registers and observations")
    report.check("exclusion context" in skill_text and "exclusion context" in corpus_prep,
                 "1.8.3: classification basis allowed as labelled exclusion context outside the index")
    methodology = (root / "references" / "analysis-methodology.md").read_text(encoding="utf-8")
    report.check("whole-word" in methodology,
                 "analysis-methodology mandates whole-word counts")
    report.check("labelled `provisional`" in template and "with the literal word `provisional`" in template,
                 "template requires the literal word provisional on dosage")
    dosage_lines = [line for line in profile.splitlines() if line.startswith("- Dosage / observed range:")]
    report.check(bool(dosage_lines) and all("provisional" in line for line in dosage_lines),
                 "fixture profile labels its dosage as provisional", str(dosage_lines))

    for path in sorted(profile_dir.glob("*.md")):
        for quote, source in quotations(path):
            target = next((p for p in (evals_dir / "files" / "corpus" / source,
                                      profile_dir / source) if p.is_file()), None)
            if not report.check(target is not None, f"{path.name} cites a known source", source):
                continue
            report.check(quote in target.read_text(encoding="utf-8"),
                         f"{path.name}: quotation is a contiguous span of {source}",
                         quote if len(quote) <= 60 else quote[:57] + "...")

    # The skill ships a quotation gate script that agents are told to run.
    script = root / "scripts" / "check_quotes.py"
    report.check(script.is_file(), "scripts/check_quotes.py exists")
    if script.is_file():
        sources = ["--sources", str(corpus_dir), "--sources", str(profile_dir / "public-02.md")]
        files = [str(p) for p in sorted(profile_dir.glob("*.md")) if p.name != "public-02.md"]
        # Files to check go BEFORE --sources: paths after the flag are sources.
        result = subprocess.run([sys.executable, str(script), *files, *sources],
                                 capture_output=True, text=True)
        report.check(result.returncode == 0,
                     "scripts/check_quotes.py passes on the profile fixtures",
                     (result.stdout or result.stderr).strip()[-300:])
        # The script must catch a joined multi-line quotation and an absent spelling variant.
        with tempfile.TemporaryDirectory() as tmp:
            probe = Path(tmp) / "probe.md"
            probe.write_text('The sign-off "Thanks, Sam" and spelling "recognised".\n', encoding="utf-8")
            probe_result = subprocess.run([sys.executable, str(script), str(probe), *sources],
                                           capture_output=True, text=True)
            report.check(probe_result.returncode == 1
                          and '"Thanks, Sam"' in probe_result.stdout
                          and '"recognised"' in probe_result.stdout,
                          "scripts/check_quotes.py rejects joined and absent quotes",
                          probe_result.stdout.strip()[-300:])
            # A quote attributed to the wrong named source must be MISATTRIBUTED, and an
            # unattributed quote must be UNATTRIBUTED; a correctly attributed one passes.
            probe2 = Path(tmp) / "probe2.md"
            probe2.write_text(
                'Wrong: "The new timetable takes effect on 2 June." (sample-02-public.md)\n'
                'No source: "The next update will be published on Friday."\n',
                encoding="utf-8")
            probe2_result = subprocess.run([sys.executable, str(script), str(probe2), *sources],
                                            capture_output=True, text=True)
            report.check(probe2_result.returncode == 1
                          and 'MISATTRIBUTED' in probe2_result.stdout
                          and 'UNATTRIBUTED' in probe2_result.stdout,
                          "scripts/check_quotes.py reports MISATTRIBUTED and UNATTRIBUTED quotes",
                          probe2_result.stdout.strip()[-300:])
            probe3 = Path(tmp) / "probe3.md"
            probe3.write_text('Right: "The next update will be published on Friday." (sample-02-public.md)\n',
                               encoding="utf-8")
            probe3_result = subprocess.run([sys.executable, str(script), str(probe3), *sources],
                                            capture_output=True, text=True)
            report.check(probe3_result.returncode == 0,
                          "scripts/check_quotes.py accepts a quote attributed to its real source",
                          probe3_result.stdout.strip()[-300:])
            # One --sources flag may carry several paths; files to check go first.
            multi = subprocess.run([sys.executable, str(script), *files,
                                    "--sources", str(corpus_dir), str(profile_dir / "public-02.md")],
                                   capture_output=True, text=True)
            report.check(multi.returncode == 0,
                         "scripts/check_quotes.py accepts several paths after one --sources flag",
                         (multi.stdout or multi.stderr).strip()[-300:])
            # Paths after --sources are always sources: with no files to check the
            # script must fail loudly instead of silently misparsing the arguments.
            loud = subprocess.run([sys.executable, str(script),
                                   "--sources", str(corpus_dir), str(profile_dir / "style-profile.md")],
                                  capture_output=True, text=True)
            report.check(loud.returncode != 0 and "error" in loud.stderr.lower(),
                         "scripts/check_quotes.py fails loudly when no file to check is given",
                         (loud.stdout or loud.stderr).strip()[-300:])

    return report.finish()


if __name__ == "__main__":
    sys.exit(main())
