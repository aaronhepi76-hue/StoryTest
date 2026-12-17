# Stage 03: World and Symbols

**Its one job:** build the story world grown from the premise, cast, and **Subject & Domain Research** in `NOTES.md`, along with the concrete images and symbols whose meaning shifts as the story unfolds.

Shared single-agent stage rules (progressive loading, non-overwriting versions inside `projects/<slug>/`, staleness tracking, and opt-in checkpoints) live in [how-stages-work.md](../how-stages-work.md). Plain-language delivery standards live in [plain-language-guide.md](../plain-language-guide.md).

## Inputs

Load only these files for Stage 03. Follow the craft guides and frozen owner theories as reference; work on the project workspace files inside `projects/<slug>/`.

| Role | File | Which part | For |
| --- | --- | --- | --- |
| Project Workspace | `projects/<slug>/STATE.md` | Active artifact versions, run mode, spoiler preference, and staleness | Where the run stands |
| Project Workspace | `projects/<slug>/NOTES.md` | `## Pinned Request & Hard Constraints`, `## Working Assumptions`, `## Domain & Subject Research`, `## Design-Space Axes` | Grounding physical settings, institutions, professions, history, ecology, and material limits before inventing departures or places |
| Project Workspace | `projects/<slug>/request.md` and `projects/<slug>/artifacts/brief-vN.md` | Verbatim request, rules, avoid list, source constraints, and (in `revise-draft`) Voice and Preservation Record | Boundaries on the world |
| Project Workspace | `projects/<slug>/artifacts/premise-vN.md` (omit in `revise-draft` if not built) | Selected premise card and seven core jobs | Designing principle, central question, and turns |
| Project Workspace | `projects/<slug>/artifacts/cast-vN.md` (omit in `revise-draft` if not built) | Cast sheet (values, flaws, never-says) and hero change | Opposed places from values; opening world pressing on the flaw |
| Project Workspace | `projects/<slug>/artifacts/draft-vN.md` (or split parts, `revise-draft` / `craft-diagnosis` only) | All, standing in for any unbuilt earlier planning sheets | What the supplied draft already establishes ([how-stages-work.md](../how-stages-work.md) section 2) |
| Workflow & Config | [_config/writer.md](../../_config/writer.md) | Preferences 1, 4, 6, 8, 11, and 14 | Medium, voice/ideas, standing craft rules, run mode, plain English, spoiler-free mode |
| Workflow & Config | [how-stages-work.md](../how-stages-work.md) and [plain-language-guide.md](../plain-language-guide.md) | All | Shared stage mechanics and plain-language explanations |
| Edit Record | [owner-edits.md](../owner-edits.md) | Rows for Stage 03 | Recurring human-edit patterns on world-building |
| Stage Worksheet | [world-and-symbols-worksheet.md](references/world-and-symbols-worksheet.md) | All | Order of work, group shorthand rules, research-to-page filter, and output structure |
| Frozen Theory | [implied-world-theory.md](../../sources/implied-world-theory.md) | Full read once per conversation, then principles 1–8, Part 2 sections 3–4, and "What it predicts" | World-building frame, reserve vs. surface, and attention budget |
| Craft Guide | [story-world/SKILL.md](../../.claude/skills/story-world/SKILL.md) | "The procedure", Building steps 1–12 | Core world-building procedure |
| Craft Guide | [world-from-story.md](../../.claude/skills/story-world/references/world-from-story.md) | Sections 2–10 | World grown from premise, arena, places from values, visual turns |
| Craft Guide | [world-materials.md](../../.claude/skills/story-world/references/world-materials.md) | Sections 1–8 | Land, people, tools, passageways, miniatures, rituals, and seasons |
| Craft Guide | [prose-and-film.md](../../.claude/skills/story-world/references/prose-and-film.md) | Sections 2–6 | What the chosen medium renders effortlessly vs. expensively |
| Craft Guide | [diagnosing-a-world.md](../../.claude/skills/story-world/references/diagnosing-a-world.md) | Section 3 | Gauge for when departure count strains reader attention |
| Craft Guide | [mood-and-maintenance.md](../../.claude/skills/emotion-and-circumstance/references/mood-and-maintenance.md) and [diverse-circumstances.md](../../.claude/skills/emotion-and-circumstance/references/diverse-circumstances.md) | Mood cues, objects as memory anchors, and community display baselines | Atmospheric continuity and honest social restraint norms |
| Craft Guide | [voice.md](../../.claude/skills/dialogue/references/voice.md) | Section 4 | What groups with shared background leave unsaid |
| Craft Guide | [symbols.md](../../.claude/skills/plot/references/symbols.md) | Sections 1–6 | Symbol webs attached to story, change, theme, characters, and places |
| Craft Guide | `.claude/skills/genre/references/genres/<genre>.md` | Section 3 | The genre's baseline expectations |
| Craft Guide | [hard-to-vary/SKILL.md](../../.claude/skills/hard-to-vary/SKILL.md) and [by-domain.md](../../.claude/skills/hard-to-vary/references/by-domain.md) | "The quick version" and section 5 | Light Remove and Swap checks on world rules and symbols |

## Process

