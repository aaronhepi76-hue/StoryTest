# Revision Logs, Exact Edits & Convergence Rules

*Sources: single-agent workspace auditability and convergence rules grounded in [docs/research-foundations.md](../../../docs/research-foundations.md), [WORKFLOW.md](../../../WORKFLOW.md), and [stages/plain-language-guide.md](../../plain-language-guide.md); every earlier version kept untouched, every finding explicitly answered, every local edit mechanically verified via [apply_exact_edits.py](../scripts/apply_exact_edits.py), and recurring faults fixed at their earliest upstream source.*

Contents: 1 What a revision log holds. 2 Convergence cap (2–3 rounds) and Final-Round Stopping Rule. 3 Applying exact edits with `apply_exact_edits.py`. 4 Clean plan updates, upstream tracing, and new-prose follow-up. 5 Finalizing deliverables, writer feedback, and workshop fixes.

## 1. What a revision log holds (`projects/<slug>/revisions/round-<k>-log.md`)

Record each revision pass in `projects/<slug>/revisions/round-<k>-log.md` in this order:

1. **From and to:** Exact source and target versioned paths inside `projects/<slug>/artifacts/` (for example, `projects/<slug>/artifacts/draft-v1.md` to `projects/<slug>/artifacts/draft-v2.md`, or `plot-v1.md` to `plot-v2.md`).
2. **Clashes settled first:** Where two Stage 08 findings pulled in opposite directions, state what was chosen, what was declined, and why. Settling clashes first prevents conflicting edits downstream.
3. **Findings table:**

| ID | Lens & Finding | Verdict | What Changed & Where |
|---|---|---|---|

   Every verdict is *accepted*, *accepted in part* (naming what was kept, what was declined, and why), or *rejected* (stating why). Name the exact scene, section, or episode so a human reader can locate every edit immediately. When `Spoiler Free: true` is active in `STATE.md`, record both the chosen story reading and rejected alternative inside `revisions/round-<k>-log.md` and `DECISIONS.md` while keeping human-facing check-in notes free of plot reveals.
4. **Exact-edit receipt and diff:** Include or reference `projects/<slug>/revisions/round-<k>-edits.json` and the stdout receipt/diff from `apply_exact_edits.py` (or a unified diff and rationale for full scene rebuilds or updated planning sheets).
5. **Unmet goals and trade-offs (no moving the goalposts):** Compare the revised work directly against untouched `projects/<slug>/request.md` (and raw quoted words from item 1 of any `revisions/feedback-<k>.md`), never only against indirect stand-in numbers. If satisfying one requirement (such as protecting voice or expanding a beat) leaves another original goal unmet, **do not move the goalposts** by redefining the goal as passed ([word-list.md](../../../.claude/skills/hard-to-vary/references/word-list.md)). Disclose the trade-off plainly here, in `DECISIONS.md`, and in `PROPOSALS.md`.
6. **Stale artifacts resolved:** List any downstream files invalidated by an upstream revision and confirm which new versions refreshed them so `projects/<slug>/STATE.md` closes with `Stale Artifacts: None`.
7. **Workshop rules flagged (if any):** Record any finding traced to a stage contract or craft guide so it routes to [error-correction/SKILL.md](../../../.claude/skills/error-correction/SKILL.md) (Section 5).

## 2. Convergence cap (2–3 rounds) and Final-Round Stopping Rule

- **Minimum 2 rounds, capped at 3 rounds (`max_rounds: 3` default):** Every substantive project completes at least `Round 1` and `Round 2` with all four Stage 08 lenses logged in `projects/<slug>/NOTES.md` ([_config/writer.md](../../../_config/writer.md), item 9). Do not exceed `max_rounds` unless the writer explicitly authorizes another pass.
- **Escalating repeated findings (before the closing pass):** While rounds remain before the cap, any finding raised across two rounds that was left open or only half-fixed must not be deferred again—either resolve its root cause cleanly now, or turn the genuine creative fork into an explicit option in `PROPOSALS.md` and `DECISIONS.md`.
- **Final-Round Stopping Rule (takes precedence on the closing pass):** On the closing pass (`Round 2` when converged, or `Round 3` at the cap), fix **only newly introduced contradictions or mechanical slips** caused by the previous revision. Do **not** reopen the draft for fresh structural overhauls or taste rewrites. Place remaining optional polish or alternative directions in `projects/<slug>/OPEN_QUESTIONS.md` (`## Optional Human Preferences for Next Iteration`) and `projects/<slug>/PROPOSALS.md` (`## What We Assumed & Easy Knobs to Turn`).

