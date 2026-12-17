# Research Foundations: Why This Story Workflow Works the Way It Does

## Putting the Pieces Together

Turning an open-ended story idea, a rough manuscript, or a knotty scene problem into clear creative options requires solving six distinct challenges at once. A **single AI assistant** must work through multiple rounds of drafting and honest critique **unaided**, keep reliable notes on disk so constraints never drift, explore genuinely different creative directions rather than cosmetic rewordings, and present its work to an intelligent human writer in everyday cause-and-effect English — always explaining **why one choice works, why rival choices were not picked, and what trade-off comes with each path**.

When any one of those pieces is missing, predictable failures appear. If every craft guide is dumped into active working memory at once, the writer's actual request gets buried under generic advice. If an assistant asks itself to "review and polish" its own draft with its planning excuses still in view, it rubber-stamps missing setups or alters lines that already worked. If it asks for "three options" without mapping the underlying creative forks first, it produces three surface variations of the exact same plot. And if it explains choices in compressed workshop shorthand, even a sharp human collaborator has to decode insider labels instead of weighing real story consequences.

This workflow joins **six research-backed methods (`R1`–`R6`)** into one closed loop:

1. **Single-Agent Progressive Context Scoping (`R1`)** keeps per-step reading focused on only the active stage and relevant craft guides so the writer's story stays front and center.
2. **Orthogonal Design-Space Conditioning (`R2`)** maps the real structural forks *before* drafting so proposals diverge in meaningful ways rather than repeating one idea in three outfits.
3. **Artifact-Isolated Clean-Room Multi-Lens Critique (`R3`)** strips internal drafting notes and evaluates clean reader text across four distinct angles plus deterministic edit scripts — catching blind spots without spawning separate helper processes.
4. **Pinned-Constraint External Note-Taking (`R4`)** records the verbatim prompt, reversible working assumptions, domain research, and round-by-round progress inside one cold-resumable project folder so runs never stall mid-stream.
5. **Pugh Controlled Convergence + Contrastive Y-Statements (`R5`)** compares options side by side against a clear baseline so every recommendation names why the winner wins, why each alternative was set aside, and when to pick an alternative instead.
6. **ISO 24495-1:2023 Plain Language + Cognitive Causal Bridging (`R6`)** translates deep narrative craft into direct cause-and-effect chains (*what changes on the page -> what the reader notices or feels -> how it pays off later*).

---

## At-a-Glance Map of the Six Research Pillars

