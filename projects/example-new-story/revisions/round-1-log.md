# Revision Log — Round 1 (`example-new-story`)

## 1. From and To

- **Source**: `artifacts/draft-v1.md` (`915` story words, `21` paragraphs, mean `43.6` words/paragraph, `5` paragraphs of 60+ words)
- **Target**: `artifacts/draft-v2.md` (`892` story words, `-23`, `21` paragraphs, mean `42.5` words/paragraph, `4` paragraphs of 60+ words)
- **Edit Order**: `revisions/round-1-edits.json` (previewed via `--dry-run` before writing `artifacts/draft-v2.md`)

## 2. Clashes Settled First

- No clash between Goal Check and Cold Reader: both agreed Scene 1 (`## 1. The Morning Sheave Check`) already works cleanly and should remain untouched while Scenes 2 and 3 needed tighter physical restraint and cleaner brake-console mechanics.

## 3. Findings Table

| ID | Lens & Finding | Verdict | What Changed & Where |
| --- | --- | --- | --- |
| R1-F1 | Cold Reader + Craft: Scene 1 (`## 1. The Morning Sheave Check`) works cleanly as written | Preserved verbatim | Locked under `untouched_sections` in `revisions/round-1-edits.json`; zero bytes changed. |
| R1-F2 | Goal Check + Cold Reader: Scene 2 grief paragraph summarized Maren's feelings instead of letting physical proof carry the turn | Fixed (`E1`) | Replaced summary block in Scene 2 with the paper trembling in the bullwheel draft and Henrik's own rule about steel. |
| R1-F3 | Cold Reader: Tomasz's pit-rail pause felt vague compared to his grounded Scene 1 presence | Fixed (`E2`) | Grounded Tomasz in Scene 2 rolling his yellow wax crayon beside his steel calipers while waiting to see which rule Maren obeys. |
| R1-F4 | Craft & Counterfactual: Scene 3 rheostat and service brake action read mechanically muddled ("uneven jerks") | Fixed (`E3`) | Split right-hand rheostat notching from left-hand hover over the service brake to protect the cold leather shoes from glazing. |
| R1-F5 | Goal Check + Cold Reader: Final clause over-explained the theme ("spotless legacy on a wall plaque") | Fixed (`E4`) | Trimmed closing sentence in Scene 3 to wet black ink drying beside Henrik's neat October zero while snow hisses against the shutters. |

## 4. Exact-Edit Receipt and Diff Summary

Command executed:
`PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --edits projects/example-new-story/revisions/round-1-edits.json`

- `STATUS: WRITTEN` -> `projects/example-new-story/artifacts/draft-v2.md` (`5928` bytes)
- Applied edits sequentially: `E1` (line 27, `count=1`), `E2` (line 29, `count=1`), `E3` (line 41, `count=1`), `E4` (line 49, `count=1`).
- Script checks (all passed):
  - `forbidden_patterns`: `0` matches across all 3 retired phrasing flaws.
  - `sacred_lines`: `first_story_line` exact match vs `draft-v1.md`; both dialogue anchors (`"Hold drive," Maren said.` and `"After," Maren said...`) present verbatim.
  - `untouched_sections`: `## 1. The Morning Sheave Check` byte-identical to `draft-v1.md`.
- Clean reader copy generated via `workflow_tool.py clean-view` (`deliverables/draft-v2.md` and `critiques/clean-round-2.md`): `892` story words, `21` paragraphs, zero working markers or `## Verify` footers.

## 5. Unmet Goals and Trade-Offs

- Every requirement in `request.md` is met. The deliberate trade-off accepted is keeping Henrik Dal off-stage as an ink-and-paper presence rather than adding a face-to-face kitchen confrontation (documented in `PROPOSALS.md` Proposal 3 and `DECISIONS.md` Decision 1).

## 6. Stale Artifacts Resolved

- All upstream planning artifacts (`brief-v1.md` through `scenes-v1.md`) remain consistent with `draft-v2.md`; zero stale artifacts remain in `STATE.md`.

## 7. Workshop Rules Flagged

- None.

## Verify

- Round 1 exact-edit receipt recorded verbatim from script output; all four edits replaced only targeted sentences.
- New-prose honesty check: newly drafted replacement lines in `E1`–`E4` match Scene 1's spare, tactile register and will be checked fresh in Round 2 via `critiques/clean-round-2.md`.
