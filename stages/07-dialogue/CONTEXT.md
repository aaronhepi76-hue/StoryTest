# Stage 07: Dialogue

**Its one job:** write the spoken lines into the action drafts so that each line carries out its beat's move, sharpens the turn, and sounds like only that character could say it.

Shared stage conventions live in [stages/how-stages-work.md](../how-stages-work.md), the autonomous single-agent loop in [WORKFLOW.md](../../WORKFLOW.md), and plain-English standards in [stages/plain-language-guide.md](../plain-language-guide.md).

## Inputs

| Source Role | File | Which part | For |
|---|---|---|---|
| Project state | `projects/<slug>/STATE.md` and `projects/<slug>/NOTES.md` | all | active mode, current versions, run mode, spoiler-free setting, pinned constraints, working assumptions |
| Project artifact | `projects/<slug>/artifacts/scenes-vN.md` (highest N, or split files `scenes-vN-ep03.md`, etc.; in `revise-draft` mode, omit if a full spoken draft entered directly as `draft-v1.md`) | all | the scene cards and action drafts, with each beat's move |
| Project artifact | `projects/<slug>/artifacts/cast-vN.md` (highest N; in `revise-draft` mode, omit if never built) | the cast sheet ("never says" rules, values, wants) and the moral line | distinct character voices and where talk argues what is right |
| Project artifact | `projects/<slug>/artifacts/world-vN.md` (highest N; in `revise-draft` mode, omit if never built) | what each group leaves unsaid and recurring symbols | insider shorthand, outsiders, and returning words |
| Project artifact | `projects/<slug>/artifacts/plot-vN.md` (highest N; in `revise-draft` mode, omit if never built) | the reveals and who knows what in each scene | when a fact may be spoken aloud |
| Project artifact | `projects/<slug>/artifacts/brief-vN.md` (highest N) | rules, avoid list, and (in `revise-draft` mode) the voice and preservation record | limits on what may change ([how-stages-work.md](../how-stages-work.md)) |
| Project artifact | `projects/<slug>/artifacts/draft-vN.md` (`revise-draft` mode only, including split files) | all, standing in for any earlier planning or Stage 06 file not built | existing spoken draft, writer voice, and sacred lines to preserve |
| Writer defaults | [_config/writer.md](../../_config/writer.md) | items 1, 4, 6, 8, 11, and 14 | medium, voice preservation, standing craft rules, run mode, plain English, spoiler-free mode |
| Workflow guide | [WORKFLOW.md](../../WORKFLOW.md) | operating modes, run controls, and clean-room handoff | autonomous flow into Stage 08 critique |
| Stage guide | [stages/how-stages-work.md](../how-stages-work.md) | all | shared stage rules |
| Plain-language guide | [stages/plain-language-guide.md](../plain-language-guide.md) | causal bridge, clean-view stripping, and glossary | plain everyday English and clean reader output |
| Edit record | [stages/owner-edits.md](../owner-edits.md) | rows for stage 07, if any | patterns in the writer's post-handover edits |
| Stage reference | [references/dialogue-passes.md](references/dialogue-passes.md) | all | the three passes, the self-contained eight scene questions, insider shorthand, output shape |
| Craft guide | [.claude/skills/dialogue/SKILL.md](../../.claude/skills/dialogue/SKILL.md) | Building steps 1 to 7 | core dialogue drafting and stress-testing method |
| Craft guide | [.claude/skills/dialogue/references/what-dialogue-does.md](../../.claude/skills/dialogue/references/what-dialogue-does.md) | talk as action, subtext, exposition | keeping lines active rather than explanatory |
| Craft guide | [.claude/skills/dialogue/references/voice.md](../../.claude/skills/dialogue/references/voice.md) | voice distinction, shared background, key words | keeping each speaker unmistakable |
| Craft guide | [.claude/skills/dialogue/references/line-and-scene-design.md](../../.claude/skills/dialogue/references/line-and-scene-design.md) | beats, turns, layers, line shape, economy | sharpening line landings and silence |
| Craft guide | [.claude/skills/dialogue/references/prose-stage-screen.md](../../.claude/skills/dialogue/references/prose-stage-screen.md) | medium-specific dialogue craft | matching line weight to prose, stage, or screen |
| Craft guide | [.claude/skills/plot/references/premise-and-theme.md](../../.claude/skills/plot/references/premise-and-theme.md) | when talk may carry theme | preventing speeches and lectures |
| Craft guide | [.claude/skills/hard-to-vary/SKILL.md](../../.claude/skills/hard-to-vary/SKILL.md) | quick choice check | testing lines and beats lightly |
| Craft guide | [.claude/skills/hard-to-vary/references/by-domain.md](../../.claude/skills/hard-to-vary/references/by-domain.md) | remove and swap tests for story choices | cutting lines that do no work |

