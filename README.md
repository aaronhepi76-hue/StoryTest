# StoryTest: A Single-Agent Story & Screenplay Workshop

StoryTest is a structured creative writing workshop built for one AI assistant working end to end on your behalf. Give it a story idea, a rough draft, a finished prose manuscript to adapt into a script, a craft question, or two competing versions of a scene, and it will work **unaided** inside an isolated folder under `projects/`, keep clear working notes as it goes, critique its own drafts across multiple clean reading passes, and hand you **plain-language proposals** that explain not only *what* works, but *why this choice beats the alternatives* and *what you give up* with each path.

Everything is grounded in six narrative theories written by the repository owner ([sources/](sources/README.md)), supplemented with practical craft guidance in the workshop's own words (`.claude/skills/`), and organized along the step-by-step folder workflow described in *Interpretable Context Methodology* (see [docs/research-foundations.md](docs/research-foundations.md)).

## Five Ways to Use StoryTest

Every project starts in one of five operating modes defined in [WORKFLOW.md](WORKFLOW.md) and routed by [CONTEXT.md](CONTEXT.md):

1. **Start a new story or script (`new-story`):** Turn a premise, theme, or brief into a researched story blueprint, full prose draft, or original screenplay (`Medium: screenplay`), complete with at least three genuinely distinct structural proposals compared side by side.
2. **Transition a story into a screenplay (`story-to-screenplay`):** Convert a finished prose project (`--from-project <story-slug>`) or external manuscript into plain-text Fountain screenplay pages via an explicit adaptation map (turning private thoughts into visible action, choosing what stays offscreen, and transferring atmospheric mood cues) audited by `scripts/screenplay_tool.py`.
3. **Revise an existing draft (`revise-draft`):** Protect your voice and sacred lines while exploring at least three distinct revision strategies, applying exact verified edits (`apply_exact_edits.py`), and keeping every earlier version untouched.
4. **Diagnose a craft problem (`craft-diagnosis`):** Audit a scene, character, emotional arc, or full manuscript ("the ending feels flat", "systemic conflict turned into a cartoon boss") with concrete page-level causes and rival fix options.
5. **Compare two versions (`compare-drafts`):** Weigh two drafts or endings on their own merits—strictly order-neutrally when it is unknown which version came first—showing which story aim each version wins under and how a hybrid could combine their strengths.

By default, the assistant runs **unaided** from start to finish and hands you a complete, verified package. Whenever you prefer to steer step by step, opt into **`interactive`** mode. Whenever you have not read a draft yet and want to experience the story fresh, opt into **`spoiler-free`** mode (as preserved on [projects/unseen-orchard/README.md](projects/unseen-orchard/README.md)), which keeps progress reports free of plot reveals and quoted lines.

## How a Run Works (What You Get in `projects/<slug>/`)

Suppose you ask for a suspense story about a canal lock-keeper who discovers something unexpected at dawn—or later adapt that finished story into a Fountain screenplay:

1. **Pin & research.** The assistant initializes `projects/<slug>/`, pins your exact request in `request.md` and `NOTES.md`, logs reversible defaults from [_config/writer.md](_config/writer.md) in `OPEN_QUESTIONS.md`, and records concrete real-world subject research in `NOTES.md` so the setting feels lived-in without heavy explanation.
2. **Map distinct proposals.** Before drafting, it locks two or three independent creative axes and develops at least **three distinct proposals** in `PROPOSALS.md`, compared side by side against a baseline across reader-experience criteria, with concrete samples and honest trade-offs. Major creative choices are also recorded in `DECISIONS.md` with what was chosen, what was rejected and why, and what cost remains.
3. **Iterate through clean-room passes.** Across two to three rounds (never overwriting earlier versions in `artifacts/`), the assistant strips internal drafting notes with `workflow_tool.py clean-view` and reviews the clean prose or `.fountain` pages from four angles: *Goal Check*, *Cold First-Time Reader*, *Craft & Counterfactual* (testing what breaks if a choice is removed, swapped, or flipped), and *Plain-Language & Contrastive-Why*. On the closing round, the Final-Round Stopping Rule restricts edits strictly to newly introduced contradictions or mechanical slips.
4. **Deliver clear, verified files.** Before handing the folder back, automated checks verify cold-resume state, multi-proposal distinctness, zero insider jargon, Fountain visual playability (when delivering `.fountain` pages), and clean deliverables in `projects/<slug>/deliverables/` alongside an executive overview in `SUMMARY.md`.

