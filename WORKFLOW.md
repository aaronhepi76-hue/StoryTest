# StoryTest Single-Agent Workflow

This document is the master operational state machine for running StoryTest as a single autonomous assistant. It turns any story prompt, draft, craft question, or two-draft comparison into a transparent, cold-resumable project inside `projects/<slug>/`, iterates across 2–3 clean-room rounds, and delivers plain-language multi-proposal packages with explicit *why-this / why-not / what-you-give-up* reasoning.

For the research evidence behind each mechanism, see [docs/research-foundations.md](docs/research-foundations.md). For the plain-language writing standard and term translation table, see [stages/plain-language-guide.md](stages/plain-language-guide.md). For quick request routing, see [CONTEXT.md](CONTEXT.md). For standing writer defaults, see [_config/writer.md](_config/writer.md).

---

## 1. Progressive Context Architecture

To keep every working pass focused and prevent context overload, load files in five progressive tiers:

1. **Entry Charter ([CLAUDE.md](CLAUDE.md)):** Core single-agent rules, frozen owner theories, copyright hygiene, and honest verification.
2. **Router & State Machine ([CONTEXT.md](CONTEXT.md), `WORKFLOW.md`):** Operating modes, workspace schema, clean-room loop, and CLI commands.
3. **Stage Playbooks (`stages/`):** Shared stage rules in [stages/how-stages-work.md](stages/how-stages-work.md), plain-language rules in [stages/plain-language-guide.md](stages/plain-language-guide.md), and individual stage contracts (`stages/01`–`10`).
4. **Craft Guides & Frozen Theories (`.claude/skills/`, `sources/`):** Load only the specific skill modules and frozen owner theories ([sources/README.md](sources/README.md)) needed for the current step.
5. **Isolated Project Workspace (`projects/<slug>/`):** All notes, versioned drafts, critique logs, surgical edit orders, proposals, and reader-ready deliverables for one story or screenplay live strictly inside its own folder.

---

## 2. Five Operating Modes

Every project initializes in one of five modes via `scripts/workflow_tool.py init`:

| Mode | When to Use It | Active Stages | Primary Deliverable Package |
| --- | --- | --- | --- |
| `new-story` | Starting from an idea, logline, theme, or brief to build a story blueprint, prose draft, or original screenplay (`Medium: screenplay`). | Stages `01` -> `02` -> `03` -> `04` -> `05` -> (`06` -> `07` for prose, or directly to `10` for screenplay) -> `08` <-> `09` (2–3 rounds). | `SUMMARY.md`, `PROPOSALS.md` (`>= 3` orthogonal story directions), `DECISIONS.md`, `OPEN_QUESTIONS.md`, and clean blueprint/draft/script in `deliverables/`. |
| `story-to-screenplay` | Transitioning a finished prose project (`--from-project <story-slug>`) or external prose manuscript into plain-text Fountain screenplay pages. | Stage `01` (import `source-story-v1.md`, adaptation axes, `>= 3` proposals) -> Stage `10` (`adaptation-map-vN.md` + `screenplay-vN.fountain`) -> `08` <-> `09` (2–3 rounds). | `SUMMARY.md`, `PROPOSALS.md` (`>= 3` orthogonal adaptation strategies), `DECISIONS.md`, `OPEN_QUESTIONS.md`, `artifacts/adaptation-map-vN.md`, and verified `.fountain` screenplay in `deliverables/`. |
| `revise-draft` | Improving, restructuring, or polishing a draft or screenplay supplied by the writer while protecting voice and sacred lines. | Stage `01` (voice & preservation brief) -> `08` (clean-room diagnosis) -> `PROPOSALS.md` (`>= 3` orthogonal revision paths—never skip rivals!) -> `09` (surgical edits via `apply_exact_edits.py`) <-> `08` (2–3 rounds). | `SUMMARY.md`, `PROPOSALS.md` (`>= 3` orthogonal revision strategies), `DECISIONS.md`, `OPEN_QUESTIONS.md`, exact edit receipts in `revisions/`, and revised clean draft/script in `deliverables/`. |
| `craft-diagnosis` | Diagnosing a specific craft problem ("the ending feels flat", "systemic pressure feels cartoon-evil", "dialogue reads like prose") or auditing a full manuscript without rewriting the whole piece. | Stage `01` (pin question & scope) -> Stage `08` (clean-room diagnosis across all four lenses + relevant `.claude/skills/`) -> Stage `09` (targeted sample fixes & trade-offs across 2 rounds). | `SUMMARY.md`, `PROPOSALS.md` (`>= 3` orthogonal fix strategies with concrete sample rewrites), `DECISIONS.md`, `OPEN_QUESTIONS.md`, and diagnostic report in `deliverables/`. |
| `compare-drafts` | Weighing two supplied versions of a story or scene to see how each works on the page, which story aim each wins under, and whether a hybrid beats both. | Stage `01` (pin both drafts & chronology status) -> Stage `08` (order-neutral clean-room comparison across all four lenses) -> `PROPOSALS.md` (`>= 3` paths: Version A, Version B, and a concrete Hybrid or structural third option) -> Round 2 verification. | `SUMMARY.md`, `PROPOSALS.md` (order-neutral side-by-side matrix & hybrid option), `DECISIONS.md`, `OPEN_QUESTIONS.md`, and comparison brief in `deliverables/`. |

