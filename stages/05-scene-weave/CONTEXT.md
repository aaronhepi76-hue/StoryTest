# Stage 05: Scene Weave

**Its one job:** turn the plot into an ordered list of scenes (and, for a series, of episodes), each with one core action and a concrete reason to be there. Together with Stages 02 through 04, this completes the story plan.

Shared stage conventions live in [stages/how-stages-work.md](../how-stages-work.md), the autonomous single-agent loop in [WORKFLOW.md](../../WORKFLOW.md), and plain-English standards in [stages/plain-language-guide.md](../plain-language-guide.md).

## Inputs

| Source Role | File | Which part | For |
|---|---|---|---|
| Project state | `projects/<slug>/STATE.md` and `projects/<slug>/NOTES.md` | all | active mode, current versions, run mode, spoiler-free setting, pinned constraints, working assumptions, design-space axes |
| Project artifact | `projects/<slug>/artifacts/plot-vN.md` (highest N; in `revise-draft` mode, omit if never built) | the plot jobs table, the reveals, who knows what at each beat, the genre beat map | what the scenes must accomplish |
| Project artifact | `projects/<slug>/artifacts/cast-vN.md` (highest N; in `revise-draft` mode, omit if never built) | the moral line and the care-building plan | where reader care and moral choices land |
| Project artifact | `projects/<slug>/artifacts/world-vN.md` (highest N; in `revise-draft` mode, omit if never built) | the places, the world's own business, and scheduled symbol appearances | where scenes happen and where recurring images return |
| Project artifact | `projects/<slug>/artifacts/brief-vN.md` (highest N) | rules, avoid list, and (in `revise-draft` mode) the voice and preservation record | limits on what may move, change, or be cut |
| Project artifact | `projects/<slug>/artifacts/draft-vN.md` or `projects/<slug>/artifacts/scenes-vN.md` (`revise-draft` mode only, including split files) | all, standing in for any earlier planning sheet not built | what the existing draft already establishes and preserves ([how-stages-work.md](../how-stages-work.md)) |
| Writer defaults | [_config/writer.md](../../_config/writer.md) | items 1, 2, 8, 11, and 14 | medium, length (episodes, running time, words), run mode, plain English, spoiler-free mode |
| Workflow guide | [WORKFLOW.md](../../WORKFLOW.md) | operating modes, run controls, and staleness tracking | autonomous execution and non-overwriting version rules |
| Stage guide | [stages/how-stages-work.md](../how-stages-work.md) | all | shared stage rules |
| Plain-language guide | [stages/plain-language-guide.md](../plain-language-guide.md) | causal bridge and glossary | plain everyday English with zero insider jargon |
| Edit record | [stages/owner-edits.md](../owner-edits.md) | rows for stage 05, if any | patterns in the writer's post-handover edits |
| Stage reference | [references/scene-weave-worksheet.md](references/scene-weave-worksheet.md) | all | order of work, series season/episode layer, output shape |
| Craft guide | [.claude/skills/plot/references/scenes.md](../../.claude/skills/plot/references/scenes.md) | what a scene must change, opening and closing, scene list, strands | building and weaving the ordered scene list |
| Craft guide | [.claude/skills/plot/references/suspense-and-fear.md](../../.claude/skills/plot/references/suspense-and-fear.md) | who knows what and the tension ratchet | pacing rising pressure and partial releases |
| Frozen theory | [sources/gap-theory-of-narrative.md](../../sources/gap-theory-of-narrative.md) | principles 4 and 5, Part 2 on mystery and wonder, writer's question 2 | which questions close, when, and whether emphasis matches |
| Craft guide | [.claude/skills/hard-to-vary/SKILL.md](../../.claude/skills/hard-to-vary/SKILL.md) | quick choice check | testing sequence choices lightly |
| Craft guide | [.claude/skills/hard-to-vary/references/by-domain.md](../../.claude/skills/hard-to-vary/references/by-domain.md) | remove and swap tests for story choices | verifying every scene earns its place |

## Process

1. **Load project state and upstream artifacts** from `projects/<slug>/` (`STATE.md`, `NOTES.md`, and the highest-numbered `plot-vN.md`, `cast-vN.md`, `world-vN.md`, and `brief-vN.md`). If the writer edited handed-over files since the last checkpoint, log those edits with `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` (see [stages/how-stages-work.md](../how-stages-work.md)). In `revise-draft` mode, read `draft-vN.md` (or `scenes-vN.md`) in place of any missing planning sheet and map or reorder only the stretch the brief opens to revision, leaving sound working scenes intact.
2. **Work through the worksheet's order** in [references/scene-weave-worksheet.md](references/scene-weave-worksheet.md) (Section 1, steps 1 through 7).
3. **Test the scene list lightly with the remove and swap tests** ([by-domain.md](../../.claude/skills/hard-to-vary/references/by-domain.md)): if removing a scene loses no plot job, character-care step, reveal, dramatic-irony tension, or world-business purpose, cut it, merge it, or give it a concrete job. Protect short scenes whose job is showing the world going about business of its own (Implied World) when they fit the story's attention budget, and preserve dramatic-irony beats where the reader sees danger the characters do not yet see.
4. **Record load-bearing choices and reversible assumptions:** log major ordering or structural decisions in `projects/<slug>/DECISIONS.md` (stating what was chosen, why alternatives were rejected, and what trade-off remains), record reversible assumptions (such as episode split points or newly needed locations) in `projects/<slug>/OPEN_QUESTIONS.md` and `projects/<slug>/NOTES.md`, and keep `projects/<slug>/PROPOSALS.md` aligned when comparing rival story sequences.
5. **Verify, update `STATE.md`, and advance:** complete every check in `## Verify` (recording the verification notes in a trailing `## Verify` block inside the working artifact), update `projects/<slug>/STATE.md` (`Active Artifact Versions`, `Current Stage`, `Next Action`, and `Stale Artifacts` if a newly required place means `world-vN.md` needs a fresh version), and proceed automatically unless `Run Mode: interactive` is enabled.

