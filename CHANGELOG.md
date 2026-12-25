# Changelog

## 1.8.3 — 2026-12-25

- Wording softening after the 1.8.2 live verification flagged a consistent pattern: `SKILL.md` step 2 and `references/corpus-preparation.md` now allow classification-basis observations about an uncertain (class 3) text in the corpus index **and elsewhere only as explicitly labelled exclusion context** (for example when justifying why the text is excluded) — never as style evidence. The previous "corpus index only" phrasing was stricter than natural agent behaviour; the 1.8.2 verification runs passed all assertions either way. `evals/check.py` wording check updated (still 164 checks).

## 1.8.2 — 2026-12-25

Hardening of gray-zone notes logged during the 1.8.1 full benchmark and the blog dogfood:

- `SKILL.md` step 4 and the analysis acceptance criteria: never pool counts, medians, or ranges across registers into one combined figure — report each register's figures separately (a benchmark run had added an "all texts combined" sum row).
- `SKILL.md` step 6 and the exactness acceptance criterion: a figure computed over a cleaned copy must name the cleaned file or state the original-to-cleaned mapping next to it — never attribute a cleaned-copy figure to the raw file without disclosure.
- `SKILL.md` step 6: the whole-word counting convention must be stated next to the figure or in a method note in the same file — a convention stated in one file does not cover figures in another.
- `SKILL.md` step 2 and `references/corpus-preparation.md`: classification-basis observations about an uncertain (class 3) text may appear in the corpus index only, explicitly labelled as classification context — never as style evidence.
- `references/corpus-preparation.md` quantitative paragraph updated to match (no pooling, cleaned-copy naming, per-file convention statement).
- `evals/check.py` extended to 164 checks with wording checks for all four clarifications.

## 1.8.1 — 2026-12-24

- Class-3 (uncertain-provenance) handling clarified after the 1.8.0 verification run profiled an uncertain text as a full third register: `SKILL.md` analysis step 2, the `registers.md` artefact rule, and the analysis acceptance criteria now state that every uncertain text is recorded in the corpus index with its provenance class and is never modelled as a register or profiled with style observations of its own — it may appear only as explicitly labelled corroboration of an existing rule. `references/corpus-preparation.md` states the same rule for class 3.
- Case 1's assertion now pins the behaviour (recorded in the corpus index, not modelled as a register, not profiled, not used as rule evidence; quoting it to justify exclusion remains acceptable), and case 8 gains the same assertion. `evals/check.py` extended to 161 checks, including wording checks for the new rule in `SKILL.md`, `corpus-preparation.md`, and both cases' assertions.

## 1.8.0 — 2026-12-24

Release driven by a live spot-check of 1.7.0: all 9 eval cases run by agents with the skill (44/44 assertions passed) and 3 cases without it (baselines failed the majority). The gaps the spot-check exposed are fixed below.

