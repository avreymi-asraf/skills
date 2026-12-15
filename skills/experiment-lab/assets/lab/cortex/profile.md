# Cortex Profile (`profile.md`)

> What this cortex is: the lab's knowledge base of its field. Read it before writing anything under `cortex/`. The operations (`add`, `verify`, `ask`, `investigate`, `consolidate`) and the forms of an extract, a claim and a page are in the `cortex` skill. Where this file and the skill differ on a name or a place, this file wins.

## 1. What the Cortex Is For

**Knowing the field of the research as widely as the lab can, so that the research advances.** The cortex is the most comprehensive collection the lab can build of what is known about its field (`purpose.md` §1 names the field). It is a general knowledge base. It is not the record of the lab's experiments.

What it gathers, from any source:

- methods and how they work; results others report, with the conditions they were obtained under;
- data: which datasets exist, what is in them, their limits, licenses and known flaws;
- tools, libraries, benchmarks and evaluation practice;
- background that the field takes for granted, and neighbouring fields a good idea may come from;
- disagreements between sources, and questions nobody has answered;
- and what the lab's own experiments showed.

The last item is one among the others. Most of the cortex comes from outside the lab, and that is how it should be: almost everything known about a field was found by someone else. A claim from an experiment of ours is not more important than a claim from a paper. The basis of a claim says where it comes from and how strong that is (§3), never how much it matters.

**The reader** comes with any question about the field: looking for a direction, planning an experiment, stuck in a round, or simply needing to understand a topic. They may never have seen an experiment of this lab.

**The cortex is not the journal.** `JOURNAL.md` is the path of the research: which directions the lab took, from which earlier work, what each concluded, what is best now and what is next. It grows like a tree, in the direction of the research, and holds only what the lab did and decided. The cortex has no direction. It is organised by topic and it grows wherever the field has something to know.

**What is worth writing**, by where it comes from:

- **From outside:** anything about the field that could inform the research, now or later. No gap, Spark or experiment has to ask for it first. Store the source, then write the claims that carry what it establishes (not one per sentence). When in doubt, add it: a source that is stored and noted can be found again; one that was only read is lost.
- **From an experiment:** what holds beyond that experiment. The test is the loop's: **would someone working on a different idea do their work differently if they knew this?** (`experiment-lab-loop` → What-to-tell-the-lab.) Most of what a round teaches is about that try's own code and settings, and stays in the try's log.

## 2. Layout

The cortex is the `cortex/` folder. Where the `cortex` skill says *page*, read a topic page here; where it says *question*, read a gap: a row of `gap_map.md`.