| Pillar | Core Research Sources | Failure Mode It Prevents | Where It Operates in This Repository |
| --- | --- | --- | --- |
| **R1: Progressive Context Scoping** | Van Clief & McDermott (2026), *Interpretable Context Methodology* (`arXiv:2603.16021v2`); Yang et al. (EMNLP 2022), *Re3* | Diluted attention, bloated startup reading, and brittle multi-process handoffs | [`CLAUDE.md`](../CLAUDE.md), `WORKFLOW.md`, [`CONTEXT.md`](../CONTEXT.md), [`stages/how-stages-work.md`](../stages/how-stages-work.md) |
| **R2: Orthogonal Design-Space Conditioning** | *Where You Inject Diversity Matters* (`arXiv:2606.10302`); Dow et al. (ACM TOCHI 2010), *Parallel Prototyping*; Ward et al. (1995), *Set-Based Concurrent Engineering* | Homogenized "three variations" sharing the same structure, or premature lock-in on one rewrite | [`templates/NOTES.md`](../templates/NOTES.md) (`Design-Space Axes`), [`templates/PROPOSALS.md`](../templates/PROPOSALS.md), [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) (`validate-deliverable`) |
| **R3: Clean-Room Multi-Lens Critique** | Huang et al. (ICLR 2024); Xu et al. (ACL 2024); Kamoi et al. (TACL 2024); Zhang et al. (ACL 2024), *Self-Contrast*; *Contextual Drag* (`arXiv:2602.04288`); Deutsch (2011) | Self-bias rubber-stamping, goalpost shifting, and damaging working prose during revision | [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) (`clean-view`), [`stages/09-revision/scripts/apply_exact_edits.py`](../stages/09-revision/scripts/apply_exact_edits.py), [`.claude/skills/hard-to-vary/SKILL.md`](../.claude/skills/hard-to-vary/SKILL.md) |
| **R4: Pinned External Note-Taking** | Anthropic Engineering (2025, 2026) on context & memory architecture; *Honest Lying* (Dec 2026); Yang et al. (EMNLP 2022), *Re3* | Summary drift across rounds, forgotten sacred lines, scattered outputs, and mid-run questionnaire stalls | [`templates/STATE.md`](../templates/STATE.md), [`templates/NOTES.md`](../templates/NOTES.md), [`templates/OPEN_QUESTIONS.md`](../templates/OPEN_QUESTIONS.md), [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) (`init`, `status`) |
| **R5: Pugh Convergence & Contrastive Y-Statements** | Pugh (1990), *Total Design*; Nygard (2011); Zimmermann (2012/2015) & MADR 4.0; *Rationale Consistency* (`arXiv:2602.04649`) | One-sided sales pitches, fake numerical scores, and recommendations that hide costs or rival options | [`templates/PROPOSALS.md`](../templates/PROPOSALS.md), [`templates/DECISIONS.md`](../templates/DECISIONS.md), [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) (`validate-deliverable`) |
| **R6: ISO 24495-1 Plain Language & Causal Bridging** | ISO 24495-1:2023 (*Plain language — Part 1*); Kintsch (1988); McNamara, Kintsch, Songer & Kintsch (1996) | Private insider codewords, leaked drafting tags, or vague writing clichés that strip out real craft logic | `stages/plain-language-guide.md`, [`templates/SUMMARY.md`](../templates/SUMMARY.md), [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) (`check-jargon`) |

---

## R1: Single-Agent Progressive Context Scoping

### Research Basis
- **Jake Van Clief & David McDermott (March 2026)**, *Interpretable Context Methodology: Folder Structure as Agent Architecture* (`arXiv:2603.16021v2`, cataloged in [`sources/README.md`](../sources/README.md)), show that a single AI assistant performs complex multi-stage creative work far more reliably when the repository's folder tree limits what enters active working memory at each step. Rather than relying on hidden orchestration code or separate helper processes, human-readable directory boundaries load global orientation first and open detailed task references only when needed.
- **Kevin Yang, Yuandong Tian, Nanyun Peng & Dan Klein (EMNLP 2022)**, *Re3: Generating Longer Stories With Recursive Reprompting and Revision*, demonstrate that long-form fiction preserves plot and character consistency when decomposed into explicit sequential passes — planning, drafting, rewriting, and targeted editing — injecting only the relevant plan slice and story state into each pass.

### How It Operates in This Workflow
Reading is organized into five progressive tiers so active working memory stays uncluttered:
1. **Compact Entry Charter ([`CLAUDE.md`](../CLAUDE.md))**: A short orientation file (under 1,000 units) establishing core operating principles and pointing straight to `WORKFLOW.md` and [`CONTEXT.md`](../CONTEXT.md).
2. **Mode Router (`WORKFLOW.md` & [`CONTEXT.md`](../CONTEXT.md))**: Maps an incoming prompt or manuscript into one of four operating modes — `new-story`, `revise-draft`, `craft-diagnosis`, or `compare-drafts` — without loading unrelated stage playbooks.
3. **Self-Contained Stage Playbooks (`stages/01-brief-and-premise/` through `stages/09-revision/`, overviewed in [`stages/how-stages-work.md`](../stages/how-stages-work.md))**: Each stage folder states explicit `Inputs`, `Process`, `Outputs`, and `Verify` checks for that step alone.
4. **Reusable Craft References ("The Factory")**: The four frozen narrative theories in `sources/` and the practical craft guides under `.claude/skills/` are opened selectively when the current stage calls for them (for example, loading just one or two relevant genre profiles rather than all twelve).
5. **Isolated Per-Story Workspaces ("The Product" — `projects/<slug>/`)**: Every story run lives in its own folder, cleanly separated from reusable workflow instructions.

