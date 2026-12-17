# Revision Log — Round 1 (`example-story-to-screenplay`)

## 1. From and To

- **Source**: `artifacts/screenplay-v1.fountain` (`991` words, `47` paragraphs, mean `21.1` words/paragraph, `1` paragraph of 60+ words)
- **Target**: `artifacts/screenplay-v2.fountain` (`980` words, `-11`, `48` paragraphs, `+1`, mean `20.4` words/paragraph, `0` paragraphs of 60+ words)
- **Edit Order**: `revisions/round-1-edits.json`

## 2. Clashes Settled First

- No clash between Goal Check and Cold Reader: both confirmed `SHEAVE BAY - PRE-DAWN`, `OFFICE ALCOVE - DAWN`, `CABIN TWO - DAWN`, and `OFFICE ALCOVE - MORNING` played crisply on camera, while Scene 3 (`COUNTERWEIGHT PIT`) contained two unfilmable internal states and Scene 5 (`CONSOLE PLATFORM`) packed console choreography into one 7-line block.

## 3. Findings Table

| ID | Lens & Finding | Verdict | What Changed & Where |
| --- | --- | --- | --- |
| R1-F1 | Cold Reader + Craft: `SHEAVE BAY - PRE-DAWN`, `OFFICE ALCOVE - DAWN`, `CABIN TWO - DAWN`, and `OFFICE ALCOVE - MORNING` play cleanly | Preserved verbatim | Locked all four headings under `untouched_sections` in `revisions/round-1-edits.json`; byte-identical to `screenplay-v1.fountain`. |
| R1-F2 | Goal Check + screenplay check: Scene 3 action line stated unfilmable feelings (`"She feels a sudden pang of guilt"`, `"she thinks about twelve winters"`) | Fixed (`E1`) | Replaced interior summary with physical framing: folded notice held directly against October's chipped red enamel paint mark in bullwheel drafts. |
| R1-F3 | Cold Reader + page rhythm: Scene 5 compressed console controls and memory into one 7-line action block | Fixed (`E2`) | Split into two concise 2-line beats separating right-hand rotary rheostat notching from left-hand hover above the iron service brake and Tomasz tracking the ammeter needle. |

## 4. Exact-Edit Receipt and Diff Summary

Command executed:
`PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --edits projects/example-story-to-screenplay/revisions/round-1-edits.json`

- `STATUS: WRITTEN` -> `projects/example-story-to-screenplay/artifacts/screenplay-v2.fountain` (`7059` bytes)
- Applied edits sequentially: `E1` (line `66`, `count=1`), `E2` (line `93`, `count=1`).
- Script checks (all passed):
  - `forbidden_patterns`: `0` matches across all 3 retired phrasing flaws.
  - `sacred_lines`: `"Hold drive."` and `"After, we stop pretending the book is clean."` present verbatim.
  - `untouched_sections`: all 4 locked scenes byte-identical vs. `screenplay-v1.fountain`.
- Clean reader copy generated via `workflow_tool.py clean-view` (`critiques/clean-round-2.fountain` and `deliverables/screenplay-v2.fountain`): `979` words, `47` paragraphs, `mean 20.8`, zero working notes or `## Verify` comments. `screenplay_tool.py check --strict --json` returned `ok: true` with `0` errors and `0` warnings.

## 5. Unmet Goals and Trade-Offs

- Every requirement in `request.md` is met. Keeping the action snowbound inside the lower drive terminal accepts the trade-off of holding Henrik Dal off screen in his ink and counterweight markings (`DECISIONS.md` Decision 1).

## 6. Stale Artifacts Resolved

- `source-story-v1.md`, `brief-v1.md`, and `adaptation-map-v1.md` align with `screenplay-v2.fountain`; zero stale artifacts remain.

## 7. Workshop Rules Flagged

- None.

## Verify

- Round 1 receipt and counts match script output verbatim.
- Revised lines contain only photographable physical detail and audible sound.
