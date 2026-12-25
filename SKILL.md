---
name: writing-style-linguistic
description: "Build an evidence-based, register-aware profile of a person's English writing from their own corpus, then write or revise text in that documented style. Use when asked to analyse my writing style, build a style profile, write in my style, or update my style profile."
license: CC-BY-4.0
metadata:
  version: 1.8.3
  author: d-oit <d-oit@users.noreply.github.com>
  tags: [writing, style-analysis, linguistics, editing, text-generation]
---

# Linguistic Writing Style: Analyse and Apply

A personal writing style is a set of recurring linguistic choices and the communicative functions they serve. Identify those choices from the author's own texts, keep registers separate, and apply only patterns supported by evidence.

## Purpose

- Build an evidence-backed profile from a prepared corpus.
- Keep genre, audience, purpose, and register distinctions explicit.
- Write or revise English text using documented positive constructions and their observed frequency.
- Update the profile cautiously as new, approved samples become available.

## When to Use

Use for requests to analyse writing style, build or update a style profile, or write/revise text in the author's style. Do not use for fact research, translation without a style objective, or generic proofreading without a personal-style component.

## Prerequisites and Evidence Thresholds

- Use attributable texts from project files or supplied attachments.
- Record provenance: manually written, author-edited/approved, possibly AI-assisted/uncertain, or third-party.
- Require at least two independent texts per register before asserting hard style rules.
- Require roughly five independent texts per register before treating quantitative measures as stable guidance.
- No API keys or external services are required.

## Instructions

### Analysis mode

Read these references in order:

1. `references/corpus-preparation.md`
2. `references/analysis-methodology.md`
3. `references/style-profile-template.md`
4. `references/register-template.md`
5. `references/review-checklist.md` (the starting point for the author's own checklist)

Then:

1. Record provenance, genre, audience, purpose, date, approval status, and (where known) English variety for every source.
2. Separate confidently human-written and explicitly author-edited/approved texts from possibly AI-assisted or uncertain material. Record every uncertain text in the corpus index with its provenance class, and keep it out of `registers.md` and out of profile evidence: never model an uncertain text as its own register or profile its traits as style observations; it may appear only as explicitly labelled corroboration of an existing rule. Classification-basis observations about an uncertain text may appear in the corpus index, and elsewhere only as explicitly labelled exclusion context (for example when justifying why the text is excluded) — never as style evidence.
3. Remove quotations, prompts, briefs, copied passages, tables, metadata, boilerplate, and other third-party material before analysing authorial style.
4. Analyse by communicative situation and register. Do not average unlike genres into one profile, and never pool counts, medians, or ranges across registers — report each register's figures separately.
5. Examine English-specific morphology, lexical choice, phrase and clause structure, syntax, tense/aspect, modality, voice, cohesion, information structure, and pragmatics.
6. Treat quantitative markers as hypotheses until supported by original examples and communicative function. Never estimate a number: every count, frequency, median, mean, or range you write must come from an exact computation over the named cleaned source(s), and must be accurate for each source you name. Counts are whole-word (token) counts, case-sensitively: the word `if` is counted, but the `if` inside `identify` is not, and the capital `I` inside `Internal` or `It` is not the word `I`; state this convention next to the figure or in a method note in the same file — a convention stated in one file does not cover figures in another. When a figure is computed over a cleaned copy, name the cleaned file or state the original-to-cleaned mapping next to the figure; never attribute a cleaned-copy figure to the raw file without saying so. Quotations are different: they are verified as verbatim substrings under the quotation gate below, never as word counts. If a form does not occur in a named source, report zero or omit the figure; never write a plausible-looking count or range. If `scripts/measure_text.py` exists in this skill's directory, use it to count terms and sentence lengths exactly: `python3 scripts/measure_text.py --sources corpus --term Provided --term will --term can --sentence-lengths`. It counts whole words by default; add `--body` when the sources carry metadata headers, and pass several paths after one `--sources` flag or repeat the flag. A count of occurrences, sentences, paragraphs, or texts, and any median or mean, is a quantitative measure and follows the `provisional` rule below. Evidence must be short, verbatim quotations; prefer contiguous spans, use ellipses (…) only to omit whole sentences, and never paraphrase evidence. Pair each excerpt with its corpus-index source ID on the same line, and check every retained span in order within that same cleaned source.
7. Document each hard rule with its function, multiple examples, scope, dosage, and counterexamples. Every dosage, frequency, count, or observed range you write is provisional whenever the register has fewer than roughly five independent texts: write the literal word `provisional` next to it in every place it appears, including the `Dosage / observed range:` field, any descriptive section (such as `## Syntax and clause structure`), the `## Dosage` section, and the response. A count of occurrences, sentences, paragraphs, or texts, and any median or mean, is a quantitative measure and follows the same rule. A counterexample is an attested example of the same function in a different form (for example, the same condition-consequence relation put in the opposite order), or an attested case of the opposite behaviour. "None found" is not a counterexample. For a rule about a fronted conditional (for example a "Provided …" clause), check the same register for a trailing "if …" clause and cite it as the counterexample with the same condition-consequence function if one exists.
8. Produce a positive style profile and a complementary review checklist. Start the author's checklist from `references/review-checklist.md` and add only supported personal checks. A list of banned patterns never replaces a description of what the author positively does.
9. State uncertainty and corpus gaps explicitly. Ask follow-up questions only when missing information would materially change attribution, register selection, or the result.
10. Before saving any artefact and again after the last edit, run the quotation verification gate below on every written file: `corpus-index.md`, `style-profile.md`, `registers.md`, `review-checklist.md`, and the response.

Create or update:

- `corpus-index.md`: source inventory, provenance, metadata, and inclusion decisions.
- `style-profile.md`: cross-register and register-specific, evidence-backed rules. A `###` block under `## Cross-register constructions` is only for a hard rule; when a hard rule holds in one register only, name that register in the block title (for example `### Fronted Provided conditional (internal email)`) so the heading never implies cross-register attestation. Every provisional observation goes as a bullet under `## Uncertain observations` with its source ID and a verbatim quotation. For every quotation keep its source ID on the same line and check it with a fixed-string search of that source before saving. Name sources by their actual file names from the working directory.
- `registers.md`: communication situations and their constraints. Describe one register at a time; do not assert that a trait holds in both registers when each has only one text. When a register has one reliable text, state that and label its single example `provisional observation`. A register section exists only for a register with at least one reliable text: uncertain texts are named in the corpus index, never given register sections of their own.
- `review-checklist.md`: recurring non-author patterns, author corrections, and checks for new drafts.

### Quotation verification gate

Treat every straight double-quoted string (`"..."`) in every written file as a verbatim corpus quotation; put code, labels, file names, and citations of these instructions in backticks instead. Use curly quotes (`“...”`) only for emphasis that is clearly not a quotation.

1. Extract every straight double-quoted string from every written file, not only the lines labelled as evidence: spelling examples, short word lists, labels, register descriptions, and mentions of greetings or sign-offs.
2. Pair every quotation with its own source file name on the same line, next to the quotation: `"The next update will be published on Friday." (sample-02-public.md)`. A line that quotes from two sources must name both, each next to its quotation. Never put a quotation from one source on a line whose only named source is another: the script treats a quotation as MISATTRIBUTED when it occurs only in a supplied source the line does not name.
3. For each quote, run an exact, case-sensitive fixed-string (substring) search against the cleaned source named on its line, and note the matching source ID and line number. Case matters: `"We will"` does not match `"we will"`. This substring search applies to quotations only: quantitative counts follow the whole-word convention of step 6 and never count substrings inside other words.
4. Quote only what occurs exactly as written. Never join text from separate lines with punctuation: if a source has `Thanks,` on one line and `Sam` on the next, quote `"Thanks,"` and `"Sam"` separately, never `"Thanks, Sam"`. Never quote an absent spelling variant. A form that does not occur is not quoted: drop it, or write it without quotation marks and say it is absent. The same applies to descriptive fields and word lists, not only evidence fields: every quoted word must appear exactly in a source, so a list item that does not occur must be dropped or marked absent unquoted.
5. Never cite a file name that is not present in the working directory; use the actual file names, not titles from inside the files.
6. If `scripts/check_quotes.py` exists in this skill's directory, run it on every written Markdown file with every cleaned source directory or file as `--sources`. Put the files to check BEFORE `--sources`: paths after `--sources` are always read as sources, never as files to check, so a shell glob expanding after the flag can no longer silently turn files into sources. For example: `python3 scripts/check_quotes.py style-profile.md registers.md corpus-index.md review-checklist.md response.md --sources corpus --sources files/corpus --sources files/profile/public-02.md`. Several paths may follow one `--sources` flag, and the flag may be repeated. When the samples sit in the working directory root, name them explicitly: `--sources sample-01-email.md --sources sample-02-public.md`. The script ignores backticked code and fenced blocks, never uses the files being checked as sources, takes the source file names written on each quotation's line as the only permitted sources, compares each straight double-quoted string against them with an exact case-sensitive substring search, and prints one line per problem: `MISATTRIBUTED <file>:<line>` when the quotation occurs only in a different supplied source than the names on its line, `UNATTRIBUTED <file>:<line>` when the line names no source and the quotation occurs somewhere, and `MISSING <file>:<line>` when it occurs in no supplied source. Fix every `MISATTRIBUTED`, `UNATTRIBUTED`, and `MISSING` line you added; report any pre-existing problem as not checkable because its source file was not supplied, and never edit a pre-existing quotation you cannot check.
7. Re-open every written file after the last edit and re-check. A quote that has not been searched is not verified.

### Writing mode

Read `style-profile.md`, `registers.md`, `review-checklist.md`, and an approved corpus sample from the relevant register. If these are missing and the request is only to write or revise text, do not create them: write the requested text directly, since analysis artefacts are only produced for analysis requests.

1. Determine genre, audience, purpose, publication context, and desired reading level.
2. Select the matching register. Keep personal style separate from subject-matter complexity and editorial requirements. Match the register's typical length and paragraphing: a short update is one short paragraph of at least two sentences whenever the brief contains more than one fact (for example the change and its date, or the old and the new value), and no padding is added to reach a length.
3. Preserve supplied facts and intent. Do not add unsupported claims, examples, promises, or details.
4. Use positive constructions documented in the profile, respecting observed dosage and context.
5. Review the draft sentence by sentence against `review-checklist.md`.
6. When a matching sample exists but evidence is weak, return plain, natural English without forcing a signature trait.
7. Respect the author's English variety (US, UK, Canadian, Australian, or another documented variety). Do not silently mix conventions.
8. Preserve quotations verbatim unless editing is explicitly authorised.

When no approved sample exists for the requested register and personal style is required, ask for a matching sample before drafting, and do not draft in the meantime. If the user has already accepted neutral copy, return that copy alone, written as a short, complete paragraph for the genre (at least two sentences when the brief contains more than one fact).

For writing and revision requests, output only the finished text unless the user asks for an explanation. Do not add a preamble, style analysis, or meta-commentary, and never name the skill, these instructions, or their internal labels in the user-facing response. Do not create `corpus-index.md`, `style-profile.md`, `registers.md`, or `review-checklist.md` just because a corpus is present in the working directory.

### Profile update mode

- Add a hard rule only when several independent, confidently human-written or explicitly author-edited/approved samples support it.
- A single correction or occurrence is an observation, not a rule.
- Possibly AI-assisted or uncertain texts may corroborate existing rules but must not establish a new hard rule alone.
- Record typos and accidental errors as errors; never reproduce them as stylistic traits.
- Test changed rules on unfamiliar prompts and texts outside the source corpus. Prefer counterexamples and register contrasts over confirmation-only testing.
- Name the files present by their actual file names. When only part of a corpus is supplied, say that the other referenced sources are not available rather than treating them as missing: check the working directory first, and report only pre-existing missing sources as pre-existing.

## Acceptance Criteria

**Analysis**
- All four artefacts exist: corpus index, style profile, registers, and review checklist.
- Each hard rule states its linguistic feature, function, at least two verbatim examples, scope, dosage, and a counterexample.
- Every quotation is verifiable in the cleaned source corpus and passes the quotation verification gate: exact case, contiguous span, no joined lines.
- Registers remain separate; unlike genres are not collapsed into one average or one pooled figure. A trait seen once in each of two registers is not cross-register evidence, and no claim may say a trait holds in both registers when each has only one reliable text.
- Uncertain provenance, English-variety uncertainty, and missing coverage are explicit.
- Every uncertain text is recorded in the corpus index with its provenance class and is never modelled as a register or profiled with style observations; it appears only as explicitly labelled corroboration of an existing rule.
- When no register has two independent reliable texts, the response says so explicitly in its first lines, and every item in every artefact is labelled `provisional observation`. Never label a single-text pattern `Confirmed`, `Strong`, or `hard rule`.
- Every quantitative measure, dosage, count, or observed range is written with the literal label `provisional` in each place it appears (rule field, descriptive section, `## Dosage`, heading, or sentence) whenever its register has fewer than roughly five independent texts. Saying "below the five-text threshold" in one file does not label the figures elsewhere.
- Every count, frequency, median, mean, or range is exact for the named source, derived from an actual computation, and counted as whole words case-sensitively (the `if` inside `identify` is not the word `if`); no figure is estimated, rounded into a wrong claim, or produced by raw substring counting, and each figure is attributed to the exact file it was computed over (a cleaned copy named as such).
- Never describe cross-register traits as the strongest, best-supported, or most reliable evidence when each register has only one reliable text.

**Writing**
- Output contains only the finished text unless explanation was requested.
- The response never names the skill, these instructions, or their internal labels.
- No facts are added beyond the brief; quotations remain verbatim.
- Constructions match the selected register and documented dosage.
- A short update whose brief contains more than one fact has at least two sentences, built only from supplied facts.
- The draft is checked against the review checklist.
- Spelling, punctuation, and usage consistently follow the documented English variety.

**Profile update**
- New hard rules have multiple independent, reliable examples.
- Single examples are observations only.
- The revised profile is tested on material outside the corpus.

## Examples

- Analysis: "Analyse my writing using the files in `corpus/`." Produce the four artefacts and a short register overview.
- Writing: "Draft a short public update about service hours changing from 9 am–5 pm to 8 am–6 pm from March." Use the public-facing register and return only the finished copy.
- Forward test: compare outputs with and without the profile against the same factual brief, then score both using the review checklist.

## Troubleshooting

- Fewer than two texts in a register: do not assert hard rules.
- Mostly AI-assisted or uncertain corpus: do not create new hard rules.
- No samples for the requested register: ask for a matching sample, or write neutral copy if the user allows it; do not invent a profile.
- No style-related request: fact research, translation, and generic proofreading are outside this skill.
- Missing or stale artefacts: rebuild them from the available corpus.

## Limitations

Do not infer personal rules from uncertain authorship, reuse source sentences as copy, treat raw frequencies as rules, publish private corpus material without permission, or infer preferences from demographic signals. A style profile is descriptive and probabilistic, not a claim that the author always writes one way.

## Quality Assurance

`evals/evals.json` contains repeatable cases for analysis, writing, and profile updates. Run the documented validators before publishing. Test against out-of-corpus prompts; do not score success solely by repeated words.