## 3. Applying exact edits with `apply_exact_edits.py`

For local prose edits, never rewrite a whole manuscript from memory. Save a JSON edit order in `projects/<slug>/revisions/round-<k>-edits.json` and execute [stages/09-revision/scripts/apply_exact_edits.py](../scripts/apply_exact_edits.py) with `PYTHONDONTWRITEBYTECODE=1 python3 -B`:

```bash
# Preview an edit order without writing the target file
PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py \
  --edits projects/<slug>/revisions/round-1-edits.json --dry-run

# Apply the verified edit order (optional: --no-diff, --long-para 60; positional <order.json> also accepted)
PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py \
  --edits projects/<slug>/revisions/round-1-edits.json

# Count story-text-only words, paragraphs, long paragraphs, and quote formatting
PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py \
  --count projects/<slug>/artifacts/draft-v2.md --long-para 60 --section "## 1."
```

*Story-only counter behavior:* `--count` excludes Markdown headings, leading file-header italic notes, inline source-trace markers, scene breaks, and trailing `## Verify` sections. `--section` is repeatable and errors cleanly if zero story sections match or if `## Verify` is targeted.

### Exact JSON edit-order schema

```json
{
  "source": "../artifacts/draft-v1.md",
  "target": "../artifacts/draft-v2.md",
  "edits": [
    {
      "id": "R1-1",
      "find": "exact old text",
      "replace": "exact new text",
      "match": "one"
    },
    {
      "id": "R1-2",
      "find": "repeated phrase",
      "replace": "sharper phrase",
      "match": "all",
      "expected_count": 3,
      "verify_absent": true
    }
  ],
  "checks": {
    "forbidden_patterns": [
      {"pattern": "\"", "scope": "story", "label": "straight double quotes"}
    ],
    "sacred_lines": [
      "Exact story line or paragraph that must remain verbatim.",
      {"text": "Exact substring when explicitly needed", "match": "substring"},
      {"file": "../artifacts/draft-v1.md", "position": "first_story_line"},
      {"file": "../artifacts/draft-v1.md", "position": "last_story_line"}
    ],
    "untouched_sections": [
      "## 1. Opening",
      {"section": "## 2.", "file": "../artifacts/draft-v1.md"}
    ]
  }
}
```

### Mechanical guarantees enforced by `apply_exact_edits.py`

- **Path resolution:** Relative `source` and reference `file` paths resolve relative to the JSON order's folder first (`projects/<slug>/revisions/` -> `../artifacts/draft-v1.md`), then fall back to the current working directory (`projects/<slug>/artifacts/draft-v1.md`). When `source` resolves via the order file's folder, relative `target` resolves there too.
- **Non-overwriting safety:** Refuses to run if `target` already exists (including dangling symlinks) or resolves to `source`. Every earlier version stays untouched.
- **Exact matching and zero-repeat checks:** Refuses empty `edits`, missing `id`, no-op edits (`find == replace`), zero matches, or more than one match when `"match": "one"` (the default). For `"match": "all"`, enforces `expected_count` (when given) and verifies zero stray occurrences remain (`verify_absent` defaults to `true` unless the replacement contains `find`), printing `zero-repeat=0 remaining` in the receipt.
- **Deterministic pre-write checks:** `checks` permits only `forbidden_patterns`, `sacred_lines`, and `untouched_sections`. In `forbidden_patterns`, literal text matching on `"scope": "story"` is the default (run `apply_exact_edits.py --help` for full pattern-matching and `"scope": "all"` options). Any failed check aborts **before** `target` is written.
- **Size ceiling warning:** Warns if `target` reaches `100,000` bytes; split longer manuscripts into `-part1.md`, `-part2.md` under `100,000` bytes.

## 4. Clean plan updates, upstream tracing, and new-prose follow-up

