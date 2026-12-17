# Stage 09: Revision

**Its one job:** answer every Stage 08 critique finding and writer note with surgical, non-overwriting versioned edits via [apply_exact_edits.py](scripts/apply_exact_edits.py), enforce the **2–3 round convergence cap** and **Final-Round Stopping Rule**, keep every project note, proposal, and decision record synchronized, and publish verified, marker-free reader deliverables into `projects/<slug>/deliverables/`.

Shared stage conventions live in [stages/how-stages-work.md](../how-stages-work.md), the autonomous single-agent loop in [WORKFLOW.md](../../WORKFLOW.md), and plain-English standards in [stages/plain-language-guide.md](../plain-language-guide.md).

## Inputs

| Source Role | File | Which part | For |
|---|---|---|---|
| Project state | `projects/<slug>/STATE.md` | all | active mode, `Run Mode`, `Spoiler Free`, `Chronology Known`, `Iteration Round`, `Active Artifact Versions`, and `Stale Artifacts` |
| Writer request | `projects/<slug>/request.md` (and raw quoted words from any `projects/<slug>/revisions/feedback-<k>.md`) | untouched writer words | checking revised work against original goals (no moving the goalposts) |
| Project notes | `projects/<slug>/NOTES.md` | pinned constraints, working assumptions, design-space axes, and Stage 08 `### Round <k>` ledger entries | preserving constraints and tracking convergence |
| Critique findings | `projects/<slug>/critiques/round-<k>*.md` | all four sequential lenses for this round | findings to settle and resolve |
| Target & upstream artifacts | Active `vN` files in `projects/<slug>/artifacts/` (plus `artifacts/draft-v1.md` and `artifacts/brief-vN.md` in `revise-draft`) | target to revise, upstream files findings trace to, and voice/preservation baseline | fixing faults at their root stage while protecting writer voice and sacred lines |
| Human-facing package | `projects/<slug>/PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md` | all | keeping proposals, contrastive decisions, assumptions, and summary aligned with the latest revision |
| Writer defaults | [_config/writer.md](../../_config/writer.md) | items 4, 6, 8–14 | voice preservation, standing craft rules, unaided default, 2–3 round cap, multi-proposal rules, plain English, workspace isolation, spoiler-free mode |
| Workflow & stage guides | [CLAUDE.md](../../CLAUDE.md), [WORKFLOW.md](../../WORKFLOW.md), [stages/how-stages-work.md](../how-stages-work.md), and [stages/plain-language-guide.md](../plain-language-guide.md) | autonomous convergence loop, ambiguity recovery, and plain-language rules | single-agent execution and clear communication |
| Edit record | [stages/owner-edits.md](../owner-edits.md) | rows for the stages touched this round | recurring patterns in post-handover human edits |
| Stage reference | [references/revision-log.md](references/revision-log.md) | all | revision log layout, exact-edit JSON schema, 2–3 round cap and Final-Round Stopping Rule, clean plan updates, deliverable finalization, and workshop escalation |
| Critique reference | [../08-critique/references/critique-rounds.md](../08-critique/references/critique-rounds.md) | clean-room lenses and root-cause tracing | aligning revision verdicts and new-prose follow-up passes |
| Exact-edit engine | [scripts/apply_exact_edits.py](scripts/apply_exact_edits.py) | run via `PYTHONDONTWRITEBYTECODE=1 python3 -B` | applying exact logged edits without drift, verifying `sacred_lines`, `untouched_sections`, and `forbidden_patterns`, and counting story prose only |
| Workflow CLI | [scripts/workflow_tool.py](../../scripts/workflow_tool.py) | `status`, `clean-view`, `check-jargon`, `validate-deliverable`, `diff-edits` | deterministic verification gates and marker-free deliverable generation |
| Craft guides | Relevant `.claude/skills/` cited by accepted findings and [error-correction/SKILL.md](../../.claude/skills/error-correction/SKILL.md) | cited craft rules and workshop fixes | implementing accepted fixes and escalating any workshop defects |

## Process

