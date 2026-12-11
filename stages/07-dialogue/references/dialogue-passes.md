# Dialogue Passes

*Sources: John Truby, The Anatomy of Story (writing three tracks of dialogue as separate passes), and Robert McKee, Dialogue (character-by-character scene questions answered before, during, and after drafting), combined into a self-contained drafting guide in plain English; grounded in the dialogue craft guide and the four frozen owner theories in [sources/README.md](../../../sources/README.md).*

**What is already in the craft guides, and not repeated here.** The dialogue craft guide's Building procedure (steps 1 to 7 in [.claude/skills/dialogue/SKILL.md](../../../.claude/skills/dialogue/SKILL.md)) is the core method. Its modules already hold talk as action, whom a line is aimed at, the said, unsaid, and unsayable, subtext, and exposition ([what-dialogue-does.md](../../../.claude/skills/dialogue/references/what-dialogue-does.md)); voice, "never says" rules, shared background, and key words ([voice.md](../../../.claude/skills/dialogue/references/voice.md)); beats, turns, the layers of an exchange, where a line's decisive word lands, economy, and silence ([line-and-scene-design.md](../../../.claude/skills/dialogue/references/line-and-scene-design.md)); and common dialogue flaws with concrete fixes ([flaws-and-fixes.md](../../../.claude/skills/dialogue/references/flaws-and-fixes.md)). This guide adds the order of the three passes (Section 1), the self-contained eight scene questions (Section 2), insider shorthand discipline (Section 3), and the output format (Section 4).

Contents: 1 The passes. 2 The scene's questions. 3 What insiders leave unsaid. 4 What the output holds.

## 1. The passes

The three layers of an exchange are detailed in [line-and-scene-design.md](../../../.claude/skills/dialogue/references/line-and-scene-design.md) (story move, moral clash, and returning key words). Drafting these layers in separate passes keeps each pass focused on a single job, because moral tension and recurring words only land once the underlying action moves already work. Starting from Stage 06's action draft (`projects/<slug>/artifacts/scenes-vN.md`), where every beat already names its move:

1. **Carry out each move.** Give each beat the words (or silence) that execute what its move demands, and nothing extra.
2. **Let values collide where the moral line falls.** Where Stage 02's moral line or a real clash of values enters this scene, let characters dispute what is right—and only when someone has something real riding on the outcome (otherwise the exchange turns into a lecture; see [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md)).
3. **Place the returning words.** Weave in the recurring words and phrases called for by Stage 03's symbols and the cast's key words, bringing each back in a changed situation so its meaning deepens ([voice.md](../../../.claude/skills/dialogue/references/voice.md)).
4. **Test each voice alone.** Read one character's lines by themselves from top to bottom: could any line be handed to another speaker without changing its rhythm, vocabulary, or edge? ([voice.md](../../../.claude/skills/dialogue/references/voice.md))

## 2. The scene's questions

Before writing spoken lines, answer a focused set of questions from the character's point of view—then revisit them halfway if the scene resists, and once more after the talk is drafted, because writing one pass often exposes an assumption in earlier beats. Record any answer that changes the scene on Stage 06's scene card or in `projects/<slug>/NOTES.md`.

**The eight scene questions (self-contained checklist):**
1. **Immediate scene want:** What does this character want from this listener *right now*—concrete enough that getting it would end the scene—and how does it serve their larger story want?
2. **Obstacle and risk:** What blocks them in this moment—the listener's competing want, the physical setting, or a relationship, job, or reputation they cannot afford to break?
3. **Said, withheld, and unspoken:** What will they say openly, what do they know and hold back (and what fear, shame, or tie keeps it down), and what deeper urge pushes them even if they would never admit it?
4. **Who knows what:** What does this speaker know, what does the listener know, and is the reader ahead of them, learning alongside them, or kept waiting—without leaking any fact ahead of Stage 04's reveal order?
5. **Reader investment:** Does the reader already care about at least one speaker here? If not, strengthen character investment through action or earlier scenes first—dialogue alone cannot order sympathy ([bond-theory.md](../../../sources/bond-theory.md)).
6. **Tactic shifts:** What concrete move (*-ing* verb) does each line execute, and when the first tactic fails, how does the speaker switch tactics instead of repeating the same push in different words?
7. **Voice and boundaries:** How do this character's background, knowledge, current pressure, and "never says" rules shape their word choice, sentence length, and silence—and would any line still fit if handed to another character?
8. **The turn and the landing:** Which exact line or silence flips what is at stake in the scene, and does the closing line leave a live pull into the next scene?

**Proportion:** For a major turning scene, run these eight questions for *every* character in the scene—not only the driver—and re-check once the dialogue is drafted. For a brief connective scene, one pass with the driver is enough. Match the depth of speaker-swap and remove tests to the scene's weight ([.claude/skills/dialogue/SKILL.md](../../../.claude/skills/dialogue/SKILL.md), Building step 7).

## 3. What insiders leave unsaid

People who share a trade, family, or long history say far less to each other—detailed under shared background in [voice.md](../../../.claude/skills/dialogue/references/voice.md). How much each group in this story leaves unspoken was set with the world in Stage 03 ([world-and-symbols-worksheet.md](../../03-world-and-symbols/references/world-and-symbols-worksheet.md), the guidance on how much each group says aloud). Hold to that level:
- When the reader genuinely must understand something insiders would never spell out to one another, look first for someone in the scene with a real reason to ask or get it wrong.
- Leave passing world shorthand unexplained whenever the reader does not need to decode it to follow the scene's action or stakes—unexplained insider terms make the world feel lived-in rather than staged for tourists.

## 4. What the output holds

Save the spoken draft as `projects/<slug>/artifacts/draft-vN.md` (`draft-v1.md` built from Stage 06's `scenes-vN.md`, or `draft-v(N+1).md` when revising a brought-in `draft-vN.md`; for a long work, split with the part suffix **after** `-vN`: `draft-vN-act1.md`, `draft-vN-ep03.md`, `draft-vN-ch01.md`, or `draft-vN-part1.md`, keeping every file under `100,000` bytes). Keep scene notes, any notes on which scene questions reshaped a beat, optional internal source-trace comments, and the trailing `## Verify` block strictly inside `projects/<slug>/artifacts/`, and strip them with `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view` before Stage 08 critique or human-facing delivery ([stages/plain-language-guide.md](../../plain-language-guide.md#4-stripping-internal-drafting-markers-before-delivery)).
