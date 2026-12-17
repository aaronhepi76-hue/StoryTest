# Stage 08 Critique — Round 1 (`example-story-to-screenplay`)

- **Clean Reader Copy Audited**: `critiques/clean-round-1.fountain` (generated via `workflow_tool.py clean-view` from `artifacts/screenplay-v1.fountain`)
- **Measurements (`screenplay-v1.fountain` / `clean-round-1.fountain`)**: `991` words, `47` paragraphs (`mean 21.1`, `>=60w: 1`), `6` scenes, `3.7` estimated pages, `2` unfilmable matches caught, `1` 7-line long action block warning.

## 1. Goal Check (Excuse-Blind Against `request.md`)

- **Zero explanatory voice-over**: Met. Dr. Anja Lind's dialogue stays grounded inside the machine-room VHF speaker (`DR. LIND (ON RADIO)`) with zero narrative `(V.O.)`.
- **Grounded cableway craft & core premise preserved**: Met. Five broken outer wires at Meter 410, Henrik Dal's October 14 blue-black zero, three centimeters of unlogged counterweight stretch, unmanned Cabin Two with twin 20 kg gravel bags, and the 07:34 lockout ink entry all reach the screen intact.
- **Lean, actors-and-camera screenwriting**: Partially met. Scene 1 (`SHEAVE BAY - PRE-DAWN`), Scene 2 (`OFFICE ALCOVE - DAWN`), Scene 4 (`CABIN TWO - DAWN`), and Scene 6 (`OFFICE ALCOVE - MORNING`) shoot cleanly. Scene 3 (`COUNTERWEIGHT PIT`) contains two unfilmable prose slips (`She feels a sudden pang of guilt`, `she thinks about twelve winters`), and Scene 5 (`CONSOLE PLATFORM`) packs rheostat, brake hover, memory, and Tomasz's eye line into one 7-line wall of action.

## 2. Cold First-Time Reader (Reading `clean-round-1.fountain` Only)

- **Scene 1 (`INT. KESTREL RIDGE DRIVE HOUSE - SHEAVE BAY - PRE-DAWN`) — Sound Scene (Nothing Important Wrong)**: Works cleanly from first frame to cut. Blowing snow ticking against timber shutters, white cotton fibers snagging broken silver wire tips, yellow wax crayon, and the sudden squelch of Dr. Lind's radio pull an audience straight into tension without a wasted syllable. Lock verbatim.
- **Scene 2 (`INT. KESTREL RIDGE DRIVE HOUSE - OFFICE ALCOVE - DAWN`) — Sound Scene**: The crooked brass-framed snapshot of younger Maren grinning beside Henrik right above his neat blue-black zero tells the bond cleanly on sight.
- **Scene 3 (`INT. KESTREL RIDGE DRIVE HOUSE - COUNTERWEIGHT PIT - DAWN`)**: Up until the municipal notice (`ONE QUIET SEASON LEFT.`), visual contrasts cut sharp. Then the action sentence *"She feels a sudden pang of guilt as she thinks about twelve winters beside Henrik and silently wishes duty did not force her hand."* hands the camera something no lens can photograph. Cut the named guilt and memory summary; let Maren hold the creased paper beside October's red enamel stretch hash in the cold shaft draft.
- **Scene 5 (`INT. KESTREL RIDGE DRIVE HOUSE - CONSOLE PLATFORM - DAWN`)**: Running one dense 7-line block slows eye speed across the page right when Cabin Two enters whiteout wind, and `"Trying to remember every winter crossing"` asks an actor to play an internal thought caption. Break into lean 2-line beats separating right-hand rheostat stepping from left-hand brake clearance and Tomasz's glare at the ammeter needle.
- **Scene 6 (`INT. KESTREL RIDGE DRIVE HOUSE - OFFICE ALCOVE - MORNING`) — Sound Scene**: Breaker drop -> sudden roaring wind silence -> wet black ink beside blue-black ink ends cleanly with zero speechifying.

## 3. Craft & Counterfactual Stress-Test

- **Remove test on Scene 3's internal sentence**: Removing `"She feels a sudden pang of guilt as she thinks about..."` and replacing it with Maren holding Henrik's folded sheet directly beside October's red enamel stretch hash forces the audience to read her heartbreak visually against thirty years of concrete reality.
- **Split test on Scene 5's console choreography**: Dividing the 7-line block into two concise visual beats makes page rhythm match the deliberate notch-by-notch crawl over Tower One and clears `screenplay_tool.py check --strict` cleanly.

## 4. Plain-Language & Contrastive-Why Check

- Both planning memos (`PROPOSALS.md`, `DECISIONS.md`) explain adaptation choices in everyday picture-and-sound terms without insider jargon.
- **Planned Round 1 Exact Edits (`revisions/round-1-edits.json`)**: Lock `SHEAVE BAY - PRE-DAWN`, `OFFICE ALCOVE - DAWN`, `CABIN TWO - DAWN`, and `OFFICE ALCOVE - MORNING` under `untouched_sections`, guard core dialogue lines under `sacred_lines`, and apply `E1`–`E2` to produce `artifacts/screenplay-v2.fountain`.
