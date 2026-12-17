# How the Stages Work

Every stage playbook in StoryTest shares the operational rules below so each rule has one clear home. This guide implements the single-agent workflow defined in [WORKFLOW.md](../WORKFLOW.md), grounded in [docs/research-foundations.md](../docs/research-foundations.md), delivered in everyday prose per [plain-language-guide.md](plain-language-guide.md), and enforced by [scripts/workflow_tool.py](../scripts/workflow_tool.py).

Contents: 1 Progressive context tiers. 2 Operating modes, run cycle, and ambiguity recovery. 3 Run controls: unaided default, interactive, and spoiler-free modes. 4 Non-overwriting versions, staleness, and file size ceiling. 5 Single-agent clean-room critique, revision, and convergence. 6 Internal verification vs. clean deliverables. 7 Tracking human edits. 8 Hard prohibitions. 9 Workspace files, stage output map, and automated CLI tooling.

---

## 1. Progressive Context Tiers

A single assistant produces stronger long-form story work when each step loads only the files that step actually needs, in a predictable order from general to project-specific:

| Tier | Role | Where It Lives | Same for Every Run? |
| --- | --- | --- | --- |
| 1 | Entry charter and non-negotiable guardrails | [CLAUDE.md](../CLAUDE.md) | Yes |
| 2 | Request router and operational state machine | [CONTEXT.md](../CONTEXT.md), [WORKFLOW.md](../WORKFLOW.md) | Yes |
| 3 | Shared stage rules, plain-language guide, standing preferences, and stage playbooks | `stages/how-stages-work.md`, [plain-language-guide.md](plain-language-guide.md), [_config/writer.md](../_config/writer.md), and `stages/01`–`10` | Yes (except [_config/writer.md](../_config/writer.md), which the writer may edit anytime) |
| 4 | Craft guides and frozen owner theories | `.claude/skills/` and [sources/README.md](../sources/README.md) (`sources/*.md`) | Yes — read-only during a story run |
| 5 | Isolated per-story project workspace | `projects/<slug>/` | No — every story gets its own folder |

Tiers 1 through 4 are the reusable craft workshop; Tier 5 (`projects/<slug>/`) holds the active story's notes, drafts, critiques, and deliverables. Never write project files inside `stages/` or any stage subfolder. One cross-run ledger bridges the two: [owner-edits.md](owner-edits.md) logs post-handover human edits as observational data so recurring adjustments can improve a stage playbook over time.

**Reading scope and one legitimate exception.** Each stage's `## Inputs` table names the exact craft guides and theory passages to load. The sole exception is the once-per-conversation full-read rule for the six frozen owner theories in `sources/` ([implied-world-theory.md](../sources/implied-world-theory.md), [gap-theory-of-narrative.md](../sources/gap-theory-of-narrative.md), [anticipation-theory.md](../sources/anticipation-theory.md), [bond-theory.md](../sources/bond-theory.md), [affective-resonance-theory.md](../sources/affective-resonance-theory.md), and [circumstance-and-agency-theory.md](../sources/circumstance-and-agency-theory.md)) when a craft skill asks for a full first reading before later selective checks. All stage worksheets and craft skills are 100% self-contained in the workshop's own plain words—no local reference books are ever required to run or verify a stage.

---

## 2. Operating Modes, Run Cycle, and Ambiguity Recovery

