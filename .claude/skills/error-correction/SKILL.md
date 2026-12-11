---
name: error-correction
description: Process for finding, diagnosing, and removing errors in workflow rules, checks, craft guidance, or comparative notes before calling any work finished. Use this whenever a check fails, a kept case in kept-cases/ reveals a regression, the writer or owner objects, or you catch a slip in a rule, rival, term, or comparison; and before writing or changing a skill's rule, rival, or verification script. Not for diagnosing a story directly (the craft skills do that) or judging a single explanation in isolation (hard-to-vary does that); this skill runs the six-step error-correction loop on the workflow's own rules, checks, and notes.
---

# Error correction

Anything in the workflow can be wrong: a skill's rule, a verification script, a working note, a summary for a writer, or this skill itself. Error correction is how the work stays reliable anyway. Errors are actively looked for, each real defect is traced to where it slipped through, and each repair leaves a practical guard so the same class of mistake does not recur.

**Error correction is the process. Hard to vary is the test at each judgement.** Whenever the loop evaluates a claim—whether a criticism holds up, where a fault actually sits, why a change fixes it without breaking neighbours, or whether a new rule earns its keep—use the `hard-to-vary` stress tests (`Remove`, `Swap`, `Flip`, `Two Routes`) rather than guesswork or numeric scores.

## The idea in one example

When comparing two drafts whose writing order is unknown (as guarded by `kept-cases/11-two-versions-which-is-better.md`), an early comparative table was headed "Version B cuts set-ups whose payoffs it keeps"—wording that quietly assumes Version B was written second.

1. **Freeze.** Pin the exact passage and context before changing anything: the comparison table heading and body sentences, alongside the brief's statement that draft order is unknown.
2. **Criticise and test.** *Defect:* the table's verbs ("cuts", "drops", "restores") assume B came after A even though chronology is unknown. *Grounds:* the flip test—if B had been written first, the identical textual difference would read "A adds set-ups for payoffs B left unplanted", reversing the diagnosis. *Verdict:* the criticism holds up.
3. **Locate.** Why did it slip through? Stress-testing had been applied to the drafts, never to the evaluator's own comparative wording, and only the three most obvious phrases were noticed at first while five subtler order-assuming verbs ("replaces", "later", "no longer") remained in the prose.
4. **Plan.** *To fix:* order-assuming language whenever draft chronology is unknown, and untested comparative claims reaching the reader. *To keep working:* all four frozen owner theories in `sources/`, every craft skill's diagnostic checks, and all benchmark cases in `kept-cases/`.
5. **Change and verify.** Replace order-assuming verbs with neutral side-by-side descriptions ("A includes X while B omits X; if the aim is suspense, A's setup supports the payoff, whereas if the aim is shock, B's omission keeps the turn sudden"), search the entire document sentence by sentence for remaining chronology assumptions, and verify that existing checks still pass.
6. **Guard.** Keep `kept-cases/11-two-versions-which-is-better.md` as a standing benchmark and check every two-draft comparison sentence by sentence for ungrounded order assumptions before handing recommendations to the human reader.

## Where to look, and when

| You are... | Open | To get |
|---|---|---|
| dealing with anything that may be wrong, or about to call something fixed or done | "The loop" below | the six steps, and where the test is used |
| unsure how much verification a change needs | "How much to do" below | which checks each kind of change runs |
| writing or changing a rule, a rival or a worked example in a skill, or adding a module | `references/writing-rules-and-rivals.md` | the rule card and the rival form |
| checking whether a passage uses an owner term in its right sense | `references/owner-terms.md` | the terms that drift easily, each with the theory's words and a telling test |
| verifying that the owner's frozen narrative theories are untouched | `scripts/check_frozen_files.py` and `frozen-files.txt` | SHA-256 fingerprint verification for all four theories in `sources/` |
| verifying exact owner-theory quotations in the term sheet | `scripts/check_owner_quotes.py` | word-for-word and length checks against `sources/` |
| verifying skill maps, pointers and shared passages | the add-source skill's `scripts/check_maps.py` | missing map rows or diagram nodes, broken file/section pointers, shared-passage drift |

```mermaid
flowchart TD
  S["A sign that something may be wrong"] --> F["1 freeze the sign and the target"]
  F --> C["2 criticise and test: does it hold up?"]
  C -->|does not hold up| X["record why in working notes"]
  C -->|depends on an unsettled aim| Q["present options clearly or ask the writer"]
  C -->|holds up| L["3 locate: where it got through"]
  L --> P["4 plan: what to fix, what to keep working"]
  P --> CH["5 change and verify: fixed, still working, trade-offs"]
  CH -->|not fixed, or something broke| L
  CH --> G["6 guard with a check or kept case"]
  CH -.->|a rule, rival or example| WR["writing-rules-and-rivals.md"]
  WR -.-> OT["owner-terms.md"]
  G -.-> CF["check_frozen_files.py & check_owner_quotes.py"]
```

