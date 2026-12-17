# Stage 08: Critique

**Its one job:** evaluate an active blueprint, proposal set, draft, or two-draft pair through **four sequential clean-room reading lenses** on a marker-free copy, distinguish genuine on-the-page faults from sound scenes, trace every confirmed issue to its root cause, and log the round in `projects/<slug>/critiques/` and `projects/<slug>/NOTES.md`.

Shared stage conventions live in [stages/how-stages-work.md](../how-stages-work.md), the autonomous single-agent loop in [WORKFLOW.md](../../WORKFLOW.md), and plain-English standards in [stages/plain-language-guide.md](../plain-language-guide.md). Stage 08 runs across **2–3 rounds** paired with [Stage 09: Revision](../09-revision/CONTEXT.md) in `new-story`, `revise-draft`, `craft-diagnosis`, and `compare-drafts`.

## Inputs

| Source Role | File | Which part | For |
|---|---|---|---|
| Project state | `projects/<slug>/STATE.md` | all | active mode (`new-story`, `revise-draft`, `craft-diagnosis`, `compare-drafts`), `Run Mode`, `Spoiler Free`, `Chronology Known`, `Iteration Round`, active artifact versions |
| Writer request | `projects/<slug>/request.md` (plus raw quoted words from item 1 of any `projects/<slug>/revisions/feedback-<k>.md`) | untouched writer words only (**used in Lens 1 Goal Check; withheld during Lens 2 Cold First-Time Reader**) | checking the work directly against what the writer asked, without workshop excuses |
| Project notes | `projects/<slug>/NOTES.md` | pinned constraints, working assumptions, design-space axes, and prior `### Round <k>` entries (**withheld during Lens 2 Cold First-Time Reader**) | tracking constraints and convergence across rounds |
| Target artifact | Latest `vN` file(s) in `projects/<slug>/artifacts/` (or `version-a-v1.md` and `version-b-v1.md` in `compare-drafts`), converted first via `workflow_tool.py clean-view` into `projects/<slug>/critiques/clean-round-<k>.md` | marker-free reader copy for Lenses 1–2; working artifact for Lens 3 root-cause tracing | evaluating strictly what lands on the page |
| Voice & baseline | `projects/<slug>/artifacts/draft-v1.md` and `projects/<slug>/artifacts/brief-vN.md` (`revise-draft` mode; **used in Lens 3, withheld during Lens 2**) | voice and preservation record, sacred lines, and original draft | catching voice drift, seams, and accidental cuts |
| Human-facing package | `projects/<slug>/PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and any `projects/<slug>/deliverables/*.md` (**used in Lens 4**) | all | auditing everyday plain English, causal clarity, and contrastive why-not reasoning |
| Prior revisions | `projects/<slug>/revisions/round-<k>-log.md` and diff receipts (Round 2+; **withheld during Lens 2**) | what the last round changed | verifying whether substantial new prose introduced fresh contradictions |
| Writer defaults | [_config/writer.md](../../_config/writer.md) | items 6, 8, 9, 10, 11, and 14 | standing craft rules (Cases 10 and 11), run mode, 2–3 round depth and 4 clean-room lenses, multi-proposal rules, plain English, spoiler-free mode |
| Workflow & stage guides | [WORKFLOW.md](../../WORKFLOW.md), [stages/how-stages-work.md](../how-stages-work.md), and [stages/plain-language-guide.md](../plain-language-guide.md) | clean-room critique loop, kept-case protections, plain-language glossary | consistent single-agent execution and clear prose |
| Stage reference | [references/critique-rounds.md](references/critique-rounds.md) | all | four clean-room lenses, sound-scene protection (Case 10), order-neutral comparison (Case 11), grounded finding format, root-cause tracing, ending-backwards lens, and rival view |
| CLI tooling | [scripts/workflow_tool.py](../../scripts/workflow_tool.py), [scripts/screenplay_tool.py](../../scripts/screenplay_tool.py) | `status`, `clean-view`, `check-jargon`, `diff-edits`, and Fountain `check --strict` | deterministic clean-room stripping, jargon checks, and screenplay playability checks |
| Craft guides & theories | Relevant `.claude/skills/` guides ([plot](../../.claude/skills/plot/SKILL.md), [character](../../.claude/skills/character/SKILL.md), [story-world](../../.claude/skills/story-world/SKILL.md), [dialogue](../../.claude/skills/dialogue/SKILL.md), [genre](../../.claude/skills/genre/SKILL.md), [emotion-and-circumstance](../../.claude/skills/emotion-and-circumstance/SKILL.md), [screenplay](../../.claude/skills/screenplay/SKILL.md), [hard-to-vary](../../.claude/skills/hard-to-vary/SKILL.md), [error-correction](../../.claude/skills/error-correction/SKILL.md)), [kept-cases/README.md](../../kept-cases/README.md), and all six frozen theories in [sources/README.md](../../sources/README.md) | loaded as needed during Lens 3 | stress-testing load-bearing story and screenplay choices |

## Process

1. **Check state and mode boundaries.** Inspect `projects/<slug>/STATE.md` via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug> --json`. Confirm the active mode, round number (`1` through `max_rounds`, default `3`), target artifact version(s), `Spoiler Free`, and `Chronology Known`. If a required manuscript or source story is missing in `revise-draft`, `craft-diagnosis` (of an existing draft), `compare-drafts`, or `story-to-screenplay`, stop cleanly and ask for the text without inventing story prose. If the writer edited handed-over files between passes, run `workflow_tool.py diff-edits <slug>` first.
2. **Generate a marker-free clean-room copy (`clean-view`).** Before evaluating any working artifact, strip inline source-trace markers, Fountain notes/boneyard (`[[...]]`, `/* ... */`), HTML comments, and trailing `## Verify` sections so drafting rationalizations cannot bias the read:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
     projects/<slug>/artifacts/<target>.md \
     --output projects/<slug>/critiques/clean-round-<k>.md
   ```
   *(For `.fountain` drafts, run `clean-view` into `projects/<slug>/critiques/clean-round-<k>.fountain`; in `compare-drafts`, run `clean-view` on both `version-a-v1.md` and `version-b-v1.md` into `projects/<slug>/critiques/clean-round-<k>-a.md` and `projects/<slug>/critiques/clean-round-<k>-b.md`.)*
3. **Run the four sequential clean-room critique lenses** ([references/critique-rounds.md](references/critique-rounds.md), Section 2):
   - **Lens 1 — Goal Check (Excuse-Blind):** Compare the clean copy directly against verbatim `request.md` and `NOTES.md` hard constraints. Flag unmet requests, dropped constraints, or rationalized shortcuts without moving the goalposts.
   - **Lens 2 — Cold First-Time Reader (*Cold Reader*):** Set aside all planning sheets, revision logs, and workshop notes; read `clean-round-<k>.md` (or `clean-round-<k>.fountain`) straight through as a first-time audience. Note what grips, where attention dips, where emotional restraint vs. melodrama lands, where confusion creeps in, what promises open or close, and whether the scene is already a **sound scene** with nothing important wrong (Cases 10, 12, 13).
   - **Lens 3 — Craft & Counterfactual:** Stress-test load-bearing choices against all six frozen owner theories ([sources/README.md](../../sources/README.md)) and relevant `.claude/skills/`, running **Remove / Swap / Flip / Two Routes** counterfactual probes and the ending-backwards lens. Check emotional contrast, constrained agency under systemic/chronic circumstances, and (for `.fountain` scripts) run `scripts/screenplay_tool.py check <path> --strict --json` alongside `artifacts/adaptation-map-vN.md` to confirm zero inner-thought leaks or flattened open gaps (Case 14). In `revise-draft`, compare against `artifacts/draft-v1.md` and `artifacts/brief-vN.md` for voice drift, seams, and sacred lines. In `compare-drafts` when `Chronology Known: false`, apply the **Order-Neutral Two-Draft Comparison** protocol (Case 11).
   - **Lens 4 — Plain-Language & Contrastive-Why:** Audit `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and any reader-facing deliverables against [stages/plain-language-guide.md](../plain-language-guide.md), and run:
     ```bash
     PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-jargon projects/<slug> --json
     ```
     Verify every explanation follows the three-step causal bridge (*on the page -> in the reader's mind -> downstream payoff*) and states plainly *why this choice, why not the alternatives, and what trade-off remains*.
4. **Ground, stress-test, and trace every finding.** Follow [references/critique-rounds.md](references/critique-rounds.md) Sections 3–5: every raised fault quotes a specific line or sequence, explains what fails on the page (never ungrounded stock notes), passes the flip and swap self-checks, states its plain-English decision basis (*confirmed on the page*, *depends on writer aim*, or *depends on an unsettled fact*), and traces its root cause (this output, an earlier artifact, or a workshop rule).
5. **Save critique files and update project memory.** Write `projects/<slug>/critiques/round-<k>.md` (or per-lens files `round-<k>-goal-check.md`, `round-<k>-cold-reader.md`, `round-<k>-craft-counterfactual.md`, `round-<k>-plain-language.md`), append the complete `### Round <k>` block under `## Iteration & Critique Ledger` in `projects/<slug>/NOTES.md`, and update `projects/<slug>/STATE.md`.
6. **Advance automatically (`unaided`) or pause (`interactive` opt-in).** By default, proceed directly into [Stage 09: Revision](../09-revision/CONTEXT.md).

## Outputs

Inside `projects/<slug>/`:
- `critiques/clean-round-<k>.md` (marker-free reader copy produced by `workflow_tool.py clean-view`; `-a.md` and `-b.md` in `compare-drafts`).
- `critiques/round-<k>.md` (or per-lens files `round-<k>-goal-check.md`, `round-<k>-cold-reader.md`, `round-<k>-craft-counterfactual.md`, `round-<k>-plain-language.md`) holding all four sequential lenses and grounded findings.
- Updated `NOTES.md` (`## Iteration & Critique Ledger` -> `### Round <k>` covering all four lenses, concrete findings, and planned revision actions) and `STATE.md`.

## Verify

Record the following checks at the end of `projects/<slug>/critiques/round-<k>.md`:
- **Clean-room reader copy used:** `workflow_tool.py clean-view` ran before Lens 2 (*Cold First-Time Reader*), removing inline source-trace markers, HTML comments, and `## Verify` footers.
- **All four lenses completed in order:** Goal Check, Cold First-Time Reader, Craft & Counterfactual, and Plain-Language & Contrastive-Why are each recorded with substantive prose in `projects/<slug>/critiques/` and `projects/<slug>/NOTES.md` (`### Round <k>`).
- **Sound-scene and line-grounding protection (Case 10):** If a scene already works cleanly, the critique states plainly that it has no important fault (nothing important wrong) and quotes specific lines explaining why it works; every fault raised quotes a specific line and explains what fails on the page, with zero ungrounded stock notes.
- **Order-neutrality check (Case 11, `compare-drafts` when `Chronology Known: false`):** Critique states openly that draft chronology is unknown, credits early setups in both versions, names story aims under which each version wins, and uses zero order-assuming phrasing.
- **Root-cause tracing and voice preservation:** Every confirmed fault traces to this output, an earlier artifact, or a workshop rule; in `revise-draft`, voice and sacred lines were checked against `artifacts/draft-v1.md` and `artifacts/brief-vN.md`.
- **Honest scope:** Any lens check or comparison not run is stated plainly with the reason.

## Handoff & Opt-In Interactive Checkpoint

- **Unaided default (`Run Mode: unaided`):** advance directly to [Stage 09: Revision](../09-revision/CONTEXT.md) to settle findings, apply surgical exact edits, and update project deliverables (continuing across 2–3 rounds until the Final-Round Stopping Rule closes the loop).
- **Interactive opt-in (`Run Mode: interactive`):** only when `Run Mode: interactive` is set in `STATE.md`, pause after writing `critiques/round-<k>.md` and updating `NOTES.md` / `STATE.md`, present a plain-English summary of findings (strictly zero plot reveals or quoted story prose if `Spoiler Free: true`), and wait for the writer to strike, add, or prioritize items before running Stage 09.
