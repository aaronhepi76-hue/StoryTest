# Stage 02: Characters

**Its one job:** build the cast the premise needs—who wants what, who opposes whom, how the hero changes (or why the hero stays fixed while the world settles), how the story argues its view through action, and how the audience comes to care.

Shared single-agent stage rules (progressive loading, non-overwriting versions inside `projects/<slug>/`, staleness tracking, and opt-in checkpoints) live in [how-stages-work.md](../how-stages-work.md). Plain-language delivery standards live in [plain-language-guide.md](../plain-language-guide.md).

## Inputs

Load only these files for Stage 02. Follow the craft guides and frozen owner theories as reference; work on the project workspace files inside `projects/<slug>/`.

| Role | File | Which part | For |
| --- | --- | --- | --- |
| Project Workspace | `projects/<slug>/STATE.md` and `projects/<slug>/NOTES.md` | Active versions, pinned constraints, working assumptions, design-space axes, and active round notes | Where the run stands and what limits apply |
| Project Workspace | `projects/<slug>/request.md` and `projects/<slug>/artifacts/brief-vN.md` | Verbatim request, rules, avoid list, and (in `revise-draft`) Voice and Preservation Record | Hard boundaries on the cast |
| Project Workspace | `projects/<slug>/artifacts/premise-vN.md` (omit in `revise-draft` if not built) | Selected premise card and the seven core jobs | Spine, central question, and hero arc |
| Project Workspace | `projects/<slug>/artifacts/draft-vN.md` (or split parts, `revise-draft` / `craft-diagnosis` only) | All, standing in for any unbuilt earlier planning sheets | What the supplied draft already establishes ([how-stages-work.md](../how-stages-work.md) section 2) |
| Workflow & Config | [_config/writer.md](../../_config/writer.md) | Preferences 1, 4, 6, 8, 11, and 14 | Medium, voice/ideas, standing craft rules, run mode, plain English, spoiler-free mode |
| Workflow & Config | [how-stages-work.md](../how-stages-work.md) and [plain-language-guide.md](../plain-language-guide.md) | All | Shared stage mechanics and plain-language explanations |
| Edit Record | [owner-edits.md](../owner-edits.md) | Rows for Stage 02 | Recurring human-edit patterns on cast work |
| Stage Worksheet | [cast-sheet-and-moral-line.md](references/cast-sheet-and-moral-line.md) | All | Comparative cast sheet, moral action arc, care plan, and order of work |
| Frozen theory | [bond-theory.md](../../sources/bond-theory.md) | Full read once per conversation, then the ladder of care, the ten levers, principles 2, 4, and 6, and the limits of care | Building care and holding allegiance through harmful acts |
| Frozen theory | [anticipation-theory.md](../../sources/anticipation-theory.md) | Principles 1 and 5 | Building care before threat strikes |
| Frozen theory | [affective-resonance-theory.md](../../sources/affective-resonance-theory.md) | Five appraisal questions, eight emotion families, and principles 1–8 | Emotional range, restraint posture, and mood preparation |
| Frozen theory | [circumstance-and-agency-theory.md](../../sources/circumstance-and-agency-theory.md) | Six regimes of circumstance and seven forms of constrained agency | Modeling real agency when open duels do not fit |
| Craft Guide | [character/SKILL.md](../../.claude/skills/character/SKILL.md) | "The procedure": Building steps 1–8 and Diagnosing step 3 | Step-by-step character method and opponent care rungs |
| Craft Guide | [emotion-and-circumstance/SKILL.md](../../.claude/skills/emotion-and-circumstance/SKILL.md) | Building steps 1–6 and `references/diverse-circumstances.md` | Full emotion resonance profile and non-adversarial agency |
| Craft Guide | [building-a-character.md](../../.claude/skills/character/references/building-a-character.md) | Sections 4–9 | Flaw and need, desire, backstory, values, and choice |
| Craft Guide | [building-a-cast.md](../../.claude/skills/character/references/building-a-cast.md) | Sections 1–9 | Cast roles, contrast, one question with many answers, cast size |
| Craft Guide | [opponents.md](../../.claude/skills/character/references/opponents.md) | Sections 1–10 | Opponents built from the hero's flaw, four-corner opposition, and non-human threats (section 9) |
| Craft Guide | [change-and-growth.md](../../.claude/skills/character/references/change-and-growth.md) | Sections 1–6 and 9 | Hero change, self-revelation, or fixed-hero settlement |
| Craft Guide | [premise-and-theme.md](../../.claude/skills/plot/references/premise-and-theme.md) | Sections 6, 7, and 9 | Theme argued through deeds, timing of meaning, and non-moral stories |
| Craft Guide | [plot/SKILL.md](../../.claude/skills/plot/SKILL.md) | "Traps" ("Letting a checklist decide") | Treating step lists as flexible prompts, never rigid formulas |
| Craft Guide | [voice.md](../../.claude/skills/dialogue/references/voice.md) | Section 4 | What each character will never say aloud (handed forward to Stage 07) |
| Craft Guide | `.claude/skills/genre/references/genres/<genre>.md` | Sections 5 and 8 | Genre's usual hero/opponent pair and where audience care comes from |
| Craft Guide | [hard-to-vary/SKILL.md](../../.claude/skills/hard-to-vary/SKILL.md) and [by-domain.md](../../.claude/skills/hard-to-vary/references/by-domain.md) | "The quick version" and section 5 | Light Remove and Swap counterfactual checks |