- **Revise at the earliest stage the fault came from:** Follow the root-cause trace from [critique-rounds.md](../../08-critique/references/critique-rounds.md) (Section 5). Mend an inherited flaw in the earliest upstream artifact (`brief-vN.md`, `cast-vN.md`, `world-vN.md`, `plot-vN.md`, `scene-weave-vN.md`) inside `projects/<slug>/artifacts/`, mark downstream artifacts `stale` in `STATE.md`, and let the fix propagate forward rather than patching symptoms scene by scene. The same principle holds at small scale: when an entire scene fails, rebuild the scene before polishing dialogue lines.
- **Clean updates for revised plans (no split truth):** Update changed sections directly inside the new version (`projects/<slug>/artifacts/plot-v2.md`) instead of leaving outdated earlier sections contradicted by an appended correction block. Never verbally retract a planning rule inside a revision log without writing the new version of that planning file.
- **Change only what the log authorizes:** Every edit must correspond to an accepted finding or logged writer note; any extra adjustment is either documented with its reason or removed.
- **Substantial new prose vs. local edits:** Pure cuts and local phrase edits are verified by `apply_exact_edits.py`'s diff receipt (`new-prose clean-room check: not run (cuts and local phrase edits only — exact-edit script diff verified)`). Whenever a revision adds substantial new story prose (new scenes or multi-sentence additions affecting timeline, physical blocking, or who knows what), run a focused clean-room Stage 08 follow-up pass (`clean-view` + Cold Reader and Craft/Counterfactual check) on the updated draft before delivery—or, if closing at `max_rounds`, record `new-prose clean-room check: not run` explicitly in the log with the reason.

## 5. Finalizing deliverables, writer feedback, and workshop fixes

- **Marker-free reader deliverables (`clean-view`):** Strip all inline source-trace comments, HTML comments, and trailing `## Verify` footers when publishing into `projects/<slug>/deliverables/`:
  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
    projects/<slug>/artifacts/draft-v2.md \
    --output projects/<slug>/deliverables/story.md
  ```
- **Contrastive `DECISIONS.md` (`>= 2` decisions):** Record every load-bearing choice following [templates/DECISIONS.md](../../../templates/DECISIONS.md) (`## Decision 1:`, `## Decision 2:`, ... with `Question`, `Chosen Path`, `How It Works on the Page & Reader Effect`, `Alternatives Rejected (and Why Not)`, and `Trade-Off Accepted`).
- **Finalizing `PROPOSALS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and `STATE.md`:**
  - Align `PROPOSALS.md` with [templates/PROPOSALS.md](../../../templates/PROPOSALS.md): at least **3 genuinely distinct orthogonal proposals** in every mode (including `revise-draft` and `compare-drafts`) with unique design-space coordinates and low overlap (Jaccard `< 0.72`), a side-by-side Pugh comparison table across at least 4 qualitative criteria, a comparative recommendation explaining why every non-primary option was not chosen and when to pick each alternative, plus reversible assumptions and easy knobs to turn.
  - Align `SUMMARY.md` with [templates/SUMMARY.md](../../../templates/SUMMARY.md): when `Spoiler Free: true`, keep `SUMMARY.md` strictly free of plot reveals and 8-word overlaps with `deliverables/` or `artifacts/draft-*`; in `compare-drafts` when `Chronology Known: false`, keep `PROPOSALS.md` and `SUMMARY.md` strictly order-neutral.
  - Update `STATE.md` (`Active Artifact Versions`, `Stale Artifacts: None`, `Iteration Round`, and all 7 `Readiness Checklist` items).
- **Pre-delivery deterministic CLI verification suite:**
  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py status <slug> --json
  PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-jargon projects/<slug> --json
  PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py validate-deliverable <slug> --json
  ```
- **Post-handover human edits (`diff-edits`) and writer feedback (`feedback-<k>.md`):**
  - When handing over deliverables for human editing (such as in `interactive` mode or between sessions), save a baseline snapshot inside `projects/<slug>/handed-over/` (or `projects/<slug>/deliverables/.baseline/`) and run:
    ```bash
    PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug> \
      --owner-edits stages/owner-edits.md
    ```
  - Record any written writer feedback verbatim in `projects/<slug>/revisions/feedback-<k>.md`: (1) exact quoted words with date and attachments, (2) plain-English reading plus nearest alternative reading (following the two-tier ambiguity recovery rule in [WORKFLOW.md](../../../WORKFLOW.md#two-tier-ambiguity-recovery-rule)), (3) what was checked and found, (4) numbered rules distinguishing project-only (`brief-vN.md`) vs. standing preferences (`_config/writer.md`), setting `Spoiler Free: true` in `STATE.md` immediately if requested, and (5) what changed.
- **Faults in the workshop:** If a finding or repeated rows in [stages/owner-edits.md](../../owner-edits.md) show that a stage contract or craft guide misreads an owner theory, gives faulty guidance, or points to the wrong file, fix this story now and route the workshop fix through [error-correction/SKILL.md](../../../.claude/skills/error-correction/SKILL.md) ([stages/how-stages-work.md](../../how-stages-work.md)).
