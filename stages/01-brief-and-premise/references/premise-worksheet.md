# Premise and Proposal Worksheet

This self-contained worksheet guides Stage 01 in everyday English. It works alongside the four frozen owner theories (especially [gap-theory-of-narrative.md](../../../sources/gap-theory-of-narrative.md) principles 2 and 7 and [implied-world-theory.md](../../../sources/implied-world-theory.md)), the workshop workflow in [WORKFLOW.md](../../../WORKFLOW.md), and the plain-language standard in [plain-language-guide.md](../../plain-language-guide.md).

**What is already in the craft guides (not repeated here):** premise line, central claim, the world's question, designing principle, final moral choice, and who learns what when live in [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) (sections 1–7 and 9); choosing whose story to tell lives in [building-a-cast.md](../../../.claude/skills/character/references/building-a-cast.md) (sections 11–12); the seven core story jobs live in [structure-and-conflict.md](../../../.claude/skills/plot/references/structure-and-conflict.md) (section 2); genre promises, guarantees, subgenres, and blends live in [genre/SKILL.md](../../../.claude/skills/genre/SKILL.md) and [how-genres-work.md](../../../.claude/skills/genre/references/how-genres-work.md).

Contents: 1 Finding the writer's own ground. 2 Writing the brief (and Voice and Preservation Record). 3 Orthogonal design-space axes and proposal cards. 4 The change at the centre. 5 A first guess at the final choice. 6 Who the story is for. 7 From chosen premise to the seven core jobs. 8 Comparing proposals and choosing a primary direction.

---

## 1. Finding the Writer's Own Ground

A premise assembled only from generic conventions gives the reader very little they did not already expect. Before generating directions, scan two quick personal inventories:

1. **Energy list:** What kinds of situations, settings, human dilemmas, or tones immediately pull the writer in (what they genuinely want to read or watch)?
2. **Recurring threads:** What images, character types, moral tensions, or questions keep surfacing in the writer's request, attached notes, earlier drafts, or [_config/writer.md](../../../_config/writer.md)?

Summarize those live threads in a few concrete lines at the top of the brief so every later proposal grows from something personal rather than recycled genre wallpaper.

*Connection to the owner theories:* Implied World theory notes that a world leaning entirely on genre defaults feels flat because it spends nothing on fresh departures (Part 2, section 1). The same holds for a premise: without at least one sharp, specific angle rooted in what the writer actually cares about, the story reads like a template.

---

## 2. Writing the Brief (and Voice and Preservation Record)

`projects/<slug>/artifacts/brief-v1.md` is the shared foundation every later stage and clean-room reading pass starts from. Write it in this order:

1. **The request, verbatim:** Copy or point directly to `projects/<slug>/request.md`, listing every attached file and whether private material must stay local and uncommitted ([_config/writer.md](../../../_config/writer.md) preference 7).
2. **Scope and working assumptions:** State clearly what is asked, what is out of scope, and any reversible Tier 1 working assumptions adopted unaided (mirrored in `projects/<slug>/NOTES.md` and `projects/<slug>/OPEN_QUESTIONS.md`).
3. **Rules for this project:** List every "must" and "never" constraint from the request, numbered so later notes can refer to them cleanly (`brief-v1 rule 3`).
4. **What to avoid:** Earlier stories, clichés, or rejected directions this project must not echo, and why.
5. **Standing preferences that apply:** Active settings from [_config/writer.md](../../../_config/writer.md), noting any preference overridden by this specific request and why.
6. **The writer's own ground:** The short synthesis from Section 1 plus pointers to key findings logged under `## Domain & Subject Research` in `projects/<slug>/NOTES.md`.
7. **Open steering knobs:** Minor reversible choices the writer can flip easily after seeing the package (linked to `projects/<slug>/OPEN_QUESTIONS.md`).

Never overwrite an earlier brief—if feedback changes the project direction, write `brief-v2.md` and keep `brief-v1.md` intact.

### Voice and Preservation Record (Supplied Drafts)

When the writer supplies an existing draft (`revise-draft`, `craft-diagnosis` of existing prose, or `compare-drafts`), items 1–7 above may stay concise where scratch-build prompts do not apply, **and `brief-v1.md` MUST include an eighth section headed `## Voice and preservation record`**, measured directly from `projects/<slug>/artifacts/draft-v1.md` before any revision touches it (never guessed) and carried forward into every later `brief-vN.md`:

1. **Scope and untouched boundaries:** Exactly which chapters, scenes, acts, or story elements are open to revision and which must stay untouched (for example, "the plot spine stays" or specific sections kept byte-identical).
2. **Voice and rhythm:** Measured from `projects/<slug>/artifacts/draft-v1.md`'s story text only (excluding headings, file notes, and scene-break lines, naming the script or method and any length cutoff used—for prose drafts, run `PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --count projects/<slug>/artifacts/draft-v1.md` as the workshop's shared paragraph counter; note that it does not split screenplay action from dialogue or strip inline scene cards). Record rhythm appropriate to the medium (for prose, typical paragraph length and distribution of long paragraphs; for scripts, action-line and speech length), register (spare and concrete vs. lyrical), and recurring habits the writer uses or avoids.
3. **Formatting and layout conventions:** Exact conventions from the source draft—whether emphasis such as italics appears at all, quotation-mark and punctuation style (curly vs. straight quotes, em-dashes), scene-break markers, and standalone line breaks used at dramatic turns.
4. **Sacred lines and anchors:** Opening and closing lines, chapter or section endings, or signature passages that revisions must preserve verbatim unless the writer explicitly asks otherwise.
5. **How the requested change will be judged (where relevant):** When a request targets pace, density, or length, specify concrete reading signals beyond raw word count (for example, cutting procedural repetition while keeping human beats, holding paragraph rhythm, or tracking cold-reader drag) so a revision never hits a length target by deleting breathing beats or merging paragraphs.
6. **Spoiler preference:** State whether normal summaries apply or whether `Spoiler Free: true` is active in `projects/<slug>/STATE.md` ([how-stages-work.md](../../how-stages-work.md) section 3; [_config/writer.md](../../../_config/writer.md) preference 14).

---

## 3. Orthogonal Design-Space Axes and Proposal Cards (All Modes)

The first idea that comes to mind is rarely the strongest, and writing three small wording variations of the same core plan wastes the writer's time. Before drafting proposals, lock **2–3 independent structural axes** in `projects/<slug>/NOTES.md` (`## Design-Space Axes`)—for example: *Information Timing* (mystery vs. reader-ahead suspense), *Dramatic Engine & Personal Cost* (external threat vs. private moral trap), or *Revision Scope* (surgical polish vs. structural re-ordering).

Give each of your **at least 3 proposals** (`Proposal 1`, `Proposal 2`, `Proposal 3`) a **unique coordinate combination** on those axes so every option explores a genuinely different architecture. This rule applies across **all four operating modes**, including `revise-draft` (never skip rival strategies when revising a draft). Only if a strict binary choice genuinely exists may you offer two base options—and only when you include a `binary_axis_justification:` of at least 6 words plus a substantive `Hybrid` third option.

### Card A: Story Premise Card (`new-story`)

Every story proposal fills the same card so directions can be compared line by line, moving from the world's normal to its breach, lead character, and concrete reader trade-offs:

| Line | What to Write | Craft Reference |
| --- | --- | --- |
| Design-Space Coordinates | Exact coordinates on the 2–3 locked axes from `NOTES.md` | [WORKFLOW.md](../../../WORKFLOW.md#step-3-orthogonal-design-space-axes-multi-proposal-generation) |
| Normal and breach | What is normal in this world, and what specific event breaks it | Gap theory, writer's question 1 |
| The world's question | The central question this story's world puts to its characters | [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) section 4 |
| Premise line | The whole story in one crisp sentence | [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) section 2 |
| Whose story | Who the hero is, and why telling it through them beats any other cast member | [building-a-cast.md](../../../.claude/skills/character/references/building-a-cast.md) sections 11–12 |
| Designing principle | The deeper process driving the story and the fresh shape it takes on the page | [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) section 5 |
| Genre | Primary genre, subgenre or blend, and the promise it makes to the reader | [genre/SKILL.md](../../../.claude/skills/genre/SKILL.md) Building steps 1–4; `<genre>.md` section 10 |
| Change or settlement | How the hero changes—or how the world's normal changes and what it costs | Section 4 below |
| Final choice, first guess | Early candidate for the hardest "A over B" choice | Section 5 below |
| The idea's own problems | What this version must pull off cleanly, and the specific risks it brings | [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) section 2 |
| Who it is for | The reader this direction draws and why | Section 6 below |
| Why This / Why Not / What You Give Up | Plain-English causal bridge (*on the page -> reader's mind -> payoff*) and honest trade-off | [plain-language-guide.md](../../plain-language-guide.md#2-the-three-step-narrative-causal-bridge) |

When the brief restricts the project to a single genre, keep proposals orthogonal by varying subgenre, secondary blend, dramatic engine, or narrator angle ([how-genres-work.md](../../../.claude/skills/genre/references/how-genres-work.md) section 8).

### Card B: Revision, Diagnostic, or Comparison Strategy Card (`revise-draft`, `craft-diagnosis`, `compare-drafts`)

When working from supplied draft(s), build at least 3 orthogonal strategy cards in `artifacts/pitches-v1.md` and `PROPOSALS.md`:

| Line | What to Write |
| --- | --- |
| Design-Space Coordinates | Exact coordinates on the locked revision or comparison axes from `NOTES.md` |
| Core Move | The primary structural, pacing, voice, or craft adjustment this option makes (or Version A / Version B / Hybrid in `compare-drafts`) |
| Preserved Elements & Sacred Lines | Exact voice habits, untouched sections, and sacred lines protected from the brief |
| How the Pieces Connect on the Page | Plain-language cause and effect: what changes on the page, what shifts in the reader's mind, and what downstream payoff improves |
| Concrete Sample / Demonstration | An actual rewritten excerpt, beat sequence, or side-by-side line illustration |
| Why This Works & What You Give Up | The main strength gained and the honest creative cost accepted compared with the other two strategies |

In `compare-drafts` with `Chronology Known: false`, keep all three cards strictly order-neutral (never assume which version came first or label one draft "the revision").

---

## 4. The Change at the Centre (Weakness -> Action -> Changed Self)

To find a strong character arc before plotting scenes, anchor the hero's starting state and ending state to the **single defining action** at the heart of the story's middle:

1. **Name the central action:** What concrete, demanding thing does the story force the hero to do in the middle?
2. **Derive the starting weakness:** Give the hero a flaw or defensive habit at the start that makes *that exact action* painful, humiliating, or costly for them.
3. **Derive the changed self:** Ask what version of the hero could finally meet that demand honestly—or what hardened self emerges if they refuse.

*Worked example:* Suppose the central action is that a solitary lighthouse keeper must shelter a wrecked ship's crew through a bitter winter.
- *Reading 1:* At the start, a person who arranged their life so they would never owe anyone help; at the end, someone able to ask for help when their own strength runs out.
- *Reading 2:* At the start, someone who gives generously only when publicly thanked; at the end, someone who can give quietly without credit.
The same central action generates two completely different stories.

**The resistance check:** If the hero on page one would already carry out the central action gladly (for instance, a warm, hospitable keeper who loves company sheltering a crew), the middle has nothing to push against. Either sharpen the starting flaw or change the central action.

**Change or settlement (owner theory alignment):** Gap theory measures an ending by how the opening normal has changed and what that shift cost (principle 7; writer's question 5). Personal change in the hero is one powerful way to answer that, not the only one: a hero may remain fundamentally unchanged while transforming—or exposing—the world around them ([structure-and-conflict.md](../../../.claude/skills/plot/references/structure-and-conflict.md) section 2; [change-and-growth.md](../../../.claude/skills/character/references/change-and-growth.md) section 9). Whenever the hero does not change, write clearly what the world's new normal becomes and what it cost.

---

## 5. A First Guess at the Final Choice

Name one or two early candidates for the hero's hardest final choice right at Stage 01. A story's meaning tends to gather at that climactic decision, so sketching it early gives later stages a magnetic target (knowing it may sharpen as cast and plot develop).

Write each candidate as **"A over B"**, where **B is something both the hero and the reader genuinely value**—never an easy choice between an obvious good and an obvious evil ([premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) section 6).

If no genuinely painful moral choice fits the story, record which of two situations applies, because later stages will plan differently:
- The story carries a moral thread, but **external threat** (survival, escape, time running out) rather than moral dilemma carries the suspense ([premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) sections 6–7).
- The story's central world question is **not a moral one** (for example, wonder, survival, or endurance; see [premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) section 9).

---

## 6. Who the Story Is For

Whether a story needs broad commercial appeal or a focused niche audience depends entirely on the writer's aim, not a universal craft rule. Check [_config/writer.md](../../../_config/writer.md) (preference 5) and `request.md`:

- When the writer wants broad reach, name concretely *who* each proposal draws in and *what hook on the page* keeps them turning pages.
- When the writer aims for a specific, personal, or specialist readership, evaluate each proposal against *that* target reader rather than penalizing it for not chasing mass appeal.

---

## 7. From Chosen Premise to the Seven Core Jobs

For the selected `new-story` direction, map the spine before leaving Stage 01 so Stage 02 (cast) and Stage 04 (plot) start from one clear backbone:

1. **Jot down the rough events in chronological order** (what happens first to last in story time—Stage 04 will decide when the reader learns each fact).
2. **Work backward from the ending (or settlement)** to assign one crisp line to each of the **seven core jobs** ([structure-and-conflict.md](../../../.claude/skills/plot/references/structure-and-conflict.md) section 2):
   1. **Weakness and Need:** What flaw or blind spot is already hurting the hero (and others) on page one, and what inner shift would free them.
   2. **Desire:** The concrete, observable goal triggered by the early breach.
   3. **Opponent:** The main force competing for the same prize or blocking that goal.
   4. **Plan:** The hero's initial approach to winning the goal.
   5. **Battle / Final Clash:** The decisive collision where the main forces meet head-on.
   6. **Self-Revelation (or Settlement Reveal):** The moment the hero sees the truth answering their inner need point for point—or, if the hero stays fixed, what the settlement reveals about the world and its cost.
   7. **New Normal:** How the closing equilibrium differs from the opening normal, and what price bought it.

**Three Stage 01 discipline checks:**
- Keep the events in chronological story order; leave reveal order and narrator hiding for Stage 04.
- When the hero does not change, work backward from the **settlement** (how the world changed and what it cost) rather than forcing a fake epiphany.
- Keep each job to one concrete line here—Stage 02 builds full cast contrast and opponent structure.

---

## 8. Comparing Proposals and Choosing a Primary Direction

Before locking `projects/<slug>/artifacts/premise-v1.md` and finalizing `projects/<slug>/PROPOSALS.md`:

1. **Run the designing principle swap test** on every story proposal: could the line describe dozens of other stories in the same genre? If so, it is a label, not a designing principle ([premise-and-theme.md](../../../.claude/skills/plot/references/premise-and-theme.md) section 5)—sharpen it before comparing.
2. **Run a clean-room check when evaluating full pitch sets:** strip internal notes via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view` and inspect the clean proposals through the four lenses in [Stage 08](../../08-critique/CONTEXT.md).
3. **Build the side-by-side comparison in `projects/<slug>/PROPOSALS.md`:** compare every proposal against a named **Baseline / Straightforward Default** (or the supplied draft) across **at least 4 qualitative reader-experience criteria** using a Pugh-style table (`Stronger`, `Baseline`, `Trade-off`, or concrete plain-English notes—never fake numeric scores).
4. **Commit to a primary recommendation with contrastive reasoning:** explain clearly why the recommended option wins for the stated goal, why each alternative was not chosen as primary, **what you give up** by picking the winner, and under what goal the writer should choose Proposal 2 or Proposal 3 instead.
5. **Log load-bearing decisions in `projects/<slug>/DECISIONS.md`:** record at least 2 Contrastive Y-Statements (*Question -> Chosen Path -> How It Works on the Page & Reader Effect -> Alternatives Rejected and Why Not -> Trade-Off Accepted*).
6. **Write `projects/<slug>/artifacts/premise-v1.md`:** include the selected card, anything deliberately borrowed from the other proposals (and why), the contrastive rationale, and (for `new-story`) the seven core jobs. In `unaided` mode, advance directly to the next active stage; in `interactive` mode, wait for the writer's selection before proceeding.
