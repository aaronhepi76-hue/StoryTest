# Request Router

Read this file right after [CLAUDE.md](CLAUDE.md). Pick the row that matches the incoming request, open only what it names, and follow [WORKFLOW.md](WORKFLOW.md) to execute cleanly inside `projects/<slug>/`.

StoryTest handles three kinds of work:

- **End-to-end single-agent story runs (`projects/<slug>/`).** One assistant runs unaided by default across planning, subject research, multi-proposal comparison (`>= 3` orthogonal proposals in every mode), clean-room critique (four sequential reading lenses across 2–3 rounds), and surgical revision. Stage-by-stage `interactive` stops and `spoiler-free` reporting are opt-in.
- **Focused craft questions (`.claude/skills/`).** Direct answers about one scene, character, line, dialogue beat, or genre promise using the craft skills and frozen owner theories.
- **Workshop maintenance.** Adding a new theory or craft source, fixing a workshop rule or script, or updating standing preferences in [_config/writer.md](_config/writer.md).

> **Missing-draft boundary:** If the writer asks to run `revise-draft`, `craft-diagnosis` (of an existing text), `compare-drafts`, or `story-to-screenplay` without providing the required draft(s), source story, or saved source project (`--from-project`), stop cleanly and ask for the prose or project name. Never invent or hallucinate user drafts.

## Where to Look, and When

| You want to... | Mode / Destination | Open First |
| --- | --- | --- |
| Start a new story or turn an idea into a blueprint or prose/screenplay draft | `new-story` (`WORKFLOW.md` + Stages `01`–`09`, or `01`–`05` -> `10` -> `08`–`09` when `Medium: screenplay`) | [WORKFLOW.md](WORKFLOW.md), [stages/01-brief-and-premise/CONTEXT.md](stages/01-brief-and-premise/CONTEXT.md) |
| Revise or restructure an existing draft you bring in (preserving voice, sacred lines, and generating `>= 3` orthogonal revision proposals—never skipping rivals) | `revise-draft` (`WORKFLOW.md` + Stage `01`, `08`, `09`) | [WORKFLOW.md](WORKFLOW.md), [stages/01-brief-and-premise/CONTEXT.md](stages/01-brief-and-premise/CONTEXT.md) |
| Adapt an existing prose story (saved project via `--from-project` or supplied prose) into a Fountain screenplay | `story-to-screenplay` (`WORKFLOW.md` + Stage `01`, `10`, `08`, `09`) | [WORKFLOW.md](WORKFLOW.md), [stages/01-brief-and-premise/CONTEXT.md](stages/01-brief-and-premise/CONTEXT.md), [stages/10-screenplay/CONTEXT.md](stages/10-screenplay/CONTEXT.md) |
| Diagnose a craft problem or run a full manuscript critique with concrete fix options | `craft-diagnosis` (`WORKFLOW.md` + Stage `08`, `09`, `.claude/skills/`) | [WORKFLOW.md](WORKFLOW.md), [stages/08-critique/CONTEXT.md](stages/08-critique/CONTEXT.md) |
| Compare two drafts or two endings (order-neutrally when chronology is unknown) and weigh a hybrid | `compare-drafts` (`WORKFLOW.md` + Stage `08`) | [WORKFLOW.md](WORKFLOW.md), [stages/08-critique/CONTEXT.md](stages/08-critique/CONTEXT.md) |
| Resume or inspect an active project | Check `projects/<slug>/STATE.md` via `python3 -B scripts/workflow_tool.py status <slug>` | `projects/<slug>/STATE.md` and `projects/<slug>/NOTES.md` |
| Work on a single stage of an active project (cast, world, plot, scene list, scenes, dialogue, screenplay) | Jump to Stage `02`–`07` or `10` inside `projects/<slug>/` | That stage's `CONTEXT.md` under `stages/` |
| Apply exact surgical edits or check story word/paragraph counts | Stage `09` exact-edit engine | [stages/09-revision/CONTEXT.md](stages/09-revision/CONTEXT.md) |
| Answer a standalone craft question (one character, scene, emotion arc, circumstance constraint, screenplay page, line, world detail, or genre beat) | Craft skills in `.claude/skills/`: `plot`, `character`, `story-world`, `dialogue`, `genre`, `emotion-and-circumstance`, `screenplay` | The matching `.claude/skills/<name>/SKILL.md` |
| Stress-test whether a story choice or explanation is doing real work | `hard-to-vary` skill | [.claude/skills/hard-to-vary/SKILL.md](.claude/skills/hard-to-vary/SKILL.md) |
| Translate internal workshop terms into everyday cause-and-effect English | Plain-language handbook | [stages/plain-language-guide.md](stages/plain-language-guide.md) |
| Add a theory, revised theory, book, or article | `add-source` skill | [.claude/skills/add-source/SKILL.md](.claude/skills/add-source/SKILL.md) |
| Fix a flaw in workshop rules, stage contracts, or tooling | `error-correction` skill | [.claude/skills/error-correction/SKILL.md](.claude/skills/error-correction/SKILL.md) |
| Change standing defaults (unaided vs. interactive, spoiler-free, medium, voice) | Writer preferences | [_config/writer.md](_config/writer.md) ([_config/questionnaire.md](_config/questionnaire.md)) |