### Graceful Missing-Draft Boundary

If the writer asks for `revise-draft`, `craft-diagnosis` (of an existing text), `compare-drafts`, or `story-to-screenplay` **without providing the required draft(s), source manuscript, or `--from-project <story-slug>`**:

1. **Stop cleanly.** Do not initialize a fake draft or invent, reconstruct, or hallucinate user prose.
2. **State plainly what is missing:** name the exact draft file(s), story slug, or pasted passage(s) needed (for `compare-drafts`, both versions, plus an optional note on whether chronology is known).
3. **Offer a clear alternative:** note that if the writer actually wants fresh drafting from an idea instead, they can say so and you will run `new-story` unaided.

---

## 3. Run Controls, Opt-In Modes & Ambiguity Recovery

### Default Run Controls (from `_config/writer.md`)

- **`Run Mode: unaided`** (`--run-mode unaided`): Run end-to-end autonomously from request pinning to verified deliverables without pausing after each stage.
- **`Iteration Round: 1 / 3`** (`--max-rounds 3`): Complete at least **2 full rounds** and cap iteration at **3 rounds**, governed by the Final-Round Stopping Rule.
- **`Spoiler Free: false`**: Normal transparent summaries by default.
- **`Chronology Known: false`**: In `compare-drafts`, treat draft order as unknown unless the writer explicitly supplies chronology (`--chronology-known`).

### Opt-In `interactive` and `spoiler-free` Modes

- **`interactive` mode (`--run-mode interactive`):** Enabled whenever the writer asks to review and steer step by step. Pause at the requested stage checkpoints, summarize what changed in plain English, record any human edits via `workflow_tool.py diff-edits`, and wait before advancing.
- **`spoiler-free` mode (`--spoiler-free`):** Enabled whenever the writer wants to experience the finished story fresh without plot reveals (as on [projects/unseen-orchard/README.md](projects/unseen-orchard/README.md)). In spoiler-free runs, `SUMMARY.md` and progress reports disclose only workflow status, structural design axes, and verification results—**zero plot twists, character reveals, or quoted draft passages** (`validate-deliverable` checks for zero 8-word n-gram overlaps between `SUMMARY.md` and `deliverables/`, `artifacts/draft-*`, or `artifacts/screenplay-*`). Rejected alternatives remain logged in `DECISIONS.md` and `PROPOSALS.md` for inspection after reading.

### Two-Tier Ambiguity Recovery Rule

When a user prompt leaves details open, recover cleanly without halting for an upfront questionnaire:

- **Tier 1 — Minor Missing Parameters (length, setting texture, secondary format details):** Adopt concrete, reversible working assumptions grounded in [_config/writer.md](_config/writer.md), log every assumption in `NOTES.md` (`## Working Assumptions`) and `OPEN_QUESTIONS.md` (`## Handled Unaided via Reversible Assumptions`), and continue unaided.
- **Tier 2 — Major Creative Forks (ending tone, narrator perspective, information timing, revision scope, adaptation interiority strategy):** Do not guess silently or stall. Map the fork onto 2–3 independent structural axes in `NOTES.md` (`## Design-Space Axes`) and develop **at least 3 orthogonal proposals** in `PROPOSALS.md` so the writer sees concrete alternatives side by side.

