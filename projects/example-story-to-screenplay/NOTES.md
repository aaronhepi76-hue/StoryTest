# Working Notes & Iteration Ledger

## Pinned Request & Hard Constraints

- **Verbatim Request**: Adapt The Winter Cableway (from example-new-story) into a lean, grounded Fountain screenplay without explanatory voice-over, preserving the quiet physical tension of the morning sheave inspection, the hidden ledger breach, and the unmanned medical ascent over the ravine.
- **Source Project Seeded**: `example-new-story` (`artifacts/source-story-v1.md` + `premise-v1.md`, `cast-v1.md`, `world-v1.md`, `plot-v1.md`, `scene-weave-v1.md`).
- **Hard Constraints & Must-Keep Elements**: Standard Fountain script syntax (`screenplay-vN.fountain`), zero explanatory `(V.O.)` narration, zero camera-unfilmable interior prose inside action blocks, faithful physical anchors (`Meter 410`, 5 snapped outer wires, 12-ton counterweight sagging `3 cm` below October red mark, *One quiet season left.*, 20 kg gravel bags beside two blue insulin cartons, `07:34` lockout), and clean line-preserving revision.

## Working Assumptions

- **Screenplay Runtime & Scope (Reversible Default)**: Delivered a tight 6-scene short film script (~4–5 standard Fountain pages, `979` clean script words) keeping every shot anchored at the stormbound lower drive house rather than shooting an expanded two-location rescue thriller or dialogue-driven kitchen epilogue.
- **Radio & Visual Externalization (Reversible Default)**: Placed Dr. Anja Lind strictly inside the wall-mounted VHF terminal speaker (`DR. LIND (ON RADIO)`) and framed a crooked brass-framed twelve-winter station snapshot of younger Maren and Henrik directly above October's inspection blotter so loyalty becomes immediately visible without a single spoken exposition speech.

## Domain & Subject Research

- **Visual & Macro Cableway Framing**: On `28 mm` 6x19 Seale-construction rope coated in cold alpine pine-tar grease, five broken outer wire tips ("porcupine needles") catch unbleached cotton weft sharply in grazing cold work-lamp light, turning an abstract safety regulation into an unmistakable silver spike against white cloth fibers.
- **Sound Design as Narrative Perspective**: Lower drive stations run at an audible low shunt-motor hum interspersed with metallic tower-sheave thumps every time a counterweight cable settles; when a broadside crosswind strikes Cabin Two aloft near Meter 900, the steel console deck pitch shifts up a half-tone before the service brake settles—making the abrupt dead quiet after pulling the master breaker at `07:34` carry physical release without music cues.
- **Physicalized Emotional Ledger**: Replacing internal retrospective sentences (*"Twelve winters of standing beside Henrik..."*) with an actual dusty black-and-white station snapshot tilted on pine wallboard beside Henrik Dal's neat blue-black ink lets viewers weigh twelve years of shared craft against three centimeters of stretched concrete pit hash marks silently in two consecutive cuts.

## Design-Space Axes

- **Axis 1 (Externalization Engine for Loyalty & History)**: Silent visual framing inside the drive house (crooked station snapshot + pit paint hash marks) vs. Expanding summit medical pressure via upper clinic sled visuals vs. Direct face-to-face kitchen interrogation with Henrik Dal.
- **Axis 2 (Spatial Focus & Temporal Sequencing)**: Unbroken real-time dawn span anchored in the lower terminal vs. Parallel intercutting between lower console and blizzard summit dock vs. Immediate morning lockout pivoting down the valley lane to Henrik's home.
- **Axis 3 (Emotional Cadence & Sound Design)**: Stark acoustic industrial realism culminating in machine-room stillness vs. Dual-location gale survival urgency vs. Quiet domestic table drama over storm scanner updates.

## Iteration & Critique Ledger

### Round 1

- **Artifacts Built / Updated**: `artifacts/brief-v1.md`, `artifacts/adaptation-map-v1.md`, `artifacts/screenplay-v1.fountain`, `critiques/clean-round-1.fountain`, `critiques/round-1.md`.
- **Goal Check**: Core characters, wire count, medical deadline, zero `(V.O.)` voice-over, and Fountain formatting met `request.md`, while Scene 3 (`COUNTERWEIGHT PIT`) retained an unfilmable internal emotion sentence and Scene 5 (`CONSOLE PLATFORM`) packed console actions into a 7-line block.
- **Cold Reader**: Scenes 1, 2, 4, and 6 pulled cleanly on sight and sound. Scene 3 briefly stalled when asked to photograph Maren's "pang of guilt" and "thinks about twelve winters", and Scene 5 slowed right during Cabin Two's blind crosswind ascent.
- **Craft & Counterfactual**: Swapping the internal line in Scene 3 for holding Henrik's folded municipal notice directly beneath October's chipped red pit mark keeps heartbreak camera-ready; splitting Scene 5's console paragraph into clear two-line visual beats cuts eye drag and clears `screenplay_tool.py check --strict` (`2` unfilmable errors and `1` long-block warning fixed).
- **Plain-Language & Contrastive-Why**: Audited `PROPOSALS.md`, `DECISIONS.md`, and `OPEN_QUESTIONS.md` for plain everyday English with zero insider jargon and explicit cause-and-effect trade-offs.
- **Changes Planned for Next Round**: Lock Scenes 1, 2, 4, and 6 verbatim in `untouched_sections`, guard `"Hold drive."` and `"After, we stop pretending the book is clean."` in `sacred_lines`, and apply surgical edits `E1`–`E2` via `revisions/round-1-edits.json` to create `artifacts/screenplay-v2.fountain`.

### Round 2

- **Artifacts Built / Updated**: `revisions/round-1-edits.json`, `revisions/round-1-log.md`, `artifacts/screenplay-v2.fountain`, `critiques/clean-round-2.fountain`, `critiques/round-2.md`, `deliverables/screenplay-v2.fountain`, `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, `STATE.md`.
- **Goal Check**: Every item in `request.md` satisfied cleanly; `deliverables/screenplay-v2.fountain` passes `screenplay_tool.py check --strict --json` with `ok: true`, `0` errors, `0` warnings, `0` unfilmables, `6` scenes, `979` clean words, and `3.7` estimated pages.
- **Cold Reader**: Cold read of `clean-round-2.fountain` confirms tight momentum from snagged cotton fibers to the snapped red lockout padlock and sliding wet station pen, with unbroken machine-room realism and zero overwritten dialogue.
- **Craft & Counterfactual**: Both Round 1 edits (`E1`–`E2`) landed cleanly while leaving all four locked scenes byte-identical (`apply_exact_edits.py`). Zero contradictions or camera-invisible prose lines remain.
- **Plain-Language & Contrastive-Why**: All writer-facing files pass `workflow_tool.py check-jargon` with zero violations and trace concrete trade-offs cleanly.
- **Convergence Verdict**: Converged at Round 2 (`2 / 3`) under the Final-Round Stopping Rule; deliverable Fountain script ready for review.