### Failure Mode Prevented
Earlier iterations of this repository overrode Van Clief and McDermott's single-assistant design by loading roughly 63,000 units of historical workshop diaries and 24-file stage input lists before work began, while requiring up to eleven spawned helper passes and over an hour per revision cycle. Important story details drowned in background noise, and sessions routinely hit usage limits before finishing.

### Why This Choice — and Why Not the Alternatives
- **Why this choice works**: Keeps every drafting and critique pass inside a crisp 2,000-to-8,000-word reading budget, letting one unaided assistant hold both the author's specific manuscript and the exact relevant craft tests in sharp focus.
- **Why NOT loading every craft guide into one giant master prompt**: Stuffing twelve genre profiles, five skill manuals, and four theory papers into active working memory at once dilutes attention and causes generic rules to crowd out the specific lines on the page.
- **Why NOT orchestrating a multi-process swarm**: Spawning separate helper processes multiplies latency and usage cost by an order of magnitude, drops subtle tonal threads across handoffs, and breaks completely in standard single-assistant setups.
- **Trade-off accepted**: Progressive routing relies on accurate file and section pointers across stage playbooks. [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) `check-repo` offsets that risk by verifying automatically that every relative Markdown link and heading anchor resolves cleanly.

---

## R2: Orthogonal Design-Space Conditioning for Non-Homogenized Proposals

### Research Basis
- ***Where You Inject Diversity Matters* (`arXiv:2606.10302`, June 2026)** proves that simply asking a language model for "three options" at the end of a prompt causes **structural homogenization**: the three responses use different surface words or character names while converging on the exact same underlying plot structure. Injecting diversity *upstream* — by locking distinct structural axes before drafting — produces genuinely different solutions.
- **Steven P. Dow, Alana Glassco, Jonathan Kass, Melissa Schwarz, Daniel L. Schwartz & Scott R. Klemmer (ACM TOCHI, Vol. 17, No. 4, 2010)**, *Parallel Prototyping Leads to Better Design Results, More Divergence, and Increased Self-Efficacy*, show experimentally that developing multiple distinct prototypes in parallel outperforms iterating on a single early concept, prevents premature fixation, and equips human decision-makers to spot stronger hybrid combinations.
- **Allen Ward, Jeffrey K. Liker, John J. Cristiano & Durward K. Sobek II (*Sloan Management Review*, 1995)**, *The Second Toyota Paradox: How Delaying Decisions Can Make Better Cars*, establish *Set-Based Concurrent Engineering*: mapping distinct regions of a design space early and narrowing down only after seeing concrete trade-offs across candidates.

### How It Operates in This Workflow
Every operating mode — including manuscript revision, craft diagnosis, and two-draft comparison, not just brand-new story premises — maps **two to three orthogonal creative axes** in [`templates/NOTES.md`](../templates/NOTES.md) (`## Design-Space Axes`) *before* drafting [`templates/PROPOSALS.md`](../templates/PROPOSALS.md). Typical structural axes include:
- **Information Timing**: Letting the reader see a threat early to build sustained dread versus holding back an earlier event to drive mystery and sharp late discovery.
- **Dramatic Engine & Personal Cost**: Centering pressure on the protagonist's own blind spot and a painful personal sacrifice versus an external social rule trapping an unwilling character.
- **Revision Scope**: A surgical trim that tightens pacing while preserving every existing scene boundary versus a structural scene-merge or viewpoint shift that unlocks deeper emotional investment.

Each numbered option (`Proposal 1`, `Proposal 2`, `Proposal 3`) claims a unique coordinate combination on those axes before its step-by-step walkthrough and sample passage are written. [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) `validate-deliverable` verifies both that every proposal declares unique design-space coordinates and that pairwise word-set Jaccard similarity across proposal bodies stays strictly below `0.72` (allowing a two-proposal binary exception only when a strict binary constraint is justified and paired with an explicit `Hybrid` option).