**Keeping the map true.** When a reference module under `references/` is added, split, or removed, update the table and the diagram in the same edit and run the add-source skill's `scripts/check_maps.py`.

**What belongs in this skill.** One test for any addition: does it help find, remove, or prevent errors in the workflow's own rules, checks, and notes? How to stress-test an explanation belongs in `hard-to-vary`; how to diagnose a story belongs in the craft skills.

## Working terms

- **Error.** Something in a rule, check, note, or deliverable that fails its job: a rule that contradicts an owner theory in `sources/`, a check that passes a planted fault, a record that misstates what ran, or advice that misleads a writer.
- **Sign.** Anything suggesting an error: a failing script, a benchmark mismatch, a stalled step, a writer's pushback, or your own doubt on a cold reread. A sign is a starting clue, not yet a tested criticism.
- **Criticism.** A sign worked into four clear parts:
  - **target**: the exact file, lines, or claim as it stands;
  - **defect**: what specifically goes wrong;
  - **grounds**: an owner-theory passage in `sources/`, a concrete case, or actual command output;
  - **connection**: how those grounds show the defect in the target.
- **Holds up.** Whether the criticism's core point survives stress-testing:
  - If removing or flipping the point breaks the explanation on real cases, the criticism **holds up**.
  - If the verdict depends on a creative goal or missing fact nobody supplied (such as which of two drafts came first), state both sides clearly rather than guessing one silently.
  - If the complaint is a stock phrase that would fit almost any file or story equally well, it **does not hold up**.
- **The thing, the setup, the inputs.** Whenever a test or run fails, those three pieces cannot all be right:
  - *the thing*: the rule, script, or draft passage under test;
  - *the setup*: the prompt, template, or check procedure around it;
  - *the inputs*: the test case or reading fed into it.
  Treat all three as live suspects before editing.
- **Evidence.** Concrete proof of what ran and what happened: the exact command, its output, and the file or line inspected—never a summary written without running the check.
- **Kept case.** One of the short story craft benchmarks in `kept-cases/` (documented in `kept-cases/README.md`), defining what a sound response must and must not do so changes to skills or workflow steps never break established craft judgment.

## The stance

