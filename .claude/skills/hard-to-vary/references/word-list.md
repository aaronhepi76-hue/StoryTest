# Word list

This file is a plain-English glossary of the testing terms used in this skill, so anyone can check what a word means without having to hunt through the other reference files.

## Where the ideas come from

- **The core idea:** "hard to vary" as the mark of a good explanation comes from David Deutsch, *The Beginning of Infinity* (2011), and his 2009 talk on explaining explanation. The seasons example in the main file is his, retold in fresh words.
- **How this skill uses it:** This skill turns that idea into concrete, everyday stress tests—**Remove**, **Swap**, **Flip**, **Poke**, **Reverse**, and **Two Routes**—that work on story choices, diagnoses, plans, arguments, rules, and written instructions without requiring any external theory document.

## Plain-English glossary

| Term in this skill | Plain-English meaning | Why it matters when testing |
|---|---|---|
| **hard to vary** | You cannot change a working part of an explanation and still have it do all of its jobs. | If swapping details changes nothing, those details were never held in place by the thing being explained. |
| **parts and match-up** | The pieces claimed to do the work, and how each piece corresponds to a real piece of the situation. | Checked by watching what moves when things change, not by how tidy the names sound. |
| **change list** | The set of changes to the situation that the explanation claims to cover. | An explanation that only matches one fixed outcome has not been tested; anything left off the list must be stated openly up front. |
| **frozen question** | What is being explained, over what range, and what exactly is being asked—held still while tests run. | Changing the question mid-test creates a new claim; record it as a new claim instead of quietly moving the goalposts. |
| **jobs** | The concrete things the explanation has to account for, each stated as a contrast (why this *and not that*). | Tag each job as **given** (the owner named it), **fixed** (a stated requirement), or **added** (you proposed it) so you never mistake your own additions for the owner's requirements. |
| **Remove** | Take a part out—alone, and then in pairs or groups—and check which job breaks. | Finds parts that do real work, parts that are idle, and groups that only work together. |
| **Swap** | Replace a part with a realistic near neighbour while keeping the question unchanged. | If the swap works just as well, the specific detail is loose; what the two versions share is often the part that is really held. |
| **Flip** | Hold the stated starting conditions fixed and ask whether the explanation could have covered the opposite outcome just as smoothly. | Catches flexible stories that explain anything after the fact. (For derived math/logic conclusions, drop or weaken a condition instead.) |
| **Poke** | Name one change that should move the outcome and a neighbouring change that should not, watching both the part and the outcome. | Separates real causes from mere labels or measurements that move when you only alter how a reading is taken. |
| **Reverse** | Test the direction actually claimed by intervening on the supposed cause and separately on the supposed effect. | Prevents reading a backward inference ("what can we tell from what we see?") as a forward cause ("what produces it?"). |
| **Two Routes** | Two parts that each cover the same job on their own, so removing either alone leaves the job intact while removing both breaks it. | Not a fault by itself; report both parts, and keep both only if each also serves a second job. |
| **critical group** | A group of parts that must be removed together to break a job, even though no single member looks required on its own. | Prevents accidentally cutting every member of a backup pair because each looked removable alone. |
| **pull (interference)** | Two parts that work against each other when strengthened, so the full set fails even though each part passed alone. | Designs and stories often break at the joints between good parts; name which gives way and where the line sits. |
| **catch-all and gauge** | A catch-all ("other", a fallback, a wild-card bin) can absorb any failure unless paired with a gauge—a concrete sign that shows when it is swallowing a real job. | No gauge, no catch-all: otherwise the catch-all hides loose reasoning. |
| **rivals and same at this level** | The strongest competing explanation, paired with a change that separates the two. | If no change on the list makes two rivals predict differently, report honestly that they are the same explanation at this grain—or ask a finer question as a new claim. |
| **origin vs. tested tightness** | Where a part came from—*drawn from past cases*, *worked out from how the thing works*, or *stated without backing*—kept strictly separate from whether tests hold it in place. | Origin never earns a pass: a carefully reasoned part can still turn out loose or idle once tested, and a pattern from past cases can turn out tightly held. |
| **conditional** | A part that holds only if a doubtful job (often one you added) or another unsettled part holds. | Name the exact job or part it depends on and what test would settle it. |
| **idle vs. loose vs. free** | **Idle** means removable (even in groups) with no loss; **loose** means a near neighbour works just as well; **free** means loose and harmless (such as an arbitrary name, convention, or taste choice). | Free choices do not need fixing—just call them free instead of dressing them up as necessary. |
| **scope (outside this test)** | Whether a part was tested here or explicitly kept fixed outside this test by the owner. | Exclusion is never evidence that a part does real work; mark it *left outside this test*. |
| **relies on** | Whether a part leans on another explanation that was not tested here. | Name the outside explanation and its best rival so borrowed support is never confused with a tested pass. |
| **surprise (adjusting settings vs. redesigning parts)** | Being caught out by a change the explanation was never prepared for. | Either adjust the settings of existing parts or redesign the underlying parts; if no setting adjustment fixes the failure, the fault is in the parts themselves. |
| **what this test is not** | Not a truth-meter, not a probability score, not a measure of elegance, and not a ruling on pure taste. | Passing means a choice is tightly held by its jobs, not that it is true; pure taste stays outside the test unless a choice is claimed to do a specific job. |

## Traps

- **Using jargon as a substitute for testing.** Calling a part "proven", "fundamental", or "worked out" never holds it in place—only Remove, Swap, Flip, and Poke do.
- **Mixing up the fields.** Never report where a part came from (its origin), what it leans on, or whether it was excluded from scope as if that were a test result.
- **Cutting both halves of Two Routes.** Always test removal in groups before declaring a part idle.
- **Adding up results into a score.** One critical missing job outweighs ten harmless confirmations; report job by job, never by totals.
