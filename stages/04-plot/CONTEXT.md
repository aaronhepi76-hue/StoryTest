# Stage 04: Plot

**Its one job:** decide what happens and in what order the reader discovers it—the causal chain from breach to settlement, the sequence of reveals, who tells the story and who knows more in each scene, and how the genre's beats earn their keep.

Shared single-agent stage rules (progressive loading, non-overwriting versions inside `projects/<slug>/`, staleness tracking, and opt-in checkpoints) live in [how-stages-work.md](../how-stages-work.md). Plain-language delivery standards live in [plain-language-guide.md](../plain-language-guide.md).

## Inputs

Load only these files for Stage 04. Follow the craft guides and frozen owner theories as reference; work on the project workspace files inside `projects/<slug>/`.

| Role | File | Which part | For |
| --- | --- | --- | --- |
| Project Workspace | `projects/<slug>/STATE.md` and `projects/<slug>/NOTES.md` | Active versions, pinned constraints, design-space axes, Subject & Domain Research, and active round notes | Where the run stands and what real-world constraints bind the plot |
| Project Workspace | `projects/<slug>/request.md` and `projects/<slug>/artifacts/brief-vN.md` | Verbatim request, rules, avoid list, and (in `revise-draft`) Voice and Preservation Record | Hard limits on plot changes |
| Project Workspace | `projects/<slug>/artifacts/premise-vN.md` (omit in `revise-draft` if not built) | Selected premise card and seven core jobs | The story spine |
| Project Workspace | `projects/<slug>/artifacts/cast-vN.md` (omit in `revise-draft` if not built) | Cast sheet, hero change, opponents, and moral action arc | Who drives, who resists, and the moral steps to place as events |
| Project Workspace | `projects/<slug>/artifacts/world-vN.md` (omit in `revise-draft` if not built) | Departures and stakes, places, and symbol web | Where each turn lands and what the world makes things cost |
| Project Workspace | `projects/<slug>/artifacts/draft-vN.md` (or split parts, `revise-draft` / `craft-diagnosis` only) | All, standing in for any unbuilt earlier planning sheets | What the supplied draft already establishes ([how-stages-work.md](../how-stages-work.md) section 2) |
| Workflow & Config | [_config/writer.md](../../_config/writer.md) | Preferences 1, 2, 3, 6, 8, 11, and 14 | Medium, length, genres, standing craft rules, run mode, plain English, spoiler-free mode |
| Workflow & Config | [how-stages-work.md](../how-stages-work.md) and [plain-language-guide.md](../plain-language-guide.md) | All | Shared stage mechanics and plain-language explanations |
| Edit Record | [owner-edits.md](../owner-edits.md) | Rows for Stage 04 | Recurring human-edit patterns on plotting |
| Stage Worksheet | [plot-worksheet.md](references/plot-worksheet.md) | All | Order of work, jobs table, Campaign vs. Moves tool, and output structure |
| Frozen Theory | [gap-theory-of-narrative.md](../../sources/gap-theory-of-narrative.md) | Full read once per conversation, then principles 2, 4, 6, and 7 and the five questions | Breach, scheduling, perspective, and settlement |
| Frozen Theory | [anticipation-theory.md](../../sources/anticipation-theory.md) | Full read before suspense work's first full run, then principles 1, 6, and 7 | Suspense multiplication, who knows more in each scene, and the ratchet |
| Craft Guide | [plot/SKILL.md](../../.claude/skills/plot/SKILL.md) | "The procedure", Building steps 1–8 | Core plotting method |
| Craft Guide | [structure-and-conflict.md](../../.claude/skills/plot/references/structure-and-conflict.md) | Sections 2–9 | Core and extended jobs, conflict, crisis, climax, and resolution |
| Craft Guide | [reveals-and-withholding.md](../../.claude/skills/plot/references/reveals-and-withholding.md) | Sections 1–7 | Reveals in sequence (logic, weight, pace) and fair withholding |
| Craft Guide | [telling-and-perspective.md](../../.claude/skills/plot/references/telling-and-perspective.md) | Sections 1–7 | Choosing the narrator (teller) and managing point of view |
| Craft Guide | [suspense-and-fear.md](../../.claude/skills/plot/references/suspense-and-fear.md) | Sections 1, 6, and 7 | The four terms of suspense, who knows more in each scene (reader ahead, alongside, or behind), and the ratchet |
| Craft Guide | [premise-and-theme.md](../../.claude/skills/plot/references/premise-and-theme.md) | Sections 7 and 8 | When meaning shows; settlement and avoiding false endings |
| Craft Guide | [genre/SKILL.md](../../.claude/skills/genre/SKILL.md) | "The procedure", Building steps 5–7 | Genre beats, guarantees, and twists |
| Craft Guide | `.claude/skills/genre/references/genres/<genre>.md` | Sections 4, 6, and 9 | Guarantees, beats as jobs, suspense and knowledge timing |
| Craft Guide | [hard-to-vary/SKILL.md](../../.claude/skills/hard-to-vary/SKILL.md) and [by-domain.md](../../.claude/skills/hard-to-vary/references/by-domain.md) | "The quick version" and section 5 | Light Remove, Swap, and Flip checks on load-bearing plot turns |

