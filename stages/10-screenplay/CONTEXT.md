# Stage 10: Screenplay & Story-to-Screen Adaptation

Draft playable, production-clean **Fountain** (`.fountain`) screenplay pages either by **converting an existing prose story cleanly** (`story-to-screenplay` mode or a finished Stage `09` prose project) or **directly from a shared story spine** (`Medium: screenplay` from Stage `05` `scene-weave-vN.md` or optional Stage `06` physical blocking).

## Inputs

- Read `STATE.md`, `NOTES.md`, `DECISIONS.md`, and `artifacts/brief-v1.md` first (plus `PROPOSALS.md` in `story-to-screenplay` mode).
- **Path A — Adaptation from prose (`story-to-screenplay` mode):**
  - Read `artifacts/source-story-v1.md` (clean prose imported via `scripts/workflow_tool.py init <slug> --mode story-to-screenplay --from-project <story-slug>` or saved from the supplied manuscript).
  - Read any imported upstream sheets if present (`premise-vN.md`, `cast-vN.md`, `world-vN.md`, `plot-vN.md`, `scene-weave-vN.md`).
- **Path B — Direct screenplay (`Medium: screenplay`):**
  - Read the latest `scene-weave-vN.md`, `cast-vN.md`, `world-vN.md`, `plot-vN.md`, and optional `scenes-vN.md`.
- Open the [Screenplay craft skill](../../.claude/skills/screenplay/SKILL.md) (especially [adaptation method](../../.claude/skills/screenplay/references/prose-to-screen-adaptation.md), [Fountain page craft](../../.claude/skills/screenplay/references/fountain-and-page-craft.md), and [sequences and visual scenes](../../.claude/skills/screenplay/references/sequences-and-visual-scenes.md)) plus [Emotion and Circumstance](../../.claude/skills/emotion-and-circumstance/SKILL.md) and [dialogue screen craft](../../.claude/skills/dialogue/references/prose-stage-screen.md).
- Read this stage's [Screenplay and adaptation worksheet](references/screenplay-and-adaptation-worksheet.md).

## Process

1. **Confirm medium budget and sequence container.** Record in `NOTES.md` whether the target is a short film (~3–15 pages), half-hour episode (~28–38p), one-hour pilot (~50–65p), or feature (~90–115p), along with visual sequence groupings or four-part observational turns (`references/screenplay-and-adaptation-worksheet.md`).
2. **Build `artifacts/adaptation-map-vN.md` (mandatory on prose-to-screenplay transitions; skip only on original non-adapted scripts):**
   - **Interiority & commentary audit:** Convert every prose inner reflection, memory summary, and editorial comment into playable physical behaviour, prop contact, silence, reaction timing, or rare counterpoint voice-over `(V.O.)`.
   - **Implied-world open-gap audit:** For each prose mystery or wonder gap, record an explicit handling decision: visually specify, cut, or preserve offscreen/in sound so cinema does not flatten the world.
   - **Time compression & scene merges:** Collapse summary time into real-time scenes, montage, match cuts, sound pre-laps (`J-cuts`/`L-cuts`), or merged minor functions.
   - **Mood-cue & restraint transfer:** Translate prose voice climate into room light, acoustic textures, contrasting emotional ripples, and physical composure under load.
3. **Draft `artifacts/screenplay-vN.fountain` in clean plain-text Fountain:**
   - Include standard Title Page keys (`Title:`, `Credit:`, `Author:`).
   - Use standard uppercase `INT.` / `EXT.` / `INT./EXT.` sluglines with explicit time-of-day (`- DAY`, `- NIGHT`, `- DAWN`, etc.).
   - Write present-tense observable action in short `<= 4`-line visual beats; introduce speakers in uppercase on first sight with age/visual silhouette; keep parentheticals brief and playable; trim greetings and polite exits.
   - Hold development notes inside Fountain `[[inline notes]]` or `[from: ...]` tags (or a trailing `## Verify` block) so `clean-view` strips them completely before Stage `08` cold reading.
   - If the screenplay approaches `100,000` bytes (feature length), split cleanly into `screenplay-v1-act1.fountain`, `screenplay-v1-act2.fountain`, `screenplay-v1-act3.fountain` (with at least `artifacts/screenplay-v1-act1.fountain` or part files linked in `STATE.md`).

## Outputs

- `artifacts/adaptation-map-vN.md` (for every `story-to-screenplay` adaptation).
- `artifacts/screenplay-vN.fountain` (or split act/episode `.fountain` files keeping every file `< 100,000` bytes).
- Updated `DECISIONS.md` logging any major structural compressions, merged characters, or offscreen gap rulings.

## Verify

1. Run deterministic Fountain syntax, inner-cognition leak, and action-block checks:
   ```bash
   python3 -B scripts/screenplay_tool.py check projects/<slug>/artifacts/screenplay-vN.fountain --strict --json
   python3 -B scripts/screenplay_tool.py stats projects/<slug>/artifacts/screenplay-vN.fountain --json
   ```
2. Strip internal notes into a clean cold-reader copy before handoff:
   ```bash
   python3 -B scripts/workflow_tool.py clean-view projects/<slug>/artifacts/screenplay-vN.fountain --output projects/<slug>/critiques/clean-round-1.fountain
   ```
3. Confirm in `## Verify` (before stripping for delivery) that:
   - Zero internal thought or memory prose remains inside action paragraphs.
   - Every essential open gap from `source-story-v1.md` / `world-vN.md` is intentionally placed onscreen, cut, or held offscreen.
   - Emotional restraint and contrasting ripples match `brief-v1.md` without named-feeling announcements.
   - Target byte size is strictly `< 100,000` bytes.

## Checkpoints & Handoff

- **Human pause checkpoint (interactive mode or structural fork):** Pause before drafting if converting prose to screen requires merging characters, cutting a whole storyline, or picking an incompatible ending frame (`PROPOSALS.md` / `OPEN_QUESTIONS.md`); record the choice in `DECISIONS.md`.
- **Update `STATE.md`:** Record `artifacts/adaptation-map-vN.md` and `artifacts/screenplay-vN.fountain` in `Active Artifacts`, mark upstream dependencies cleanly, and set `Next Action`.
- **Next stage:** Always hand off to [Stage 08 Critique](../08-critique/CONTEXT.md) (`08-critique`) for the four-lens cold reading of the stripped `.fountain` script (`critiques/clean-round-k.fountain`), followed by surgical iteration through [Stage 09 Revision](../09-revision/CONTEXT.md).