1. **Load current workspace state and upstream files.** Read `projects/<slug>/STATE.md`, `NOTES.md`, `request.md`, `artifacts/brief-vN.md`, `artifacts/premise-vN.md`, and `artifacts/cast-vN.md` (or `artifacts/draft-vN.md` in `revise-draft`, updating only the world or symbol layer requested). If returning from an `interactive` pause where the writer edited an upstream file, run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` first. Note the designing principle, central question, seven core jobs, and cast values.
2. **Ground the world in Subject & Domain Research (`projects/<slug>/NOTES.md`).** Read `## Domain & Subject Research` in `projects/<slug>/NOTES.md`. List every physical setting, profession, institution, historical period, legal or economic procedure, or ecological limit this story touches. Wherever details remain thin or generic, run focused **Subject & Domain Research** and append concrete, usable findings to `## Domain & Subject Research` in `projects/<slug>/NOTES.md`—recording *what genuinely constrains daily life and raises real friction*, not encyclopedia essays. Apply the Research-to-Page filter ([world-and-symbols-worksheet.md](references/world-and-symbols-worksheet.md) section 3) so roughly 90% stays in reserve in `NOTES.md` while only lived-in details surface on the page.
3. **Work through the world-building order** ([world-and-symbols-worksheet.md](references/world-and-symbols-worksheet.md) section 1, steps 1–10), setting each community's display baseline (what restraint, silence, or polite procedure means in this room) and recurring environmental mood cues ([mood-and-maintenance.md](../../.claude/skills/emotion-and-circumstance/references/mood-and-maintenance.md) sections 1 and 4), as well as what each group leaves unsaid (worksheet section 2).
4. **Build the symbol and object-memory web** (worksheet section 1, step 11; [symbols.md](../../.claude/skills/plot/references/symbols.md) sections 2–4), scheduling each concrete object or motif's first shared routine, shifting meaning, and final return.
5. **Stress-test load-bearing choices with `hard-to-vary` (lightly)** ([story-world/SKILL.md](../../.claude/skills/story-world/SKILL.md) Building step 12): verify that every major departure, place, mood cue, and symbol would leave a real hole if removed or swapped.
6. **Verify and update workspace tracking.** Complete `## Verify` inside `projects/<slug>/artifacts/world-vN.md`, append any new Subject & Domain Research to `projects/<slug>/NOTES.md`, update `projects/<slug>/STATE.md` (active `world-vN.md`, upstream deps, staleness), record major world trade-offs in `DECISIONS.md`, and log reversible texture defaults in `OPEN_QUESTIONS.md`.

## Outputs

All files live strictly inside `projects/<slug>/` (never under `stages/`):

- `projects/<slug>/artifacts/world-vN.md` (non-overwriting `v1`, `v2`, …; strictly `< 100,000` bytes) structured per [world-and-symbols-worksheet.md](references/world-and-symbols-worksheet.md) section 4, including a concise **Subject & Domain Grounding** block tying key rules, places, and trade details to `projects/<slug>/NOTES.md`, plus `## Verify`. Keep source notes and craft rationale in `NOTES.md` and `DECISIONS.md` rather than inline bracket tags.
- Workspace updates to `projects/<slug>/NOTES.md` (`## Domain & Subject Research`), `STATE.md`, `DECISIONS.md`, and `OPEN_QUESTIONS.md`.

## Verify

Check and record inside `projects/<slug>/artifacts/world-vN.md` (comparing against `draft-vN.md` and `brief-vN.md` in `revise-draft` when earlier sheets were not built):

- **Against Subject & Domain Research (`projects/<slug>/NOTES.md`):** Physical settings, institutions, professions, history, ecology, and material limits match the concrete findings logged in `NOTES.md`; research stays mostly in reserve and surfaces through lived-in habits, tools, and bottlenecks rather than lectures.
- **Against Stage 01 (`premise-vN.md`):** The main departure embodies the premise's central question (Implied World principle 8), and every one of the seven core jobs has a concrete place.
- **Against Stage 02 (`cast-vN.md`):** Opposed character values occupy opposed places; the opening world presses directly on the hero's starting flaw; any symbol tied to the hero's change appears where the flaw shows and returns at the shift.
- **Against Implied World & Kept-Case safeguards ([kept-cases/README.md](../../kept-cases/README.md)):**
  - **World independence & surplus (Case 05):** The world has ongoing business of its own and planned surplus texture that serves no plot turn; no genuine lived-in detail is stripped merely for advancing no plot question.
  - **Standing departures vs. inciting breach (Case 06):** Every long-standing rule or hardship of the setting is listed as part of the **world's normal** (defining what things cost), kept strictly separate from the story's inciting breach (Stage 04).
  - **Attention budget, passing terms & guides (Case 07):** Passing unexplained terms carry clear **context edges** in surrounding sentences so a first-time reader knows what kind of thing each is without a glossary; load-bearing terms the plot depends on have a planned way in; a guide (either an outsider learning alongside the reader or an outside aid such as a map, epigraph, or framing note) is planned only when total early departures strain the attention budget before the first major turn ([diagnosing-a-world.md](../../.claude/skills/story-world/references/diagnosing-a-world.md) section 3).
- **Against the brief (`brief-vN.md`):** No hard rule is broken and any requested source constraints are honored.

## Checkpoints & Handoff

- **Unaided default (`Run Mode: unaided`):** Do not pause after Stage 03. Once `Verify` passes and `STATE.md` / `NOTES.md` are updated, advance directly to [Stage 04: Plot](../04-plot/CONTEXT.md).
- **Interactive opt-in (`Run Mode: interactive`):** If the writer requested step-by-step checkpoints, pause after writing `world-vN.md`, summarize the main world rules, domain grounding, and symbol trade-offs in plain English (respecting `Spoiler Free: true` if active), and log any post-handover edits via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` before advancing.
