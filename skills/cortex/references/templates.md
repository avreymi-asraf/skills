# Cortex templates

Read this when starting a cortex or writing a node of a kind for the first time. The forms are defaults: a cortex's `profile.md` may rename folders and page types, and then its names are the ones to use.

Files are lowercase kebab-case. A claim's filename is its sentence, shortened. Dates are `YYYY-MM-DD`. Files whose name starts with `_` are templates and are skipped by `cortex.py`.

## `profile.md`

The default, for a reading knowledge base. Fill the first section in the owner's words; a guess there steers every later write.

```md
# Cortex profile

> What this cortex is. Read before any operation. Where this file and the `cortex` skill differ on a name or a place, this file wins.

## 1. What this cortex is for
[The purpose of the cortex, in the owner's words, and the research questions it has to serve, as a list. They are the test for what is worth writing: a claim or a page earns its place when it changes what a reader with these questions understands or decides. What is in scope, and what is not. Ask the owner; do not infer this from the first sources.]

## 2. Layout
| Layer | Where | Notes |
|---|---|---|
| Sources | `../sources/`: `raw/` originals, `text/` the text read (written by `cortex.py store`), `<source-id>.md` notes | Never edited |
| Claims | `claims/` | One per file |
| Synthesis | `pages/` (concept, method, comparison), `questions/` (gaps, and disagreements between claims) | Cite claims |
| Map | `index.md` | One line per page and question |

## 3. Anchors
| Anchor | Accepted | What it earns here |
|---|---|---|
| `quote` | Yes | The source says it. A page resting only on quotes says so. |
| `experiment` | [Yes / No] | |
| `stated` | [Yes / No] | |

A claim moves from `provisional` to `confirmed` when: [a second independent source supports it | it was used and held | ...].

## 4. Checking
`cortex.py check` passes before every commit. Blind verification of new claims (`/cortex verify`): [always | for claims a page will cite | never].

## 5. Moments
Fusion happens at the end of every `add`. A review runs [every ~20 claims | before a decision that leans on the cortex].
```

## Claim: `claims/<the-claim-shortened>.md`

```md
---
type: claim
status: provisional          # provisional | confirmed | withdrawn
verified: unchecked          # pass | partial | fail | unchecked
created: YYYY-MM-DD
description: <search words: the terms someone looking for this would type>
---
# <The claim, as one sentence that can be true or false, with the conditions that belong in it.>

## Evidence
- quote::[[sources/<source-id>]] — <section, page or timestamp>
  > <verbatim words from the stored text in sources/text/. Use [...] for an omission.>
- experiment::`<experiment name>` round <n> @ `<commit>` — <what was measured, and with what>
- stated::<who>, YYYY-MM-DD — <in what context>

## Conditions
<What this was true under: model, data, metric and its version, population, date. "None stated in the source" is an answer.>

## Relations
- supports::[[claims/<other>]] — <why, and whether the evidence is independent>
- contradicts::[[claims/<other>]] — <what exactly disagrees>
- refines::[[claims/<other>]] — <narrower conditions, or a more exact statement>
```

One anchor kind per claim is the normal case; keep only the lines that apply. `verified` stays `unchecked` until a verifier other than the writer gives a verdict. At verification a `partial` is narrowed in place and verified again, and a `fail` is deleted. A claim that has passed is not rewritten. When it stops holding, set `status: withdrawn` and add one line to Relations; `check` requires it:

```md
- withdrawn::<why, and after what: an experiment and round, a source, a review>
```

When a newer claim says the same thing more exactly, the newer claim replaces it: the old file is deleted, and the pages and relations that cited it are pointed at the newer one in the same change.

## Source note: `sources/<source-id>.md`

The note is what `quote::[[sources/<source-id>]]` points at. It describes the source; the source's words are in `sources/text/<source-id>.md` (and `<source-id>--<part>.md`), written by `cortex.py store`, and those files are the only place `check` looks for quoted words.

```md
---
type: source
kind: paper | article | docs | transcript | dataset | code | conversation | other
origin: "<authors or organization>"
published: YYYY-MM-DD | unknown
captured: YYYY-MM-DD
location: "<URL, or sources/raw/<file>>"
read: full | partial (<which parts>) | abstract only | not obtained
route: file | tool file | conversation, compared with a second fetch | none
reliability: primary | secondary | informal | unknown
---
# <Title>

**What it is and what it can establish:** <two or three sentences. What it measures or argues, and what it cannot tell us.>

**Limits:** <single preprint, one dataset, no code, vendor-written, ...>

## Text
<"Stored in `sources/text/<source-id>.md`": the whole text, or the passages claims quote with the sentences that carry their conditions. Or, with `read: not obtained`: each route tried, when, and what stopped it. A lead has no claims until a later `add` stores its text.>
```

## Page: `pages/<idea>.md`

```md
---
type: concept               # or the type names the profile uses: method, comparison, finding, ...
status: developing          # stub | developing | stable | contested
updated: YYYY-MM-DD
aliases: [<other names for the same idea>]
---
# <The idea>

## In short
<What a reader should take away, in a few sentences. Every load-bearing sentence ends with its claim: ([[claims/<claim>]]).>

## How it works / what distinguishes it
<The explanation: mechanisms, distinctions, conditions. Cite claims. Mark reasoning beyond them as `Inference:` or `Hypothesis:`.>

## Where it stops holding
<Conditions under which the claims were made, known failures, what must not be concluded.>

## Open
- question::[[questions/<question>]] — <one line>

## Related
- contrasts_with::[[pages/<other>]] — <both address ..., and differ in ...>
```

Adapt the middle headings to the type. A comparison uses the dimensions compared; a method uses preconditions, procedure and failure modes.

Relation names in common use: `is_a`, `part_of`, `requires`, `enables`, `causes`, `measures`, `generalizes`, `contrasts_with`, `competes_with`, `explains`, `applies_to`.

## Question: `questions/<the-question>.md`

One form for both kinds of open point: something the cortex should know and does not, and a disagreement between its claims, written as the question in dispute. The research questions the cortex serves are not written here; they are in `profile.md` §1.

```md
---
type: question
status: open                # open | narrowed | answered
created: YYYY-MM-DD
asked_by: <the user | a page | an add | a review>
description: <search words>
---
# <The question. For a disagreement: the point in dispute, as a question.>

<Two or three sentences: what is asked. For a disagreement: what each side reports.>

## What we have
- bears_on::[[claims/<claim>]] — <what it says about the question, and under which conditions; for a disagreement, which side it is on>

## What might explain the disagreement
<Only when claims disagree: the differences in conditions between the sides: model, scale, metric, data, date.>

## What would answer it
<The source or the measurement that would decide. This is a lead for `investigate`, or for an experiment.>

## Searched
<What was looked for and where, with dates, so the next search starts further on.>
```

When it is answered, set `status: answered`, say by which claims, and keep the file.

## `index.md`

```md
# Cortex index

> One line per page and question: what it helps answer. Updated in the same commit as the change. Claims are not listed here; find them with `cortex.py claims`.

## Pages
- [[pages/<idea>]]: <the question it helps answer>

## Open questions
- [[questions/<question>]]: <one line>
```