### Failure Mode Prevented
In earlier runs, alternative pitches were skipped altogether whenever a writer brought in an existing draft — silently locking eight rounds of revision onto a single unexamined interpretation — while scratch premises generated without upstream axes converged on the same plot skeleton.

### Why This Choice — and Why Not the Alternatives
- **Why this choice works**: Surfaces the real creative crossroads in a project so the human writer chooses between genuinely distinct reader experiences rather than cosmetic rephrasings.
- **Why NOT handing over a single "best" rewrite**: A single answer hides high-stakes creative forks behind a finished fait accompli, forcing throwaway rework whenever the assistant's silent tonal bet differs from what the author wanted.
- **Why NOT cranking up sampling randomness or asking for "three creative variations" without axes**: Randomness produces noisy inconsistency or superficial reskins (swapping a harbor for a railyard around identical scene beats) rather than coherent structural alternatives.
- **Trade-off accepted**: Mapping axes and illustrating three distinct directions takes more upfront thought per run than drafting one path, which the workflow balances by keeping rival demonstrations focused on the exact turning points where the options diverge.

---

## R3: Artifact-Isolated Clean-Room Multi-Lens Critique

### Research Basis
- **Jie Huang, Xinyun Chen, Swaroop Mishra, Huaixiu Steven Zheng, Adams Wei Yu, Xinying Song & Denny Zhou (ICLR 2024)** — studying why language models fail to self-correct reasoning without external grounding — show that generic "review your answer and improve it" passes miss structural flaws and frequently talk themselves out of sound choices.
- **Wenda Xu, Guanglei Zhu, Xuandong Zhao, Liangming Pan, Lei Li & William Yang Wang (ACL 2024)** — studying self-bias amplification during iterative self-refinement in language models — demonstrate that re-reading one's own fluent prose alongside one's planning notes reinforces blind spots rather than exposing missing setups on the page.
- **Ryo Kamoi, Yusen Zhang, Nan Zhang, Jiawei Han & Rui Zhang (TACL 2024)** — analyzing when language models can reliably correct their own mistakes and why external verification signals are required — establish that single-assistant self-correction succeeds when anchored by **external tool verification**, **decontextualized views of the artifact**, and **narrow diagnostic criteria**.
- **Wenqi Zhang et al. (ACL 2024)**, *Self-Contrast: Better Reflection Through Inconsistent Solving Perspectives*, and ***Contextual Drag* (`arXiv:2602.04288`, February 2026)** show that stripping prior planning rationalizations out of view and inspecting an artifact from sharply separated angles breaks confirmation bias.
- **David Deutsch (2011)**, *The Beginning of Infinity*, introduces counterfactual "hard to vary" criticism — testing an explanation or artistic structure by asking what breaks when you remove, swap, or flip a component (operationalized in [`.claude/skills/hard-to-vary/SKILL.md`](../.claude/skills/hard-to-vary/SKILL.md)).

### How It Operates in This Workflow
One assistant achieves genuine critical distance without spawning separate helper processes by combining **clean-room text isolation**, **four narrow sequential lenses**, and **deterministic verification scripts**:
1. **Clean-Room Reader View**: Before any critique pass, [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) `clean-view` strips inline stage-origin bracket tags, internal HTML metadata comments, and trailing `## Verify` diagnostic footers so the draft is judged strictly by what actually stands on the page for a human reader.
2. **Four Sequential Clean-Room Lenses Across 2–3 Rounds** (logged in `critiques/` and [`templates/NOTES.md`](../templates/NOTES.md)):
   - **Goal Check (Excuse-Blind)**: Compares the clean reader text *only* against the writer's verbatim `request.md` — preventing goalpost-moving or rationalizing missed requests.
   - **Cold First-Time Reader**: Walks through the clean text line by line tracking what a newcomer knows, expects, feels, and questions, while explicitly **protecting sound scenes that already work** ([`kept-cases/README.md`](../kept-cases/README.md), Case 10).
   - **Craft & Counterfactual Stress-Test**: Applies the four frozen narrative theories in `sources/` together with practical `Remove / Swap / Flip` counterfactual probes (and voice-preservation checks when editing an existing draft).
   - **Plain-Language & Contrastive-Why Audit**: Verifies everyday cause-and-effect clarity and complete comparative trade-off reasoning across all human-facing files.
