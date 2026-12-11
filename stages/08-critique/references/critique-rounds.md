# Clean-Room Critique Rounds

*Sources: single-agent clean-room multi-lens self-critique grounded in [docs/research-foundations.md](../../../docs/research-foundations.md); tracing a fault back to its earliest source; the four frozen owner theories in [sources/README.md](../../../sources/README.md) (especially [gap-theory-of-narrative.md](../../../sources/gap-theory-of-narrative.md), principle 5 and Part 2 on endings and mystery vs. wonder); John Truby, The Anatomy of Story (on endings that keep working after the last line), rendered self-contained in plain English; and the craft benchmarks in [kept-cases/README.md](../../../kept-cases/README.md).*

**What is already in the craft guides, and not repeated here.** Each craft guide's diagnostic sequence (pin the symptom on the page, find the cause, build a rival diagnosis, fix the smallest thing) lives in `.claude/skills/`. Three false endings and how an ending reframes the opening live in [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md); checking reversals lives in [reveals-and-withholding.md](../../../.claude/skills/plot/references/reveals-and-withholding.md); dialogue flaw families live in [flaws-and-fixes.md](../../../.claude/skills/dialogue/references/flaws-and-fixes.md); counterfactual tests live in [hard-to-vary/SKILL.md](../../../.claude/skills/hard-to-vary/SKILL.md) and [word-list.md](../../../.claude/skills/hard-to-vary/references/word-list.md); error escalation lives in [error-correction/SKILL.md](../../../.claude/skills/error-correction/SKILL.md); and plain-English standards live in [stages/plain-language-guide.md](../../plain-language-guide.md). This guide details clean-room round setup (Section 1), the four sequential lenses (Section 2), sound-scene protection (Section 3), order-neutral two-draft comparison (Section 4), grounded finding anatomy and root-cause tracing (Section 5), and the ending-backwards lens with its rival view (Section 6).

Contents: 1 Preparing a clean-room round. 2 The four sequential clean-room lenses. 3 Sound-scene protection and line-grounded findings (Case 10). 4 Order-neutral two-draft comparison (Case 11). 5 Anatomy of a grounded finding and root-cause tracing. 6 The ending-backwards lens and rival view.

## 1. Preparing a clean-room round

- **Why clean-room isolation matters for a single assistant:** Drafting notes, inline source-trace markers, HTML comments, and trailing `## Verify` blocks quietly nudge self-evaluation toward defending what you meant to write rather than judging what actually lands on the page. Stripping them mechanically before reading forces an honest encounter with the reader's experience.
- **Always generate a clean reader copy first:**
  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
    projects/<slug>/artifacts/<target>.md \
    --output projects/<slug>/critiques/clean-round-<k>.md
  ```
  In `compare-drafts`, run `clean-view` on both drafts (`version-a-v1.md` and `version-b-v1.md`) into `projects/<slug>/critiques/clean-round-<k>-a.md` and `projects/<slug>/critiques/clean-round-<k>-b.md`.
- **Where rounds are stored:** Save full round notes in `projects/<slug>/critiques/round-<k>.md` (or per-lens files `round-<k>-goal-check.md`, `round-<k>-cold-reader.md`, `round-<k>-craft-counterfactual.md`, `round-<k>-plain-language.md`), and append a complete `### Round <k>` entry under `## Iteration & Critique Ledger` in `projects/<slug>/NOTES.md` covering all four lenses.
- **2–3 round budget:** Complete at least **2 full rounds** (`Round 1` and `Round 2`), capped at `max_rounds` (default **3 rounds** in [_config/writer.md](../../../_config/writer.md), item 9). On the closing pass, follow the **Final-Round Stopping Rule** in [revision-log.md](../../09-revision/references/revision-log.md) so iteration converges cleanly without eroding working prose.
- **No separate AI fix verifier:** Do not burn a critique pass checking whether edits landed, whether formatting stayed clean, or whether counts match. Mechanical verification belongs to Stage 09's deterministic script ([apply_exact_edits.py](../../09-revision/scripts/apply_exact_edits.py)). Reserve a focused Stage 08 new-prose pass only when a revision introduces substantial new story prose (new scenes or multi-sentence additions affecting timeline, physical blocking, or who knows what).

## 2. The four sequential clean-room lenses

Run all four lenses in order during every critique round, respecting each lens's input boundary:

