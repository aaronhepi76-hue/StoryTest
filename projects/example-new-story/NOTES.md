# Working Notes & Iteration Ledger

## Pinned Request & Hard Constraints

- **Verbatim Request**: Write a grounded literary short story set at a winter mountain aerial tramway where a veteran inspector discovers her retired mentor falsified the cable wear ledger on the morning a snowstorm cuts off the road and the upper ridge clinic urgently needs insulin. Keep the prose crisp and lived-in, explore genuine structural choices before committing, and explain every major story choice in plain language.
- **Hard Constraints & Must-Keep Elements**: Grounded winter aerial tramway craft with zero melodrama or cartoon villainy; authentic falsified wear ledger linked to a retired mentor; urgent storm-isolated ridge clinic insulin delivery; crisp unsentimental prose; three genuinely distinct structural proposals compared in plain English; exact line-preserving revision pass preserving strong opening prose.

## Working Assumptions

- **Length & Form (Reversible Default)**: Delivered a tight 900-word literary short story across three continuous scenes (morning check, counterweight pit discovery, unmanned medical haul and lockout) rather than a multi-chapter novella, keeping every beat sharp and readable in one sitting.
- **Point of View (Reversible Default)**: Close third-person focused solely on chief inspector Maren Solberg so the reader discovers each wire break, paint hash mark, and ledger discrepancy alongside her hands.
- **Mentor Presence (Reversible Default)**: Kept Henrik Dal off-stage as an active presence through his blue-black fountain-pen zeros, brass wall plaque, and penciled municipal notice so the winter morning never stalls into a long kitchen argument (reversible via Proposal 3).

## Domain & Subject Research

- **Haul Rope Construction & Inspection**: Reversible bi-cable aerial tramways typically use `28 mm` 6x19 Seale-construction steel haul ropes (six outer strands wrapped around an independent wire-rope core, with thicker outer wires built to resist abrasion over bullwheel and tower sheaves). One full spiral turn of an outer strand—one lay length—measures roughly `185 mm`, close to the span of a gloved adult hand.
- **Broken-Wire Condemnation Thresholds**: Alpine tramway safety codes mandate taking a haul rope out of passenger service when six broken outer wires appear within a single lay length or three within one strand in a lay length. Five breaks clustered in one handspan sits one wire short of mandatory lock-out and far beyond any honest zero entry.
- **Tactile Rag Sweep vs. Magnetic-Flux Testing**: While periodic magnetic-flux inductive coils inspect internal wire fractures, daily morning visual-and-tactile checks sweep an unbleached cotton rag along the creeping greased rope so protruding broken outer wires ("porcupine" needles) snag cotton fibers before grease hides them from sight.
- **Counterweight Pit & Brake Mechanics**: A suspended twelve-ton concrete tension counterweight in the lower pit keeps steady tension on the haul loop; painted red elevation hash marks on the pit wall reveal permanent elastic and plastic rope stretch that paper logs cannot disguise. On cold mornings, applying the leather-lined bullwheel service brake under jerky motor torque can glaze the brake shoes and cut stopping friction, while rime ice on stationary track cables alters crosswind vibration harmonics. Roughly ninety percent of these technical facts stay in reserve so only lived-in sensory anchors surface in the prose.

## Design-Space Axes

- **Axis 1 (When the Falsified Ledger Surfaces)**: Pre-departure discovery at dawn (forces a deliberate choice before launching) vs. Mid-crossing discovery aloft (forces an improvised mechanical survival crisis).
- **Axis 2 (How Maren Handles the Medical Need)**: Unmanned controlled crawl with gravel ballast vs. Emergency live-passenger recovery vs. Immediate total cable shutdown.
- **Axis 3 (Where the Moral Reckoning Lands)**: Permanent public ledger condemnation witnessed by her apprentice vs. Delayed municipal inquiry vs. Private face-to-face kitchen confrontation with Henrik Dal.

## Iteration & Critique Ledger

### Round 1

- **Artifacts Built / Updated**: `artifacts/brief-v1.md`, `artifacts/premise-v1.md`, `artifacts/cast-v1.md`, `artifacts/world-v1.md`, `artifacts/plot-v1.md`, `artifacts/scene-weave-v1.md`, `artifacts/scenes-v1.md`, `artifacts/draft-v1.md`, `critiques/clean-round-1.md`, `critiques/round-1.md`.
- **Goal Check**: Setting, falsified wear ledger, storm-blocked clinic insulin need, and unsentimental opening voice matched `request.md`, but Scene 2 summarized Maren's grief aloud and Scene 3 ended with a preachy theme statement.
- **Cold Reader**: Scene 1 (`## 1. The Morning Sheave Check`) worked cleanly as a sound scene and pulled the first-time reader straight into physical competence and alarm. Scene 2 lost momentum during the explicit grief explanation and vague pit-rail pause; Scene 3 blurred the rheostat and brake lever into clumsy jerks and over-explained the final ink stroke.
- **Craft & Counterfactual**: Removing Scene 2's emotional summary and letting the paper shiver in the bullwheel draft sharpened Maren's inner conflict; splitting right-hand rheostat stepping from left-hand brake hover restored veteran authority; trimming the closing clause let wet black ink beside Henrik's zero carry the ending silently.
- **Plain-Language & Contrastive-Why**: Locked three genuinely distinct proposals onto the design-space axes and audited all human-facing explanations for everyday cause-and-effect clarity with zero insider shorthand.
- **Changes Planned for Next Round**: Lock Scene 1 under `untouched_sections` and guard the opening sentence plus two key dialogue anchors under `sacred_lines`; execute four surgical edits (`E1`–`E4`) via `revisions/round-1-edits.json` to create `artifacts/draft-v2.md`.

### Round 2

- **Artifacts Built / Updated**: `revisions/round-1-edits.json`, `revisions/round-1-log.md`, `artifacts/draft-v2.md`, `critiques/clean-round-2.md`, `critiques/round-2.md`, `deliverables/draft-v2.md`, `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, `STATE.md`.
- **Goal Check**: Every original goal in `request.md` is satisfied cleanly across all three scenes without moving the goalposts; `draft-v2.md` holds tight at `892` story words (`21` paragraphs, mean `42.5`).
- **Cold Reader**: Reading `clean-round-2.md` cold confirms smooth forward pull from the first snagged cotton thread to the locked red padlock and wet black ink beside Henrik's neat October zero, with zero awkward seams or overwritten speeches.
- **Craft & Counterfactual**: All four Round 1 edits landed cleanly (`apply_exact_edits.py` verified zero forbidden patterns, exact sacred lines, and byte-identical Scene 1) without introducing contradictions or flattening Maren's voice.
- **Plain-Language & Contrastive-Why**: `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and `deliverables/draft-v2.md` pass clean with zero insider jargon and explicit cause-and-effect trade-offs.
- **Convergence Verdict**: Converged at Round 2 (`2 / 3`) under the Final-Round Stopping Rule; zero structural defects or mechanical slips remain, and the package is ready for human review.