## Process

1. **Load current workspace state and upstream files.** Read `projects/<slug>/STATE.md`, `NOTES.md`, `request.md`, `artifacts/brief-vN.md`, and `artifacts/premise-vN.md` (or `artifacts/draft-vN.md` in `revise-draft`, updating only the character layer the brief requests). If returning from an `interactive` pause where the writer edited an upstream file, run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` to log those edits first. Note the hero, the seven core jobs, the story's central question, and every hard constraint on the cast.
2. **Fill the comparative cast sheet** ([cast-sheet-and-moral-line.md](references/cast-sheet-and-moral-line.md) section 1): map the hero and main pressure/opponent side by side first, then every other major character across all nine columns. For systemic, chronic, communal, or non-human pressure (bureaucracy, illness, debt, weather), follow [opponents.md](../../.claude/skills/character/references/opponents.md) section 9 and [diverse-circumstances.md](../../.claude/skills/emotion-and-circumstance/references/diverse-circumstances.md) rather than inventing a fake cartoon villain.
3. **Map the hero's change (or fixed-hero settlement) and constrained agency.** Work backward from the ending using section 3 step 2 of the worksheet and [change-and-growth.md](../../.claude/skills/character/references/change-and-growth.md) (sections 1–6, or section 9 when the hero stays fixed), naming which of the seven constrained-agency forms apply.
4. **Build the opposition and collective web.** Design each relationship or institutional counterpart to press cleanly on the lead's values and real degrees of freedom (including multi-generational or ensemble webs answering one shared condition).
5. **Draft the Moral Action Arc and Allegiance Plan** (worksheet section 2), or state clearly on the sheet that the story's central question is non-moral or observational. In a short story or tight episode, fold adjacent steps into one turning scene or omit padded steps and note which steps were compressed and why.
6. **Build the care and emotional resonance plan for each lead and opponent** ([character/SKILL.md](../../.claude/skills/character/SKILL.md) Building step 7; [emotion-and-circumstance/SKILL.md](../../.claude/skills/emotion-and-circumstance/SKILL.md) Building steps 3–6). Establish care (*Recognise -> Understand -> Side with -> Worry*) **before** loss or peak turns hit, build *Miss* through shared time and living routines, note each character's dominant emotional current, contrasting ripples, and physical restraint posture under stress. For an opponent meant to be opposed, ration private interiority consciously so allegiance does not flip unintentionally.
7. **Stress-test load-bearing choices with `hard-to-vary` (lightly).** Run quick Remove and Swap checks ([character/SKILL.md](../../.claude/skills/character/SKILL.md) Building step 8): if a character's flaw, want, or backstory could be swapped for another with no real ripple in the plot, sharpen or replace it.
8. **Verify and update workspace tracking.** Complete the `## Verify` checklist inside `projects/<slug>/artifacts/cast-vN.md`, register `cast-vN.md` and its upstream dependencies in `projects/<slug>/STATE.md`, log key cast insights in `NOTES.md`, record major cast trade-offs using Contrastive Y-Statements in `DECISIONS.md`, and log reversible cast defaults in `OPEN_QUESTIONS.md`.