- **Look for errors; do not wait for them.** Clean-room rereads, counterfactual swaps, and deterministic scripts catch mistakes that feel invisible while drafting.
- **Use a fresh lens rather than trusting momentum.** Re-read outputs stripped of internal notes, test rival explanations fairly, and run deterministic checks (`scripts/check_frozen_files.py`, `scripts/check_owner_quotes.py`, and the add-source skill's `scripts/check_maps.py`) rather than assuming an edit landed cleanly.
- **Fix the stage or rule, not just the single symptom.** When an error slipped past an unclear instruction or missing check, strengthen that instruction or check as well as fixing the immediate file.
- **Respect the writer's and owner's aims.** Never silently overrule an explicit constraint, and never alter a frozen file in `sources/`. When two goals pull against each other, explain the trade-off plainly and show what each choice gives up.
- **A failing check is a clue, never an obstacle to bypass.** Fix the underlying problem—or, if the check itself is flawed, fix the check openly and test it against a planted fault so you know it still catches real failures.

## The loop

**1. Freeze the sign and the target.** Write down the exact symptom or objection and pin the exact file and lines as they stand before making any edit.

**2. Criticise and test.** State the target, defect, grounds, and connection. Stress-test your own diagnosis before acting:
- *Flip:* Would the opposite complaint sound just as plausible?
- *Swap:* Would this same note fit almost any file or story? If so, it is a stock note rather than a real diagnosis.
- *Rival:* Could the check itself, the test setup, or a misreading of the theory in `sources/` explain the symptom instead?

If a rule, rival, or worked example in a skill is at issue, apply the rule card or rival form in `references/writing-rules-and-rivals.md` and check term boundaries against `references/owner-terms.md`.

**3. Locate where it got through.** Check whether the fault sits in the rule/file itself, in the workflow instruction or template that produced it, or in how the input was read. Search the rest of the repository for every other place carrying the same pattern—do not stop at the first instance you noticed.

**4. Plan before editing.** Write down clearly:
- **What to fix:** the specific defect and the command or case that exposes it.
- **What to keep working:** the frozen theories in `sources/`, existing verification scripts, shared skill passages, and the relevant benchmarks in `kept-cases/`.
- **Open choices:** any trade-off or unsettled preference that should be surfaced as clear options rather than quietly assumed.

**5. Change and verify.** Put shared rules in one home and point to them rather than duplicating text that can drift. For prose draft revisions, apply surgical verified edits with `stages/09-revision/scripts/apply_exact_edits.py` rather than retyping untouched sections. Then verify:
- **Fixed:** re-run the command or case that exposed the failure, plus a neighbouring case where a superficial patch would fail.
- **Still working:** run the relevant integrity checks (`scripts/check_frozen_files.py`, `scripts/check_owner_quotes.py`, the add-source skill's `scripts/check_maps.py`, and the add-source skill's `scripts/overlap_check.py --check-allowed-list sources/README.md`) and verify innocent neighbouring cases still hold.
- **Trade-offs:** state plainly what the change gave up or altered so a human reader can judge the choice openly.

If the problem is not fixed or something else broke, return to step 3.

**6. Guard.** Leave behind the lightest-weight guard that prevents recurrence:
- a unit or planted-fault test on a script (verifying it fails when the fault is present and passes when clean);
- a benchmark case in `kept-cases/`; or
- a clear check in the relevant skill or `CLAUDE.md`.

**Before presenting any claim or comparison to a human reader:**
- Every "checked", "verified", or "passes" claim rests on a command or inspection you actually ran.
- "Not found" names where you searched.
- When an aim is open or two creative directions are genuinely viable, present distinct options with clear *why this and why not the alternative* reasoning and trade-offs.
- When draft order is unknown, check every comparative sentence one by one so no verb silently assumes which version came first.

## How much to do

Match verification depth to what the change touches and the cost of being wrong:

| Kind of change | Verification to run |
|---|---|
| **Formatting, typo, or map/link cleanup** (no meaning change) | Verify every touched file path and map row with the add-source skill's `scripts/check_maps.py`, and confirm `scripts/check_frozen_files.py` exits `0`. |
| **Clarifying or updating a passage in a skill** | Run step 2's stress test, search all skills for parallel or shared passages, check owner-theory terms against `references/owner-terms.md` and `scripts/check_owner_quotes.py`, run the add-source skill's `scripts/check_maps.py`, and test against the relevant `kept-cases/` benchmarks. |
| **Adding or changing a rule, rival, or worked example** | Apply the full rule card or rival form in `references/writing-rules-and-rivals.md`, walk the owner theories' own examples through the rule, and verify maps and quotes. |
| **Changing a verification script or hook** | Run existing unit tests plus at least one planted-fault check (in an isolated temporary directory, never mutating `sources/`) proving the script exits non-zero on a real fault and `0` when clean. |

## Where the guards run

| Guard | What it protects | Script / File |
|---|---|---|
| Pre-edit frozen-file hook | Refuses tool edits to any frozen owner theory listed in `frozen-files.txt` before the edit happens | `.claude/hooks/protect_frozen_files.py` |
| Frozen-file SHA-256 check | Verifies all four owner theories in `sources/` match their exact recorded SHA-256 fingerprints and no unlisted file sits in `sources/` | `scripts/check_frozen_files.py` and `frozen-files.txt` |
| Owner-theory quote check | Verifies every quotation in `references/owner-terms.md` matches its named theory in `sources/` word for word (15 words max) | `scripts/check_owner_quotes.py` |
| Skill map and pointer check | Verifies every skill's `Where to look, and when` table, diagram, backticked file/section pointers, description length, and shared passages | the add-source skill's `scripts/check_maps.py` |
| Allowed-titles register check | Verifies the overlap allowlist matches whole author names and titles registered in `sources/README.md` | the add-source skill's `scripts/overlap_check.py` |
| Exact-edit prose applicator | Applies surgical `find`/`replace` draft edits without overwriting prior versions and verifies untouched sections, sacred lines, and story-only word counts | `stages/09-revision/scripts/apply_exact_edits.py` |

## Traps

- **Acting on a vague hunch before pinning the defect.** "Feels heavy" is a sign, not yet a diagnosis; pin what breaks on the page before editing.
- **Fixing one instance while leaving the pattern intact.** Search the whole file or skill set for every sibling occurrence, not just the first three you spotted.
- **Changing a shared passage in only one skill.** Update every carrier together so skills never contradict one another.
- **Confirming a fix only on the case that prompted it.** Test a neighbouring innocent case (such as `kept-cases/10-sound-scene-nothing-wrong.md` when tightening diagnostic rules) so the fix does not over-correct.
- **Guessing missing facts silently.** When draft chronology is unknown, never smuggle an assumed order into verbs like "cut" or "restored"; when a major creative fork is open, show the options and trade-offs plainly.
- **Weakening a check or benchmark to force a pass.** Fix the defect the check caught, or test any genuine check update against a planted fault so real protection is never lost.
