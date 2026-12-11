# Revision Log — Round 1 (`example-draft-revision`)

## 1. From and To

- **Source**: `artifacts/draft-v1.md` (`750` story words, `17` paragraphs, mean `44.1` words/paragraph, `3` paragraphs of 60+ words, `28` straight quotes, `1` italic run)
- **Target**: `artifacts/draft-v2.md` (`710` story words, `-40`, `17` paragraphs, `+0`, mean `41.8` words/paragraph, `2` paragraphs of 60+ words, `28` straight quotes, `1` italic run)
- **Edit Order**: `revisions/round-1-edits.json` (previewed via `--dry-run` before writing `artifacts/draft-v2.md`)

## 2. Clashes Settled First

- No clash across lenses: Goal Check, Cold First-Time Reader, and Craft & Counterfactual all confirmed `## 1. The Stairwell and the Key` is a sound opening scene requiring zero edits, while Scenes 2 and 3 needed four targeted fixes to restore vocal restraint and accurate piano-tuning craft.

## 3. Findings Table

| ID | Lens & Finding | Verdict | What Changed & Where |
| --- | --- | --- | --- |
| R1-F1 | Cold Reader + Craft: `## 1. The Stairwell and the Key` already establishes sibling distance and voice cleanly | Preserved verbatim | Locked under `untouched_sections`; byte-identical between `draft-v1.md` and `draft-v2.md` (`254` words, `6` paragraphs). |
| R1-F2 | Goal Check + Cold Reader: Scene 2 summarized six full years of Clara's anger instead of letting silent room cues carry estrangement | Fixed (`E1`) | Replaced summary block with the dry snap of brown packing tape behind Clara as she counts six winters between two flat notes. |
| R1-F3 | Craft & Counterfactual: Scene 2 tuning gesture ("cranked the tuning wrench quickly") contradicted real pinblock seating mechanics | Fixed (`E2`) | Replaced with red rubber wedge muting outer unison strings, star tip on center pin, slight sharp pull, and light counter-clockwise pin seat into the beech block. |
| R1-F4 | Cold Reader: Scene 3 explicitly labeled Bea "feeling surprised and guilty" instead of letting physical stillness show the shift | Fixed (`E3`) | Replaced label with Bea drawing the thin 1984 slip between thumb and forefinger, standing still beside the bench lid, and smoothing the fold twice against her palm. |
| R1-F5 | Goal Check + Cold Reader: Closing clause explained the theme aloud ("steady love had been hidden inside the old upright piano all along") | Fixed (`E4`) | Trimmed ending to Clara lowering the fallboard, buckling her leather roll shut, and leaving the brass paperweight beside the folded receipt on the music desk. |

## 4. Exact-Edit Receipt and Diff Summary

Command executed:
`PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --edits projects/example-draft-revision/revisions/round-1-edits.json`

- `STATUS: WRITTEN` -> `projects/example-draft-revision/artifacts/draft-v2.md` (`4339` bytes)
- Applied edits sequentially: `E1` (line 21, `count=1`), `E2` (line 23, `count=1`), `E3` (line 35, `count=1`), `E4` (line 41, `count=1`).
- Script checks (all passed):
  - `forbidden_patterns`: `0` matches across all 3 retired phrasing flaws.
  - `sacred_lines`: `first_story_line` exact match vs `draft-v1.md`; both verbatim dialogue anchors (`"A maple hammer does not weigh nothing"...` and `"The pinblock is tight"...`) present verbatim.
  - `untouched_sections`: `## 1. The Stairwell and the Key` identical to `draft-v1.md`.
- Clean reader copy generated via `workflow_tool.py clean-view` (`deliverables/draft-v2.md` and `critiques/clean-round-2.md`): `710` story words, `17` paragraphs, mean `41.8`, matching `artifacts/draft-v2.md` word-for-word.

## 5. Unmet Goals and Trade-Offs

- Every request constraint in `request.md` is met without altering paragraph count (`17` -> `17`) or voice punctuation (`28` straight quotes, `1` italic run). The accepted trade-off is keeping reconciliation completely unspoken rather than writing a longer spoken argument over whether to cancel the music-school sale (explored in `PROPOSALS.md` Proposal 2).

## 6. Stale Artifacts Resolved

- `artifacts/brief-v1.md` and `artifacts/draft-v1.md` remain completely aligned with `artifacts/draft-v2.md`; zero stale artifacts remain in `STATE.md`.

## 7. Workshop Rules Flagged

- None.

## Verify

- Exact stdout receipt and word-count measurements verified directly from `apply_exact_edits.py`.
- New-prose honesty check: newly replaced sentences in `E1`–`E4` match the dry, unsentimental rhythm of untouched Scene 1 and are verified cold in Round 2 via `critiques/clean-round-2.md`.
