# Stage 06: Scenes

**Its one job:** draft every scene on the list as physical action and behaviour—who wants what, what pushes back, what they do, where the scene turns, and where it lands—marking each beat of talk only by what the line must do to its listener, before exact words are written in Stage 07.

Shared stage conventions live in [stages/how-stages-work.md](../how-stages-work.md), the autonomous single-agent loop in [WORKFLOW.md](../../WORKFLOW.md), and plain-English standards in [stages/plain-language-guide.md](../plain-language-guide.md).

## Inputs

| Source Role | File | Which part | For |
|---|---|---|---|
| Project state | `projects/<slug>/STATE.md` and `projects/<slug>/NOTES.md` | all | active mode, current versions, run mode, spoiler-free setting, pinned constraints, working assumptions |
| Project artifact | `projects/<slug>/artifacts/scene-weave-vN.md` (highest N, or split `scene-weave-vN-ep01.md`; in `revise-draft` mode, omit if never built) | the scene list and strands | which scenes to draft, in what order, doing which job |
| Project artifact | `projects/<slug>/artifacts/cast-vN.md` (highest N; in `revise-draft` mode, omit if never built) | the cast sheet (wants, flaws, care builders, "never says" rules) and the care plan | who wants what and how reader care is built |
| Project artifact | `projects/<slug>/artifacts/world-vN.md` (highest N; in `revise-draft` mode, omit if never built) | the places, the world's own business, what each group leaves unsaid, and recurring symbols | where scenes happen and what the world does meanwhile |
| Project artifact | `projects/<slug>/artifacts/plot-vN.md` (highest N; in `revise-draft` mode, omit if never built) | the reveals and who knows what in each scene | what the reader knows versus the characters |
| Project artifact | `projects/<slug>/artifacts/brief-vN.md` (highest N) | rules, avoid list, and (in `revise-draft` mode) the voice and preservation record | limits on what may change ([how-stages-work.md](../how-stages-work.md)) |
| Project artifact | `projects/<slug>/artifacts/scenes-vN.md` or `projects/<slug>/artifacts/draft-vN.md` (`revise-draft` mode only, including split files) | all, standing in for any earlier planning sheet not built | what the existing draft already establishes and preserves |
| Writer defaults | [_config/writer.md](../../_config/writer.md) | items 1, 2, 4, 8, 11, and 14 | medium, length, voice preservation, run mode, plain English, spoiler-free mode |
| Workflow guide | [WORKFLOW.md](../../WORKFLOW.md) | operating modes, run controls, and non-overwriting versions | autonomous execution and workspace rules |
| Stage guide | [stages/how-stages-work.md](../how-stages-work.md) | all | shared stage rules |
| Plain-language guide | [stages/plain-language-guide.md](../plain-language-guide.md) | causal bridge and glossary | clear, everyday language throughout |
| Edit record | [stages/owner-edits.md](../owner-edits.md) | rows for stage 06, if any | patterns in the writer's post-handover edits |
| Stage reference | [references/drafting-scenes.md](references/drafting-scenes.md) | all | action first and talk in Stage 07, the five-step behaviour sequence (first four steps here, spoken words in Stage 07), output shape |
| Craft guide | [.claude/skills/plot/references/scenes.md](../../.claude/skills/plot/references/scenes.md) | what a scene must change, scene card, beats, getting in and out | turning each beat cleanly |
| Craft guide | [.claude/skills/plot/references/suspense-and-fear.md](../../.claude/skills/plot/references/suspense-and-fear.md) | who knows what and tension questions for a scene | sharpening reader anticipation and dread |
| Craft guide | [.claude/skills/story-world/references/prose-and-film.md](../../.claude/skills/story-world/references/prose-and-film.md) | medium strengths | using what the chosen medium makes effortless |
| Craft guide | [.claude/skills/story-world/references/world-materials.md](../../.claude/skills/story-world/references/world-materials.md) | the world's own business, in passing | grounding scenes in an independent living world |
| Craft guide | [.claude/skills/hard-to-vary/SKILL.md](../../.claude/skills/hard-to-vary/SKILL.md) | quick choice check | testing scene choices lightly |
| Craft guide | [.claude/skills/hard-to-vary/references/by-domain.md](../../.claude/skills/hard-to-vary/references/by-domain.md) | remove and swap tests for story choices | ensuring each scene carries real weight |

## Process