| Order | Lens | Allowed Project Workspace Inputs (and Clean-Room Exclusions) | Core Job |
|---|---|---|---|
| 1 | **Goal Check** (Excuse-Blind) | Untouched `projects/<slug>/request.md`, `NOTES.md` hard constraints, `critiques/clean-round-<k>.md` (plus `artifacts/draft-v1.md` in `revise-draft` and raw quoted words from item 1 of any `revisions/feedback-<k>.md`). *Exclude revision logs, planning rationalizations, and stand-in explanations.* | Answer bluntly whether the work actually fulfills the writer's raw request without moving the goalposts ([word-list.md](../../../.claude/skills/hard-to-vary/references/word-list.md)). |
| 2 | **Cold First-Time Reader** (*Cold Reader*) | `projects/<slug>/critiques/clean-round-<k>.md` **only** (*exclude `STATE.md`, `NOTES.md`, `request.md`, `brief-vN.md`, planning artifacts, and revision logs*). | Read straight through as a fresh first-time reader: track what grips, where attention drops, where prose turns murky or flat, what promises open or close, and whether a scene is already sound (Section 3). |
| 3 | **Craft & Counterfactual** | Clean copy + `brief-vN.md` + active planning artifacts in `artifacts/` + `artifacts/draft-v1.md` (in `revise-draft`) + frozen theories (`sources/`) + relevant `.claude/skills/`. | Stress-test load-bearing choices using **Remove / Swap / Flip / Two Routes** counterfactual probes and the ending-backwards lens (Section 6). In `revise-draft`, audit voice drift, seams, and sacred lines against `draft-v1.md`. In `compare-drafts`, apply Order-Neutral Comparison (Section 4). |
| 4 | **Plain-Language & Contrastive-Why** | `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and reader-facing deliverables + [stages/plain-language-guide.md](../../plain-language-guide.md) + `scripts/workflow_tool.py check-jargon`. | Strip insider shorthand, confirm every explanation uses the three-step causal bridge (*on the page -> in the reader's mind -> downstream payoff*), and ensure every choice states *why this, why not the alternatives, and what trade-off remains*. |

## 3. Sound-scene protection and line-grounded findings (Case 10)

Every critique pass must honor the sound-scene safeguard ([kept-cases/10-sound-scene-nothing-wrong.md](../../../kept-cases/10-sound-scene-nothing-wrong.md)):

- **Recognize and protect sound scenes:** No narrative theory claims every scene is broken. When a scene or passage already carries its weight cleanly on the page, **state plainly that it is a sound scene with no important fault (nothing important wrong)**, and label any optional polish thoughts explicitly as *minor* or *optional* taste notes. Do not manufacture flaws just to look thorough.
- **Quote what works and explain why:** Name at least one concrete strength, quote or point directly to the line doing the work, and trace how it lands in the reader's mind (for example, how a physical gesture or silence reveals a character's inner conflict without anyone naming it aloud).
- **Ground every fault in exact text:** For every fault you raise, quote the specific line or sequence and state concretely what it fails to do for a first-time reader. Never misread what is already on the page—do not accuse a scene of "telling" or "missing" something that an action or detail already shows clearly.
- **Banned stock notes:** Never issue ungrounded writing-class slogans. Specifically ban stock notes such as *"show, don't tell"*, *"raise the stakes"*, *"add more conflict"*, *"needs more tension"*, and *"make the character more likable"*. Either replace the slogan with a quoted line and the three-step causal bridge (*on the page -> in the reader's mind -> downstream payoff*), or drop the note entirely.

## 4. Order-neutral two-draft comparison (Case 11)

When running `compare-drafts`, inspect `Chronology Known` in `projects/<slug>/STATE.md` before comparing Version A and Version B ([kept-cases/11-two-versions-which-is-better.md](../../../kept-cases/11-two-versions-which-is-better.md)):

- **When `Chronology Known: false` (default when the writer has not told you which version came first):**
  1. **State openly that draft chronology is unknown:** Declare clearly at the top of the critique, `PROPOSALS.md`, and `SUMMARY.md` that it is unknown which version was written first or later, and evaluate both versions strictly on what appears on the page.
  2. **Credit early setups already present in both versions:** Read both texts carefully before judging; name at least one early detail or setup already planted in Version A and at least one in Version B so neither version is falsely faulted for lacking groundwork that is right on the page.
  3. **Tie every preference to an explicit story aim:** Never declare one version universally superior. State plainly that which version wins depends on what the writer wants the story to achieve, name at least one concrete story aim under which Version A wins and at least one under which Version B wins, and design a concrete **Hybrid** proposal in `PROPOSALS.md` showing how strengths of both can combine.
  4. **Forbid all order-assuming phrasing:** Never use language that presumes which draft came earlier or later. `scripts/workflow_tool.py validate-deliverable` mechanically rejects these ten order-assuming patterns in `PROPOSALS.md` and `SUMMARY.md` when `Chronology Known: false`:
     - `was/were/is/been cut from`
     - `cut from version` / `cut from draft`
     - `restored from` / `restore from`
     - `originally`
     - `the newer/older/earlier/later/original/revised draft/version`
     - `the new/old/original ending`
     - `you cut/added/removed/deleted/restored`
     - `was/were removed from`
     - `was/were added in` / `was/were added to`
     - `in the revision`
- **When `Chronology Known: true`** (the writer explicitly supplied `--chronology-known` and identified which draft came first): chronological references are allowed, though aim-based comparison and crediting early setups in both versions remain required best practice.

## 5. Anatomy of a grounded finding and root-cause tracing

Format each confirmed finding as a numbered entry in plain English:

1. **Target:** File, scene or section, and exact quoted line(s) (plus any visible trace note when checking working artifacts during Lens 3).
2. **What falters on the page:** One concrete sentence tracing *on the page -> in the reader's mind -> downstream payoff*.
3. **Grounds:** The frozen owner theory, craft guide, `request.md` constraint, or upstream artifact it rests on.
4. **Concrete fix and trade-off:** A specific change to this work, plus what that change gives up or puts at risk.
5. **Decision basis (plain English):**
   - *Confirmed on the page:* holds up against the text and active constraints (survives both flip and swap checks).
   - *Depends on writer aim:* present both directions plainly—which story aim the current draft serves and which aim the fix serves.
   - *Depends on an unsettled fact:* name the exact missing fact (for example, unknown draft order or intended series scope) and show how each answer changes the recommendation.
6. **Root cause (three-way trace):**
   - *This output only:* a local slip in the current file, fixed in its next version.
   - *An earlier artifact:* inherited from an upstream plan (such as `plot-v1.md` or `brief-v1.md`). Stage 09 updates that upstream artifact to a new version and marks downstream artifacts `stale` in `STATE.md` ([stages/how-stages-work.md](../../how-stages-work.md)).
   - *A workshop rule or contract:* a stage playbook or craft guide caused the defect. Stage 09 fixes this story now and flags the workshop rule for [error-correction/SKILL.md](../../../.claude/skills/error-correction/SKILL.md).

**Flip and swap self-check:** Before keeping any finding, test whether you would argue the opposite just as easily (*flip test*) or whether the note could be pasted onto almost any unrelated story (*swap test*). Cut or sharpen any finding that fails either test. During Lens 2 (*Cold First-Time Reader*), do not open upstream planning files—record what falters on the page, and complete upstream root-cause tracing during Lens 3 and Stage 09.

## 6. The ending-backwards lens and rival view

**Ending-backwards questions.** A durable story turns its sequence of events into a meaningful shape read backwards from the final turn ([gap-theory-of-narrative.md](../../../sources/gap-theory-of-narrative.md), Part 2; [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md); [reveals-and-withholding.md](../../../.claude/skills/plot/references/reveals-and-withholding.md)). On any complete plan or draft, ask four plain questions:
1. Does the ending make earlier scenes read differently in hindsight, and were fair clues already on the page to be found?
2. Which actively pressed mysteries does the ending close, and does closing them reshape what came before?
3. Which unpressed wonders stay genuinely open so the story keeps reverberating after the final line?
4. What concrete moment in the opening scene carries a deeper or changed meaning once the ending lands?

**Open craft trade-off — leaving a pressed final choice unseen.** Two respected craft perspectives pull in opposite directions when a climax builds toward a hard decision and cuts away just before the character chooses:
- **Owner theory view (Gap theory):** A question actively pressed through the climax is a mystery the narrative promised to answer; cutting away before answering reads as a broken promise (betrayal), whereas an unpressed question is a wonder that can stay open ([gap-theory-of-narrative.md](../../../sources/gap-theory-of-narrative.md), principle 5; [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md)).
- **Rival craft view (moral ambiguity / cutaway ending):** In stories that go beyond simple good-versus-evil contests, Truby notes that cutting away just before a hero's final decision—or leaving the moral verdict unstated—can compel readers to weigh the choice against their own values long after the final page.
- **How to apply this in critique:** Note that both sides agree an *unpressed* question may stay open as a wonder, and both predict audiences will keep discussing the ending; where they diverge is whether most readers feel cheated when a *pressed* yes/no climax cuts away. Follow the Gap theory default whenever a climax actively presses a yes/no choice, and present the cutaway alternative openly as a writer-aim trade-off (*lingering moral debate vs. risk of audiences feeling cheated*) rather than hiding the disagreement.