## Outputs

All files live strictly inside `projects/<slug>/` (never under `stages/`):

- `projects/<slug>/artifacts/cast-vN.md` (non-overwriting `v1`, `v2`, …; strictly `< 100,000` bytes) containing: the 9-column cast sheet, hero change or fixed-hero settlement, opposition web, moral action arc with 4-column allegiance plan, care plan for each lead and opponent, and `## Verify`. Keep craft rationale and source pointers inside `NOTES.md` and `DECISIONS.md` rather than inline bracket tags (and strip internal notes via `workflow_tool.py clean-view` before critique or delivery).
- Workspace updates to `projects/<slug>/STATE.md`, `NOTES.md`, `DECISIONS.md`, and `OPEN_QUESTIONS.md`.

## Verify

Check and record inside `projects/<slug>/artifacts/cast-vN.md` (comparing against `draft-vN.md` and `brief-vN.md` in `revise-draft` when earlier sheets were not built):

- **Against Stage 01 (`premise-vN.md`):** The hero's starting flaw and ending state match the premise's "change or settlement" line (or any deliberate shift is explained and upstream staleness noted); the hero's concrete outer want matches the premise's desire.
- **Against the story's central question:** Every major character holds a distinct one-line answer on the cast sheet—no duplicate stances and no blank passengers.
- **Against the brief (`brief-vN.md`):** No hard rule is broken and nothing on the avoid list reappears; in `revise-draft`, existing character voices and sacred traits remain intact.
- **Against Bond theory & Kept-Case safeguards ([kept-cases/README.md](../../kept-cases/README.md)):**
  - For every harmful act on the moral line, the allegiance plan names what holds reader allegiance (time/access alignment, a balancing lever turned up, or "meant to lose allegiance here").
  - **Case 03 (Levers & villain interiority):** Each lead runs cleanly on 3–4 active levers with intentionally low levers named; no character (hero or villain) is faulted merely for intentionally blank levers, villain interiority is rationed deliberately, and any reversed villain care ladder is treated as a practical workshop convention rather than Bond theory's own wording.
  - **Case 08 (Care before threat & Miss):** Care rungs are built through lived scenes before major danger strikes, and any planned loss or death draws on established relationships and shared time rather than trying to create grief through deaths alone.
- **Against the genre profile:** The hero and main opponent fit—or knowingly twist—the genre's expected pairing (`.claude/skills/genre/references/genres/<genre>.md` section 5).

## Checkpoints & Handoff

- **Unaided default (`Run Mode: unaided`):** Do not pause after Stage 02. Once `Verify` passes and `STATE.md` / `NOTES.md` are updated, advance directly to [Stage 03: World and Symbols](../03-world-and-symbols/CONTEXT.md).
- **Interactive opt-in (`Run Mode: interactive`):** If the writer requested step-by-step checkpoints, pause after writing `cast-vN.md`, summarize the main cast choices and trade-offs in plain English (respecting `Spoiler Free: true` if active), and log any post-handover edits via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` before advancing. If the writer edits `premise-vN.md` instead, mark `cast-vN.md` stale in `STATE.md` ([how-stages-work.md](../how-stages-work.md) section 4).
