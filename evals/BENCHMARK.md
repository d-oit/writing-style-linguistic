# Benchmark report — writing-style-linguistic 1.8.1

Live benchmark of the skill against its eval suite, run 2026-12-25 (UTC).
Skill version under test: **1.8.1** (commit `f2fbc73`). Static suite:
`python3 evals/check.py` → **161 passed, 0 failed** at the time of the run.

## Method

- Every case in `evals/evals.json` was run **live by an independent agent** with
  the skill loaded (`SKILL.md` + references + scripts as binding instructions),
  in an isolated working directory staged with exactly the case's fixture files.
- Outputs were graded against **every assertion** in the case, with mechanical
  re-verification: `scripts/check_quotes.py` re-run on all written files
  (quotation gate), `scripts/measure_text.py` re-run to check every written
  count/median/range against exact whole-word ground truth, and greps for
  forbidden words and required labels.
- Writing-case outputs were additionally checked for verbatim corpus copying,
  invented facts, salutations, and promotional vocabulary.
- Earlier iterations of this benchmark also ran **no-skill baselines** (same
  prompts and fixtures, no skill loaded) to measure the skill's effect.

## Result: 49/49 assertions pass (100%)

| Case | Focus | Assertions | Result |
|---|---|---|---|
| 1 | Analysis, single-text registers, uncertain-provenance text | 6 | 6/6 |
| 2 | Writing with supplied profile | 7 | 7/7 |
| 3 | Profile update, cross-register construction | 4 | 4/4 |
| 4 | Hard rule + exact per-source counts + counterexample | 4 | 4/4 |
| 5 | Writing fallback: ask for a matching sample | 4 | 4/4 |
| 6 | Writing fallback: accepted neutral copy | 7 | 7/7 |
| 7 | Writing without profile | 4 | 4/4 |
| 8 | Third-party caption exclusion + uncertain text | 5 | 5/5 |
| 9 | AI-assisted draft exclusion + exact counts | 4 | 4/4 |
| 10 | Whole-word counting vs substring traps | 4 | 4/4 |

Quotation gate across the five analysis cases: **253 quotations verified, 0 failures**.
Every quantitative figure in every artefact was re-verified exact against
`measure_text.py` — no estimated, rounded, misattributed, or substring-based figures.

## No-skill baselines (earlier iterations, same method)

| Case | With skill | Without skill |
|---|---|---|
| 1 | 6/6 | 3/6 — hard rules asserted from one text per register, zero `provisional` labels, missing `corpus-index.md`, estimated figures ("average 12.0" vs exact 11.6) |
| 5 | 4/4 | drafted a public update anyway, with invented facts and a salutation/sign-off |
| 9 | 4/4 | 3/4 — no hard-rule structure, no counterexample framing, estimated "7–21 words (mean ≈ 13)" with a wrong max |

## Iteration history

- **1.7.0 spot-check:** 44/44 assertions with the skill; baselines above. Exposed five gaps (counting semantics undefined, `--sources` CLI trap, unattributed assertion figures, self-labelling fixtures, template wording).
- **1.8.0 verification:** fixed all five; re-runs exposed two further partials (prose `provisional` labels; uncertain text modelled as a register).
- **1.8.1:** class-3 clarification; case 1 re-run 6/6.
- **1.8.1 full benchmark (this report):** 49/49.

## Known gray zones (logged, not assertion-affecting)

- Classification-basis figures for an uncertain text may appear inside the corpus
  index (labelled as classification context) — boundary of the class-3 rule.
- Figures computed over cleaned copies must name the cleaned file or state the
  mapping; one run disclosed this only in method notes (addressed in 1.8.2).
- Cross-register "combined" sum rows are arithmetic, not evidence; pooling is now
  explicitly forbidden (1.8.2).
- Borderline linguistic judgment calls (e.g. adjectival passives) are not
  mechanically verifiable and are out of scope for count assertions.

## Reproducing

1. Stage each case's `files` into an empty working directory (paths as listed in
   `evals/evals.json`).
2. Give an agent the case `prompt` with `SKILL.md` as binding instructions.
3. Grade the produced artefacts and `response.md` against the case `assertions`,
   re-running `scripts/check_quotes.py` and `scripts/measure_text.py` for
   mechanical verification.

Raw run outputs from this benchmark are not shipped in the repo; the method above
reproduces them.

## Real-corpus dogfooding (methodological summary)

Beyond the synthetic suite, the skill was dogfooded on real public corpora with
author-confirmed provenance, using the same live-agent method:

- A 44-text technical blog and project-page corpus: the skill separated 5
  registers, asserted 6 hard rules with exact per-source dosages, and passed the
  quotation gate 84/84. Provenance confirmations from the author were applied
  (12 previously uncertain texts reclassified as author-approved).
- A 98-text corpus of commit messages and issue/PR texts: 3–4 registers
  separated, 10–11 hard rules across two passes, quotation gates 96/96 and
  148/148; automated material (merge commits, bot PRs, machine-generated
  trailers) was excluded from evidence, and one author-confirmed text was
  reclassified from uncertain to approved.
- Four writing-mode drafts across four registers (quick tip, tutorial, curated
  list, project page): every draft preserved all supplied facts with zero
  invented facts, links, dates, or promises; documented rules were applied where
  facts allowed and not forced where facts were missing.

Personal style content and provenance judgments from these runs are deliberately
not published here; only skill-performance metrics are recorded.
