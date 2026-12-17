---
name: screenplay
description: Write, adapt from prose stories, and diagnose screenplays (feature films, TV pilots, short films) in plain-text Fountain format—auditing inner thoughts into playable physical behaviour, preserving implied world open gaps offscreen, translating mood cues into light/sound/rhythm, and keeping clean screen pages checked by scripts/screenplay_tool.py.
---

# Screenplay

Use this skill whenever writing a screenplay from a shared story spine (`Stage 01–05` directly into `Stage 10`), **transitioning a finished prose story into a screenplay** (`story-to-screenplay`), or diagnosing scenes that read like prose rather than playable cinema or television. Extends the medium bridges in the `story-world` skill (`.claude/skills/story-world/references/prose-and-film.md`) and the `dialogue` skill (`.claude/skills/dialogue/references/prose-stage-screen.md`), plus [the Affective Resonance theory](../../../sources/affective-resonance-theory.md) and [the Circumstance and Agency theory](../../../sources/circumstance-and-agency-theory.md).

**Words used in one sense only.** **Playable action** is present-tense behaviour an actor performs or a camera and microphone register directly (never inner reflection, backstory prose, or named internal emotions). A **slugline** (`INT./EXT. LOCATION - TIME`) sets physical container and clock. **Scene economy** means entering after the social throat-clearing ends and cutting once the beat turns. An **adaptation map** records how prose interiority, open world gaps, compressed summary time, and mood cues translate before writing Fountain pages.

---

## Where to look, and when

Open a module only when its row fits what the draft or adaptation needs:

| Need | Open | Why |
|---|---|---|
| Converting a prose story or novel chapter into screen scenes cleanly | `references/prose-to-screen-adaptation.md` | Five-step adaptation audit: interiority, open gaps, time compression, mood cues, and dialogue trim |
| Fountain plain-text syntax, sluglines, `<= 4`-line action rhythm, and page math | `references/fountain-and-page-craft.md` | Standard Fountain elements, spec camera discipline, and `scripts/screenplay_tool.py` checks |
| Sequence architecture (feature, TV pilot, short, observational turn), sound, and visual entrances | `references/sequences-and-visual-scenes.md` | Structural containers, enter-late/leave-early trimming, motifs, and offscreen audio |
| Fixing drafts that read like prose, bloat runtime, or flatten the original story | `references/diagnosing-a-screenplay.md` | Symptom-to-repair table and counterfactual tests on visual scenes |
| Spoken subtext, overlap, and differences between stage and screen dialogue | the `dialogue` skill (`.claude/skills/dialogue/references/prose-stage-screen.md`) | Ear, cadence, and trimmed cinematic exchanges |
| Emotional restraint, contrasting ripples, or systemic/non-adversarial scenes | the `emotion-and-circumstance` skill (`.claude/skills/emotion-and-circumstance/SKILL.md`) | Mood-cue transfer and constrained physical agency |
| Keeping open world gaps alive offscreen | the `story-world` skill (`.claude/skills/story-world/references/prose-and-film.md`) | Prose-versus-film implications of offscreen reserve |

```mermaid
flowchart TD
  Q{"What screenwriting task\nare you performing?"}
  Q -->|"Adapting an existing prose story\nor drafting an adaptation map"| M1["references/prose-to-screen-adaptation.md"]
  Q -->|"Checking Fountain syntax, action\nblocks, cues, or runtime math"| M2["references/fountain-and-page-craft.md"]
  Q -->|"Designing sequence spine, sound\ncontrast, or scene cuts"| M3["references/sequences-and-visual-scenes.md"]
  Q -->|"Diagnosing prose leaks, talking\nheads, or sluggish screen pages"| M4["references/diagnosing-a-screenplay.md"]
  Q -->|"Refining spoken subtext\nor screen line length"| DL["the dialogue skill"]
  Q -->|"Calibrating emotional restraint\nand mood cues"| EC["the emotion-and-circumstance skill"]
  Q -->|"Preserving open world gaps"| SW["the story-world skill"]
```

---

## Method

### Adapting a Prose Story or Building a New Screenplay

1. **Carry the shared story spine first.** Verify or import the brief, premise, cast, world, plot, and scene-weave sheets (either directly from Stage 05 when starting in screenplay medium, or imported from a finished prose project via `--from-project`). Never re-invent the story premise without recording the shift in the decisions log.
2. **Build the intermediate adaptation map before writing Fountain scenes (adaptation path).** Run all five steps in `references/prose-to-screen-adaptation.md`:
   - Audit every inner thought, memory summary, and narrator comment -> assign a playable physical action, prop, reaction shot, cut, or deliberate counterpoint voice-over.
   - Audit every open world gap from the `story-world` skill (`.claude/skills/story-world/references/prose-and-film.md`) -> specify visually, trim, or hold in offscreen space and sound.
   - Map narrative time compression (`references/prose-to-screen-adaptation.md`, section 3).
   - Map affective mood cues (`the emotion-and-circumstance skill`, `.claude/skills/emotion-and-circumstance/references/mood-and-maintenance.md`, section 5) into lighting, room acoustics, and prop rhythm.
