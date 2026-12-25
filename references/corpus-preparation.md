# Corpus Preparation

## Provenance classes

Assign every source to one class before analysis:

1. Confidently written manually by the author.
2. Edited by the author or explicitly reviewed and approved by them.
3. Possibly AI-assisted or uncertain in origin.
4. Third-party material: quotations, prompts, briefs, tables, transcripts, metadata, boilerplate, or automatically inserted content.

Only classes 1 and 2 may establish new hard style rules. Class 3 may corroborate existing rules. Remove class 4 from personal-style analysis. A class 3 text is recorded in the corpus index with its provenance class and is never modelled as a register or profiled with style observations of its own; it may appear in the profile only as explicitly labelled corroboration of an existing rule. Classification-basis observations about a class 3 text may appear in the corpus index, and elsewhere only as explicitly labelled exclusion context (for example when justifying exclusion) — never as style evidence.

## Metadata per source

```markdown
## Source: [unique identifier]

- Author:
- Date or period:
- Genre:
- Audience:
- Purpose:
- Public or internal:
- Relationship to the reader:
- English variety: US | UK | Canadian | Australian | other | unknown
- Origin: manual | author-edited/approved | possibly AI-assisted | third-party
- Third-party material:
- Approval status:
- Notes on historical spelling, house style, or accidental errors:
```

## Cleaning

Remove or clearly mark quotations and interview answers written by others; prompts and supplied source copy; navigation, CMS, layout, and interface text; table values and generated summaries; repeated signatures, disclaimers, legal boilerplate, and templates; text with unknown authorship; and bare links, filenames, and attachments.

Never silently edit original corpus sources. Record typos and accidental errors, but do not treat them as stylistic features.

## Register coverage

Check whether each register has multiple independent samples, varied topics and tasks, full paragraphs for cohesion analysis, and identifiable English variety. Watch for one register dominating the corpus.

Use quantitative measures (median, quantiles, frequencies) as guidance only after roughly five independent texts per register. Below that, label measures provisional. With fewer than two independent texts per register, make no hard rules. Two texts in different registers count as one text in each register, not two texts for one register: registers are never combined to reach the threshold.

Even below the threshold, any count, frequency, median, or mean that is reported must be exact for the cleaned source it names, computed by a search or calculation, and never estimated. Counts are whole-word (token) counts, case-sensitively — the word `if` is not the `if` inside `identify`, and the capital `I` inside `Internal` is not the word `I` — and the convention is stated next to the figure or in a method note in the same file; raw substring counts are not acceptable figures. Never pool figures across registers or sources into one combined number, and when a figure is computed over a cleaned copy, name the cleaned file or state the original-to-cleaned mapping next to it. Report each source's figure separately when two sources differ, and label every figure `provisional`.

## Evidence

Use short verbatim quotations and prefer contiguous spans. Use ellipses (…) only to omit whole sentences between retained spans; never join distant passages with an internal ellipsis. Never paraphrase a passage and present it as direct evidence. Pair every quotation with its source identifier from the corpus index on the same line, and check each retained span in order within that same cleaned source. Never place a quotation on a line whose only named source is a different file. Quoted word lists, spelling examples and labels follow the same rule: every quoted form must occur exactly as written, with the same case and spelling, or it must not be quoted. Name sources by their actual file names in the working directory. When a search finds no counterexample, record the absence as such rather than an attested counterexample.

A corpus is sufficient for an initial profile when each hard rule has multiple examples, counterexamples have been checked, and the main intended genres have representative samples. No fixed word count replaces this evidence check.