- Counting convention defined: every count, frequency, median, mean, or range is a whole-word (token) count, case-sensitive, over the named cleaned source — the word `if` is not the `if` inside `identify`, and the capital `I` inside `Internal` or `It` is not the word `I`. `SKILL.md` step 6, the acceptance criteria, `references/corpus-preparation.md`, `references/analysis-methodology.md`, and `references/style-profile-template.md` state the convention and require it next to each figure; raw substring counts are not acceptable figures. Quotations remain verbatim substring matches under the quotation gate, and the two conventions are now explicitly distinguished.
- `scripts/measure_text.py` counts whole words by default (raw substring counting removed), adds `--body` to skip metadata headers, greetings, and sign-offs for term counts, and accepts several paths per `--sources` flag and several terms per `--term` flag (repeated flags still work).
- `scripts/check_quotes.py` accepts several paths per `--sources` flag; paths after `--sources` are always read as sources, so the files to check must come first — a shell glob expanding after the flag now fails loudly instead of silently turning files to check into sources. The `SKILL.md` gate example and the README put the files first.
- Eval assertions name the source of every enumerated figure: case 4 and case 9 now give per-source medians (13 words in sample-04-email.md, 17 in sample-05-email.md, 14 in sample-02-public.md) instead of an unattributed or cross-register pooled median.
- Provenance de-labelling: `sample-03-ai-draft.md` is now `sample-03-marketing.md` and `sample-07-ai-email.md` is now `sample-07-email-draft.md`; neither fixture carries a `Provenance:` label, and sample-03's embedded instruction line is removed. The case 1 and case 8 prompts state the provenance uncertainty ("at least one of them might not be my own writing"); case 9's brief already names the AI-assisted draft. The AI-exclusion assertions now test judgment from content plus the brief, not header-reading; case 1's assertion states that quoting excluded material to justify its exclusion is acceptable, while using it as author-style evidence is not.
- New eval case 10: whole-word counting against substring traps (`if` inside `identify`; capital `I` inside `Internal` and `It`), with exact expected counts per source, each labelled provisional.
- `SKILL.md` and `references/style-profile-template.md`: a hard rule that holds in one register only names that register in its block title (for example `### Fronted Provided conditional (internal email)`), so the heading never implies cross-register attestation; the fixture profile's rule title now follows this.
- `SKILL.md` writing mode and acceptance criteria: the user-facing response never names the skill, these instructions, or their internal labels.
- `evals/check.py` extended from 131 to 158 checks: whole-word ground truth and substring-trap premises, multi-path `--sources` and multi-term `--term` forms, `--body` behaviour, loud CLI failure when no file to check is given, de-labelled fixture and prompt-clause premises, and the new wording requirements.

## 1.7.0 — 2026-12-24

- `SKILL.md` step 6 and acceptance criteria: never estimate a number. Every count, frequency, median, mean, or range must come from an exact, case-sensitive search or a computation over the named cleaned source(s) and be accurate for each source named; a count of occurrences, sentences, paragraphs, or texts and any median or mean is a quantitative measure.
- `SKILL.md` step 7 and acceptance criteria: the literal word `provisional` is required next to every quantitative figure in every place it appears, including descriptive sections such as `## Syntax and clause structure`, not only the `## Dosage` section.
- Added `scripts/measure_text.py`, a zero-dependency helper that prints exact per-source counts for each `--term` and sentence-length figures (n, min, median, max); `SKILL.md` tells agents to use it when present.
- `references/style-profile-template.md` and `references/corpus-preparation.md` now require figures to be exact per source and never estimated, with each source's figure reported separately when they differ.
- `evals/evals.json`: case 4 assertion 4 now requires exact counts and median; added case 9 with `evals/files/corpus/sample-07-ai-email.md` (an AI-assisted internal email that must be excluded while the approved emails still support the hard rule).
- `evals/check.py` now verifies the case 9 premises and that `scripts/measure_text.py` reports exact per-source counts and sentence-length figures (131 checks).

## 1.6.0 — 2026-12-23

- `scripts/check_quotes.py` now verifies source attribution, not only corpus membership. A quotation is checked only against the source file names written on its own line(s): it prints `MISATTRIBUTED <file>:<line>` when the quote occurs only in a different supplied source than the names on that line, `UNATTRIBUTED <file>:<line>` when the line names no source, and `MISSING <file>:<line>` when it occurs in no supplied source. Exit code 1 on any of these.
- `SKILL.md` quotation verification gate now requires every quotation to be paired with its own source file name on the same line (a line quoting two sources names both), and documents the three script verdicts.
- `references/corpus-preparation.md` and `references/style-profile-template.md` require the source ID on the same line as its quotation.
- Fixture profile's weekday quotation now names its sources (`"Friday" in sample-02-public.md, "Monday" and "Tuesday" in sample-04-email.md`).
- `evals/check.py` now probes that `scripts/check_quotes.py` reports `MISATTRIBUTED` and `UNATTRIBUTED` for wrongly placed or source-less quotations and accepts a correctly attributed one (115 checks).

## 1.5.0 — 2026-12-22

