# Stage 01: Brief, Research, and Orthogonal Proposals

**Its one job:** initialize the project workspace inside `projects/<slug>/`, pin the writer's verbatim request, hard constraints, and (for supplied drafts) Voice and Preservation Record, conduct **Subject & Domain Research** in `NOTES.md`, lock 2–3 orthogonal design-space axes, generate **at least 3 genuinely orthogonal proposals** across **all four operating modes** (including `revise-draft`), and establish the primary direction in `artifacts/premise-v1.md` and `PROPOSALS.md`.

Shared single-agent stage rules (progressive loading, non-overwriting versions inside `projects/<slug>/`, staleness tracking, and opt-in checkpoints) live in [how-stages-work.md](../how-stages-work.md) and [WORKFLOW.md](../../WORKFLOW.md). Plain-language delivery standards live in [plain-language-guide.md](../plain-language-guide.md).

## Inputs

Load only these files for Stage 01. Follow the craft guides and frozen owner theories as reference; work on the project workspace files inside `projects/<slug>/`.

| Role | File | Which part | For |
| --- | --- | --- | --- |
| Project Workspace | The writer's request, verbatim, plus any supplied draft(s) | All | What is asked and any source prose to preserve |
| Project Workspace | `projects/<slug>/request.md`, `STATE.md`, `NOTES.md` | All, once initialized | Pinned constraints, active run state, research, and axes |
| Project Workspace | `projects/<slug>/critiques/round-<k>.md` and `projects/<slug>/revisions/` | Latest round (follow-up iterations only) | Clean-room feedback and prior revision receipts |
| Workflow & Config | [CLAUDE.md](../../CLAUDE.md) | Two-Tier Ambiguity Recovery and Missing-Draft Boundary | Stopping cleanly if a required draft is absent; handling ambiguity without stalling |
| Workflow & Config | [WORKFLOW.md](../../WORKFLOW.md) | Sections 2–5 and 7 | Operating modes, workspace layout, orthogonal proposals, and CLI commands |
| Workflow & Config | [_config/writer.md](../../_config/writer.md) | All 14 concrete standing defaults | Non-blocking defaults (optional explanations in [questionnaire.md](../../_config/questionnaire.md)) |
| Workflow & Config | [how-stages-work.md](../how-stages-work.md) and [plain-language-guide.md](../plain-language-guide.md) | All | Shared stage mechanics and plain-language causal bridging |
| Edit Record | [owner-edits.md](../owner-edits.md) | Rows for Stage 01 | Recurring human-edit patterns to respect early |
| Stage Worksheet | [premise-worksheet.md](references/premise-worksheet.md) | All | Brief order, Voice & Preservation Record, proposal cards, and 7-step structure |
| Tooling | [workflow_tool.py](../../scripts/workflow_tool.py) | `init`, `status`, `clean-view`, `check-jargon` | Workspace setup, clean-room preparation, and jargon verification |
| Tooling | [apply_exact_edits.py](../09-revision/scripts/apply_exact_edits.py) | `--count` (supplied prose drafts) | Measuring exact story-only paragraph and word counts from `draft-v1.md` |
| Craft Guide | [premise-and-theme.md](../../.claude/skills/plot/references/premise-and-theme.md) | Sections 1–7 and 9 | Premise line, world's question, designing principle, final choice, rivals |
| Craft Guide | [structure-and-conflict.md](../../.claude/skills/plot/references/structure-and-conflict.md) | Section 2 | The seven core story jobs for the chosen premise |
| Craft Guide | [plot/SKILL.md](../../.claude/skills/plot/SKILL.md) | "The procedure", Building steps 2–3 | Normal, breach, and chronological events for the seven jobs |
| Craft Guide | [genre/SKILL.md](../../.claude/skills/genre/SKILL.md) | "Built on" and "The procedure", Building steps 1–4 | Naming the genre and its reader promises |
| Craft Guide | [how-genres-work.md](../../.claude/skills/genre/references/how-genres-work.md) | Sections 2, 4, 5, and 8 | Promises vs. guarantees, genre question, twelve genres, and blends |
| Craft Guide | `.claude/skills/genre/references/genres/<genre>.md` | Sections 1–4, 7, 10, and 11 (for each genre used) | Genre promise, baseline, guarantees, subgenres, blends, and twists |
| Craft Guide | [building-a-cast.md](../../.claude/skills/character/references/building-a-cast.md) | Sections 11 and 12 | Whose story to tell and testing point of view |
| Craft Guide | [building-a-character.md](../../.claude/skills/character/references/building-a-character.md) | Section 4 | Personal flaw vs. flaw that harms others |
| Craft Guide | [change-and-growth.md](../../.claude/skills/character/references/change-and-growth.md) | Section 9 | Stories where the hero does not change |
| Frozen Theory | [gap-theory-of-narrative.md](../../sources/gap-theory-of-narrative.md) | Full read once per conversation, then principles 2, 5, 7, Part 2 sections 4 & 6, five questions | Normal, breach, promises, and settlement |
| Frozen Theory | [implied-world-theory.md](../../sources/implied-world-theory.md) | Part 2 sections 1–2 (add section 3 for Horror or Fantasy) | World baseline and departures |
| Frozen Theory | [anticipation-theory.md](../../sources/anticipation-theory.md) | Principles 1, 5, 6 and Part 2 sections 1, 5, 6 (add principles/sections 3 & 8 for Horror or Fantasy) | Guarantees and building care before threat |
| Frozen Theory | [bond-theory.md](../../sources/bond-theory.md) | The ten levers and principle 4 | Which care levers a genre's lead runs on |