3. **Structure visual sequences before scene prose.** Pick the medium container in `references/sequences-and-visual-scenes.md` (8-sequence feature spine, TV cold open + act-outs, short-film compression, or four-part observational turn) and check enter-late/leave-early cut points.
4. **Write standard Fountain pages.** Follow `references/fountain-and-page-craft.md`: standard `INT./EXT.` sluglines, concrete present-tense action paragraphs (`<= 4` lines per beat), uppercase first introductions with age/telling physical anchor, lean dialogue checked against the `dialogue` skill (`.claude/skills/dialogue/references/prose-stage-screen.md`), and `[[notes]]` / `[from: ...]` tags cleanly stripped via `clean-view` before cold reading.
5. **Run deterministic validation.** Execute `scripts/screenplay_tool.py` (`check <path> --strict`) and `scripts/workflow_tool.py` (`check-jargon`) to catch internal-cognition verbs in action lines, orphaned parentheticals, wall-of-text blocks, or leaked internal labels before handing pages to Stage 08 critique.

### Diagnosing

1. **Pin the failing symptom on a specific page or scene heading.** State what falls flat — "page reads like prose synopsis", "characters explain feelings aloud", "scenes end five lines too late", "adaptation lost the eerie depth of the prose" (`references/diagnosing-a-screenplay.md`).
2. **Test medium root cause vs. upstream story root cause.** Before rewriting camera cues, check whether the scene weave put scenes in an undramatic order (the `plot` skill, `.claude/skills/plot/SKILL.md`), whether character care was never earned (`character` skill), or whether all characters emote instead of holding weight back (`emotion-and-circumstance` skill).
3. **Offer a rival fix with a real trade-off.** Compare two genuinely different screen solutions — e.g., cutting a spoken explanation and letting an object hold for four beats *versus* keeping one line of wry counterpoint voice-over — and name what each gives up.
4. **Check automated screenplay diagnostics.** Run `scripts/screenplay_tool.py` to check whether action paragraphs exceed 4–6 wrapped lines, whether cognition verbs (`realizes`, `thinks about`, `remembers how`) leaked into action lines, or whether dialogue ratio skews off target for the genre.

<!-- shared: reply-check; carried by: character/SKILL.md, dialogue/SKILL.md, emotion-and-circumstance/SKILL.md, genre/SKILL.md, plot/SKILL.md, screenplay/SKILL.md, story-world/SKILL.md -->
**Before sending, check the notes themselves.** Do it in proportion to the case: a line for a quick note, each step for a full critique. Write in plain everyday cause-and-effect language following `stages/plain-language-guide.md`, with no workshop shorthand or technical jargon: show what happens on the page, what a first-time reader notices or infers, and why this choice works and why not the alternatives. For every proposed fix or choice, state plainly what it gives up or puts at risk (its trade-offs). When a scene already works cleanly (a sound scene), say plainly that there is no important fault (nothing important wrong), quote specific lines that work and explain why, and mark any taste suggestions as optional; never invent ungrounded stock notes ("show, don't tell", "raise the stakes", "add more tension"). For every fault you do raise, quote the specific line of the draft and explain what it fails to do on the page. Where a verdict depends on the writer's aim, give it both ways and ask. When comparing two drafts or versions whose chronology nobody has told you (which draft came first), stay strictly order-neutral: never write as if you knew which came earlier or later, read every comparison sentence to strip order-assuming words ("cuts", "adds", "becomes", "no longer", "the revision", "restore from", "originally"), name at least one setup each version already shows on the page, state which story aim each version serves better, and ask. Test each note: would it fit any story (a stock note: tie it to a quoted line of the draft, or cut it), and would you have been as sure of the opposite? Let the ground show in plain words: point to the draft line (or pitch detail) and explain whether the point comes from an owner theory principle, a craft-book pattern worth questioning (never presented as law), a working workshop reading, or an honest guess. If the writer pushes back on a note, answer it in the reply. If the objection holds up against the page, withdraw or change the note and say why. If the note assumed a fact the writer knows ("she's lying"), turn it into the reader question that fact opens (should the audience catch the lie now?). If the difference is the writer's aim, the aim decides. The reply is the whole record of it; only if the wrong note came from this skill's own text does it go further as a skill correction in the `error-correction` skill.
<!-- /shared -->

---

## Quick version

For a single scene conversion or quick Fountain pass:
1. Cut every action sentence reporting what the camera and microphone cannot perceive directly (`references/prose-to-screen-adaptation.md`).
2. Split any action paragraph over 4 lines into separate focal beats (`references/fountain-and-page-craft.md`).
3. Cut the first two greeting lines and last polite closing line of each scene (`references/sequences-and-visual-scenes.md`).
4. Run `scripts/screenplay_tool.py` (`check <file>.fountain --strict`) to verify zero structural or inner-cognition leaks.

---

## Traps

- **Dumping inner monologue into action blocks.** "She wonders whether her father ever meant the apology" looks crisp on the line and stops dead on set — an actor cannot act a subordinate mental clause without a playable deed, prop, or reaction turn.
- **Over-specifying open prose gaps.** Showing the monster clearly on screen or drafting full blueprints shrinks the implied world; leave mystery inside offscreen footsteps, half-heard radio static, or blocked doorways (`story-world` skill).
- **Directing camera shots from the spec script.** Filling pages with `PAN TO`, `ZOOM IN`, and lens sizes interrupts visual flow unless a true cut point turns on reveal timing; imply focus through new action paragraphs instead.
- **Adapting scene-by-scene without compressing summary.** Five prose chapters covering two silent winters belong in one taut three-shot sequence anchored to an aging object, not fifteen repetitive hallway scenes.