1. **Check project state and any post-handover human edits.** Run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug> --json`. If the writer edited handed-over deliverables between passes (for example during an `interactive` checkpoint), run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug> --owner-edits stages/owner-edits.md` and record any written feedback verbatim in `projects/<slug>/revisions/feedback-<k>.md` ([references/revision-log.md](references/revision-log.md), Section 5).
2. **Triage findings, settle clashes, and apply round-control rules** ([references/revision-log.md](references/revision-log.md), Sections 1–2):
   - Resolve opposing findings first so every downstream verdict stays consistent.
   - **Before the closing pass (`Round 1`, or `Round 2` when `max_rounds: 3` and structural issues remain):** fix confirmed faults at their earliest upstream stage. Escalate any finding raised across two rounds rather than deferring it again—either fix its root cause now or capture the genuine creative fork in `PROPOSALS.md` and `DECISIONS.md`.
   - **On the closing pass (Final-Round Stopping Rule — `Round 2` if converged, or `Round 3` at the cap):** fix **only newly introduced contradictions or mechanical slips** caused by the previous round. Do **not** reopen the draft for fresh structural overhauls or taste rewrites; record optional taste directions in `OPEN_QUESTIONS.md` and `PROPOSALS.md`.
3. **Apply surgical, non-overwriting edits via `apply_exact_edits.py`.**
   - For local draft or screenplay edits, author `projects/<slug>/revisions/round-<k>-edits.json` with `sacred_lines`, `untouched_sections` (supporting `## Heading` sections or Fountain `INT./EXT.` scene headings), and `forbidden_patterns` checks, preview with `--dry-run`, apply to create the next version (`projects/<slug>/artifacts/draft-v2.md` or `screenplay-v2.fountain`), check rhythm with `--count` (and optional `--section`), and archive the full stdout receipt and diff in `projects/<slug>/revisions/round-<k>-log.md` ([references/revision-log.md](references/revision-log.md), Section 3).
   - For full scene rebuilds or upstream planning revisions (`brief-v2.md`, `adaptation-map-v2.md`, `plot-v2.md`, `scene-weave-v2.md`), write a clean new version inside `projects/<slug>/artifacts/` updating changed sections directly in place (never appending contradictory addenda), mark affected downstream artifacts `stale` in `STATE.md`, and refresh every stale artifact before final delivery.
4. **Run a clean-room Stage 08 follow-up pass whenever substantial new prose or screenplay action is added.** Pure cuts and local phrase edits are mechanically verified by `apply_exact_edits.py`'s diff receipt. Whenever a revision introduces substantial new story prose or dramatic action (new scenes or multi-sentence additions affecting timeline, physical blocking, or who knows what), run a focused clean-room Stage 08 pass (`clean-view` + Cold Reader and Craft/Counterfactual check) on the updated draft before delivery—or, if stopped at `max_rounds`, explicitly log `new-prose clean-room check: not run` and why in `revisions/round-<k>-log.md`.
5. **Check against `request.md` (no moving the goalposts).** Compare the revised work against untouched `projects/<slug>/request.md`. If protecting writer voice or satisfying one constraint leaves another original goal unmet, disclose the trade-off plainly under `Unmet goals and trade-offs` in `revisions/round-<k>-log.md`, `DECISIONS.md`, and `PROPOSALS.md`—never redefine an unmet goal as passed.
6. **Synchronize deliverables and all project workspace files.**
   - Produce marker-free reader deliverables inside `projects/<slug>/deliverables/` via `workflow_tool.py clean-view` (saving a baseline snapshot in `projects/<slug>/handed-over/` or `projects/<slug>/deliverables/.baseline/` if future post-handover `diff-edits` tracking is needed). When delivering `.fountain` pages, run `scripts/screenplay_tool.py check <path> --strict --json`.
   - Finalize `PROPOSALS.md` (`>= 3` genuinely distinct orthogonal proposals in every mode with unique design-space coordinates, Pugh side-by-side matrix across `>= 4` criteria, comparative recommendation naming why-not for every non-primary option and when to choose an alternative, plus easy knobs), `DECISIONS.md` (`>= 2` contrastive records), `OPEN_QUESTIONS.md`, `SUMMARY.md` (strictly spoiler-free when `Spoiler Free: true`; strictly order-neutral when `compare-drafts` with `Chronology Known: false`), `NOTES.md`, and `STATE.md` (`Stale Artifacts: None`, `Active Artifact Versions`, and completed `Readiness Checklist`).
