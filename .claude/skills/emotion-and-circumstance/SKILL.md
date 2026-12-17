---
name: emotion-and-circumstance
description: Elicit and sustain the full spectrum of human emotions across time (grief, joy, humour, intimacy, shame, guilt, anger, awe, and mixed adult feeling), prevent reader numbness through mood cues and contrasting ripples, and build or diagnose stories across systemic, chronic, domestic, ensemble, cultural, and non-adversarial circumstances.
---

# Emotion and Circumstance

Use this skill when deciding **how a story moves the reader beyond fear and suspense**, how it **keeps feeling alive over long stretches**, or how it works when **the central pressure is not a one-on-one duel** (institutional/economic systems, chronic illness or caregiving, everyday family rituals, multi-generational ensembles, or quiet observational structures). Grounded in [the Affective Resonance theory](../../../sources/affective-resonance-theory.md) and [the Circumstance and Agency theory](../../../sources/circumstance-and-agency-theory.md).

**Words used in one sense only.** **Resonance** is felt emotion produced by `Bond × Appraisal × Restraint × Mood` — audiences feel when care meets a specific turn in what matters, held with enough restraint that they carry the unspent weight, inside a prepared emotional climate. **Appraisal** covers five silent judgements (goal shift, responsibility, finality, room to act, dignity/norm). **Mood cues** are small recurring sensory and rhythmic signals that hold an emotional climate open between spikes. The **dominant thread** is the steady main emotional current; **contrasting ripples** are brief opposite feelings (dry humour inside grief, mortality inside joy) that defeat numbness. A **regime of circumstance** is where central pressure genuinely lives; **constrained agency** covers the seven concrete ways people act inside narrow margins; **display baseline** is what a community treats as ordinary composure versus open confrontation.

---

## Where to look, and when

Open a reference module only when its row matches the craft question:

| Need | Open | Why |
|---|---|---|
| Building or fixing grief, joy, humour, longing, shame, guilt, anger, awe, or mixed adult emotion | `references/emotional-spectrum.md` | Appraisal switches, four audience channels, and failure/rival checks per family |
| Preventing emotional flatness, melodrama, or reader numbness over chapters/acts | `references/mood-and-maintenance.md` | Mood-cue chains, dominant current vs. contrasting ripples, expressive restraint, object anchors |
| Systemic bureaucracy, chronic illness/caregiving, domestic rituals, ensembles, cultural manners, or non-adversarial turning | `references/diverse-circumstances.md` | Six regimes of circumstance, seven forms of constrained agency, and display baselines |
| Character care itself is weak (nobody worries or misses yet) | the `character` skill (`.claude/skills/character/SKILL.md`) | The ladder of care and the ten character levers |
| Scene causality, reveal timing, or pure suspense mechanics | the `plot` skill (`.claude/skills/plot/SKILL.md`) | Gap scheduling, knowledge positions, and anticipation rungs |
| World plausibility, baseline departures, or medium shift to screen | the `story-world` skill (`.claude/skills/story-world/SKILL.md`) or the `screenplay` skill (`.claude/skills/screenplay/SKILL.md`) | World departures and visual/sonic translation |

```mermaid
flowchart TD
  Q{"What emotional or circumstantial\ncraft problem are you solving?"}
  Q -->|"Eliciting grief, joy, humour, love,\nshame, guilt, anger, awe, or mixed states"| M1["references/emotional-spectrum.md"]
  Q -->|"Preventing numbness, melodrama,\nor abrupt tonal whiplash"| M2["references/mood-and-maintenance.md"]
  Q -->|"Systemic, chronic, domestic, ensemble,\ncultural baseline, or four-part turn"| M3["references/diverse-circumstances.md"]
  Q -->|"Character care missing before\nfeelings can land"| CH["the character skill"]
  Q -->|"Reveal order or anticipation\nis what broke"| PL["the plot skill"]
  Q -->|"Translating inner feeling and mood\ninto image and sound"| SC["the screenplay skill"]
```

---

## Method

### Building

1. **Name the regime of circumstance before importing a fight.** Open `references/diverse-circumstances.md`, section 1. State honestly whether the central pressure is interpersonal duel, impersonal institution/economics, chronic reality, domestic ritual, collective ensemble, or observational contrast. Never bolt on a cartoon villain just to imitate action-movie momentum.
2. **Inventory real room to move and display baselines.** Pick which of the seven forms of constrained agency (refusal, endurance, caretaking, code-switching, witness, ritual maintenance, or direct pursuit) remain open without breaking the world's logic (`references/diverse-circumstances.md`, sections 2–3).
3. **Check care before choosing emotional peaks.** Confirm which rung the audience holds toward each lead in the `character` skill (`.claude/skills/character/SKILL.md`). Zero bond produces spectacle instead of feeling.
4. **Select the dominant emotional thread and two contrasting ripples.** Choose one steady current from the eight families (`references/emotional-spectrum.md`, sections 1–4) plus brief opposite ripples (`references/mood-and-maintenance.md`, section 2) so long stretches stay alive.
5. **Lay mood cues three beats ahead and anchor memory in objects.** Plant small concrete habits, objects, light, or verbal rhythms early (`references/mood-and-maintenance.md`, sections 1 and 4). When the turn lands, shift the **appraisal** through behaviour or what a character holds back — never announce "she felt a pang of grief."
6. **Check where restraint beats speech.** Identify the peak beat where a character tries *not* to break inside an ordinary task (`references/mood-and-maintenance.md`, section 3) and test one alternative ending cost so the emotional residue lingers honestly.