- `SKILL.md` step 7 and acceptance criteria now require the literal word `provisional` next to every dosage, frequency, count, or observed range whenever the register has fewer than roughly five independent texts, in each place it appears (rule field, `## Dosage` section, response).
- `SKILL.md` acceptance criteria forbid describing cross-register traits as the strongest, best-supported, or most reliable evidence when each register has only one reliable text.
- `references/style-profile-template.md` asks for the literal `provisional` label on the dosage field and every figure in `## Dosage`.
- Fixture profile dosage now labelled provisional.
- `evals/check.py` asserts the new skill and template wording and that the fixture dosage is labelled provisional (113 checks).

## 1.4.0 — 2026-12-22

- `references/style-profile-template.md` and `SKILL.md` now state that a `###` block under `## Cross-register constructions` is only for hard rules; every provisional observation is a bullet under `## Uncertain observations` with its source ID and a verbatim quotation.
- Moved the fixture profile's provisional "Condition before consequence" entry from a block to `## Uncertain observations`.
- `scripts/check_quotes.py` now catches a quotation wrapped across lines in a written file while still rejecting line joins (for example "Thanks, Sam") and absent spellings.
- `evals/check.py` now asserts that every Cross-register constructions block is a hard rule, that the template documents the placement rule, and that the fixture records a provisional observation under Uncertain observations (105 checks).

## 1.3.0 — 2026-12-22

- Added the quotation verification gate: every straight double-quoted string in every written file is treated as a verbatim corpus quotation, with a mechanical fixed-string check, no joining of separate source lines, and explicit handling of absent forms.
- Added `scripts/check_quotes.py`, a zero-dependency checker that lists every `MISSING <file>:<line>` quotation and exits non-zero; the gate tells the agent to run it on every written file until it exits 0.
- Acceptance criteria now state that when no register has two independent reliable texts, the response says so in its first lines and every item is labelled provisional; `Confirmed`, `Strong`, and `hard rule` are forbidden for single-text patterns.
- Fixed the profile fixture's English-variety quotation to use forms present in the corpus.
- `evals/check.py` now verifies `scripts/check_quotes.py` exists, passes on the profile fixtures, and rejects a probe containing a joined multi-line quotation and an absent spelling variant (99 checks).

## 1.2.0 — 2026-12-21

- Added case 8: a pasted marketing caption must be excluded as third-party material, and promotional words must not be listed as the author's traits.
- Added fixture `evals/files/corpus/sample-06-email.md` (author email with a blockquoted caption).
- Writing mode now states a two-sentence minimum for a short update when the brief contains more than one fact, and asks the agent not to draft while requesting a missing-register sample.
- Quotation rules now cover every quoted word list, label and spelling example, forbid joining separate lines, and require exact case and spelling.
- Analysis mode must use actual file names from the working directory and treat trailing if-clauses as counterexamples to fronted Provided-rules.
- Counterexample definition clarified: attested same-function in another form, or attested opposite behaviour; "none found" is not a counterexample.
- `evals/check.py` extended to 96 checks, including case 3 source-name premises and case 8 third-party premises.

## 1.1.0 — 2026-12-20

- Eval case 1 now expects restraint: no hard rules from one text per register, provisional observations only.
- Cases 2 and 3 start from a supplied profile fixture; case 2 also grades fact preservation, not only invention.
- Added cases 4-6: a positive multi-source hard rule with a counterexample, and both writing-mode fallback branches.
- Evidence guidance: pair quotations with source IDs, prefer contiguous spans, and record an absent counterexample as absent.
- Added `references/review-checklist.md` to the analysis reading list and bounded the weak-evidence writing fallback.
- Strengthened cases 5 and 6 to reject invented public traits and email-only constructions.
- Added `evals/check.py`, a static validator for the eval spec, fixtures, case premises, and quotation spans.

## 1.0.0 — 2026-11-30

- Initial English-language release.
- Added English-specific analysis coverage for clause structure, tense/aspect, modality, voice, information structure, and regional language variety.
- Preserved provenance thresholds, register separation, verbatim evidence, positive profiling, and cautious profile updates.
- Added an independent English evaluation corpus and test cases.
