# Plain-Language Communication Guide

This handbook defines how every human-facing file in StoryTest (`PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, `README.md`, and files inside `projects/<slug>/deliverables/`) is written and checked. It is grounded in [docs/research-foundations.md](../docs/research-foundations.md) and enforced mechanically by [scripts/workflow_tool.py](../scripts/workflow_tool.py) (`check-jargon` and `validate-deliverable`).

Our reader is **intelligent, observant, and non-technical**. Writing plainly never means talking down or diluting craft judgment into hollow slogans. It means replacing private workshop shorthand, software jargon, and academic codewords with crisp cause-and-effect explanations that let a human collaborator grasp every trade-off on the first read.

---

## 1. ISO 24495-1:2023 Governing Principles

Every deliverable follows **ISO 24495-1:2023** (*Plain language — Part 1: Governing principles and guidelines*), which defines four outcomes for clear communication:

1. **Relevant:** Focus strictly on what the writer needs in order to judge, compare, or choose—leave internal bookkeeping and process metadata out of reader-facing documents.
2. **Findable:** Organize from top-level synthesis down to concrete evidence (`## Putting the Pieces Together` -> `## Side-by-Side Comparison` -> numbered proposals with concrete samples -> `## Recommended Choice — Why This and Why Not the Others`).
3. **Understandable:** Use accurate everyday words and concrete page demonstrations so an intelligent reader never has to decode private labels or look up a separate taxonomy.
4. **Usable:** State clear, actionable choices, honest costs, and easy one-sentence steering knobs so the writer can respond immediately.

---

## 2. The Three-Step Narrative Causal Bridge

Whenever you explain a craft diagnosis, propose a structural change, or defend a creative decision, walk the reader through three explicit links:

1. **On the page:** Point to the exact scene order, concrete detail, line of dialogue, or character action being proposed or changed.
2. **In the reader's mind:** State plainly what a first-time reader notices, infers, worries about, or questions in that exact moment.
3. **Downstream payoff:** Show how that setup pays off later in the story—and what specific confusion, flatness, or broken promise a rejected alternative would cause.

Never substitute vague writing-class slogans (*"show, don't tell"*, *"raise the stakes"*, *"make the protagonist more likable"*) for this three-step causal bridge.

---

## 3. Orthogonal Design-Space Axes, Pugh Matrices & Contrastive Y-Statements

Clear choices require real structural separation and honest comparisons:

- **Orthogonal Design-Space Axes:** Before writing [PROPOSALS.md](../templates/PROPOSALS.md), lock 2–3 independent structural forks in `NOTES.md` (`## Design-Space Axes`)—such as *Information Timing*, *Dramatic Engine & Personal Cost*, or *Revision Scope*. Give each numbered proposal a unique coordinate combination so the options differ in genuine architecture rather than surface phrasing (enforced by unique coordinates and pairwise Jaccard similarity `< 0.72`).
- **Pugh Side-by-Side Comparison Matrix:** Compare all proposals side by side against a shared reference **baseline** (the straightforward default or the brought-in draft) across at least four qualitative reader-experience criteria. Never invent fake numeric scorecards ("Proposal 1: 88/100"); narrative craft is multiplicative, not additive. Use the matrix to spot when a **Hybrid** combining two proposals' strongest moves outperforms either alone.
- **Contrastive Y-Statements:** In [DECISIONS.md](../templates/DECISIONS.md) and the recommendation section of [PROPOSALS.md](../templates/PROPOSALS.md), state every load-bearing choice contrastively:
  > *In the context of [goal], facing [tension], we chose [Path A] and rejected [Paths B and C] to achieve [reader effect], accepting [trade-off / what you give up].*

  Every proposal must explain **Why This Choice Works**, **Why Not the Alternatives**, and **What You Give Up / Trade-Off** before naming a primary recommendation—and the recommendation must state concretely when the writer should pick Proposal 2 or Proposal 3 instead.

---

## 4. Stripping Internal Drafting Markers Before Delivery

Internal workshop drafts may carry trace notes or `## Verify` footers while you work. Never let those leak into clean-room critiques or human-facing deliverables:

```bash
# Strip internal drafting tags, HTML comments, and ## Verify sections
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view \
  projects/<slug>/artifacts/draft-v1.md --output projects/<slug>/deliverables/story.md

# Verify zero remaining jargon across all human-facing files
PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-jargon projects/<slug> --json
```

---

## 5. Before / After Translation Examples

1. **Worldbuilding & emotional stakes**
   - *Avoid:* "Scene 3 has a weak departure gap and low iceberg ratio; add a visible lever to raise the value charge."
   - *Use:* "On the page, Scene 3 explains the canal guild's history in two paragraphs of lecture instead of showing a worn brass tariff token changing hands. A first-time reader stops imagining the larger world and feels managed rather than drawn in. Replacing the lecture with one tense toll dispute lets the reader infer the guild's power on their own and makes the lock-keeper's later defiance feel earned."

2. **Suspense & reveal timing**
   - *Avoid:* "Move the ending from horror rung to terror rung by adjusting the withholding gap and knowledge position."
   - *Use:* "Showing the full creature under floodlights in Scene 9 spends the reader's dread all at once. Keeping the creature half-hidden behind the sluice gate while the reader sees the waterline rising lets the reader's imagination picture worse than any description, stretching tension all the way to the final latch turn."

3. **Comparing proposals & testing choices**
   - *Avoid:* "Proposal 2 is standing: held if and provenance: asserted; its edit-signature fails Popperian falsification."
   - *Use:* "Proposal 2 works well only if you want a cool mystery puzzle rather than an intimate family reckoning. If we remove the sister's forged ledger from Scene 4, the rest of the plot barely changes—meaning that subplot isn't pulling real weight yet, unlike Proposal 1 where the ledger directly forces the climax."

4. **Workflow & verification notes**
   - *Avoid:* "Run a subagent over the context window to check SHA-256 and issue a review receipt before the commit gate."
   - *Use:* "Run a focused clean-room reading pass over the active chapters, confirm the frozen theory files remain untouched byte for byte, and save a concise critique summary in `NOTES.md` before finishing."

---

## 6. Internal-Term Translation Glossary

Every row below maps one exact internal, technical, or theoretical term (Column 1) to its plain-English everyday replacement (Column 2) and a concrete example on the page (Column 3). `scripts/workflow_tool.py check-jargon` automatically loads Column 1 -> Column 2 from these tables to enrich its rewrite suggestions.

### A. Inline Drafting Tags & Formal Status Codes

| Internal term | Plain-English translation | Example on the page |
| --- | --- | --- |
| `[from: ...]` | Strip internal stage-origin bracket tags before human reading and state directly what happens on the page and how it pays off. | Replace inline step tags with clean prose; keep source tracking inside `NOTES.md` only. |
| `provenance: fitted` | State plainly that a story choice grew organically out of earlier scenes and character goals rather than using a raw status tag. | Explain that the key's hidden mark works because Scene 2 already established her locksmith training. |
| `provenance: built` | State plainly that a story element was deliberately introduced to support a specific later turn on the page. | Note that the leaking lock gate was planted in Scene 1 specifically so the flood rescue feels earned in Scene 6. |
| `provenance: asserted` | State plainly that a fact or backstory detail is merely declared without being earned yet through on-the-page action. | Point out that calling the mayor ruthless in dialogue doesn't land until the reader sees him cut off the canal workers' rations. |
| `status: held` | State plainly that cutting or changing this detail would break a concrete setup or reader payoff later in the story. | Show that removing the brother's debt collapses his motive for betraying the crew in Act 3. |
| `status: loose` | State plainly that this detail or scene is not yet connected to a later consequence and can be tightened or tied in. | Note that the tavern argument in Scene 4 never changes anyone's decision afterward, so it either needs a payoff or can be cut. |
| `status: idle` | State plainly that a planted clue, prop, or trait currently sits unused on the page and never alters what happens next. | Flag that the stolen map is mentioned once in Chapter 1 and never shapes a choice or surprise later. |
| `status: two routes` | State plainly that two competing scenes or clues accomplish the same job, so combining or picking one sharpens the story. | Show that both the dockhand's rumor and the ledger entry tell the reader the same secret, dulling the second reveal. |
| `standing: bears` | State plainly that a criticism or story rule genuinely holds up against what actually happens on the page for a reader. | Confirm that the pacing lag in Scene 5 is real because the reader already knows the ambush outcome three pages early. |
| `standing: held if` | State plainly which author goal this judgment depends on, showing how the choice works under that aim and when to pick an alternative. | Explain that the abrupt ending lands if you want lingering unease, whereas a final conversation serves a warmer emotional close. |
| `standing: does not bear` | State plainly that a concern does not apply to what is actually on the page (or depends on an unsettled fact you should name openly). | Note that the scene already establishes the sister's fear through her shaking hands, so adding an extra explanation would slow it down. |

### B. Software, Process & Tooling Shorthand

| Internal term | Plain-English translation | Example on the page |
| --- | --- | --- |
| `LLM` | Say "language model" or "single AI assistant"—or skip AI talk entirely and focus on what changes on the page for the reader. | Write "the assistant ran two critique passes" rather than referring to model internals. |
| `subagent` | Say "focused reading pass" or "clean-room critique pass" and name what concrete story issue that pass checks. | Describe "a cold first-time reader pass" instead of implying separate helper processes. |
| `context window` | Say "active working memory" or "per-step reading budget" for the chapters and notes currently in focus. | Explain that loading only the active stage and chapter keeps each pass sharp and attentive. |
| `Layer 0` | Say "entry charter" (`CLAUDE.md`)—the short set of core rules read at the start of every session. | Refer to "the entry charter in `CLAUDE.md`" rather than a numbered layer code. |
| `Layer 1` | Say "request router and workflow guide" (`CONTEXT.md` and `WORKFLOW.md`) that directs each task to the right mode. | Point the reader directly to `WORKFLOW.md` instead of a layer number. |
| `Layer 2` | Say "stage playbook" (each stage's `CONTEXT.md` under `stages/`) describing one focused step in building or revising a story. | Name "the critique stage playbook" instead of an abstract layer label. |
| `Layer 3` | Say "craft guide or frozen narrative theory" (`.claude/skills/` and `sources/`) consulted when a specific story problem arises. | Say "the dialogue craft guide" instead of a numbered tier. |
| `Layer 4` | Say "project workspace" (`projects/<slug>/`) where one story's notes, drafts, proposals, and finished files live. | Refer directly to "your project folder under `projects/`." |
| `ICM` | Write out "Interpretable Context Methodology" or "step-by-step folder workflow" so a non-specialist reader immediately understands it. | Explain that the step-by-step folder workflow loads only the notes needed for each step. |
| `SHA-256` | Say "exact byte-for-byte integrity check" or "file fingerprint" when describing how frozen theory files stay protected. | Note that an automated integrity check confirms the four owner theories were never altered. |
| `commit gate` | Say "automated quality check" and state plainly which concrete story or repository rule it verifies. | Explain that the repository check confirms every Markdown link works and every text file stays under `100,000` bytes. |
| `githook` | Say "automatic check script" and explain in one line what mistake it prevents before files change. | Note that an automatic protection script blocks accidental edits to the four frozen owner theories. |
| `review receipt` | Say "recorded critique summary" or "verification note" saved in `NOTES.md` or `revisions/`. | Point the writer to the critique log in `NOTES.md` and the exact-edit receipt in `revisions/`. |
| `regex` | Say "automated text-pattern check" or "exact phrase search" when explaining how a script inspects a draft. | State that the script checks for straight double quotes or leftover drafting tags across the draft. |
| `heuristic` | Say "practical rule of thumb" and explain concretely how applying it improves the reader's experience on the page. | Describe the 2–3 round cap as a practical rule of thumb that stops revisions from over-polishing live prose. |
| `proxy metric` | Say "indirect stand-in measure" and contrast it with judging how the actual scene reads to a first-time reader. | Explain why word-count balance is only a quick stand-in measure and never replaces reading the scene aloud for rhythm. |

### C. Formal Reasoning & Counterfactual Shorthand

| Internal term | Plain-English translation | Example on the page |
| --- | --- | --- |
| `Claude Fable Semantics` | Omit the formal name in human deliverables; show directly on the page what breaks for the reader if you remove, swap, or flip a choice. | Demonstrate that swapping the traitor's identity collapses three earlier clues, proving the current suspect is doing real structural work. |
| `Popperian` | Omit academic labels; state concretely how a story choice is tested on the page and what reader failure it rules out. | Show how testing whether the ending still works without Scene 2 exposes whether Scene 2 is truly pulling its weight. |
| `edit-signature` | Say "what changes on the page when this element is altered" and trace how that change ripples through the reader's experience. | Explain that moving the letter's discovery from Act 2 to Act 1 shifts the middle chapters from mystery to tense dramatic irony. |
| `admitted edit` | Say "a concrete story variation to test on the page" so the writer sees an exact rival move rather than abstract terminology. | Test the variation where the lock-keeper reports the parcel immediately instead of hiding it overnight. |
| `codomain` | Use plain words describing the concrete set of story outcomes or reader reactions a choice can produce on the page. | List the three real ways the meeting can end: reluctant truce, exposed lie, or quiet walkout. |
| `held if` | State the exact cause and effect in plain English: which story goal this choice serves on the page and when an alternative fits better. | Write "Keeping the motive hidden works best if you want a sharp final twist; revealing it early works better if you want slow dread." |
| `does not bear yet` | Say "depends on an unsettled story fact" and explain plainly how each possible answer changes the scene for the reader. | State that choosing between Version A and Version B depends on whether you want a single short story or the opening chapter of a novel. |

### D. Narrative Theory & Craft Shorthand

| Internal term | Plain-English translation | Example on the page |
| --- | --- | --- |
| `departure gap` | Describe concretely how the story world differs from everyday reality on the page and how the reader grasps that difference through action. | Show commuters pausing to weigh salt tokens at the bridge toll instead of lecturing on the city's currency rules. |
| `withholding gap` | State what earlier event or motive is deliberately held back on the page, what question it opens in the reader's mind, and when it pays off. | Keep the doctor's real reason for leaving the ward unstated until Scene 6 so the reader watches her every hesitation with curiosity. |
| `perspective gap` | Explain the clear mismatch between what a narrator or character claims on the page and what the reader begins to suspect from the details. | Let the father insist the house is peaceful while the reader notices every bedroom door has a fresh inside bolt. |
| `knowledge position` | State plainly who knows more in the scene—the reader ahead of the character, learning alongside them, or watching a character hide a secret. | Put the reader ahead of the courier by showing the swapped address label before he steps onto the train, turning a routine ride into suspense. |
| `terror rung` | Show how keeping the threat partly in shadow on the page lets the reader's imagination picture something worse than a full reveal. | Let the lantern catch only wet boot prints leading into the boathouse so the reader dreads what is waiting inside. |
| `horror rung` | Explain that revealing the threat in full plain sight spends the reader's imagination at once and shifts the feeling from dread to shock. | Note that showing the full collapsed tunnel on page two delivers immediate shock but leaves less dread to build toward the climax. |
| `dread rung` | Show how small, off-kilter details on the page signal to the reader that something is quietly wrong before any open danger appears. | Have every bird fall silent and the river gauge drop two inches in a minute so the reader senses trouble before anyone speaks. |
| `suspense rung` | Name the visible danger on the page, what the reader fears losing, and how stretching the wait sharpens the turning point. | Show the fuse burning down while the apprentice struggles with a rusted padlock, making every second count because the reader cares about her survival. |
| `iceberg ratio` | Explain how one concrete, well-chosen detail on the page lets the reader sense a deep history without stopping for exposition. | Mention the three faded paint lines on the lock wall so the reader infers decades of floods in one sentence. |
| `value charge` | Name the concrete human stake that flips on the page (for example, trust turning into suspicion or safety turning into danger) and where the reader feels the turn. | Point out that Scene 4 opens with warm camaraderie and ends in cold distrust the moment the missing manifest surfaces. |
| `pivot word` | Name the exact word a line's surprise hinges on and show how placing it at the end of the sentence sharpens the beat for the reader. | Reorder "He paid the guard before he poisoned the wine" to end on "poisoned" so the shock hits at the very end of the breath. |
| `visible lever` | Explain why an unearned emotional shortcut on the page feels manipulative to the reader and how grounding it in character choice fixes it. | Replace a sudden montage of a crying orphan with one quiet moment where the hero risks his own coat to keep a promise. |
| `fabula` | Say "the underlying events in chronological order" as opposed to the sequence in which the story chooses to reveal them. | Clarify that chronologically the betrayal happened three winters earlier, even though the reader only pieces it together in Chapter 5. |
| `syuzhet` | Say "the order in which scenes reveal events on the page" to shape curiosity, surprise, or suspense for the reader. | Show that opening after the arrest and flashing back turns a linear chase into a tense puzzle about who tipped off the inspector. |
| `diegetic` | State plainly that a sound, song, or piece of writing exists inside the scene itself so the characters can hear or read it too. | Note that the radio broadcast playing from the kitchen counter interrupts the argument because both characters hear the announcement. |
| `non-diegetic` | State plainly that a narrator remark, music cue, or title card sits outside the scene so only the audience perceives it. | Explain that a dry voice-over comment adds ironic distance for the audience while the characters stay unaware. |
| `parasocial` | Describe the personal emotional bond a reader builds by spending close time inside a character's choices, hopes, and vulnerabilities on the page. | Show how sharing the apprentice's small daily pride in keeping the gears oiled makes the reader ache when the lock fails. |
| `anomalous suspense` | Explain plainly that even when a reader already knows how a story ends, tension stays alive through *how* the characters navigate the moment. | Point out that opening with the sunken ferry still holds tight tension because the reader desperately wants to see whether the captain saves the passengers. |
| `binding gap` | Describe the central unanswered story question that pulls the reader forward from opening hook all the way to the ending payoff. | Frame the whole story around one clear question: will the watchmaker expose the fraud if it costs his daughter her scholarship? |
| `causal gap` | Explain a missing cause-and-effect link on the page that makes a reader wonder *why* an event happened or feel a sudden leap is unearned. | Flag that the sheriff's sudden forgiveness in Scene 7 skips the moment that changed his mind, leaving the reader confused. |
| `information gap` | Describe the concrete difference between what the reader currently knows and what they want to find out next. | Open Scene 2 with a sealed envelope on the kitchen table so the reader leans forward waiting to learn who sent it. |
| `dramatic irony` | State plainly that the reader knows a crucial secret or danger that the character on the page has not discovered yet. | Let the reader see the forged signature before the judge accepts the deed, turning a polite handshake into a nail-biting beat. |
| `hard to vary` | Explain that a scene, trait, or twist is doing real work when swapping it for an arbitrary substitute breaks later setups or payoffs. | Show that making the hero a cartographer rather than a generic clerk matters only if reading a flawed coastal chart solves the climax. |
| `inciting breach` | Name the concrete early event that breaks the character's ordinary balance and forces a choice they cannot ignore. | Pinpoint the moment the flood inspector condemns the family mill as the turn that sets every later confrontation in motion. |
| `moral argument` | Describe the lived clash of values tested through character choices on the page—never a lecture—so the ending proves what those values cost. | Contrast the captain's loyalty to his crew with the merchant's obedience to the contract so the final choice carries real human weight. |
| `beat sheet` | Say "scene-by-scene turning-point outline" showing how each key shift moves the story and the reader's expectations forward. | Present the revised outline as eight concrete turning points so you can see the pacing rhythm at a glance. |
| `sthayibhava` | Say "the steady dominant emotional current carried across the story" and show how later beats build back into it. | Frame quiet protective tenderness as the story's steady emotional thread from opening breakfast to closing goodbye. |
| `vyabhicharibhava` | Say "a brief contrasting emotional ripple that keeps the main feeling alive" without letting the tone go numb. | Let a dry joke about the crooked stove break the room's tension right before the difficult phone call arrives. |
| `kishotenketsu` | Spell out "four-part observational structure built around a fresh perspective turn rather than a fight" alongside how the closing image reframes the opening. | Treat the winter train schedule in Scene 7 as the contrasting turn that makes the opening kitchen quarrel read as veiled care. |
| `unfilmable` | Say "inner thought or summary the camera cannot photograph or hear, translated into visible behaviour" on screen. | Cut "she silently resented his debt" and show her stacking only his unpaid receipts beneath the kettle before locking up. |

---

## 7. Cross-References

- Master workflow state machine: [../WORKFLOW.md](../WORKFLOW.md)
- Shared stage rules: [how-stages-work.md](how-stages-work.md)
- Proposal & decision templates: [../templates/PROPOSALS.md](../templates/PROPOSALS.md), [../templates/DECISIONS.md](../templates/DECISIONS.md), [../templates/SUMMARY.md](../templates/SUMMARY.md)
- Research foundations: [../docs/research-foundations.md](../docs/research-foundations.md)
- Automated checker: [../scripts/workflow_tool.py](../scripts/workflow_tool.py)
