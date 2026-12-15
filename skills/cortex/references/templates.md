# Cortex templates

Read this when starting a cortex or writing a node of a kind for the first time. The forms are defaults: a cortex's `profile.md` may rename folders and page types, and then its names are the ones to use.

Files are lowercase kebab-case. A claim's filename is its sentence, shortened. Dates are `YYYY-MM-DD`. Files whose name starts with `_` are templates and are skipped by `cortex.py`. A link is `[[folder/name]]`, and `[[sources/<source-id>]]` leads to that source's extract.

## `profile.md`

Fill the first section in the owner's words: ask them. A guess there steers every later write.

```md
# Cortex profile

> What this cortex is. Read before any operation. Where this file and the `cortex` skill differ on a name or a place, this file wins.

## 1. What this cortex is for
[The purpose, in the owner's words, and the research questions it has to serve, as a list. They are the test for what is worth writing: a claim or a page earns its place when it changes what a reader with these questions understands or decides. What is in scope, and what is not.]

## 2. Sources
| Kind | What it is worth here |
|---|---|
| [paper, article, ruling, transcript, ...] | [It reports. A claim that rests only on these says what is reported.] |
| [experiment] | [We observed it. The text of its extract is the experiment's record.] |
| [statement] | [The user, or a named person, told us.] |

Quotes: [a claim quotes its source only when the wording matters | every claim quotes its source, because here the wording is the substance].
Where they live: `../sources/raw/`, `../sources/extract/<source-id>.md`. [A source that changes is stored per version: say how versions are named.]

## 3. Claims
New here means: [what a reader of this cortex does not already know; what would be trivial].
Every claim carries: [a date | model, dataset and metric | who said it and in what role | ...].

## 4. Pages
Page types: [concept, method, comparison | person, institution, affair, event | component, finding | ...].
Areas of the index: [the few headings the subject divides into].

## 5. Moments
`verify`: [at the end of every `add` | before a page rests on a draft].
`consolidate`: [when about 20 claims sit in no page | weekly | before a decision that leans on the cortex].
```

## Extract: `sources/extract/<source-id>.md`

One per source. `cortex.py store` creates it with an empty header and puts the text under `## Text`; the header and the Notes are written by the agent. Everything above `## Text` is ours and may be corrected; everything below it is the source's, and is only ever added to.

```md
---
type: source
kind: paper | article | document | transcript | dataset | code | experiment | statement | media | other
origin: "<authors, organization, or who said it>"
published: YYYY-MM-DD | unknown
captured: YYYY-MM-DD
location: "<URL, or sources/raw/<file>, or <repo>@<commit>>"
version: <for a source that changes: the commit, edition or date this extract is of>
read: full | partial (<which parts>) | not obtained
route: file | tool file | conversation, compared with a second fetch | written here | none
---
# <Title>

## Notes
**What it is and what it can establish:** <two or three sentences. What it measures, argues or records, and what it cannot tell us.>

**Where it got its information:** <first-hand: its own measurement, document or testimony | repeats [[sources/<other>]] or an outside report, named | mixed: which parts are which>

**Limits:** <single preprint, one dataset, vendor-written, an interested party, a description of a video made by an agent, ...>

**Left out:** <what the text below does not hold, and what in it was not drawn into claims.>

## Text
<The source's content as it was delivered, with [...] between passages that are not adjacent. For an experiment: its record. For a statement: the words and the date. With `read: not obtained` there is no Text: write under Notes each route tried, when, and what stopped it.>
```

## Claim: `claims/<the-claim-shortened>.md`

```md
---
type: claim
status: draft                # draft | checked | withdrawn
created: YYYY-MM-DD
description: <search words: the terms someone looking for this would type>
---
# <The claim: one sentence that can be true or false. Where the thing changes over time, the date is in the sentence.>

## Basis
<In words, how strong this is: which sources are first-hand, which repeat another, what kind each is, how far apart they stand. Rewritten whenever a source is added.>
- [[sources/<source-id>]], <section, page, minute or record> — <what it says there>
  > <a quote, when the wording matters or the profile requires one. Use [...] for an omission.>
- [[sources/<another>]], <place> — <what it says there>

## Conditions
<What this was true under: model, data, metric, population, and when. "None stated in the source" is an answer.>
```

`status` is set to `checked` only on the verdict of an agent that did not write the claim. Any later change to the sentence, the conditions or the basis sets it back to `draft`.

When a claim turns out not to hold, set `status: withdrawn`, keep the file, and add at its end:

```md
## Withdrawn
YYYY-MM-DD: <why it did not hold, and after what: a source, an experiment, a verification.>
```

## Page: `pages/<idea>.md`

A page's form is free. This skeleton is a start, and its middle is whatever the idea needs: for a comparison, the dimensions compared; for a person or an institution, roles and dated events; for a method, preconditions, procedure and failure modes.

```md
---
type: concept               # a page type the profile names
status: developing          # stub | developing | stable
updated: YYYY-MM-DD
aliases: [<other names for the same idea>]
---
# <The idea>

## In short
<What a reader should take away, in a few sentences, with the claims behind it: ([[claims/<claim>]]). Say what it rests on: "two papers report", "we saw", "the minutes record".>

## <The explanation>
<What is known, on what, where sources differ and why, what follows. Reasoning that goes beyond the claims is worded as reasoning.>

## Where it stops holding
<The conditions and dates the claims were made under, known failures, what must not be concluded.>

## Open
- [[questions/<question>]] — <one line>

## Related
- [[pages/<other>]] — <how the two bear on each other>
```

## Question: `questions/<the-question>.md`

```md
---
type: question
status: open                # open | narrowed | answered
created: YYYY-MM-DD
asked_by: <the user | an add | an ask | a consolidate>
description: <search words>
---
# <The question.>

<Two or three sentences: what is asked, and why this cortex wants to know. Where two claims cannot both hold: what each says, and what differs between their conditions.>

## What we have
- [[claims/<claim>]] — <what it says about the question, and under which conditions>

## What would answer it
<The source or the measurement that would decide. A lead for `investigate`, or for an experiment.>

## Searched
<What was looked for and where, with dates, so the next search starts further on.>
```

When it is answered, set `status: answered`, say by which claims, fold the answer into its page, and keep the file.

## `index.md`

```md
# Cortex index

> The map: one line per page and open question, under the area it belongs to. Updated in the same commit as the change. Claims are not listed here; reach them through the pages, or with `cortex.py claims`.

## <Area>
- [[pages/<idea>]]: <what it helps answer>

## Open questions
- [[questions/<question>]]: <one line>
```

When an area's list grows too long to read, it moves to a page of its own, `index/<area>.md`, with `type: index` in its header and the same form, and `index.md` keeps one line that links to it.