## Process

1. **Load project state, action drafts, and planning sheets** from `projects/<slug>/` (`STATE.md`, `NOTES.md`, `scenes-vN.md`, `cast-vN.md`, `world-vN.md`, `plot-vN.md`, and `brief-vN.md`) for the scenes being written. Log any post-handover human edits via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>`. In `revise-draft` mode, read `brief-vN.md` and `draft-vN.md` in place of missing planning sheets, updating only the scenes or spoken lines the brief opens to revision while preserving working scenes, writer voice, and sacred lines.
2. **Run the self-contained eight scene questions** before writing ([references/dialogue-passes.md](references/dialogue-passes.md), Section 2), from every character's side for scenes the story turns on (and from the driver's side for brief connective scenes).
3. **Write the three dialogue passes, then run the voice check** ([references/dialogue-passes.md](references/dialogue-passes.md), Section 1), respecting how much each group leaves unsaid (Section 3).
4. **Re-check the scene questions halfway and at the end,** updating any beat where an answer shifted and recording what changed in `projects/<slug>/NOTES.md` (plus any load-bearing voice or reveal trade-offs in `projects/<slug>/DECISIONS.md`).
5. **Read aloud and stress-test** using the dialogue craft guide's Building step 7 ([.claude/skills/dialogue/SKILL.md](../../.claude/skills/dialogue/SKILL.md)): swap the speaker, remove the line, swap the tactic, and flip the reply.
6. **Verify, prepare the clean-room copy, update `STATE.md`, and hand off:** complete every check in `## Verify`, update `projects/<slug>/STATE.md` (`Active Artifact Versions` with `draft-vN.md`, `Current Stage`, `Next Action`), and strip internal notes for Stage 08 clean-room critique:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
     projects/<slug>/artifacts/draft-vN.md \
     --output projects/<slug>/critiques/clean-round-1.md
   ```

## Outputs

Inside `projects/<slug>/artifacts/` (never overwrite an earlier version; keep every file strictly under `100,000` bytes):
- `draft-vN.md` (`draft-v1.md` when drafting spoken dialogue from Stage 06's `scenes-vN.md`, or `draft-v(N+1).md` when revising a brought-in `draft-vN.md`), or split files per act, episode, chapter, or part with the suffix **after** `-vN` (`draft-vN-act1.md`, `draft-vN-ep03.md`, `draft-vN-ch01.md`, `draft-vN-part1.md`): the full scenes with spoken dialogue.

Updated project records inside `projects/<slug>/`:
- `STATE.md`, `NOTES.md`, and (as needed) `DECISIONS.md` and `OPEN_QUESTIONS.md`.

**Clean-view rule:** keep scene cards, optional internal source-trace comments, and the trailing `## Verify` block strictly inside `projects/<slug>/artifacts/`. Strip them via `workflow_tool.py clean-view` before Stage 08 critique (`projects/<slug>/critiques/clean-round-<k>.md`) and before publishing clean reader copies into `projects/<slug>/deliverables/` ([plain-language-guide.md](../plain-language-guide.md#4-stripping-internal-drafting-markers-before-delivery)).

## Verify

Record the following checks at the end of each `draft-vN*.md` file (in `revise-draft` mode, check against whatever planning sheets were built plus the brought-in draft, following [stages/how-stages-work.md](../how-stages-work.md)):
- **Against the action draft (Stage 06):** each beat's line executes the move marked in `scenes-vN.md`, or any intentional change is noted in `NOTES.md`; the scene turn stays on the beat the scene card names.
- **Against the cast (Stage 02):** nobody says what their "never says" rules forbid—unless this is the exact turning scene where that boundary breaks, and the turn earns it; each voice passes the speaker-swap test (handing the line to another character fails).
- **Against the plot (Stage 04):** no line reveals a fact ahead of its place in Stage 04's reveal order.
- **Against the world (Stage 03 — insider shorthand):** insiders keep their own shorthand; every term the reader must decode to follow the story has a natural way in, and passing world shorthand the reader does not need decoded is left unexplained.

## Handoff & Opt-In Interactive Checkpoint

- **Unaided default (`Run Mode: unaided`):** generate the marker-free reader copy with `workflow_tool.py clean-view` and advance directly into Stage 08 ([../08-critique/CONTEXT.md](../08-critique/CONTEXT.md)) for the four-lens clean-room critique loop (2–3 rounds paired with Stage 09 surgical revision).
- **Interactive opt-in (`Run Mode: interactive`):** only when `Run Mode: interactive` is explicitly set in `STATE.md`, pause after saving `draft-vN.md` (and a clean reader copy in `deliverables/` if requested), share a plain-English summary (zero plot reveals or quoted lines if `Spoiler Free: true`), and log any writer edits via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` before advancing to Stage 08.