```mermaid
flowchart LR
  REQ["Your Request<br/>(+ optional draft or story)"] --> ROUTE["CONTEXT.md &amp; WORKFLOW.md<br/>(5 operating modes)"]
  CFG["_config/writer.md<br/>(unaided defaults)"] -.-> ROUTE
  ROUTE --> SPINE["stages/01-05<br/>Shared Story Spine"]
  TH["sources/ (6 frozen theories)<br/>&amp; .claude/skills/"] -.-> SPINE
  SPINE --> PROSE["stages/06-07<br/>Prose Draft (.md)"]
  SPINE ==>|"Direct screenplay"| SCR["stage 10 Screenplay<br/>(adaptation map + .fountain)"]
  PROSE ==>|"story-to-screenplay"| SCR
  PROSE --> CRIT["stage 08 Clean-Room Critique<br/>(4 sequential reading angles)"]
  SCR --> CRIT
  ROUTE -.->|draft-in or compare| CRIT
  CRIT --> REV["stage 09 Surgical Revision<br/>(exact verified edits)"]
  REV -.->|"2-3 rounds (Stopping Rule)"| CRIT
  REV --> OUT["projects/&lt;slug&gt;/<br/>SUMMARY.md, PROPOSALS.md,<br/>DECISIONS.md, deliverables/"]
```

## Quick Start Commands

All workflow automation runs through [scripts/workflow_tool.py](scripts/workflow_tool.py) (plus [scripts/screenplay_tool.py](scripts/screenplay_tool.py) for `.fountain` scripts) using standard Python (`PYTHONDONTWRITEBYTECODE=1 python3 -B` keeps the working tree clean of bytecode caches):

```bash
# 1. Start a new isolated project workspace (or transition an existing story to screenplay)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py init canal-dawn \
  --mode new-story --request "A canal lock-keeper finds a sealed brass cylinder at dawn."
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py init canal-film \
  --mode story-to-screenplay --from-project canal-dawn

# 2. Inspect current stage, artifact versions, and staleness
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status canal-dawn

# 3. Strip internal drafting markers before critique or human reading (works on .md and .fountain)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
  projects/canal-dawn/artifacts/draft-v1.md --output projects/canal-dawn/critiques/clean-round-1.md

# 4. Check human-facing files for clear everyday language (and Fountain scripts for visual playability)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-jargon projects/canal-dawn
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/screenplay_tool.py check \
  projects/canal-film/deliverables/screenplay-v2.fountain --strict --json

# 5. Validate all deliverable gates before handover
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py validate-deliverable canal-dawn

# 6. Check repository health (frozen theories, size ceiling, links, single-agent rules)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-repo --root .
```

## The Ten Story & Screenplay Stages

| Stage | Its Job |
| --- | --- |
| [stages/01-brief-and-premise/CONTEXT.md](stages/01-brief-and-premise/CONTEXT.md) | Pin the request, voice/preservation rules, working assumptions, subject research, and orthogonal axes |
| [stages/02-characters/CONTEXT.md](stages/02-characters/CONTEXT.md) | Build the cast, character agency under constraint, emotional bonds & resonance profile, opponent weight, and moral argument |
| [stages/03-world-and-symbols/CONTEXT.md](stages/03-world-and-symbols/CONTEXT.md) | Grow implied world details, atmospheric mood cues, display manners, and organic symbols from subject research |
| [stages/04-plot/CONTEXT.md](stages/04-plot/CONTEXT.md) | Shape structure (adversarial, systemic, chronic, ensemble, or four-part observational turn), reveals, and genre promises |
| [stages/05-scene-weave/CONTEXT.md](stages/05-scene-weave/CONTEXT.md) | Order scenes or episodes for rising tension, contrasting emotional ripples, and earned payoffs |
| [stages/06-scenes/CONTEXT.md](stages/06-scenes/CONTEXT.md) | Draft each prose scene in vivid on-the-page action |
| [stages/07-dialogue/CONTEXT.md](stages/07-dialogue/CONTEXT.md) | Sharpen spoken voice, subtext, and line-by-line turns |
| [stages/08-critique/CONTEXT.md](stages/08-critique/CONTEXT.md) | Run clean-room critique across all four reading angles (on prose `.md` or stripped `.fountain`) |
| [stages/09-revision/CONTEXT.md](stages/09-revision/CONTEXT.md) | Apply exact verified edits, log changes, produce clean deliverables, or hand finished prose into Stage 10 adaptation |
| [stages/10-screenplay/CONTEXT.md](stages/10-screenplay/CONTEXT.md) | Build adaptation maps (translating inner thought and offscreen world gaps) and draft clean plain-text Fountain screenplays |