7. **Run deterministic verification gates before finishing or looping:**
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug> --json
   PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-jargon projects/<slug> --json
   PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py validate-deliverable <slug> --json
   ```
   If another round is needed (`round < max_rounds` and confirmed faults remain, or fewer than 2 rounds have run), advance directly back to [Stage 08: Critique](../08-critique/CONTEXT.md). Once at least 2 rounds are complete, the closing pass satisfies the Final-Round Stopping Rule, and all three CLI gates return `"ok": true`, deliver the finished package.

## Outputs

Inside `projects/<slug>/`:
- `revisions/round-<k>-edits.json` (exact-edit JSON order) and `revisions/round-<k>-log.md` (clashes settled, finding verdicts, exact-edit receipt and diff, unmet goals/trade-offs, stale-artifact resolution, and any workshop rule flags). Optional `revisions/feedback-<k>.md` if the writer supplied feedback.
- Next non-overwriting versioned artifact(s) in `projects/<slug>/artifacts/` (for example, `draft-v2.md`, `screenplay-v2.fountain`, `plot-v2.md`), preserving every earlier version unchanged.
- Marker-free reader deliverables in `projects/<slug>/deliverables/` (`.md` or `.fountain`) generated via `workflow_tool.py clean-view`.
- Synchronized `STATE.md`, `NOTES.md`, `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, and `SUMMARY.md`.

## Verify

Record the following checks at the end of `projects/<slug>/revisions/round-<k>-log.md`:
- **Every finding answered:** Every Stage 08 finding has a logged verdict (*accepted*, *accepted in part*, or *rejected* with concrete reason).
- **Exact-edit mechanical verification:** Local draft edits are backed by `apply_exact_edits.py`'s receipt (applied edit IDs, match counts, zero-repeat status for `"all"` edits, `sacred_lines` / `untouched_sections` / `forbidden_patterns` pass status, story-only counts, and unified diff); `.fountain` deliverables additionally pass `scripts/screenplay_tool.py check --strict --json`.
- **No moving the goalposts:** Checked against verbatim `request.md`; every trade-off or unmet original aim is disclosed plainly.
- **Voice and preservation (`revise-draft`):** Checked against `artifacts/draft-v1.md` and `artifacts/brief-vN.md` (see [premise-worksheet.md](../01-brief-and-premise/references/premise-worksheet.md)) via `apply_exact_edits.py` checks and rhythm/voice review.
- **Convergence and new-prose honesty:** Enforced the **2–3 round** cap and **Final-Round Stopping Rule**; states explicitly whether substantial new prose received a clean-room Stage 08 follow-up pass, `new-prose clean-room check: not run` (with reason), or `not run (cuts and local phrase edits only — exact-edit script diff verified)`.
- **Zero staleness and green CLI gates:** Every upstream change refreshed all dependent artifacts (`Stale Artifacts: None`), and `workflow_tool.py status <slug> --json`, `check-jargon projects/<slug> --json`, and `validate-deliverable <slug> --json` all exit `0` with `"ok": true`.

## Handoff & Opt-In Interactive Checkpoint

- **Unaided default (`Run Mode: unaided`):** Loop autonomously between Stage 08 and Stage 09 for 2–3 rounds until converged, then hand over the verified package (`SUMMARY.md`, `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, and `deliverables/`). When transitioning a completed prose story into a screenplay (`--from-project <slug>`), advance cleanly to [Stage 10: Screenplay](../10-screenplay/CONTEXT.md) (`10-screenplay`).
- **Interactive opt-in (`Run Mode: interactive`):** Only when `Run Mode: interactive` is set in `STATE.md`, pause after completing the revision round and updating `STATE.md`, summarize what changed and any open trade-offs (zero spoilers if `Spoiler Free: true`), and log any post-handover human edits with `workflow_tool.py diff-edits <slug>` before starting the next round, transitioning to [Stage 10](../10-screenplay/CONTEXT.md), or finalizing.
