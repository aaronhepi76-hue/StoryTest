# Drafting Scenes

*Sources: John Truby, The Anatomy of Story (drafting scenes as physical behaviour before writing dialogue), and Robert McKee, Dialogue (breaking behaviour into five steps and writing spoken words last), adapted into a self-contained two-stage drafting method in plain English; the Gap theory ([gap-theory-of-narrative.md](../../../sources/gap-theory-of-narrative.md), principle 4) and Bond theory ([bond-theory.md](../../../sources/bond-theory.md)) as the narrative frame.*

**What is already in the craft guides, and not repeated here.** What a scene must change, the scene card (job and story question, driver, resistance, tactic, who knows what, care and time, turn, landing), beats, and getting in and out cleanly live in [.claude/skills/plot/references/scenes.md](../../../.claude/skills/plot/references/scenes.md). Questions for sharpening tension in a scene live in [.claude/skills/plot/references/suspense-and-fear.md](../../../.claude/skills/plot/references/suspense-and-fear.md). Fixing the scene before polishing lines lives in [.claude/skills/dialogue/references/flaws-and-fixes.md](../../../.claude/skills/dialogue/references/flaws-and-fixes.md). This guide adds the two-stage split between action and dialogue (Section 1), the self-contained five-step behaviour sequence (Section 2), and the output format (Section 3).

Contents: 1 Action now, talk in Stage 07. 2 Five steps of behaviour, divided between two stages. 3 What the output holds.

## 1. Action now, talk in Stage 07

Both Truby and McKee arrive at the same working order from different angles: draft each scene as physical behaviour before writing a single line of speech, then write the dialogue last. Drafting behaviour first gives later dialogue real weight to carry, whereas drafting dialogue first often tempts lines into explaining feelings and actions that physical choices should show on the page.

In this workflow, that working order becomes two clean stages. Stage 06 drafts each scene as behaviour—who does what, in what place, beat by beat—marking each beat of talk only by what it tries to do to its listener (one *-ing* verb such as *pleading*, *cornering*, or *stalling*), never by its finished words. Stage 07 writes the spoken words.

This also honors the Bond theory's core limit that reader care cannot be ordered: readers care because of what they watch a character do and risk on the page, not because a line announces how to feel. The same holds for stakes and turns.

*An invented case.* Two sisters sort their late father's workshop. The action draft: the elder boxes tools fast, without looking; the younger takes each one back out and turns it over; the elder stops and holds out the box (*offering*); the younger slips a chisel into her own coat pocket (*claiming*); the elder sees it and seals the box (*conceding*). The turn lands on the pocket. Not a single word is written yet, and the scene already has its want, resistance, turn, and landing.

## 2. Five steps of behaviour, divided between two stages

To keep physical action solid before dialogue is written, break every beat of a scene into five plain steps (adapted from McKee's five-step sequence of character behaviour into a practical two-stage division of work):

1. **Immediate want (desire):** What the driving character wants from the other person or situation *right now*—concrete enough that granting it would end the scene (the **driver's want** on the scene card).
2. **Perceived resistance:** How the character reads what is pushing back—the listener's competing goal, the physical setting, or a relationship or reputation the character cannot afford to break (the **resistance** on the scene card).
3. **Chosen tactic (the move):** How the character decides to get past that resistance, openly or covertly—named with an *-ing* action verb such as *pleading*, *stalling*, *flattering*, or *cornering* (the **tactic** on the scene card).
4. **Visible action and reaction:** What the character physically does on the page, and how the other person pushes back or adapts in behaviour, beat by beat, before exact wording is locked.
5. **Spoken expression (Stage 07):** The exact words, subtext, rhythm, and silence that carry out that move in the character's own voice.

**Stage 06 writes Steps 1 through 4 for every beat; Stage 07 writes Step 5.** When a beat refuses to come alive, inspect Steps 1 through 4 before rewriting words—stiff or flat lines almost always trace back to a missing want, weak resistance, or repeated tactic underneath (as McKee puts it, dialogue problems are story problems).

**What is at stake and how it shifts.** On every scene card ([scenes.md](../../../.claude/skills/plot/references/scenes.md)), name the concrete human stake in play and where it starts versus where it ends—for example, *trust turning to suspicion*, *safety turning to danger*, *control turning to exposure*, or *hope turning to dread*. If what is at stake ends in the same place it began, the scene has not turned.

## 3. What the output holds

Save action drafts as `projects/<slug>/artifacts/scenes-vN.md` (for a long work, split per act, episode, chapter, or part with the suffix **after** `-vN`: `scenes-vN-act1.md`, `scenes-vN-ep03.md`, `scenes-vN-ch01.md`, or `scenes-vN-part1.md`, keeping every file under `100,000` bytes). For each scene in the order of Stage 05's list, include:

1. **The scene card** ([scenes.md](../../../.claude/skills/plot/references/scenes.md)), naming what is at stake at the start and how it shifts by the end.
2. **The behaviour draft,** beat by beat, with each beat of talk marked only by its action move (*-ing* verb).
3. **Working trace and verify footer:** keep optional internal source-trace comments and the trailing `## Verify` block strictly inside `projects/<slug>/artifacts/`, and strip them via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view` before Stage 08 critique or human-facing delivery ([stages/plain-language-guide.md](../../plain-language-guide.md#4-stripping-internal-drafting-markers-before-delivery)).