## Process

1. **Load current workspace state and upstream files.** Read `projects/<slug>/STATE.md`, `NOTES.md`, `request.md`, `artifacts/brief-vN.md`, `artifacts/premise-vN.md`, `artifacts/cast-vN.md`, and `artifacts/world-vN.md` (or `artifacts/draft-vN.md` in `revise-draft`, updating only the plot layer requested). If returning from an `interactive` pause where the writer edited an upstream file, run `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` first.
2. **Work through the plot worksheet in order** ([plot-worksheet.md](references/plot-worksheet.md) section 1, steps 1–8): hold the plot to the premise, map normal and breach, build the jobs table, map Campaign vs. Moves for hero and main opponent, sequence the reveals, set the narrator and who knows more scene by scene, map the genre beats, and lock the settlement.
3. **Stress-test every load-bearing turn with `hard-to-vary`** ([plot/SKILL.md](../../.claude/skills/plot/SKILL.md) Building step 8): verify that major turns, reveals, and opponent counter-moves genuinely change what happens next on the page rather than sitting loose.
4. **Verify and update workspace tracking.** Complete `## Verify` inside `projects/<slug>/artifacts/plot-vN.md`, register `plot-vN.md` and its upstream dependencies in `projects/<slug>/STATE.md`, log key structural notes in `NOTES.md`, record major plot trade-offs using Contrastive Y-Statements in `DECISIONS.md`, and record reversible pacing/ordering assumptions in `OPEN_QUESTIONS.md`.

## Outputs

All files live strictly inside `projects/<slug>/` (never under `stages/`):

- `projects/<slug>/artifacts/plot-vN.md` (non-overwriting `v1`, `v2`, …; strictly `< 100,000` bytes) structured per [plot-worksheet.md](references/plot-worksheet.md) section 4, plus `## Verify`. Keep internal craft notes and source references in `NOTES.md` and `DECISIONS.md` rather than inline bracket tags.
- Workspace updates to `projects/<slug>/STATE.md`, `NOTES.md`, `DECISIONS.md`, and `OPEN_QUESTIONS.md`.

## Verify

Check and record inside `projects/<slug>/artifacts/plot-vN.md` (comparing against `draft-vN.md` and `brief-vN.md` in `revise-draft` when earlier sheets were not built):

- **Against Stage 01 (`premise-vN.md`):** The plot stays faithful to the designing principle; the ending answers the story's central question; the settlement matches the premise's "change or settlement" line (or clearly explains any deliberate evolution).
- **Against Stage 02 (`cast-vN.md`):** Every step of the moral action arc lands as a concrete event in the jobs table (not a speech); the main opponent appears directly in the final clash rather than a stand-in ([structure-and-conflict.md](../../.claude/skills/plot/references/structure-and-conflict.md) section 2).
- **Against Stage 03 (`world-vN.md`) & Case 06 (Standing normal vs. breach):** Each turn occurs in its planned place and pays the stakes set by the world (Gap principle 2). The inciting breach breaks *this* world's own established normal—and may even look welcome at first—while long-standing hardships remain part of the normal that defines what the breach costs.
- **Reveals, knowledge timing & Cases 01 & 02 ([kept-cases/README.md](../../kept-cases/README.md)):**
  - Reveals pass logic, weight, and pace checks ([reveals-and-withholding.md](../../.claude/skills/plot/references/reveals-and-withholding.md) section 4) and fair withholding (section 7).
  - **Case 01 (Reader-ahead suspense):** A reveal shown only to the reader while characters remain unaware earns its place through what it does to reader anticipation and dread, even when no character changes a decision on the page.
  - **Case 02 (Known-outcome openings):** Disclosing the ending or outcome early does not drain tension to zero; it shifts uncertainty from *whether* it happens to *how* and *why* it unfolds.
- **Genre beats, mystery promises vs. safety guarantees & Cases 04 & 09:**
  - Every genre beat's job is fulfilled or knowingly omitted with a reason.
  - **Mystery promises (Gap theory)** and **safety guarantees (Anticipation theory)** are kept strictly distinct: every insistently pressed open question (mystery) is answered or dialed back into an intentional wonder, whereas breaking **one** unspoken genre safety guarantee convincingly early removes reader complacency and makes later danger feel real (without cheating)—while breaking protections repeatedly numbs care.

## Checkpoints & Handoff

- **Unaided default (`Run Mode: unaided`):** Do not pause after Stage 04. Once `Verify` passes and `STATE.md` / `NOTES.md` are updated, advance directly to [Stage 05: Scene Weave](../05-scene-weave/CONTEXT.md) (or run an early clean-room blueprint check on `cast-vN.md` + `world-vN.md` + `plot-vN.md` in [Stage 08: Critique](../08-critique/CONTEXT.md) when testing a multi-chapter plan before listing scenes).
- **Interactive opt-in (`Run Mode: interactive`):** If the writer requested step-by-step checkpoints, pause after writing `plot-vN.md`, summarize the main plot structure, reveal timing, and trade-offs in plain English (respecting `Spoiler Free: true` if active), and log any post-handover edits via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` before advancing.