## Process

1. **Check the Missing-Draft Boundary and standing defaults.** Read [_config/writer.md](../../_config/writer.md) and any Stage 01 rows in [owner-edits.md](../owner-edits.md). Determine the operating mode (`new-story`, `revise-draft`, `craft-diagnosis`, or `compare-drafts`) and any opt-in controls (`interactive`, `spoiler-free`, `chronology-known`). **If `revise-draft`, `craft-diagnosis` (of an existing text), or `compare-drafts` omits the required draft(s), stop cleanly and ask for the prose—never invent or reconstruct user text.**
2. **Apply Two-Tier Ambiguity Recovery.**
   - *Tier 1 (minor missing details — target length, medium, format texture):* adopt concrete, reversible defaults from `_config/writer.md` and record them under `## Working Assumptions` in `NOTES.md` and `## Handled Unaided via Reversible Assumptions` in `OPEN_QUESTIONS.md`.
   - *Tier 2 (major creative forks — ending tone, narrator angle, reveal timing, revision scope):* do not stall or guess silently; map them onto 2–3 orthogonal design-space axes in Step 6 so the writer receives genuinely distinct alternatives side by side in `PROPOSALS.md`.
3. **Initialize the workspace and preserve supplied drafts verbatim.** Run:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py init <slug> \
     --mode <mode> --request "Verbatim writer request"
   ```
   Pass `--run-mode interactive`, `--spoiler-free`, or `--chronology-known` whenever requested. Pin the verbatim request and all hard constraints under `## Pinned Request & Hard Constraints` in `projects/<slug>/NOTES.md`. For `revise-draft`, copy the untouched source draft verbatim to `projects/<slug>/artifacts/draft-v1.md` (splitting into `-part1.md`, `-part2.md`, ... if approaching `100,000` bytes). For `compare-drafts`, save both drafts verbatim as `projects/<slug>/artifacts/version-a-v1.md` and `projects/<slug>/artifacts/version-b-v1.md`, keeping all comparisons strictly order-neutral unless `Chronology Known: true`.
4. **Write the brief (`projects/<slug>/artifacts/brief-v1.md`).** Follow [premise-worksheet.md](references/premise-worksheet.md) section 2. In `revise-draft` (and any draft-in run), measure and include `## Voice and preservation record` directly from `artifacts/draft-v1.md` using:
   ```bash
   PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --count projects/<slug>/artifacts/draft-v1.md
   ```
   Record exact paragraph rhythm, formatting style, untouched boundaries, sacred lines, non-word-count reading signals, and spoiler preference—never guess counts or conventions.
5. **Conduct Subject & Domain Research (`projects/<slug>/NOTES.md`).** Before inventing setting rules, professions, institutional procedures, historical context, or material limits, run a focused **Subject & Domain Research** pass and log concrete, usable findings under `## Domain & Subject Research` in `projects/<slug>/NOTES.md`. Capture real-world constraints and lived-in details that shape character choices rather than generic encyclopedia summaries.
6. **Lock orthogonal design-space axes and generate at least 3 proposals (all modes).** Lock 2–3 independent structural axes under `## Design-Space Axes` in `projects/<slug>/NOTES.md` *before* drafting options. Across **every operating mode**—including `revise-draft`, `craft-diagnosis`, and `compare-drafts`—generate **at least 3 genuinely orthogonal proposals** with unique axis coordinates (differing in real architecture, not cosmetic wording; a two-option split is allowed only under a genuine binary constraint documented with `binary_axis_justification:` of at least 6 words plus a substantive `Hybrid` option). Use the cards in [premise-worksheet.md](references/premise-worksheet.md) section 3:
   - `new-story`: three distinct story directions in `artifacts/pitches-v1.md` and `PROPOSALS.md` (if the writer supplied their own premise seed, preserve it as the anchor direction and build at least two genuinely orthogonal structural variations alongside it so trade-offs stay visible).
   - `revise-draft`: three distinct revision strategies (for example, varying *Revision Scope*, *Dramatic Engine*, and *Information Timing*) that honor all sacred lines and voice traits.
   - `craft-diagnosis`: three distinct repair strategies with concrete sample fixes.
   - `compare-drafts`: Version A, Version B, and a concrete Hybrid (or structural third option), strictly order-neutral when `Chronology Known: false`.