## Outputs

Inside `projects/<slug>/artifacts/` (never overwrite an earlier version; keep every file strictly under `100,000` bytes):
- `scene-weave-vN.md`: the ordered scene list, strand notes, tension rhythm check, and (for a series) episode table ([references/scene-weave-worksheet.md](references/scene-weave-worksheet.md), Section 3).
- For a long series that would approach `100,000` bytes, split episode scene lists with the part suffix **after** `-vN` (for example, `scene-weave-vN-ep01.md`, `scene-weave-vN-ep02.md`) so `workflow_tool.py status` tracks staleness accurately.

Updated project records inside `projects/<slug>/`:
- `STATE.md`, `NOTES.md`, and (when load-bearing choices or assumptions arise) `DECISIONS.md`, `OPEN_QUESTIONS.md`, and `PROPOSALS.md`.

**Clean-view rule:** keep optional internal source-trace comments and the trailing `## Verify` section strictly inside `projects/<slug>/artifacts/`. Before Stage 08 critique or any human-facing copy, strip them with `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view` ([plain-language-guide.md](../plain-language-guide.md#4-stripping-internal-drafting-markers-before-delivery)).

## Verify

Record the following checks at the end of `scene-weave-vN.md` (in `revise-draft` mode, check against whatever planning files were built plus the existing draft, following [stages/how-stages-work.md](../how-stages-work.md)):
- **Against the plot (Stage 04):** every job in the jobs table is served by at least one scene; every reveal lands in the exact order Stage 04 set.
- **Against the cast (Stage 02):** each step of the moral line and each rung of the care-building plan has its scene **before** the scene that relies on reader worry, dread, or grief.
- **Against the world (Stage 03):** each scene takes place in a planned location and carries its scheduled symbol appearances. If a scene needs a new place, log it in `NOTES.md`, mark affected world and downstream artifacts as needing a refresh in `STATE.md` (`Stale Artifacts`), and write `world-v(N+1).md` before final delivery ([WORKFLOW.md](../../WORKFLOW.md#non-overwriting-versions-upstream-staleness)).
- **Open questions (mystery vs. wonder):** every question the plan opens is assigned to this episode, this season, a named later season, or left as an unpressed wonder—and the emphasis matches. A question the plan actively presses is never filed as a wonder, and a wonder is mentioned in passing and never pressed ([gap-theory-of-narrative.md](../../sources/gap-theory-of-narrative.md)).
- **Tension & emotional rhythm:** none of the tension-chart faults in [suspense-and-fear.md](../../.claude/skills/plot/references/suspense-and-fear.md) (straight climb without breath, drop all the way to zero, or mechanical equal spacing) appear by accident, and sustained sequences refresh their dominant emotional thread with contrasting ripples ([mood-and-maintenance.md](../../.claude/skills/emotion-and-circumstance/references/mood-and-maintenance.md)); any deliberate exception explains its reader effect plainly.

## Handoff & Opt-In Interactive Checkpoint

- **Unaided default (`Run Mode: unaided`):** advance to Stage 06 ([../06-scenes/CONTEXT.md](../06-scenes/CONTEXT.md)) for prose drafting, OR advance directly to [Stage 10: Screenplay](../10-screenplay/CONTEXT.md) (`10-screenplay`) when `Medium` in `brief-v1.md` is a screenplay or television script (with Stage 06 optional for visual scene blocking). You may also run an early plan-level clean-room critique in Stage 08 ([../08-critique/CONTEXT.md](../08-critique/CONTEXT.md)) over `cast-vN.md`, `world-vN.md`, `plot-vN.md`, and `scene-weave-vN.md` when testing a multi-episode or feature plan before drafting pages.
- **Interactive opt-in (`Run Mode: interactive`):** only when `Run Mode: interactive` is explicitly set in `STATE.md` (or requested by the writer), pause after updating `STATE.md`, present a plain-English summary of the scene order and open trade-offs (strictly zero plot reveals or quoted story lines if `Spoiler Free: true`), wait for writer edits or direction, and run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` to record any post-handover edits before advancing to Stage 06 or Stage 10.