When a row routes to a skill under `.claude/skills/`, follow that skill's own "Where to look, and when" table from there.

## The Ten Stages (`stages/`)

| Stage | Primary Job | Craft Skills & Tools Used |
| --- | --- | --- |
| [01 brief and premise](stages/01-brief-and-premise/CONTEXT.md) | Pin verbatim request, medium/voice rules, working assumptions, subject research, and `>= 3` orthogonal design-space axes | `plot`, `genre`, `emotion-and-circumstance`, `workflow_tool.py init` |
| [02 characters](stages/02-characters/CONTEXT.md) | Build the cast, character agency, bond levers, lived circumstances, opponent weight, and moral argument | `character`, `emotion-and-circumstance`, `plot` |
| [03 world and symbols](stages/03-world-and-symbols/CONTEXT.md) | Grow implied world details, social realities, and sensory environment from subject research and organic symbols | `story-world`, `emotion-and-circumstance`, `plot` |
| [04 plot](stages/04-plot/CONTEXT.md) | Design structure, information timing, emotional escalation, reveals, narrator stance, and genre beats | `plot`, `genre`, `emotion-and-circumstance` |
| [05 scene weave](stages/05-scene-weave/CONTEXT.md) | Sequence scenes or episodes for rising tension, mood shifts, and earned payoffs | `plot`, `emotion-and-circumstance` |
| [06 scenes](stages/06-scenes/CONTEXT.md) | Draft prose scenes in concrete on-the-page action | `plot`, `story-world`, `emotion-and-circumstance` |
| [07 dialogue](stages/07-dialogue/CONTEXT.md) | Sharpen spoken voice, subtext, and turn-by-turn conflict | `dialogue` |
| [08 critique](stages/08-critique/CONTEXT.md) | Run clean-room critique (`workflow_tool.py clean-view`) across all four reading lenses (Goal Check, Cold First-Time Reader, Craft & Counterfactual, Plain-Language & Contrastive-Why) | All `.claude/skills/`, `hard-to-vary`, `plain-language-guide.md`, `screenplay_tool.py check` |
| [09 revision](stages/09-revision/CONTEXT.md) | Execute surgical exact edits (`apply_exact_edits.py`), enforce convergence (2–3 rounds + Final-Round Stopping Rule), and publish clean `projects/<slug>/deliverables/` | `apply_exact_edits.py`, `workflow_tool.py validate-deliverable`, `screenplay_tool.py check` |
| [10 screenplay](stages/10-screenplay/CONTEXT.md) | Adapt a prose story (via `story-to-screenplay`) or draft an original script (`Medium: screenplay`) into an actors-and-camera Fountain script (`adaptation-map-v1.md` + `screenplay-vN.fountain`) | `screenplay`, `emotion-and-circumstance`, `dialogue`, `screenplay_tool.py check` |

```mermaid
flowchart LR
  REQ["User Request"] --> MODE{"Operating Mode"}
  MODE -->|new-story| S1["01 Brief & Axes"]
  MODE -->|revise-draft| S1
  MODE -->|story-to-screenplay| S1
  MODE -->|craft-diagnosis| C8
  MODE -->|compare-drafts| C8
  S1 --> S25["02-05 Cast, World, Plot, Weave"]
  S1 -.->|story-to-screenplay| S10["10 Screenplay &amp; Adaptation"]
  S25 --> S67["06-07 Scenes & Dialogue"]
  S25 -.->|"Medium: screenplay"| S10
  S67 --> C8["08 Clean-Room Critique<br/>(4 Sequential Lenses)"]
  S10 --> C8
  S1 -.->|draft-in| C8
  C8 --> R9["09 Surgical Revision<br/>(apply_exact_edits.py)"]
  R9 -.->|"2-3 rounds (Stopping Rule)"| C8
  R9 --> OUT["projects/&lt;slug&gt;/<br/>PROPOSALS.md, DECISIONS.md,<br/>SUMMARY.md, deliverables/"]
  CFG["_config/writer.md<br/>(unaided defaults)"] -.-> S1
  SK[".claude/skills/ &amp; sources/"] -.-> C8
```

Shared stage rules (progressive file loading, non-overwriting versions, staleness tracking, post-handover edit logging, and opt-in checkpoints) live in [stages/how-stages-work.md](stages/how-stages-work.md). Plain-language delivery rules live in [stages/plain-language-guide.md](stages/plain-language-guide.md).
