# Fountain Formatting and Screenplay Page Craft

StoryTest drafts screenplays in plain-text **Fountain** (`.fountain`), an open human-readable plain-text screenplay format directly importable into Final Draft, Highland, Fade In, and Beat, diffable by `git`, editable by `stages/09-revision/scripts/apply_exact_edits.py`, and checked deterministically by `scripts/screenplay_tool.py`.

---

## 1. Title Page and Scene Headings (Sluglines)

### Title page
Starts at line 1 with optional colon keys before a blank line:
```fountain
Title: Salt and Tide
Credit: Adapted from the short story
Author: Workshop Draft
```
Avoid workshop jargon or spoilers on title lines.

### Scene headings
- Standard prefixes (must be surrounded by blank lines and uppercase): `INT.`, `EXT.`, `INT./EXT.`, `I/E`, or `EST.`
- Format: `PREFIX. SPECIFIC LOCATION - TIME OF DAY` (e.g., `INT. HARBOURMASTER OFFICE - NIGHT`, `EXT. BREAKWATER - CONTINUOUS`).
- Keep `TIME OF DAY` explicit (`DAY`, `NIGHT`, `DAWN`, `DUSK`, `MORNING`, `CONTINUOUS`, `MOMENTS LATER`) so production lighting and mood continuity stay unmistakable.
- Forced scene headings start with a single leading dot (`.FLASHBACK - SUMMER PIER` or `.MONTAGE - WINTER REPAIRS`). Never use bare uppercase lines without `.` when naming structural shots or mini-slugs (`THE SHED DOOR` alone can look like an action line; prefer `.THE SHED DOOR` if acting as a sub-header).

---

## 2. Action Paragraphs: Present Tense, Observable, and Lean

- **Always present tense, active third person:** Write what happens now in front of the lens and boom mic ("Mara lifts the brass barometer. Hairline crack across the dial.") — never past tense ("was wiping") and never passive ("the door is slowly opened by someone").
- **Keep each action block <= 4 lines (white space carries pacing):** Long unbroken blocks slow the eye and mimic prose paragraphs rather than screen rhythm. Break whenever attention shifts from room -> hand -> reaction. Note: `scripts/screenplay_tool.py check` warns above 6 wrapped lines and `--strict` fails above 10 wrapped lines.
- **No inner thoughts in action lines:** Never write "he remembers", "she realizes that", "Tomas feels a sharp pang of guilt", or "for twenty years she had avoided this room." Replace every invisible cognition verb with observable behaviour, object contact, silence, or timing (`references/prose-to-screen-adaptation.md`).
- **First character introductions:** Uppercase the character's name once on first visual entrance, with age or telling physical silhouette/habit rather than biography ("MARA (40s), wool cuffs frayed to string, checks the lock before touching the kettle.").

---

## 3. Character Cues, Dialogue, Parentheticals, and Transitions

- **Character cues:** Uppercase name on its own line preceded by a blank line (`MARA`, `MARA (O.S.)`, `MARA (V.O.)`, `TOMAS (CONT'D)`), followed immediately (no blank line unless intentionally holding two literal spaces `  `) by parenthetical or spoken lines.
  - `(V.O.)` = Voice-Over (narrator, letter read over images, memory outside the scene).
  - `(O.S.)` = Offscreen (physically present nearby inside the scene — behind a door, outside a window, in the next room).
- **Dialogue discipline:** Trim speech until only what *cannot* be played silently remains (`the dialogue skill`, `.claude/skills/dialogue/references/prose-stage-screen.md`). An uninterrupted speech over 4–5 lines needs active counter-business from the listener or the visual action.
- **Parentheticals:** Only for essential delivery contradiction or who a line addresses inside a crowded room: `(quietly)`, `(to the apprentice)`, `(beat)`. Keep brief (`<= 12` words); never smuggle multi-line stage blocking or inner psychology inside parentheses. Never place a stage direction parenthetical outside a character dialogue block (only `(beat)` / `(pause)` / `(silence)` stands meaningfully inside dialogue breaks).
- **Dual dialogue:** Append a trailing caret `^` to the second simultaneous speaker cue (`TOMAS ^`). Use sparingly for real overlapping interruption.
- **Transitions:** Right-aligned uppercase transitions ending in `TO:` (`CUT TO:`, `MATCH CUT TO:`, `SMASH CUT TO:`) or forced `> PRE-LAP:` belong only at genuine rhythm or time shifts — never `CUT TO:` between every normal scene.

---

## 4. Spec-Script Camera Discipline and Page-Per-Minute Math

- **Imply focus instead of barking camera moves:** Start a new short action block or write what crosses frame ("Water creeps under the sill.") instead of `CLOSE UP ON WATER` or `DOLLY IN TO MARA` unless exact framing shifts plot meaning.
- **Page & runtime balance:** Standard Courier layout maps roughly **55 vertical Courier lines to 1 page**, and **1 page to ~1 minute of screen time**:
  - Short film: ~3–15 pages
  - Half-hour comedy / dramedy pilot: ~28–38 pages
  - One-hour drama pilot: ~50–65 pages
  - Feature screenplay: ~90–115 pages
- **Workshop markers & verification:** Keep development traceability notes in Fountain `[[inline note]]` or `[from: ...]` tags (or `## Verify` at the bottom), strip before cold reading with `scripts/workflow_tool.py clean-view` or `scripts/screenplay_tool.py clean-view`, and validate via:
  - `scripts/screenplay_tool.py check <file>.fountain --strict --json`
  - `scripts/screenplay_tool.py stats <file>.fountain --json`
  - Note StoryTest's strict per-file limit (`< 100,000` bytes): split long features or episodes by act or episode (`screenplay-v1-act1.fountain`, `screenplay-v1-act2.fountain`) before approaching the ceiling.