A *run* is one story project moving through its active stages inside `projects/<slug>/`, initialized with a lowercase hyphenated slug (for example, `harbor-watch`) via `scripts/workflow_tool.py init`. StoryTest supports five operating modes (detailed in [WORKFLOW.md](../WORKFLOW.md#2-five-operating-modes)):

- **`new-story`**: Build a story blueprint or draft from an idea, logline, theme, or brief across Stages `01`–`05`, then `06`–`07` for prose (or Stage `10` when `Medium: screenplay`), then iterate through Stages `08` and `09`.
- **`revise-draft`**: Improve, tighten, or restructure a writer-supplied draft while preserving author voice and sacred lines (Stage `01` brief & preservation record -> Stage `08` clean-room diagnosis -> `>= 3` orthogonal revision proposals in `PROPOSALS.md` -> Stage `09` surgical edits <-> Stage `08`).
- **`story-to-screenplay`**: Adapt an existing prose story (seeded from an active project via `--from-project <slug>` or supplied prose `source-story-v1.md`) into an actors-and-camera Fountain screenplay (Stage `01` brief & adaptation proposals -> Stage `10` adaptation map & `.fountain` draft -> Stages `08` and `09`).
- **`craft-diagnosis`**: Audit a specific craft problem or manuscript without rewriting the entire piece (Stage `01` scope -> Stage `08` clean-room diagnosis -> Stage `09` targeted sample fixes and trade-offs).
- **`compare-drafts`**: Weigh two supplied versions side by side, strictly order-neutral when chronology is unknown (Stage `01` pin both drafts -> Stage `08` four-lens comparison -> `PROPOSALS.md` with Version A, Version B, and a concrete Hybrid or third path).

### Graceful Missing-Draft Boundary

If the writer asks for `revise-draft`, `craft-diagnosis` (of an existing text), `compare-drafts`, or `story-to-screenplay` without supplying the required draft(s), source story, or existing project (`--from-project`), **stop cleanly before initializing a fake workspace**. Name the exact draft file(s), passed prose, or `--from-project <slug>` needed—never invent, reconstruct, or hallucinate user prose—and note that you can run `new-story` unaided instead if they want fresh drafting from an idea.

### Standard Stage Execution Cycle

At every active stage, the single assistant:

1. **Reads current state and notes.** Inspect `projects/<slug>/STATE.md` and `projects/<slug>/NOTES.md` (and verify versions/staleness with `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug>`).
2. **Loads only the active stage's inputs.** Read the active stage's `CONTEXT.md`, its worksheet under `references/`, and the specific craft guides and frozen theory passages listed in its `## Inputs` table.
3. **Runs or updates Subject & Domain Research.** Ground real-world professions, institutions, physical settings, history, or material limits under `## Domain & Subject Research` in `projects/<slug>/NOTES.md` (especially in Stages `01` and `03`) so details feel lived-in rather than generic.
4. **Works through `## Process` in order.** Follow every numbered step, recording major creative trade-offs in `DECISIONS.md` and reversible defaults in `OPEN_QUESTIONS.md`.
5. **Writes versioned working artifacts and updates state.** Save new versions under `projects/<slug>/artifacts/` (never overwriting older versions), record consistency checks in each working artifact's `## Verify` section, and update `STATE.md` and `NOTES.md`.
6. **Advances unaided (or pauses only in `interactive` mode).** Under the default `unaided` run mode, move directly to the next active stage. Pause for writer review only when `Run Mode: interactive` is active.

### Two-Tier Ambiguity Recovery

When a request leaves details open, recover cleanly without halting for an upfront questionnaire:

- **Tier 1 (minor missing details — length, medium, format texture):** Adopt concrete, reversible working assumptions from [_config/writer.md](../_config/writer.md), record them in `projects/<slug>/NOTES.md` (`## Working Assumptions`) and `projects/<slug>/OPEN_QUESTIONS.md` (`## Handled Unaided via Reversible Assumptions`), and keep going.
- **Tier 2 (major creative forks — ending tone, narrator angle, reveal timing, revision scope):** Do not stall or guess silently. Lock 2–3 independent structural axes in `NOTES.md` (`## Design-Space Axes`) and develop **at least 3 genuinely orthogonal proposals** in `projects/<slug>/PROPOSALS.md` (with unique axis coordinates and genuinely distinct approaches, never cosmetic variants).

### Revising an Existing Draft (`revise-draft` / Draft-In Runs)

When the writer supplies an existing draft to Stage `01`:

- **Baseline preservation and Voice & Preservation Record:** Copy the untouched baseline verbatim to `projects/<slug>/artifacts/draft-v1.md` (splitting into `-part1.md`, `-part2.md`, ... if approaching `100,000` bytes). Measure the **Voice and Preservation Record** directly from `draft-v1.md` using `PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --count projects/<slug>/artifacts/draft-v1.md` and write it into `projects/<slug>/artifacts/brief-v1.md` (see [premise-worksheet.md](01-brief-and-premise/references/premise-worksheet.md) section 2).
- **Never skip rivals in draft-in runs:** Even when revising a supplied draft, Stage `01` and `PROPOSALS.md` MUST develop **at least 3 genuinely orthogonal revision proposals** mapped onto structural axes (for example, *Revision Scope*, *Pacing Engine*, or *Information Timing*) so the writer can weigh concrete strategies and trade-offs.
- **Running planning stages (`02`–`07`) on a supplied draft:** When a revision targets one specific craft layer (such as tightening cast dynamics in Stage `02` or world grounding in Stage `03`), `projects/<slug>/artifacts/draft-vN.md` stands in for any earlier planning sheets that were never built. State at the top of the artifact that it builds on `draft-vN.md`, update only the requested layer, and verify against `draft-vN.md` and `brief-vN.md`.
- **Voice and sacred-line protection:** Stage `08` (Craft & Counterfactual lens) and Stage `09` (`apply_exact_edits.py` `checks`: `sacred_lines`, `untouched_sections`, `forbidden_patterns`) verify that revisions preserve voice, paragraph rhythm, formatting style, and untouched boundaries.

---

## 3. Run Controls: Unaided Default, Interactive, and Spoiler-Free Modes

Standing defaults live in [_config/writer.md](../_config/writer.md) and are recorded per project in `projects/<slug>/STATE.md`:

- **`unaided` (default, `--run-mode unaided`):** Execute autonomously from request pinning through subject research, orthogonal proposals, active stage execution, 2–3 clean-room critique and revision rounds, and automated deliverable checks without pausing between stages.
- **`interactive` (opt-in, `--run-mode interactive`):** Enabled when the writer asks to steer step by step. Pause at the requested stage checkpoints, explain what changed and why in everyday English, log any in-place edits the writer makes with `workflow_tool.py diff-edits <slug>`, and wait for direction before advancing.
- **`spoiler-free` (opt-in, `--spoiler-free`, `Spoiler Free: true` in `STATE.md`):** Enabled when the writer wants to read the finished story fresh without plot reveals (as preserved in [projects/unseen-orchard/README.md](../projects/unseen-orchard/README.md)). While `Spoiler Free: true` is active:
  - `SUMMARY.md` and all progress reports disclose only workflow status, structural axes, counts, and verification checks—**zero plot events, character reveals, twists, or quoted draft passages** (checked by `workflow_tool.py validate-deliverable` via zero 8-word overlap against `deliverables/` and `artifacts/draft-*`).
  - Do not ask the writer to open stage working files (including `brief-vN.md` if it quotes closing or sacred lines) until they say they are ready to read.
  - Any story choice that would reveal plot content is resolved using the direction closest to `request.md` and `brief-vN.md`, with rejected alternatives logged in `DECISIONS.md` and `PROPOSALS.md` for post-reading review.

---

## 4. Non-Overwriting Versions, Staleness, and File Size Ceiling

- **Never overwrite a prior version.** Increment version suffixes monotonically inside `projects/<slug>/artifacts/` (`brief-v1.md` -> `brief-v2.md`, `draft-v1.md` -> `draft-v2.md`, `screenplay-v1.fountain` -> `screenplay-v2.fountain`). Earlier versions remain untouched on disk for comparison and rollback.
- **Track active versions and upstream staleness in `STATE.md`.** `scripts/workflow_tool.py status <slug>` tracks active versions along the pipeline dependency order:
  `brief` -> `pitches` -> `premise` -> `cast` / `characters` -> `world` -> `plot` -> `scene-weave` / `outline` -> `scenes` -> `draft` (or `source-story` / `scene-weave` -> `adaptation-map` -> `screenplay` for screenplays).
  Whenever an upstream artifact advances (for example, `premise-v2.md` is newer than `cast-v1.md`), mark affected downstream files under `## Stale Artifacts` in `STATE.md` and refresh them into new versions before delivery. `workflow_tool.py validate-deliverable` rejects any unresolved stale artifact.
- **Keep every text file strictly under `100,000` bytes** (roughly 15,000 words). Split longer drafts cleanly into `draft-vN-part1.md` / `-part2.md` (or `screenplay-vN-part1.fountain` / `-part2.fountain`), and `workflow_tool.py check-repo` enforces this ceiling across the repository.
- **Save baseline snapshots before handover.** When handing a file to the writer for in-place edits during an `interactive` run or final delivery, save an untouched baseline copy in `projects/<slug>/handed-over/` or `projects/<slug>/deliverables/.baseline/` so `workflow_tool.py diff-edits <slug>` can detect and log human edits automatically.

---

## 5. Single-Agent Clean-Room Critique, Revision, and Convergence

StoryTest runs as a **single autonomous assistant** without splitting work across separate helper personas. Fresh critical distance is created mechanically through clean-room preparation and four sequential reading lenses:

1. **Generate a clean reader copy first.** Before every critique pass—and before publishing final files to `deliverables/`—strip internal drafting trace notes, HTML comments, `.fountain` `[[note]]` / `/* boneyard */` comments, and trailing `## Verify` sections:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
     projects/<slug>/artifacts/draft-v1.md \
     --output projects/<slug>/critiques/clean-round-1.md
   ```
   (When critiquing a Fountain screenplay, pass `artifacts/screenplay-vN.fountain` and `--output projects/<slug>/critiques/clean-round-1.fountain`.)
2. **Apply all four sequential clean-room lenses in Stage `08`** (recording findings in `projects/<slug>/critiques/round-<k>.md` and `projects/<slug>/NOTES.md`):
   - **Lens 1 — Goal Check (Excuse-Blind):** Compare the clean copy strictly against verbatim `request.md` and `## Pinned Request & Hard Constraints`. Catch dropped requirements, scope drift, or rationalized shortcuts (plus running `screenplay_tool.py check --strict` when delivering a Fountain script).
   - **Lens 2 — Cold First-Time Reader:** Read line by line as someone encountering the story for the first time. Note where clarity holds, where anticipation, care, or emotional resonance builds, where confusion or drag creeps in, and which story promises stay open.
   - **Lens 3 — Craft & Counterfactual Stress-Test:** Evaluate load-bearing choices against the six frozen owner theories in `sources/` and run **Remove / Swap / Flip** counterfactual checks ([hard-to-vary/SKILL.md](../.claude/skills/hard-to-vary/SKILL.md)). In `revise-draft`, verify that author voice and sacred lines remain intact; in screenplay runs, verify that inner feeling reaches the screen through visible action, object, sound, or subtext rather than camera-invisible interior monologue.
   - **Lens 4 — Plain-Language & Contrastive-Why Audit:** Check human-facing files (`PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and `deliverables/`) against [plain-language-guide.md](plain-language-guide.md) and `workflow_tool.py check-jargon`. Confirm every explanation walks clearly from *what happens on the page* -> *what happens in the reader's mind* -> *what downstream payoff follows*, and states why rejected alternatives were not picked.
3. **Execute surgical revisions in Stage `09`.** Write an exact-edit JSON order in `projects/<slug>/revisions/` and execute it through [apply_exact_edits.py](09-revision/scripts/apply_exact_edits.py) (which refuses to overwrite existing files and verifies `sacred_lines`, `untouched_sections`, and `forbidden_patterns`), archiving the diff receipt in `revisions/`.
4. **Enforce the 2–3 round cap (`max_rounds`) and Final-Round Stopping Rule.** Complete at least **2 full critique-and-revision rounds**, capped at **`max_rounds` (default `3`)**. On the closing pass (Round 2 if converged, or Round 3 at the cap), obey the **Final-Round Stopping Rule**: fix **only newly introduced contradictions or mechanical slips**—never launch a fresh structural overhaul on the final pass.
5. **Honor Kept-Case craft protections ([kept-cases/README.md](../kept-cases/README.md)):**
   - **Sound-Scene Protection (Case 10):** When a scene works cleanly on the page, declare plainly that it is a sound scene with nothing important wrong, quote specific lines showing why it works, and mark any taste ideas as minor/optional. Never issue ungrounded stock notes such as *"show, don't tell"* or *"raise the stakes"*.
   - **Order-Neutral Two-Draft Comparison (Case 11):** When `Chronology Known: false`, state explicitly that draft order is unknown, credit early setups in both versions, show which aim each wins under, and never use order-assuming phrasing (`was cut from`, `originally`, `the newer version`, `in the revision`, etc.).

---

## 6. Internal Verification vs. Clean Deliverables

- **Working artifacts (`projects/<slug>/artifacts/`):** Every planning sheet or working draft ends with a `## Verify` section checking consistency against upstream files, `NOTES.md`, and craft rules. Record each check's comparison and result as *agrees*, *disagrees* (noting where and what was fixed), or *not run* (noting why). **`not run` is never treated as a pass.** Consistency checking inside a stage catches mismatches early; substantive quality evaluation happens in Stage `08` after `clean-view` strips internal notes.
- **Internal trace notes vs. reader-ready prose:** Record source references, craft reasoning, and trade-offs inside `NOTES.md` and `DECISIONS.md`. Never leave inline source-trace bracket tags, HTML comments, or `## Verify` footers inside `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, or `deliverables/`. Run `workflow_tool.py clean-view` before critique and delivery, and run `workflow_tool.py check-jargon projects/<slug> --json` to confirm zero insider shorthand reaches the writer.

---

## 7. Tracking Human Edits (`owner-edits.md` & `diff-edits`)

When the writer edits a handed-over file, distinguish two kinds of edits:

- **One-off personal taste:** A line only the writer would hear, a detail from their own life, or a choice unique to this story. Keep it in the project; no playbook needs to change.
- **Recurring pattern pointing back to a stage:** The same adjustment appearing across runs (for example, always trimming exposition at scene openings or softening a character's phrasing). Fixing the stage playbook or craft guide helps every future story.

**How edits are logged:** Run the automated diff logger against the saved baseline snapshot:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>
```

The command appends one Markdown row per detected change directly to [owner-edits.md](owner-edits.md) (never deleting existing rows). If a single edit exposes a clear factual or craft-rule error, update the playbook right away through [error-correction/SKILL.md](../.claude/skills/error-correction/SKILL.md). For taste or habit patterns, once the same kind of edit recurs across **three separate runs** (or whenever the writer flags a pattern directly), propose a targeted playbook update via [error-correction/SKILL.md](../.claude/skills/error-correction/SKILL.md) and update the row's `Status` column in [owner-edits.md](owner-edits.md).

---

## 8. Hard Prohibitions (What Never Enters an Output or Repo)

- **No copied book text or ebook/PDF binaries.** Craft knowledge lives in the workshop's own plain words inside `.claude/skills/` and stage worksheets. Never copy book passages into outputs and never store `.epub`, `.mobi`, `.azw3`, or `.pdf` files in the repository.
- **No edits to frozen owner theories.** The six theory files in `sources/` are read-only and guarded by [protect_frozen_files.py](../.claude/hooks/protect_frozen_files.py) and `workflow_tool.py check-repo`.
- **No internal tags, raw verdict codes, or technical jargon in human-facing files.** Every deliverable in `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and `deliverables/` must pass `workflow_tool.py check-jargon` with zero violations.
- **No unverified claims.** Never mark a check as passing unless it actually ran; `not run` stays honestly labeled as `not run`.

---

## 9. Workspace Files, Stage Output Map, and Automated CLI Tooling

### Per-Project Workspace Files (`projects/<slug>/`)

Initialized from `templates/` by `workflow_tool.py init`:

- `request.md` — immutable verbatim writer request
- `STATE.md` ([template](../templates/STATE.md)) — active stage, run controls, artifact versions, staleness, and readiness checklist
- `NOTES.md` ([template](../templates/NOTES.md)) — pinned constraints, working assumptions, **Subject & Domain Research**, design-space axes, and round-by-round four-lens critique ledger
- `PROPOSALS.md` ([template](../templates/PROPOSALS.md)) — plain-language overview, Pugh side-by-side matrix, `>= 3` orthogonal proposals with concrete samples, and contrastive recommendation
- `DECISIONS.md` ([template](../templates/DECISIONS.md)) — `>= 2` Contrastive Y-Statement decision records
- `OPEN_QUESTIONS.md` ([template](../templates/OPEN_QUESTIONS.md)) — reversible assumptions handled unaided plus easy steering knobs
- `SUMMARY.md` ([template](../templates/SUMMARY.md)) — executive overview (strictly spoiler-free when `Spoiler Free: true`)
- `artifacts/`, `critiques/`, `revisions/`, `deliverables/` — versioned working drafts, clean-room copies and critique logs, exact-edit orders/receipts, and final clean reader-ready outputs

### Stage-to-Workspace Output Map

| Stage | Playbook | Primary Files Written Inside `projects/<slug>/` |
| --- | --- | --- |
| `01` | [01-brief-and-premise/CONTEXT.md](01-brief-and-premise/CONTEXT.md) | `request.md`, `STATE.md`, `NOTES.md` (with Subject & Domain Research & Axes), `OPEN_QUESTIONS.md`, `PROPOSALS.md`, `DECISIONS.md`, `artifacts/brief-vN.md`, `artifacts/draft-v1.md` or `source-story-v1.md` (if supplied), `artifacts/pitches-vN.md`, `artifacts/premise-vN.md` |
| `02` | [02-characters/CONTEXT.md](02-characters/CONTEXT.md) | `artifacts/cast-vN.md` + updates to `STATE.md`, `NOTES.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md` |
| `03` | [03-world-and-symbols/CONTEXT.md](03-world-and-symbols/CONTEXT.md) | `artifacts/world-vN.md` + Subject & Domain Research updates in `NOTES.md`, `STATE.md`, `DECISIONS.md` |
| `04` | [04-plot/CONTEXT.md](04-plot/CONTEXT.md) | `artifacts/plot-vN.md` + updates to `STATE.md`, `NOTES.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md` |
| `05` | [05-scene-weave/CONTEXT.md](05-scene-weave/CONTEXT.md) | `artifacts/scene-weave-vN.md` + updates to `STATE.md`, `NOTES.md` |
| `06` | [06-scenes/CONTEXT.md](06-scenes/CONTEXT.md) | `artifacts/scenes-vN.md` (or `artifacts/draft-vN.md`) + updates to `STATE.md`, `NOTES.md` |
| `07` | [07-dialogue/CONTEXT.md](07-dialogue/CONTEXT.md) | `artifacts/draft-vN.md` + updates to `STATE.md`, `NOTES.md` |
| `08` | [08-critique/CONTEXT.md](08-critique/CONTEXT.md) | `critiques/clean-round-<k>.md` (or `.fountain`), `critiques/round-<k>.md` + four-lens ledger in `NOTES.md` |
| `09` | [09-revision/CONTEXT.md](09-revision/CONTEXT.md) | `revisions/round-<k>-edits.json`, diff receipts, next `artifacts/*-v(N+1).*`, and verified clean `deliverables/` + `SUMMARY.md` |
| `10` | [10-screenplay/CONTEXT.md](10-screenplay/CONTEXT.md) | `artifacts/adaptation-map-v1.md`, `artifacts/screenplay-vN.fountain` + updates to `STATE.md`, `NOTES.md`, `DECISIONS.md` |

### Automated CLI Tooling (Always Use `PYTHONDONTWRITEBYTECODE=1 python3 -B`)

```bash
# 1. Initialize an isolated project workspace
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py init <slug> \
  --mode <new-story|revise-draft|craft-diagnosis|compare-drafts|story-to-screenplay> \
  --request "Your verbatim request" [--from-project <source-slug>] [--run-mode unaided|interactive] [--max-rounds 3] [--spoiler-free] [--chronology-known]

# 2. Check cold-resume status, artifact versions, and staleness
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug> --json

# 3. Create a clean reader copy (strips internal drafting tags, comments, and ## Verify footers)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
  projects/<slug>/artifacts/draft-v1.md --output projects/<slug>/critiques/clean-round-1.md

# 4. Verify human-facing files contain zero insider shorthand or technical jargon
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-jargon projects/<slug> --json

# 5. Validate all deliverable quality gates before handover
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py validate-deliverable <slug> --json

# 6. Verify Fountain screenplay structure, beat counts, and screen-externalizable checks
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/screenplay_tool.py check \
  projects/<slug>/deliverables/screenplay-v2.fountain --strict --json

# 7. Log post-handover human edits into stages/owner-edits.md
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>

# 8. Verify repository-wide integrity (frozen theories, size ceiling, links, single-agent rules)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-repo --root . --json

# Surgical revision & story-only paragraph counting (Stage 01 / Stage 09)
PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --count projects/<slug>/artifacts/draft-v1.md
PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --edits projects/<slug>/revisions/round-1-edits.json --dry-run
```