---

## 4. Per-Project Workspace Layout & Templates

Every run lives in `projects/<slug>/` (created from `templates/` by `workflow_tool.py init`). Never scatter project outputs inside the `stages/` folder tree—every project artifact belongs strictly inside `projects/<slug>/`.

```text
projects/<slug>/
  request.md          # Verbatim user request (immutable source of truth)
  STATE.md            # Cold-resumable state, active artifact versions, staleness & readiness
  NOTES.md            # Pinned constraints, working assumptions, subject research, axes & round ledger
  PROPOSALS.md        # Plain-language overview, Pugh side-by-side table, >= 3 proposals & recommendation
  DECISIONS.md        # >= 2 contrastive decision records (Why This, Why Not, Trade-Off)
  OPEN_QUESTIONS.md   # Reversible assumptions used unaided + optional knobs for next pass
  SUMMARY.md          # Executive overview (strictly spoiler-free when Spoiler Free: true)
  artifacts/          # Non-overwriting versioned artifacts (brief-v1.md, draft-v1.md, adaptation-map-v1.md, screenplay-v1.fountain...)
  critiques/          # Clean-room reader copies & Round 1 / Round 2 / Round 3 four-lens logs
  revisions/          # Exact-edit JSON orders & receipts from apply_exact_edits.py
  deliverables/       # Final clean reader-ready story or .fountain screenplay files (zero internal tags or jargon)
```

Exact schema alignment with `templates/`:

- [templates/STATE.md](templates/STATE.md): Tracks `Project`, `Workflow Mode`, `Run Mode`, `Spoiler Free`, `Chronology Known`, `Current Stage`, `Iteration Round` (`<k> / <max_rounds>`), `Next Action`, `## Active Artifact Versions` (`Role | Active File | Upstream Dependencies | Status`), `## Stale Artifacts`, and the 7-item `## Readiness Checklist`.
- [templates/NOTES.md](templates/NOTES.md): Tracks `## Pinned Request & Hard Constraints`, `## Working Assumptions`, `## Domain & Subject Research`, `## Design-Space Axes`, and `## Iteration & Critique Ledger` (`### Round 1`, `### Round 2`, and optional `### Round 3`, each logging `Artifacts Built / Updated`, `Goal Check`, `Cold Reader`, `Craft & Counterfactual`, `Plain-Language & Contrastive-Why`, and `Changes Planned for Next Round` / `Convergence Verdict`).
- [templates/PROPOSALS.md](templates/PROPOSALS.md): Tracks `## Putting the Pieces Together`, `## Side-by-Side Comparison`, `## Proposal 1`..`3` (each with `Design-Space Coordinates`, `### Core Idea`, `### Step-by-Step: Connecting the Pieces`, `### Concrete Sample / Demonstration`, `### Why This Choice Works`, `### Why Choose This Over the Alternatives & What You Give Up`), `## Recommended Choice — Why This and Why Not the Others`, and `## What We Assumed & Easy Knobs to Turn`.
- [templates/DECISIONS.md](templates/DECISIONS.md): Tracks `>= 2` numbered `## Decision N:` entries, each with `Question`, `Chosen Path`, `How It Works on the Page & Reader Effect`, `Alternatives Rejected (and Why Not)`, and `Trade-Off Accepted`.
- [templates/OPEN_QUESTIONS.md](templates/OPEN_QUESTIONS.md): Tracks `## Handled Unaided via Reversible Assumptions` and `## Optional Human Preferences for Next Iteration`.
- [templates/SUMMARY.md](templates/SUMMARY.md): Tracks `## What Was Requested & What We Built`, `## How the Pieces Fit Together`, and `## Recommended Direction & Next Step`.

### Non-Overwriting Versions & Upstream Staleness