3. **Surgical Prose Edits & Convergence**: Revisions to existing drafts run through [`stages/09-revision/scripts/apply_exact_edits.py`](../stages/09-revision/scripts/apply_exact_edits.py), which enforces exact single-match replacements, sacred-line locks, untouched-section guarantees, and story-only word counts. A 2-to-3 round cap with a **Final-Round Stopping Rule** restricts the closing pass to fixing newly introduced contradictions or mechanical slips so iteration converges cleanly instead of churning.

### Failure Mode Prevented
Historical trials in this repository documented ten concrete failures where ungrounded revision passes overwrote working lines into new contradictions, declared "make it less dense" satisfied when word count actually grew by five percent, or deadlocked because legacy rules forbade a single assistant from grading its own work.

### Why This Choice — and Why Not the Alternatives
- **Why this choice works**: Pairs clean reader-only text with four orthogonal inspection angles and deterministic script checks, giving a single unaided assistant reliable, evidence-grounded quality control.
- **Why NOT single-pass "read your draft and improve it" reflection**: With off-page intentions still fresh in working memory, a single general review overlooks unplanted clues on the page while inventing generic workshop complaints ("raise the stakes") that flatten distinctive prose.
- **Why NOT mandating separate reviewer processes**: Blocks unaided single-assistant execution and still fails whenever reviewers inspect planning notes instead of clean reader text and exact script diffs.
- **Trade-off accepted**: Running at least two rounds across four explicit lenses takes more discipline than a single one-shot reply, trading instant first-draft speed for earned setups, protected voice, and verified constraint compliance.

---

## R4: Pinned-Constraint External Note-Taking & Unaided Ambiguity Recovery

### Research Basis
- **Anthropic Engineering (September 2025)**, *Effective Context Engineering for AI Agents*, and **(November 2026)**, *The Components of Agent Memory*, show that relying on rolling conversation summaries causes *summary-of-summary drift* — subtle author constraints, tonal boundaries, and must-keep lines erode over multi-step work unless pinned verbatim in structured files on disk.
- ***Honest Lying: Understanding Memory Confabulation in Reflexive Agents* (December 2026)** demonstrates that unstructured narrative diaries let iterative systems confabulate reasons why a dropped requirement no longer mattered, whereas structured state schemas paired with deterministic validators keep original commitments intact.
- **Kevin Yang et al. (EMNLP 2022)**, *Re3*, confirm that explicit external ledgers for premise, cast, world rules, and revision plans prevent contradictions across recursive story passes.

### How It Operates in This Workflow
Every project is initialized by [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) `init` into one self-contained folder `projects/<slug>/` built from canonical templates and checked by `workflow_tool.py status`:
- **`request.md`**: The author's untouched verbatim prompt or brief.
- **[`templates/STATE.md`](../templates/STATE.md)**: A cold-resumable dashboard recording workflow mode, run mode, spoiler-free setting, draft-chronology setting, current stage, `k / max_rounds` counter, concrete next action, active versus stale artifact versions, and readiness checklist.
- **[`templates/NOTES.md`](../templates/NOTES.md)**: Holds `Pinned Request & Hard Constraints`, `Working Assumptions`, `Domain & Subject Research` (grounding historical, professional, or real-world details before drafting), `Design-Space Axes`, and the `Iteration & Critique Ledger`.
- **[`templates/OPEN_QUESTIONS.md`](../templates/OPEN_QUESTIONS.md)**: Separates minor ambiguities resolved unaided via reversible defaults from optional taste preferences the human writer can steer in a follow-up round.
- **Non-Overwriting Artifact History (`artifacts/`)**: Saves sequential versions (`v1`, `v2`, `v3`) and flags downstream files whenever an upstream foundation changes, ensuring no prior work is ever overwritten and no downstream draft quietly goes out of sync.

