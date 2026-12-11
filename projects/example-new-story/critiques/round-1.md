# Stage 08 Critique — Round 1 (`example-new-story`)

- **Clean Reader Copy Audited**: `critiques/clean-round-1.md` (stripped of working tags and `## Verify` via `workflow_tool.py clean-view` from `artifacts/draft-v1.md`)
- **Measurements (`draft-v1.md`)**: `915` story words, `21` paragraphs, mean `43.6` words per paragraph, `5` paragraphs of 60+ words.

## 1. Goal Check (Excuse-Blind Against `request.md`)

- **Winter mountain aerial tramway setting**: Met. Kestrel Ridge's lower drive house, bullwheel catwalk, counterweight pit, and snow-sealed switchbacks feel concrete and grounded.
- **Retired mentor falsified wear ledger**: Met. Henrik Dal's blue-black fountain-pen zero against five actual broken outer wires and three centimeters of unlogged counterweight stretch creates an immediate, undeniable contradiction.
- **Urgent ridge clinic insulin deadline**: Met. Dr. Anja Lind's VHF call sets a real 36-hour road closure and concrete two-carton insulin need without melodrama.
- **Crisp, lived-in prose**: Partially met. Scene 1 hits the exact unsentimental cadence requested, while Scene 2 slips into overt emotional explanation and Scene 3 ends with a moralizing summary clause that undercuts the dry restraint established earlier.

## 2. Cold First-Time Reader (Reading `clean-round-1.md` Only)

- **Scene 1 (`## 1. The Morning Sheave Check`) — Sound Scene (Nothing Important Wrong)**: This opening works cleanly as written and should not be touched. The opening detail ("cold grease smelled faintly of pine tar and wet iron"), the tactile snag ("the cotton jerked hard enough to pull two threads clean out of the hem"), and Maren's two-word stop command (`"Hold drive," Maren said.`) pull a first-time reader straight into physical competence and earned alarm. Dr. Lind's calm radio request arrives at the exact beat where routine work turns urgent. Leave Scene 1 completely intact.
- **Scene 2 (`## 2. The Ledger Under the Counterweight`)**: The counterweight concrete hanging three centimeters below Henrik's red paint mark lands hard because the reader sees physical proof paper cannot hide. However, the very next paragraph ("Maren felt a deep, complicated surge of grief and betrayal...") pauses the scene to explain emotions the reader was already piecing together from Henrik's four penciled words (*One quiet season left.*). Right afterward, Tomasz "shifted his boots and looked uncertain" feels blurry compared to his sharp crayon-and-calipers presence in Scene 1.
- **Scene 3 (`## 3. Cabin Two Over the Ravine`)**: Loading the blue cooler beside gravel bags and running Cabin Two empty builds genuine physical tension. Two beats snag the reader: first, gripping the rheostat wheel and service brake "simultaneously while nudging the shunt motor forward in uneven jerks" reads mechanically clumsy and contradicts Maren's steady hands; second, the final clause ("realizing that real honesty toward the living always matters far more than protecting a retired mentor's spotless legacy on a wall plaque") spells out the theme the wet ink beside Henrik's zero already proved silently.

## 3. Craft & Counterfactual Stress-Test

- **Remove test on Scene 2's grief summary**: Removing the explanatory paragraph and letting Maren press her thumbnail along the pencil margin while watching Tomasz's quiet test makes the scene sharper and trusts the reader to infer twelve years of broken loyalty.
- **Swap test on Scene 3's brake action**: Swapping "uneven jerks" for deliberate two-hand control—right hand stepping the shunt rheostat notch by notch while her left hand hovers light over the iron service brake to avoid glazing the cold leather shoes—restores Maren's veteran authority while keeping the crosswind danger real.
- **Flip test on the closing beat**: Ending on the physical sight of wet black ink drying beside Henrik's neat blue-black zero while snow hisses against the shutters lets the reader carry the moral verdict home themselves rather than hearing a lecture.

## 4. Plain-Language & Contrastive-Why Check

- All working proposals, decision logs, and summaries avoid insider shorthand and trace every change from what appears on the page to what a first-time reader feels and how it pays off at the climax.
- **Planned Round 1 Exact Edits (`revisions/round-1-edits.json`)**: Preserve `## 1. The Morning Sheave Check` verbatim (`untouched_sections`) and lock the opening line plus two key dialogue anchors (`sacred_lines`), while applying four targeted fixes (`E1`–`E4`) in Scenes 2 and 3 to create `artifacts/draft-v2.md`.
