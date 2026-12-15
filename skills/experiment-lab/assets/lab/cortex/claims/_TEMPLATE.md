---
type: claim
status: draft                # draft | checked | withdrawn. `checked` only on the verdict of an agent that did not write the claim.
created: YYYY-MM-DD
description: <the words someone looking for this knowledge would search for>
---
# <One sentence that can be true or false, written for a reader who has seen neither the source nor the experiment.>

## Basis
<In words, how strong this is. For outside sources: which are first-hand and which repeat another. For an experiment: how many tries and runs, and "interim: the experiment is open" until it closes.>
<!-- Keep the lines that apply. A claim can rest on several sources; each names the place in it. -->
- [[sources/<source-id>]], <section or page> — <what it says there>
  > <a quote, when the exact wording or number matters. Use [...] for an omission.>
- [[experiments/<repo short name>/<experiment name>/lab-steps]], lab step `<try name>` @ `<commit>` — <what was measured and on what; the run files are in `notes/<experiment name>/runs/<nn>-<short-name>/` at that commit>

## Conditions
<The setting the claim holds under, and when. For an outside source: the source's own setting (model, data, scale, domain, year). For an experiment: experiment repo and try branch, model, data and split, metric and evaluation version (`evaluation_version` in the lab step record), what was held fixed. A reader uses this to decide whether the claim applies to their case.>
<!-- How a claim is changed: `cortex/profile.md` §4. When it turns out not to hold, set `status: withdrawn`, keep the file, and add at its end:

## Withdrawn
YYYY-MM-DD: <the source, or `<experiment name>` try `<try name>`> — <why it did not hold>
-->