### Diagnosing

1. **Pin the flat or false beat on the page.** Name the reader symptom ("melodramatic", "numbingly bleak", "cardboard boss", "hero reads passive", "joke breaks tension", "guilt reads like simple fear of getting caught"). If the writer did not name a line or scene, state what you assume first.
2. **Separate Bond failure from Appraisal, Mood, Restraint, or Circumstance failure.** Don't prescribe "cry more" when the scene never built shared routine; don't prescribe "give him a fistfight" when the premise lives inside chronic caretaking.
3. **Build the rival diagnosis and test the cheaper move.** Offer at least two incompatible explanations — e.g., (a) grief feels hollow because characters weep too explicitly (`Restraint` low -> transfer weight into a routine task), versus (b) grief feels hollow because shared habit was never shown (`Miss`-rung `Bond` missing -> add one concrete pre-loss scene or shared object). Show what each edit fixes or risks breaking.
4. **Verify against the theory source words.** Re-read the exact section in `references/emotional-spectrum.md`, `references/mood-and-maintenance.md`, or `references/diverse-circumstances.md` (and [the Affective Resonance theory](../../../sources/affective-resonance-theory.md) / [the Circumstance and Agency theory](../../../sources/circumstance-and-agency-theory.md)) before stating any rule.
5. **Deliver plain-English advice and hand off when upstream owns it.** State what already works on the page, give concrete scene moves without specialist labels unless defined, name one clear cost of taking your fix, and hand off to `character`, `plot`, `story-world`, or `screenplay` when the root cause lives there.

<!-- shared: reply-check; carried by: character/SKILL.md, dialogue/SKILL.md, emotion-and-circumstance/SKILL.md, genre/SKILL.md, plot/SKILL.md, screenplay/SKILL.md, story-world/SKILL.md -->
**Before sending, check the notes themselves.** Do it in proportion to the case: a line for a quick note, each step for a full critique. Write in plain everyday cause-and-effect language following `stages/plain-language-guide.md`, with no workshop shorthand or technical jargon: show what happens on the page, what a first-time reader notices or infers, and why this choice works and why not the alternatives. For every proposed fix or choice, state plainly what it gives up or puts at risk (its trade-offs). When a scene already works cleanly (a sound scene), say plainly that there is no important fault (nothing important wrong), quote specific lines that work and explain why, and mark any taste suggestions as optional; never invent ungrounded stock notes ("show, don't tell", "raise the stakes", "add more tension"). For every fault you do raise, quote the specific line of the draft and explain what it fails to do on the page. Where a verdict depends on the writer's aim, give it both ways and ask. When comparing two drafts or versions whose chronology nobody has told you (which draft came first), stay strictly order-neutral: never write as if you knew which came earlier or later, read every comparison sentence to strip order-assuming words ("cuts", "adds", "becomes", "no longer", "the revision", "restore from", "originally"), name at least one setup each version already shows on the page, state which story aim each version serves better, and ask. Test each note: would it fit any story (a stock note: tie it to a quoted line of the draft, or cut it), and would you have been as sure of the opposite? Let the ground show in plain words: point to the draft line (or pitch detail) and explain whether the point comes from an owner theory principle, a craft-book pattern worth questioning (never presented as law), a working workshop reading, or an honest guess. If the writer pushes back on a note, answer it in the reply. If the objection holds up against the page, withdraw or change the note and say why. If the note assumed a fact the writer knows ("she's lying"), turn it into the reader question that fact opens (should the audience catch the lie now?). If the difference is the writer's aim, the aim decides. The reply is the whole record of it; only if the wrong note came from this skill's own text does it go further as a skill correction in the `error-correction` skill.
<!-- /shared -->

---

## Quick version

When a question is small and self-contained (a single flat beat, an awkward joke inside serious stakes, or checking whether a character in an unjust system looks passive):

1. Locate the exact appraisal shift (`references/emotional-spectrum.md`): what changed in what the character values, and who caused it?
2. Ask what the character is trying *not* to show during a physical task (`references/mood-and-maintenance.md`).
3. Measure the character's action against their real degrees of freedom (`references/diverse-circumstances.md`), not a generic action hero.
4. Give one concrete change on the page plus its visible trade-off.

---

## Traps

- **Naming feelings instead of triggering appraisals.** Writing "he felt lonely and ashamed" tells the reader what actor cue wasn't dramatized. Show exposure before valued eyes (shame) or an empty second mug left on the drying rack (grief).
- **Forcing solemnity everywhere.** Treating serious drama as uninterrupted bleakness dulls the reader's nervous system inside twenty pages. Let small dry humour, practical errands, or brief pride refresh the surface.
- **Inventing a comic-book villain for a systemic story.** Turning a housing waitlist, hospital triage policy, or class divide into one sadistic clerk shrinks real social tragedy into an easy fantasy punch-out.
- **Calling constrained agency "passivity."** Refusing an unfair signature, shielding a child's bedtime ritual during grief, or code-switching safely through hostile checkpoints are high-stakes active choices when the margins of the world allow no charge.
- **Judging restrained cultures or households as "underwritten."** Measure what a pause or unpoured cup of tea weighs against the story's own manners (`implied-world-theory.md` baseline + display baseline).