Shared stage rules live in [stages/how-stages-work.md](stages/how-stages-work.md), and the plain-language standard lives in [stages/plain-language-guide.md](stages/plain-language-guide.md).

## Repository Map

| Place | What It Holds |
| --- | --- |
| [CLAUDE.md](CLAUDE.md) | Compact single-agent charter read at the start of every session |
| [WORKFLOW.md](WORKFLOW.md) | Master autonomous workflow: 5 modes, workspace layout, clean-room loop, and CLI commands |
| [CONTEXT.md](CONTEXT.md) | Fast request router connecting user requests to modes, stages, and craft skills |
| [_config/writer.md](_config/writer.md), [_config/questionnaire.md](_config/questionnaire.md) | Non-blocking standing writer defaults (`unaided` by default; `interactive` and `spoiler-free` opt-in) |
| [stages/](stages/how-stages-work.md) | Shared stage rules, [plain-language-guide.md](stages/plain-language-guide.md), [owner-edits.md](stages/owner-edits.md), ten stage contracts (`01`–`10`), and [apply_exact_edits.py](stages/09-revision/scripts/apply_exact_edits.py) |
| `templates/` | Reusable templates for `STATE.md`, `NOTES.md`, `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, and `SUMMARY.md` |
| [scripts/workflow_tool.py](scripts/workflow_tool.py), [scripts/screenplay_tool.py](scripts/screenplay_tool.py) | Single-agent CLI helpers (`init`, `status`, `clean-view`, `check-jargon`, `validate-deliverable`, `diff-edits`, `check-repo`, Fountain `check`/`stats`) plus unit tests ([test_workflow_tool.py](scripts/test_workflow_tool.py), [test_screenplay_tool.py](scripts/test_screenplay_tool.py)) |
| [docs/research-foundations.md](docs/research-foundations.md) | Research grounding for progressive loading, orthogonal proposals, clean-room critique, side-by-side comparison, plain-language causal bridging, and decomposed prose-to-screenplay workflow |
| [sources/](sources/README.md) | The owner's six frozen narrative theories (`implied-world-theory.md`, `gap-theory-of-narrative.md`, `anticipation-theory.md`, `bond-theory.md`, `affective-resonance-theory.md`, `circumstance-and-agency-theory.md`) and source register |
| `.claude/skills/` | Craft skills (`character`, `dialogue`, `emotion-and-circumstance`, `genre`, `plot`, `screenplay`, `story-world`, `hard-to-vary`) plus maintenance skills (`add-source`, `error-correction`) |
| `.claude/settings.json`, `.claude/hooks/protect_frozen_files.py` | Automatic file protection that blocks accidental edits to the frozen owner theories |
| [kept-cases/README.md](kept-cases/README.md) | Fourteen benchmark craft cases ensuring revisions and critiques preserve core story instincts |
| [projects/](projects/) | Isolated story and screenplay workspaces, including archived [unseen-orchard](projects/unseen-orchard/README.md) and worked examples (`example-new-story`, `example-draft-revision`, `example-story-to-screenplay`) |
| `tests/` | Automated end-to-end verification suite (`tests/README.md`, `tests/run_e2e.py`) |

## Core Working Rules

- **The owner's six theories come first and stay frozen.** Never edit the frozen theory files in `sources/`; `.claude/hooks/protect_frozen_files.py` and `workflow_tool.py check-repo` protect their exact byte-for-byte integrity. Craft books add practical detail in the workshop's own words, and any disagreement is noted openly.
- **Strict copyright and size hygiene.** Never store copyrighted ebooks or PDFs in the repository—keep local reading copies outside version control as documented in [sources/README.md](sources/README.md). New source summaries pass through `.claude/skills/add-source/SKILL.md` and `overlap_check.py`. Every text file stays strictly under `100,000` bytes.
- **Plain everyday English with honest trade-offs.** Every human-facing note traces concrete cause and effect (*on the page -> in the reader's mind -> downstream payoff*), explains why rejected options were not chosen, and names what each choice gives up.
- **Fair craft judgment.** If a scene already works cleanly, say so plainly—never invent stock complaints. When comparing two drafts whose chronological order is unknown, keep the comparison strictly order-neutral.
- **Not run is never passed.** Every verification claim points to the exact command run and its actual output; anything unchecked is disclosed plainly.