1. **Load project state and planning artifacts** from `projects/<slug>/` (`STATE.md`, `NOTES.md`, and the highest-numbered `scene-weave-vN.md`, `cast-vN.md`, `world-vN.md`, `plot-vN.md`, and `brief-vN.md`) for the scenes being drafted (a whole work, or one act, chapter, or episode at a time). Log any post-handover human edits with `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>`. In `revise-draft` mode, read `brief-vN.md` and the brought-in draft in place of any missing planning outputs, updating only the scenes the brief opens to revision while preserving working scenes, writer voice, and sacred lines.
2. **Fill each scene card** ([references/drafting-scenes.md](references/drafting-scenes.md), Section 2), stating plainly what is at stake for the character at the start and how that stake shifts by the end (for example, *trust to suspicion* or *safety to danger*), who knows what, and whether reader care is already built before danger lands.
3. **Draft each scene as physical action and behaviour,** beat by beat, writing the first four steps of the behaviour sequence (immediate want, perceived resistance, chosen tactic, and visible action/reaction) and marking each beat of talk only by its move (an *-ing* verb such as *pleading*, *cornering*, or *stalling*), leaving exact words for Stage 07 ([references/drafting-scenes.md](references/drafting-scenes.md), Sections 1 and 2).
4. **Test each scene lightly with the remove test** ([by-domain.md](../../.claude/skills/hard-to-vary/references/by-domain.md)): what concrete plot shift, character-care step, dramatic-irony tension, or world-business texture does the story lose without it? Log load-bearing scene adjustments in `projects/<slug>/DECISIONS.md` and reversible assumptions in `projects/<slug>/OPEN_QUESTIONS.md` and `projects/<slug>/NOTES.md`.
5. **Verify, update `STATE.md`, and advance:** complete every check in `## Verify`, update `projects/<slug>/STATE.md` (`Active Artifact Versions` recording `scenes-vN.md`, `Current Stage`, `Next Action`, and `Stale Artifacts` if any upstream sheet needs updating), and proceed automatically unless `Run Mode: interactive` is enabled.

## Outputs

Inside `projects/<slug>/artifacts/` (never overwrite an earlier version; keep every file strictly under `100,000` bytes):
- `scenes-vN.md`, or split files per act, episode, chapter, or part with the part suffix **after** `-vN` (`scenes-vN-act1.md`, `scenes-vN-ep03.md`, `scenes-vN-ch01.md`, `scenes-vN-part1.md`): the scene cards and beat-by-beat action drafts. Using the `scenes` stem separates Stage 06 action drafts cleanly from Stage 07's spoken `draft-vN.md` inside `projects/<slug>/artifacts/` so `workflow_tool.py status` tracks staleness automatically.

Updated project records inside `projects/<slug>/`:
- `STATE.md`, `NOTES.md`, and (when load-bearing choices or assumptions occur) `DECISIONS.md` and `OPEN_QUESTIONS.md`.

**Clean-view rule:** keep optional internal source-trace comments and the trailing `## Verify` block strictly inside `projects/<slug>/artifacts/`. Strip them with `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view` before any Stage 08 critique or human-facing copy ([plain-language-guide.md](../plain-language-guide.md#4-stripping-internal-drafting-markers-before-delivery)).

## Verify

Record the following checks at the end of each `scenes-vN*.md` file (in `revise-draft` mode, check against whatever planning files were built plus the existing draft, following [stages/how-stages-work.md](../how-stages-work.md)):
- **Against the scene list (Stage 05):** each scene carries out its planned job and shifts the intended story question or stake; no scene is dropped or added without an explicit note in `NOTES.md`.
- **Against the plot (Stage 04):** who knows what (reader ahead, learning alongside, or kept waiting) matches the plan; no fact leaks before its place in the reveal order.
- **Against the cast (Stage 02):** each driver's immediate want in the scene serves their larger story want; each character acts within their flaw, values, and "never says" rules—or the draft marks the surprise and why it still fits who they are ([sources/bond-theory.md](../../sources/bond-theory.md), Principle 7).
- **Against the world (Stage 03):** the place and its rules hold; the world's own independent business appears in passing where planned without lecturing.

## Handoff & Opt-In Interactive Checkpoint

- **Unaided default (`Run Mode: unaided`):** advance directly to Stage 07 ([../07-dialogue/CONTEXT.md](../07-dialogue/CONTEXT.md)), which reads the highest-numbered `scenes-vN.md` (and any split files). If structural trouble surfaces while drafting action beats—before dialogue is written is the cheapest moment to move, cut, or rebuild a scene—log the adjustment in `NOTES.md` and update the scene weave before writing lines.
- **Interactive opt-in (`Run Mode: interactive`):** only when `Run Mode: interactive` is explicitly set in `STATE.md`, pause after saving `scenes-vN.md`, summarize the action drafts and any structural changes in plain English (zero plot reveals or quoted lines if `Spoiler Free: true`), and log any writer edits via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` before advancing.