To guarantee uninterrupted unaided progress, the workflow applies a **Two-Tier Ambiguity Recovery Rule**:
- **Tier 1 (Minor Missing Parameters)**: When length, formatting, or secondary setting details are unstated, adopt sensible non-blocking defaults from `_config/writer.md`, log the reversible assumption in `NOTES.md` and `OPEN_QUESTIONS.md`, and keep moving without pausing.
- **Tier 2 (Major Creative Forks)**: When a brief admits two or three genuinely different artistic readings, capture those readings as distinct options in `PROPOSALS.md` rather than freezing to ask upfront questions (and in `compare-drafts` mode when draft order is unknown, keep every comparison strictly order-neutral per [`kept-cases/README.md`](../kept-cases/README.md), Case 11).

### Failure Mode Prevented
Eliminates scattered files spread across nine separate `stages/0X-.../output/` folders, 99-kilobyte root project diaries, mandatory human pauses after every stage, and unconfirmed `_config/writer.md` placeholders that halted unaided runs before Stage 01 could start.

### Why This Choice — and Why Not the Alternatives
- **Why this choice works**: Enables true start-to-finish unaided execution and clean cold resumption from disk alone without losing a single constraint, sacred line, or critique finding.
- **Why NOT tracking progress in chat history or freeform prose logs**: Chat memory drifts or truncates across stages, and freeform prose diaries mask missing `v1` baselines and unrefreshed downstream files.
- **Why NOT stopping to ask clarifying questions whenever a seed prompt is brief**: Stalls autonomous work and forces the human author to answer abstract questionnaire prompts in a vacuum before seeing concrete story possibilities.
- **Trade-off accepted**: Maintaining structured fields in `STATE.md` and `NOTES.md` adds small bookkeeping steps between rounds, kept effortless by canonical templates and instant `workflow_tool.py status` checks.

---

## R5: Pugh Controlled Convergence + Contrastive Y-Statements

### Research Basis
- **Stuart Pugh (1990)**, *Total Design: Integrated Methods for Successful Product Engineering* (Addison-Wesley), introduced **Pugh Controlled Convergence**: evaluating candidate designs qualitatively side by side against a shared reference **baseline (datum)** across clear user-centered criteria. Rather than collapsing trade-offs into opaque point totals, Pugh matrices make relative strengths and weaknesses visible at a glance and help teams synthesize stronger **hybrid** designs.
- **Michael Nygard (2011)**, *Documenting Architecture Decisions*, and **Olaf Zimmermann (2012/2015)**, *Architectural Decision Guidance Across Projects* (**Contrastive Y-Statements**, extended in *MADR 4.0*), show that a decision rationale is genuinely comprehensible only when framed contrastively: *In the context of [goal], facing [tension], we chose [Path A] and rejected [Paths B and C] to achieve [effect], accepting [downside]*.
- ***Rationale Consistency* (`arXiv:2602.04649`, February 2026)** demonstrates that committing to concrete per-option trade-offs *before* writing a final recommendation prevents hollow, post-hoc cheerleading.