7. **Compare proposals, select the primary direction, and write `projects/<slug>/artifacts/premise-v1.md`.** Run the designing principle swap test (and a clean-room review via `workflow_tool.py clean-view` + [Stage 08](../08-critique/CONTEXT.md) when evaluating full pitch sets). In `projects/<slug>/PROPOSALS.md`, build the Pugh side-by-side comparison table against a clear baseline across at least 4 qualitative reader-experience criteria (no invented numeric scores), include a concrete sample for each proposal, and state clearly *why this choice works*, *why not the alternatives*, and *what you give up*. Record at least 2 load-bearing Contrastive Y-Statements in `projects/<slug>/DECISIONS.md`. Write `projects/<slug>/artifacts/premise-v1.md` with the selected direction and (for `new-story`) the seven core story jobs ([premise-worksheet.md](references/premise-worksheet.md) section 7).
8. **Verify, update state, and advance (or pause if interactive).** Add `## Verify` sections to internal working artifacts (`brief-v1.md`, `pitches-v1.md`, `premise-v1.md`), update `projects/<slug>/STATE.md` (`Active Artifact Versions`, `Current Stage`, `Next Action`, `Readiness Checklist`) and `NOTES.md`, and run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug> --json` to confirm clean workspace state.

## Outputs

All outputs live strictly inside `projects/<slug>/` (never under `stages/`):

- `projects/<slug>/request.md` — verbatim writer request (immutable).
- `projects/<slug>/STATE.md` — active run controls, versions, staleness, and readiness state.
- `projects/<slug>/NOTES.md` — pinned constraints, working assumptions, **Subject & Domain Research**, locked design-space axes, and Stage 01 notes.
- `projects/<slug>/OPEN_QUESTIONS.md` — reversible assumptions adopted unaided plus easy steering knobs.
- `projects/<slug>/PROPOSALS.md` — plain-language overview, Pugh side-by-side matrix, `>= 3` orthogonal proposals with concrete samples, and contrastive recommendation.
- `projects/<slug>/DECISIONS.md` — `>= 2` Contrastive Y-Statement decisions (*Why This, Why Not, Trade-Off Accepted*).
- `projects/<slug>/artifacts/brief-vN.md` — project brief (including `## Voice and preservation record` for supplied drafts).
- `projects/<slug>/artifacts/draft-v1.md` (or `version-a-v1.md` / `version-b-v1.md`) — untouched baseline draft(s) when supplied.
- `projects/<slug>/artifacts/pitches-vN.md` — working cards for the rival proposals.
- `projects/<slug>/artifacts/premise-vN.md` — selected direction, rationale, and (for `new-story`) the seven core story jobs.

Human-facing files (`PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and `deliverables/`) must follow [plain-language-guide.md](../plain-language-guide.md), pass `workflow_tool.py check-jargon`, and contain zero internal drafting trace notes or `## Verify` footers.

## Verify

Check and record inside the working artifacts' `## Verify` sections:

- **Brief vs. `request.md`:** Every explicit requirement and hard constraint is pinned; any working addition is labeled as a reversible assumption with why.
- **Brief vs. `_config/writer.md`:** All applicable standing defaults are applied (or explicitly overridden with why), and Tier 1 assumptions are logged in both `NOTES.md` and `OPEN_QUESTIONS.md`.
- **Voice and Preservation Record (supplied drafts):** Measured directly from `artifacts/draft-v1.md` (naming the exact count script/method and any length cutoff), listing untouched boundaries, sacred lines, non-word-count reading signals, and spoiler preference (logged in `STATE.md` when `Spoiler Free: true`).
- **Subject & Domain Research & Axes (`NOTES.md`):** `## Domain & Subject Research` holds concrete, usable domain constraints, and `## Design-Space Axes` locks 2–3 independent structural axes before proposal drafting.
- **Orthogonal Proposals (`pitches-vN.md` & `PROPOSALS.md`):** At least 3 genuinely orthogonal proposals exist across **all modes** (including `revise-draft`), each with unique axis coordinates, concrete samples, clear trade-offs, and zero brief violations.
- **Selected Direction (`premise-vN.md`):** Passes the designing principle swap test (`premise-and-theme.md` section 5), honors or knowingly twists its genre promise and names any deliberately broken safety guarantee, and aligns the seven core jobs (self-revelation answers inner need, or settlement specifies how the normal changed and what it cost).
- **Workspace status:** `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug> --json` reports `ok: true`.

## Checkpoints & Handoff

- **Unaided default (`Run Mode: unaided`):** Do not pause after Stage 01. Once `Verify` passes and `STATE.md` / `NOTES.md` are updated, advance directly to [Stage 02: Characters](../02-characters/CONTEXT.md) in `new-story` runs, or to [Stage 08: Critique](../08-critique/CONTEXT.md) in `revise-draft`, `craft-diagnosis`, and `compare-drafts` runs.
- **Interactive opt-in (`Run Mode: interactive`):** If the writer requested step-by-step checkpoints, pause here, present `PROPOSALS.md` and a plain-language summary of `brief-vN.md` (strictly omitting plot content if `Spoiler Free: true`), and log any human edits via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` before advancing.