Never overwrite a prior versioned artifact (`brief-v1.md` -> `brief-v2.md`, `draft-v1.md` -> `draft-v2.md`, `screenplay-v1.fountain` -> `screenplay-v2.fountain`). Whenever an upstream artifact advances along the dependency order (`source-story`/`brief` -> `pitches` -> `premise` -> `cast`/`characters` -> `world` -> `plot` -> `scene-weave`/`outline` -> `scenes`/`adaptation-map` -> `draft` -> `screenplay`), mark affected downstream files as `stale` in `STATE.md` until refreshed in a new version. Before finalizing, resolve every stale artifact so `workflow_tool.py status <slug>` reports zero staleness errors.

---

## 5. End-to-End Execution Loop

```mermaid
flowchart TD
  REQ["User Request (+ Optional Draft / Story)"] --> CHK{"Required source<br/>present?"}
  CHK -- "Missing in revise/diagnose/compare/adapt" --> STOP["Stop cleanly & ask for source<br/>(never invent prose)"]
  CHK -- "Ready" --> INIT["1. workflow_tool.py init<br/>Pin request.md, STATE.md, NOTES.md"]
  INIT --> RES["2. Subject & Domain Research<br/>Log in NOTES.md"]
  RES --> AXES["3. Map Design-Space Axes &<br/>Build >= 3 Orthogonal Proposals"]
  AXES --> BUILD["4. Run Active Stages (01-07 or 10)<br/>Versioned artifacts/v1..vN"]
  BUILD --> CLEAN["5. workflow_tool.py clean-view<br/>Strip tags, notes & verify footers"]
  CLEAN --> LENS["6. Four Sequential Clean-Room Lenses<br/>Goal | Cold Reader | Craft & Counterfactual | Plain-Language"]
  LENS --> REV["7. Stage 09 Surgical Revision<br/>apply_exact_edits.py -> next version"]
  REV --> CAP{"Round < max_rounds (2-3)<br/>& real issues remain?"}
  CAP -- "Yes (apply Final-Round Stopping Rule on closing pass)" --> CLEAN
  CAP -- "Converged (Round >= 2)" --> VER["8. Verify Deliverables<br/>status, check-jargon, screenplay_tool, validate-deliverable"]
  VER --> DEL["9. Deliver Clean Package<br/>SUMMARY.md, PROPOSALS.md, DECISIONS.md, deliverables/"]
```

### Step 1 — Initialize Workspace & Pin Constraints

Run `workflow_tool.py init` (adding `--from-project <story-slug>` when converting an existing StoryTest prose project cleanly without altering it), copy any user-supplied draft(s) verbatim into `artifacts/` as `draft-v1.md` (or `version-a-v1.md` / `version-b-v1.md` or `source-story-v1.md`), and populate `NOTES.md`:

- Quote or summarize the verbatim prompt under `## Pinned Request & Hard Constraints`, explicitly listing sacred lines, must-keep plot beats, voice traits, and boundaries.
- Log all Tier 1 defaults from `_config/writer.md` under `## Working Assumptions` and `OPEN_QUESTIONS.md`.

### Step 2 — Subject & Domain Research

Before inventing world rules, professions, historical details, or institutional procedures, run a dedicated **Subject & Domain Research** pass and record concrete findings under `## Domain & Subject Research` in `NOTES.md`. Grounding details in real-world craft, physical constraints, or domain logic prevents generic placeholders and makes inferred world details feel lived-in without info-dumping.

### Step 3 — Orthogonal Design-Space Axes & Multi-Proposal Generation

In **every operating mode** (including `story-to-screenplay`, `revise-draft`, `craft-diagnosis`, and `compare-drafts`), generate **at least 3 genuinely orthogonal proposals** in `PROPOSALS.md`:

1. Lock **2–3 independent structural axes** in `NOTES.md` (`## Design-Space Axes`) *before* drafting proposals (for example: *Information Timing*, *Dramatic Engine & Personal Cost*, *Revision Scope*, or *Interiority Strategy*).
2. Assign each proposal (`Proposal 1`, `Proposal 2`, `Proposal 3`) a **unique coordinate combination** on those axes so no two proposals are cosmetic variants of the same plot or edit plan (`validate-deliverable` enforces unique coordinates and pairwise word-set Jaccard similarity strictly `< 0.72`).
3. *Binary-axis exception:* Two proposals are permitted **only** when a strict binary constraint genuinely exists, explicitly documented with `binary_axis_justification:` (`>= 6` words) **and** paired with a substantive `Hybrid` option combining strengths of both.
4. Build a **Pugh Side-by-Side Comparison** table comparing every proposal against a clear **Baseline / Straightforward Default** (or the brought-in draft) across at least **4 qualitative reader-experience criteria**—never invent fake numeric scores (such as "87/100").
5. Write each proposal's `### Concrete Sample / Demonstration` (an actual scene excerpt, Fountain page sample, rewritten lines, or concrete beat sequence) and commit to `### Why Choose This Over the Alternatives & What You Give Up` before naming the winner in `## Recommended Choice — Why This and Why Not the Others`.
6. Record at least **2 load-bearing Contrastive Y-Statement decisions** in `DECISIONS.md` (*Question -> Chosen Path -> How It Works on the Page & Reader Effect -> Alternatives Rejected and Why Not -> Trade-Off Accepted*).

### Step 4 — Stage Execution

Execute the required stage contracts in order, loading each stage's `CONTEXT.md` and only the `.claude/skills/` and `sources/` files it specifies:

- [stages/01-brief-and-premise/CONTEXT.md](stages/01-brief-and-premise/CONTEXT.md) — Brief, voice/preservation record, `--from-project` import check, and orthogonal premise/adaptation axes.
- [stages/02-characters/CONTEXT.md](stages/02-characters/CONTEXT.md) — Cast, constrained agency, bond levers, emotional resonance profile, opponent weight, and moral argument.
- [stages/03-world-and-symbols/CONTEXT.md](stages/03-world-and-symbols/CONTEXT.md) — Implied world details, atmospheric mood cues, display manners, subject grounding, and organic symbols.
- [stages/04-plot/CONTEXT.md](stages/04-plot/CONTEXT.md) — Structure (adversarial, systemic, chronic, ensemble, or four-part observational turns), reveals, knowledge timing, and genre promises.
- [stages/05-scene-weave/CONTEXT.md](stages/05-scene-weave/CONTEXT.md) — Ordered scene or episode sequence, contrasting emotional ripples, and tension rhythm (handoff to `06` for prose or `10` for direct screenplay).
- [stages/06-scenes/CONTEXT.md](stages/06-scenes/CONTEXT.md) — Action-driven scene drafting.
- [stages/07-dialogue/CONTEXT.md](stages/07-dialogue/CONTEXT.md) — Subtext, character voice, and spoken turns.
- [stages/08-critique/CONTEXT.md](stages/08-critique/CONTEXT.md) — Clean-room four-lens critique (on `.md` or `.fountain`).
- [stages/09-revision/CONTEXT.md](stages/09-revision/CONTEXT.md) — Surgical exact-edit revision, convergence verification, or transition to Stage 10 adaptation.
- [stages/10-screenplay/CONTEXT.md](stages/10-screenplay/CONTEXT.md) — `adaptation-map-vN.md` (externalizing inner thoughts & defending offscreen world gaps) and Fountain screenplay drafting checked by `scripts/screenplay_tool.py`.

Shared stage conventions live in [stages/how-stages-work.md](stages/how-stages-work.md).

### Step 5 — Clean-Room Multi-Lens Critique Loop (2–3 Rounds)

Before every critique pass, strip internal drafting tags, Fountain notes/boneyard, HTML comments, and trailing `## Verify` sections so the draft is evaluated strictly on what a reader experiences:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
  projects/<slug>/artifacts/draft-v1.md \
  --output projects/<slug>/critiques/clean-round-1.md
```

Evaluate the clean reader copy sequentially through all **four clean-room lenses** and record findings in `critiques/round-<k>.md` and `NOTES.md` (`### Round <k>`):

