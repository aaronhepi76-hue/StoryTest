# Stage 08 Critique — Round 1 (`example-draft-revision`)

- **Clean Reader Copy Audited**: `critiques/clean-round-1.md` (generated via `workflow_tool.py clean-view` from untouched `artifacts/draft-v1.md`)
- **Baseline Measurements (`draft-v1.md`)**: `750` story words, `17` paragraphs, mean `44.1` words per paragraph, `3` paragraphs of 60+ words.

## 1. Goal Check (Excuse-Blind Against `request.md`)

- **Preserve opening stairwell scene (`## 1.`)**: Baseline Scene 1 is already tight, dry, and observant; must stay completely untouched.
- **Preserve quiet vocal restraint**: Broken in two places—Scene 2 stops to summarize six full years of Clara's anger toward Bea, and Scene 3 ends with a neat moral summary ("realized both sisters finally understood that their mother's steady love had been hidden inside the old upright piano all along").
- **Sharpen physical piano-tuning craft**: Scene 2 starts well with the arched Sitka spruce soundboard and brass harp, but slips into an inaccurate, rushed sentence ("cranked the tuning wrench quickly clockwise and back without seating the pin into the beech block while striking the key three times at once").
- **Exact line-preserving edits**: All repairs belong strictly inside Scenes 2 and 3, leaving Scene 1 and the salt-ring revelation completely intact.

## 2. Cold First-Time Reader (Reading `clean-round-1.md` Only)

- **Scene 1 (`## 1. The Stairwell and the Key`) — Sound Scene (Nothing Important Wrong)**: This opening works cleanly as written and should not be edited. Specific lines carrying the scene: opening on `"Clara Osei rested her black leather tool roll on the fourth-floor radiator while the brass stairwell bulb hummed overhead."`, Bea answering the door holding `"two cardboard tape guns and a ceramic mug with no handle"`, and Clara's understated reply `"A maple hammer does not weigh nothing"`. A first-time reader immediately senses years of polite distance and practical grief without a single sentence of backstory. Leave Scene 1 completely verbatim.
- **Scene 2 (`## 2. The Middle Octave`)**: The salt ring left by the winter water bowl beside the brass pedal rods is a standout silent detail. Right before it, however, the long resentment paragraph ("Clara had carried quiet anger toward Bea for six full years...") jolts the reader out of the room and tells them what the stiff shoulders and tape guns already conveyed. Immediately after, the rushed tuning-wrench sentence reads muddy and unconvincing for a retired professional tuner.
- **Scene 3 (`## 3. The Bench and the Receipt`)**: Finding the October 1984 treble re-pinning receipt shifts the emotional gravity cleanly—especially Clara's reply `"She did not want you thinking the house went quiet after you packed."` Two small spots flatten the lift: first, telling the reader Bea was `"feeling surprised and guilty"` instead of letting her fingers pause on the folded paper; second, the final sentence explaining the story's theme aloud instead of stopping on the closed fallboard and quiet objects.

## 3. Craft & Counterfactual Stress-Test

- **Voice & sacred-line check against `draft-v1.md` and `brief-v1.md`**: Every dialogue exchange in Scene 1 plus the porcelain water-bowl exchange in Scene 2 holds the author's dry, spare register (`mean ~42–45` words per paragraph, straight quotes, zero melodrama).
- **Remove test on Scene 2's resentment summary**: Replacing the summary paragraph with the sharp dry snap of packing tape behind Clara while she counts six winters between two flat notes preserves the exact six-year estrangement while restoring Scene 1's quiet control.
- **Swap test on Scene 2's tuning gesture**: Replacing the frantic wrench crank with real tuning craft—red rubber wedge muting the outer unison strings, drawing middle A slightly sharp, then seating the pin back into the beech block with a light counter-clockwise nudge—earns Clara's retired-tuner authority in one clean sentence.
- **Flip test on Scene 3's closing beat**: Cutting the moralizing final clause and ending on Clara lowering the fallboard, buckling her leather roll, and leaving the brass paperweight resting beside the folded 1984 receipt lets the reader feel the unspoken reconciliation themselves.

## 4. Plain-Language & Contrastive-Why Check

- All three revision proposals in `PROPOSALS.md` represent genuinely distinct editorial strategies (surgical restraint restoration, expanded acoustic tuning spine, and shifting the receipt discovery to open Scene 2) compared side by side against `draft-v1.md` with zero insider jargon.
- **Planned Round 1 Exact Edits (`revisions/round-1-edits.json`)**: Lock `## 1. The Stairwell and the Key` under `untouched_sections` and protect the opening line plus two verbatim dialogue anchors under `sacred_lines`, applying four exact targeted edits (`E1`–`E4`) to create `artifacts/draft-v2.md`.