### How It Operates in This Workflow
Contrastive comparison is built directly into [`templates/PROPOSALS.md`](../templates/PROPOSALS.md) and [`templates/DECISIONS.md`](../templates/DECISIONS.md) and enforced programmatically by [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) `validate-deliverable`:
1. **Side-by-Side Comparison Table**: Compares every proposal (alongside the straightforward default or brought-in baseline draft) across at least **four reader-experience criteria** in plain language.
2. **Per-Proposal Contrast & Honest Cost**: Each proposal ends with `### Why Choose This Over the Alternatives & What You Give Up`, stating both where it outperforms rival paths and what real cost or limitation the writer accepts by choosing it.
3. **Contrastive Recommendation (`## Recommended Choice — Why This and Why Not the Others`)**: Names why the recommended proposal (or a specific Pugh hybrid combining two proposals' strongest moves) best serves the request, states **why every non-selected proposal was rejected as the primary path**, and spells out **when the human author should pick Proposal 2 or Proposal 3 instead**.
4. **Contrastive Decision Ledger ([`templates/DECISIONS.md`](../templates/DECISIONS.md))**: Records at least two load-bearing decisions per run, each documenting `Question`, `Chosen Path`, `How It Works on the Page & Reader Effect`, `Alternatives Rejected (and Why Not)`, and `Trade-Off Accepted`.

### Failure Mode Prevented
Replaces one-sided recommendations and cryptic revision-log codes that told the writer *what* was edited without explaining *why that choice beat plausible alternatives* or *what had to be traded away*.

### Why This Choice — and Why Not the Alternatives
- **Why this choice works**: Treats the human author as the real creative decision-maker, laying out the full causal map so accepting, overriding, or blending proposals takes minutes instead of guesswork.
- **Why NOT weighted numeric scorecards ("Proposal 1 scores 89/100")**: Narrative craft is non-additive — as [`sources/anticipation-theory.md`](../sources/anticipation-theory.md) establishes for suspense (`Care x Threat x Uncertainty x Time`), when reader care or real threat drops to zero, the entire effect collapses to zero regardless of high marks elsewhere. Invented numbers hide fatal flaws behind false precision.
- **Why NOT explaining only the merits of the winning option**: Praising one option without showing why viable alternatives fell short reads like arbitrary taste or salesmanship rather than trustworthy editorial reasoning.
- **Trade-off accepted**: Requires naming the genuine downsides of one's own recommended path, trading an illusion of perfection for earned editorial trust.

---

## R6: ISO 24495-1:2023 Plain Language + Cognitive Causal Bridging

### Research Basis
- **ISO 24495-1:2023**, *Plain language — Part 1: Governing principles and guidelines* (International Organization for Standardization, 2023), defines plain communication not as "talking down" to readers, but by four outcomes for an intelligent audience: **Relevant** (focused on what the reader needs to decide), **Findable** (structured from executive synthesis to comparison table to concrete samples), **Understandable** (accurate everyday words and concrete demonstrations on first read), and **Usable** (ready to act on immediately).
- **Walter Kintsch (1988)**, *The Role of Knowledge in Discourse Comprehension: A Construction-Integration Model* (*Psychological Review*, 95(2), 163–182), and **Danielle S. McNamara, Eileen Kintsch, Nancy Butler Songer & Walter Kintsch (1996)**, *Are Good Texts Always Better? Interactions of Text Coherence, Background Knowledge, and Levels of Understanding in Learning From Text* (*Cognition and Instruction*, 14(1), 1–43), prove a crucial cognitive principle: **intelligent readers who do not share an author's private technical taxonomy** cannot build an accurate mental model when writers compress multi-step mechanisms into insider labels and omit **causal bridging inferences**. Spelling out the explicit cause-and-effect bridge lets an intelligent non-specialist put all the pieces together effortlessly without losing an ounce of analytical depth.

### How It Operates in This Workflow
All four of the repository's original narrative theories remain 100% intact and byte-for-byte frozen ([`sources/implied-world-theory.md`](../sources/implied-world-theory.md), [`sources/gap-theory-of-narrative.md`](../sources/gap-theory-of-narrative.md), [`sources/anticipation-theory.md`](../sources/anticipation-theory.md), and [`sources/bond-theory.md`](../sources/bond-theory.md)), while `stages/plain-language-guide.md` and the templates ([`templates/SUMMARY.md`](../templates/SUMMARY.md), [`templates/PROPOSALS.md`](../templates/PROPOSALS.md), [`templates/DECISIONS.md`](../templates/DECISIONS.md)) express every insight through a **Three-Step Narrative Causal Bridge**:
1. **On the page**: Point to the concrete scene order, detail, line, or character action being proposed or changed.
2. **In the reader's mind**: State what a first-time reader notices, infers, worries about, or questions in that moment.
3. **Downstream payoff**: Show how that setup pays off later — and what confusion, flatness, or broken promise the rejected alternative would cause.

For example, instead of dropping compressed narratology or workshop labels for world distance, withheld backstory, threat staging, or foretold endings, proposals state directly *how the story's world differs from everyday reality and how much attention the reader spends learning that rule*, *what earlier event the scenes hold back and when the reveal lands*, *whether keeping a danger unseen in the dark lets the reader's imagination conjure something worse than showing it in full light*, or *how moment-by-moment tension stays alive even when the outcome is known because uncertainty shifts from whether it happens to how it unfolds*.

[`scripts/workflow_tool.py`](../scripts/workflow_tool.py) `check-jargon` enforces this standard across forty rules covering leaked drafting tags, software and repository terms, formal-logic vocabulary, raw verdict codes, and unglossed workshop labels — returning concrete causal plain-English replacement guidance whenever a violation appears.

### Why This Choice — and Why Not the Alternatives
- **Why this choice works**: Respects the human writer's intelligence while removing every private vocabulary barrier, making complex structural connections immediately transparent.
- **Why NOT simplifying advice into generic writing-class slogans ("show, don't tell", "make the hero likable")**: Hollow slogans erase causal precision and fail [`kept-cases/README.md`](../kept-cases/README.md) craft benchmarks (such as recognizing from [`sources/bond-theory.md`](../sources/bond-theory.md) that readers bond with morally flawed leads through shared time, clear agency, and inner access rather than polite niceness).
- **Why NOT keeping internal workshop terms in proposals and appending a glossary**: A separate glossary forces the human decision-maker to pause mid-argument and translate forty coinages by hand instead of seeing directly how the story pieces work together.
- **Trade-off accepted**: Writing out a three-step cause-and-effect bridge takes a full sentence rather than a two-word code label — a deliberate investment in clarity that pays back immediately in human comprehension.

---

## How the Craft Theories and Workflow Research Meet

The six frozen narrative theories in `sources/` explain **how stories work on human audiences across mediums and human circumstances**: how audiences infer a larger lived world from passing details ([`sources/implied-world-theory.md`](../sources/implied-world-theory.md)), how open gaps and narrative promises focus curiosity ([`sources/gap-theory-of-narrative.md`](../sources/gap-theory-of-narrative.md)), how care, threat, uncertainty, and time multiply to create anticipation ([`sources/anticipation-theory.md`](../sources/anticipation-theory.md)), how time in a character's company builds lasting attachment ([`sources/bond-theory.md`](../sources/bond-theory.md)), how situational appraisal, mood priming, contrasting emotional ripples, and expressive restraint elicit and sustain the full spectrum of human feeling ([`sources/affective-resonance-theory.md`](../sources/affective-resonance-theory.md)), and how stories work cleanly across impersonal systems, chronic realities, domestic rituals, collective ensembles, and non-adversarial shifts ([`sources/circumstance-and-agency-theory.md`](../sources/circumstance-and-agency-theory.md)).

When moving from a prose story to a screenplay, the workflow applies the same decomposition principle: shared story foundations (`01`–`05`) carry across mediums, while Stage `10` isolates adaptation decisions (turning inner thoughts the camera cannot see or hear into playable physical behaviour, deciding which open prose gaps stay offscreen or in sound, and carrying mood cues into light and rhythm) in an explicit adaptation map before writing standard Fountain pages checked by [`scripts/screenplay_tool.py`](../scripts/screenplay_tool.py). Together with the six workflow pillars (`R1`–`R6`), [`scripts/workflow_tool.py`](../scripts/workflow_tool.py), and [`stages/09-revision/scripts/apply_exact_edits.py`](../stages/09-revision/scripts/apply_exact_edits.py), one unaided AI assistant applies that craft rigor reliably — protecting the frozen theories byte for byte, keeping clean notes across rounds, exploring genuinely distinct creative options, and handing the human author clear, honest, jargon-free choices.

