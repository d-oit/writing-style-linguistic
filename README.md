# writing-style-linguistic

An evidence-based linguistic writing-style skill for AI agents. Build a register-aware profile from an author's own English corpus, then draft or revise text using documented patterns rather than generic tone imitation.

**Version 1.8.3** · License: CC-BY-4.0.

## What it does

- **Analyse:** classify source provenance, separate registers, and document constructions with verbatim evidence.
- **Write:** create new text using positive, evidenced patterns at their observed dosage.
- **Update:** promote observations to hard rules only after repeated support from reliable samples.

Every rule includes communicative function, verbatim examples, scope, dosage, and counterexamples. A list of things to avoid never replaces the positive profile.

## Installation

```bash
npx skills add d-oit/writing-style-linguistic --yes
```

Alternatively, copy `SKILL.md`, `references/`, `agents/`, and `evals/` into your skills workspace.

No API keys or external services are required.

## Layout

```
SKILL.md
references/
  corpus-preparation.md
  analysis-methodology.md
  style-profile-template.md
  register-template.md
  review-checklist.md
agents/openai.yaml
scripts/
  check_quotes.py
  measure_text.py
evals/
  config.yml
  evals.json
  check.py
  files/corpus/
  files/profile/
```

## Use

1. Supply attributable writing samples with provenance metadata.
2. Have the agent read the references in the order specified by `SKILL.md`.
3. Generate `corpus-index.md`, `style-profile.md`, `registers.md`, and `review-checklist.md`.
4. For new writing, choose the correct register and apply positive constructions without copying source sentences.
5. Update the profile only when repeated evidence supports a rule.

## English-specific scope

The profile explicitly records English variety (US, UK, Canadian, Australian, or another requested variety), spelling, punctuation, tense/aspect, modality, voice, clause patterns, information structure, and pragmatic choices.

## Evaluation

Use the repeatable cases in `evals/evals.json` and the validators documented for your agent platform. Evaluation output should include the corpus revision, skill revision, validator version, and limitations. `evals/BENCHMARK.md` records the live 1.8.1 benchmark (49/49 assertions, with no-skill baselines) and how to reproduce it.

`evals/check.py` runs the static checks without any model calls: it validates `evals.json`, confirms every named fixture exists, checks each case's premise holds in the fixtures (for example, case 1 has no register with two reliable texts), and verifies that every quotation in the profile fixtures is a contiguous verbatim span of its cited source.

```bash
python3 evals/check.py
```

`scripts/check_quotes.py` is the quotation gate the skill tells agents to run. It checks every double-quoted string with an exact, case-sensitive search and compares it only against the source files named on the same line: `MISATTRIBUTED <file>:<line>` when the quote occurs only in a different supplied source, `UNATTRIBUTED <file>:<line>` when the line names no source, and `MISSING <file>:<line>` when it occurs in no supplied source. It exits non-zero on any of them:

```bash
python3 scripts/check_quotes.py style-profile.md registers.md corpus-index.md review-checklist.md --sources corpus --sources files/corpus
```

Put the files to check before `--sources`: paths after the flag are always read as sources, and several paths may follow one flag.

`scripts/measure_text.py` is the companion measurement helper: it prints exact per-source whole-word counts for each `--term` (case-sensitive; the word `if` is not the `if` inside `identify`) and sentence-length figures (n, min, median, max), so no count or range in a profile has to be estimated. Add `--body` to skip metadata headers, greetings, and sign-offs when sources carry them:

```bash
python3 scripts/measure_text.py --sources corpus --term Provided --term will --sentence-lengths
```

## License

CC-BY-4.0 — see `LICENSE`.
