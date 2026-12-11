# Working Brief — The Upright in Room 4B

- **Project**: `example-draft-revision`
- **Mode**: `revise-draft` (`unaided`, `Chronology Known: true`)
- **Supplied Baseline**: `artifacts/draft-v1.md` (untouched human prose draft)

## Revision Goals (Pinned from `request.md`)

1. Preserve `## 1. The Stairwell and the Key` completely untouched—its restrained sibling cadence, sensory detail, and quiet authority already work cleanly.
2. Preserve the mother's quiet vocal restraint across Scenes 2 and 3 by cutting overt emotional summaries and moralizing wrap-up statements.
3. Sharpen the physical piano-tuning craft (Sitka spruce soundboard check, rubber mute wedge placement, pin-seating torque in the beech pinblock) so a first-time reader feels Clara's competence through her hands rather than technical lectures.
4. Explore three genuinely distinct revision directions in plain English (`PROPOSALS.md`) before executing verified line-preserving edits via `apply_exact_edits.py`.

## Voice and Preservation Record

Measured directly from untouched baseline `artifacts/draft-v1.md` using `stages/09-revision/scripts/apply_exact_edits.py --count`:

- **Whole draft (`draft-v1.md`)**: `750` story words, `17` paragraphs, mean `44.1` words per paragraph, `3` paragraphs of `60+` words (long-paragraph cutoff: `60` words), `28` straight double-quote characters, `1` italic run (`*KITCHEN*`).
- **Per-section baseline**:
  - `## 1. The Stairwell and the Key`: `254` words, `6` paragraphs, mean `42.3`, `1` paragraph of `60+` words, `14` straight quotes, `1` italic run.
  - `## 2. The Middle Octave`: `272` words, `6` paragraphs, mean `45.3`, `2` paragraphs of `60+` words, `6` straight quotes, `0` italic runs.
  - `## 3. The Bench and the Receipt`: `224` words, `5` paragraphs, mean `44.8`, `0` paragraphs of `60+` words, `8` straight quotes, `0` italic runs.
- **Untouched boundaries**: `## 1. The Stairwell and the Key` MUST remain byte-for-byte identical between `draft-v1.md` and `draft-v2.md`.
- **Sacred lines & anchors**:
  - First story prose line: `Clara Osei rested her black leather tool roll on the fourth-floor radiator while the brass stairwell bulb hummed overhead. Three steps back, the landlord's freshly painted corridor still smelled of turpentine and cold plaster dust. When the latch of 4B clicked open, Bea stood inside holding two cardboard tape guns and a ceramic mug with no handle.`
  - Dialogue anchor 1 (Scene 1): `"A maple hammer does not weigh nothing," Clara answered, stepping past the stacked bookshelves into the front room. "And you said the movers come Thursday at eight."`
  - Dialogue anchor 2 (Scene 2): `"The pinblock is tight," Clara said, not looking up. "She kept a porcelain bowl of water inside the bottom case every winter. Look at the rim."`
- **Punctuation & voice signals**: Straight double quotes (`"`), unspaced em-dashes (`—`), crisp unvarnished dialogue tags (`said`, `answered`), zero exclamation points, and restraint that trusts household objects (tape guns, salt ring, receipt, paperweight) over emotional explanation.
- **Spoiler preference**: `Spoiler Free: false` (standard open revision notes and comparative summary).

## Verify

- Exact counts match `apply_exact_edits.py --count projects/example-draft-revision/artifacts/draft-v1.md`.
- All three revision proposals in `PROPOSALS.md` respect the untouched Scene 1 boundary and sacred dialogue anchors.