| Layer | Where | Holds |
|---|---|---|
| Sources | `cortex/sources/extract/<source-id>.md` | One extract per outside source, of any kind: paper, article, documentation, dataset description, code, talk, discussion, something the user said. Our notes on it, then the text that was actually read, put there by `cortex.py store` as it was fetched. The original stays where it was published (the header's `location`); a file that exists nowhere else goes to `cortex/sources/raw/`. A source whose text could not be obtained is an extract with `read: not obtained`: a lead, with no claims. |
| | `experiments/<repo short name>/<experiment name>/lab-steps.md` | The lab's own experiments, as one more kind of source. A lab step record is the record of what a try showed; a claim from an experiment names it, with the try and the commit. |
| Claims | `cortex/claims/<category>.md` | The claims, kept together by category, which is an area of `index.md`. One block per claim: its sentence, its status, its basis, its conditions. |
| Synthesis | `cortex/topics/<topic>.md` | A **topic page**: what is known about one topic of the field, fused from every source that bears on it. Its `kind` says what sort of topic it is (concept, method, result, dataset, tool, comparison, background). |
| | `cortex/gap_map.md` | What the cortex wants to know and does not, one row each |
| Map | `cortex/index.md` | The map of the field: its areas, and under each the topic pages. An area with nothing under it shows where the cortex is thin. Kept by hand, in the same commit as the page. |
| | `cortex/log.md` | One line per operation on the cortex, and per experiment opened, evaluated or closed |
| Beside the knowledge | `cortex/purpose.md`, `cortex/systems/<repo>.md` | What the lab is for; and one system page per experiment repo (where its Experiment Language is, its data and its limits, resting on the code). They live here so that everything a reader needs is in one place; they are about the lab, not about the field. |

Templates: `sources/extract/_TEMPLATE.md`, `claims/_TEMPLATE.md`, `topics/_TEMPLATE.md`, `systems/_TEMPLATE.md`.

## 3. Sources, and What Each Is Worth

| Kind of source | What a claim resting on it says, and how its basis is written |
|---|---|
| An outside source | **A source reports it.** The basis names the extract and the place in it. The Conditions are the source's own setting. |
| An experiment of the lab | **The lab saw it.** The basis names `[[experiments/<repo short name>/<experiment name>/lab-steps]]`, the lab step (try and commit), and what was measured. The Conditions name the model, the data and split, and the evaluation version. |
| A statement | **The user said it.** An extract of kind `statement`, with their words and the date. For facts about the data, the environment or the goal that nothing else records. |

A claim quotes its source when the exact wording or number matters; otherwise the place is enough.

**The kinds are not ranks.** Every claim is knowledge and is used the same way: it answers questions, fills a topic page, opens a gap or a Spark, shapes a plan. A result reported by a careful study on much data can deserve more trust than one round of ours; what decides is written in the claim's basis, in words, and in its conditions, and whether they match the reader's case. The kinds are kept apart only so that a reader can tell where a sentence comes from: a topic page says which kinds it rests on, and "the literature reports" and "we found" are different sentences here.

One place takes only what the lab did: the journal. A number on the Frontier and an entry on the Banlist are records of the lab's own path, so each rests on a claim whose basis is an experiment of the lab.

## 4. Status and Corrections

`status` says whether an agent other than its writer has checked a claim against its sources: `draft`, then `checked`; `withdrawn` when it did not hold. How strong a claim is, is not a status: it is written in the claim's basis, in words.

**A claim from an outside source:**

- Verified when it is added (§6).
- An experiment of ours never changes what a source reports. The experiment writes its own claim, under its own conditions, and the topic page says both. When the two cannot both hold under the same conditions, a gap: what held there, what held here, and the difference between them.

**A claim from an experiment:**

- Written in a lab step, as a `draft`, and its basis says that the experiment is still open: an interim conclusion.
- When the experiment closes, each of its claims is settled. One that did not hold becomes `withdrawn`, and its `withdrawn:` line names the experiment and the try and says why. One that held gets its basis rewritten to what the whole experiment showed. Then it is verified like any other (§6).

**Changing a claim** is as the skill says. A draft is corrected in place. A checked claim that is changed becomes a draft again, and the topic pages that link to it are re-read in the same commit (`cortex.py links`). A claim that did not hold is withdrawn and kept: what the lab once held, and why it stopped, is part of the knowledge. Two claims that say the same thing are joined into one.

When two claims cannot both hold and it is not yet clear which does: a gap, and both stay. A technical failure (crash, out-of-memory, missing credential) produces no claim at all.

## 5. How the Cortex Grows

Mostly by its own operations, at any time. The experiment loop adds to it at fixed moments.

| When | What happens in the cortex |
|---|---|
| **Any time:** something about the field was read, found, or handed over by the user | `add`: store the source, draw its claims, and change the topic pages they touch. No gap or experiment has to ask for it. Gathering knowledge about the field is work of the lab in its own right, and a lab session with nothing else to do does this. |
| Claims sit in no topic page (`cortex.py check` counts them), or a page no longer says what its claims say | `consolidate`: place the claims, write or rewrite the topic page, and put it under its area in `index.md`. |
| An area of the field in `index.md` is empty or thin | Read into it (`add`), or write the gap. |
| A question the cortex cannot answer, or two claims that cannot both hold | A row in `gap_map.md`; `investigate` starts from the row and ends by updating it. |
| Finding a direction for an experiment | `ask`: topic pages and the gap map; and the journal for the path so far. Read widely around the idea and `add` what was read. |
| A round of a try ends with something to tell the lab | The try writes a note to the lab in its log and nothing in the cortex. |
| A lab step on a try | For each `lesson` note: the claim (`draft`, resting on this lab step's record), worked into the topic page it changes; the gap it touches, or a new gap if it cannot hold together with a claim the cortex has. A `source` note is an `add`; a `correction` is settled as §4 says; a `question` is an `ask`, then an `investigate`. |
| An experiment closes | Its claims are settled as §4 says, and the pages that rested on a withdrawn one revised. If the idea ran cleanly, its final conclusion is written as a claim too. |
| From time to time, and before a wide request that will choose a direction | `consolidate`, with the additions in §7. |

## 6. Checking

From the lab root, before every commit that touches `cortex/`:

```bash
uv run .agents/skills/cortex/scripts/cortex.py check
uv run .agents/skills/cortex/scripts/cortex.py links claims/<category>#<claim-id>   # what rests on a claim
uv run .agents/skills/cortex/scripts/cortex.py claims --from <experiment name>  # the claims a closing experiment has to settle
```

Verification: every `draft` claim is checked against its sources by an agent that did not write it: `/cortex verify`, which says who starts it when the agent that wrote the claims cannot. `check` prints how many claims wait.

## 7. Consolidate, in This Lab

In addition to the skill's checklist.

**The knowledge base:**

- **Breadth.** Go through the areas in `index.md` against the field as `purpose.md` §1 names it. An area that is missing, empty, or holds only what the lab's own experiments showed is reported, with what to read. A cortex that knows only what the lab tried is the main failure this pass looks for.
- **Pages.** Claims that sit in no topic page; a page about one source instead of one topic. Whether each topic page follows from the claims it links is the skill's page check, done by a second agent before the pass is committed.
- **Basis.** No topic page presents as seen by the lab something that rests only on outside sources, or the other way round.
- **Gaps.** A gap listed as open that a source or an experiment has answered; a question that is on no list.
- **One experiment's detail.** Settings and debugging of a single experiment in a topic page. They belong in that try's log.

**Against the lab's own path.** Read `JOURNAL.md` and every `experiments/<repo short name>/<experiment name>/postmortem.md` and `results.json`, and run:

```bash
uv run scripts/lab.py sync-repos     # so system pages can be compared with the code
uv run scripts/lab.py check-drift    # system pages whose monitored code changed
```

- **Closed experiments.** No closed experiment (a row with a verdict in the journal's matrix) has a claim whose basis still calls it interim, and the pages its postmortem says it changed show it.
- **Frontier and Banlist.** Frontier numbers match the `metrics.json` of the lab step they name, and numbers that are compared were measured with the same `evaluation_version`. Every Banlist entry names the claim it rests on, and that claim rests on an experiment of the lab; none rests only on an outside source or on a technical failure. A Banlist entry whose "unless" condition has since changed; a Spark already done or made pointless.
- **System pages.** Read the diff `check-drift` points at and see what on the page is no longer so.

Experiment folders are evidence: do not edit them. To check a claim against its experiment, read the postmortem and the lab step records in its lab folder; the plan and the log are in `notes/<experiment name>/` on the try branch the claim names (`uv run scripts/lab.py mount --exp <id> --try <try name>`). Append one line to `cortex/log.md`: `## [YYYY-MM-DD HH:MM] consolidate | cortex — <what was reshaped, how many items reported>`.