1. **Goal Check (Excuse-Blind):** Compare the clean text strictly against verbatim `request.md` and `## Pinned Request & Hard Constraints`. Catch scope drift, dropped constraints, or rationalized shortcuts.
2. **Cold First-Time Reader:** Read line by line as someone seeing the story or script for the first time. Track what is clear, what creates genuine anticipation, emotional restraint, or care, where confusion or flatness creeps in, and what promises are set up or left hanging.
3. **Craft & Counterfactual Stress-Test:** Test major choices against all six frozen owner theories in `sources/` (Implied World, Gap, Anticipation, Bond, Affective Resonance, Circumstance and Agency) and run **Remove / Swap / Flip** counterfactual probes: what actually breaks on the page if a scene, backstory detail, or twist is removed, swapped for a rival choice, or flipped? In `revise-draft`, verify voice and sacred lines remain intact; on `.fountain` screenplays, verify playability via `scripts/screenplay_tool.py check --strict`.
4. **Plain-Language & Contrastive-Why Audit:** Check every human-facing file (`PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and `deliverables/`) against [stages/plain-language-guide.md](stages/plain-language-guide.md) and `workflow_tool.py check-jargon`. Confirm every claim follows the three-step causal bridge (*on the page -> in the reader's mind -> downstream payoff*) and explains why alternatives were rejected and what trade-off remains.

### Step 6 — Surgical Revision & Final-Round Stopping Rule

Apply planned changes in Stage 09 via [stages/09-revision/scripts/apply_exact_edits.py](stages/09-revision/scripts/apply_exact_edits.py) using a JSON edit order saved in `revisions/`:

- Always write to a **new version** (`draft-v1.md` -> `draft-v2.md`, or `screenplay-v1.fountain` -> `screenplay-v2.fountain`; the script refuses to overwrite an existing target).
- Protect author prose and scripts using the `checks` block: `sacred_lines` (exact line/paragraph or `first_story_line`/`last_story_line` reference), `untouched_sections` (byte-identical level-2 Markdown sections or Fountain `INT./EXT.` scene headings), and `forbidden_patterns` (for example, straight double quotes or retired phrasing).
- Preview with `--dry-run`, verify paragraph/word rhythm with `--count` and optional `--section`, then execute and archive the diff receipt in `revisions/`.

**Convergence Cap & Final-Round Stopping Rule:**

- Complete at least **2 full critique-and-revision rounds** (`Round 1` and `Round 2`), capped at **`max_rounds` (default `3`)**.
- On the **closing pass** (Round 2 if converged, or Round 3 at the cap), enforce the **Final-Round Stopping Rule**: fix **only newly introduced contradictions or mechanical slips**. Do not launch fresh structural overhauls on the final round, so iteration converges cleanly without eroding prose that already works.

---

## 6. Craft Protections (Kept-Case Invariants)

Every critique, adaptation, and comparison pass must honor the fourteen craft benchmarks in [kept-cases/README.md](kept-cases/README.md), especially these safeguards:

### Sound-Scene Protection (Case 10)

When a scene already works cleanly on the page:

- **Declare it plainly as a sound scene with nothing important wrong**, and mark any optional taste suggestions explicitly as minor or optional. Do not invent busywork or manufacture flaws to justify a critique pass.
- **Quote specific lines** showing why the scene carries its weight on the page.
- **Never issue ungrounded stock notes** such as *"show, don't tell"*, *"raise the stakes"*, or *"make the hero more likable"*. Every critique finding must point to an actual line or sequence on the page, explain its effect in the reader's mind, and show what downstream payoff breaks.

### Order-Neutral Two-Draft Comparison (Case 11)

When running `compare-drafts` with `Chronology Known: false` (it is **unknown which version came first**):

- **State explicitly** at the top of `PROPOSALS.md` and `SUMMARY.md` that draft chronology is unknown.
- **Credit early setups in both versions** and show which story aim each version wins under (plus how a concrete hybrid could combine their strengths).
- **Never use order-assuming language** (`validate-deliverable` rejects all 10 order-assuming patterns: `was/were cut from`, `cut from version/draft`, `restored from`, `originally`, `the newer/older/earlier/later/original/revised draft/version`, `the new/old/original ending`, `you cut/added/removed/deleted/restored`, `was/were removed from`, `was/were added in/to`, `in the revision`).

### Affective Restraint, Systemic Pressure & Screen Adaptation (Cases 12–14)

- **Restrained grief & comic contrast (Case 12):** Never advise forcing tears or long emotional speeches where quiet composure inside an ordinary task and a brief comic contrast beat already hold deep weight.
- **Systemic pressure without a cartoon villain (Case 13):** Never ask for a mustache-twirling villain when impersonal policy, economic pressure, or a chronic reality drives the conflict.
- **Prose interiority & open gaps on screen (Case 14):** Translate inner thoughts into playable physical behaviour and hold open world mysteries offscreen or in sound rather than dumping cognition into action lines.

---

## 7. Automated CLI Tooling Reference

Always invoke Python with `PYTHONDONTWRITEBYTECODE=1 python3 -B` so no bytecode caches enter the repository.

### `scripts/workflow_tool.py` (All 7 Subcommands)

```bash
# 1. Initialize a new project workspace (use --from-project <slug> in story-to-screenplay)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py init <slug> \
  --mode <new-story|revise-draft|craft-diagnosis|compare-drafts|story-to-screenplay> \
  [--from-project <story-slug>] \
  --request "Your verbatim request here" \
  [--run-mode unaided|interactive] [--max-rounds 3] [--spoiler-free] [--chronology-known]

# 2. Check cold-resume state, artifact versions, and upstream/downstream staleness
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug> [--json]

# 3. Strip internal [from: ...] tags, Fountain notes/boneyard, HTML comments, and ## Verify sections
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
  projects/<slug>/artifacts/draft-v1.md --output projects/<slug>/critiques/clean-round-1.md

# 4. Scan human-facing files (including .fountain deliverables) against all jargon rules
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-jargon projects/<slug> [--json]

# 5. Validate all 8 deliverable quality gates (alias: validate-project)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py validate-deliverable <slug> [--json]

# 6. Log post-handover human edits into stages/owner-edits.md
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug> \
  [--owner-edits stages/owner-edits.md]

# 7. Run all 7 repository integrity checks (frozen theories, size < 100 KB, links, single-agent rules)
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-repo --root . [--json]
```

### `scripts/screenplay_tool.py` (Fountain Validation, Runtime Stats & Clean-View)

```bash
# Validate Fountain syntax, inner-cognition leaks in action lines, and action block density
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/screenplay_tool.py check \
  projects/<slug>/deliverables/screenplay-v2.fountain --strict [--json]

# Report scenes, speakers, dialogue ratio, and ~55-line Courier pages/minutes
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/screenplay_tool.py stats \
  projects/<slug>/artifacts/screenplay-v2.fountain [--json]

# Strip Fountain boneyard /* ... */, [[notes]], comments, and ## Verify blocks
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/screenplay_tool.py clean-view \
  projects/<slug>/artifacts/screenplay-v1.fountain --output projects/<slug>/critiques/clean-round-1.fountain
```

### `stages/09-revision/scripts/apply_exact_edits.py`

```bash
# Preview an exact-edit order without writing the target file
PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py \
  --edits projects/<slug>/revisions/round-1-edits.json --dry-run

# Apply the verified edit order (creates a new version; never overwrites target)
PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py \
  --edits projects/<slug>/revisions/round-1-edits.json

# Count story-only words, paragraphs, long paragraphs, and quote formatting (whole file or selected sections)
PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py \
  --count projects/<slug>/artifacts/draft-v2.md --long-para 60 --section "## 1."
```

### Pre-Delivery Verification Checklist

Before handing any finished project to the writer, run and confirm zero errors from:

1. `workflow_tool.py status <slug> --json` (`ok: true`, with zero unresolved stale artifacts or warnings—`status --json` reports marked stale files as warnings, while `validate-deliverable` rejects any unresolved stale artifact).
2. `workflow_tool.py check-jargon projects/<slug> --json` (`ok: true`, zero violations across `PROPOSALS.md`, `SUMMARY.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, and `deliverables/`).
3. `workflow_tool.py validate-deliverable <slug> --json` (`ok: true` across all 8 checks: cold-resume state, `>= 2` rounds with all 4 lenses, pinned notes, `>= 3` orthogonal proposals with Jaccard `< 0.72`, `>= 2` contrastive decisions, mode-specific order-neutral / spoiler-free / screenplay rules, and zero jargon).
4. `screenplay_tool.py check <deliverable>.fountain --strict --json` (when delivering a Fountain screenplay: zero structural errors, zero internal-cognition leaks, compact visual action blocks).
5. `workflow_tool.py check-repo --root . --json` (`ok: true` across all 6 frozen theories, `< 100,000` byte ceiling, zero ebook binaries, zero legacy clutter, zero stage outputs, valid Markdown links, and single-agent entrypoints).
