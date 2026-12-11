# Working Notes & Iteration Ledger

## Pinned Request & Hard Constraints

- **Verbatim Request**: Revise my supplied short story about two estranged sisters meeting to tune their mother's 1958 upright piano before clearing her fourth-floor apartment. Preserve the opening stairwell scene and the mother's quiet vocal restraint, sharpen the physical piano-tuning craft and unspoken tension in scenes two and three, show three genuinely distinct revision directions in plain English, and apply exact line-preserving edits.
- **Hard Constraints & Must-Keep Elements**: Keep `artifacts/draft-v1.md` untouched as baseline; preserve `## 1. The Stairwell and the Key` byte-for-byte; keep the opening story sentence and key dialogue anchors verbatim; maintain straight-quote punctuation and understated vocal restraint; explore three genuinely distinct revision directions in plain English before executing verified exact edits.

## Working Assumptions

- **Editorial Scope (Reversible Default)**: Treated the supplied 750-word piece as a complete, self-contained domestic short story rather than expanding it into a longer multi-scene novella, honoring the tight paragraph economy measured in `brief-v1.md` (`mean 44.1` words per paragraph).
- **Sale Outcome (Reversible Default)**: Left Thursday's music-school pickup unresolved rather than explicitly canceling the sale on page three, preserving the bittersweet ambiguity of the original ending (reversible via Proposal 2).
- **Scene Order (Reversible Default)**: Kept the supplied chronological progression (stairwell arrival -> middle octave tuning & salt ring -> bench receipt & quiet closing octave) rather than front-loading the 1984 receipt before tuning begins (reversible via Proposal 3).

## Domain & Subject Research

- **Upright Soundboard & Plate**: Mid-century European and British upright pianos rely on a slightly arched Sitka spruce soundboard ("crown") behind a cast-iron plate ("harp") holding roughly sixteen to eighteen tons of total wire tension. Dry winter radiator heat flattens soundboard crown and opens hairline splits unless moisture is buffered—a simple porcelain bowl of water placed inside the lower cabinet was a real mid-century household humidifier practice, leaving a faint chalky mineral ring on the unfinished bottom wood.
- **Pinblock Torque & Pin Seating**: Steel tuning pins are driven into laminated hard rock maple or quarter-sawn beech pinblocks. Tuning a note cleanly requires drawing the wire slightly past target pitch so friction equalizes across the bearing points, then settling the tuning hammer back with a tiny counter-clockwise "seat" so torsional twist in the pin does not unwind hours later.
- **Unison Muting & Beats**: Middle-register notes strike three strings per key (a trichord unison). A piano tuner pushes a red rubber mute wedge between the outer strings to isolate the center string first, then removes the wedge to tune each outer string until acoustic interference pulses ("beats") vanish into glassy stillness. Roughly ninety percent of these acoustics stay in reserve so only tactile, ordinary gestures appear on the page.

## Design-Space Axes

- **Axis 1 (Where the 1984 Receipt Enters)**: Earned late in Scene 3 after tuning steadies the room vs. Front-loaded at the top of Scene 2 so every struck wire rings under an exposed family secret.
- **Axis 2 (Extent of Prose Revision)**: Surgical four-edit voice restoration keeping exact 17-paragraph structure vs. Expanded collaborative middle scene adding spoken negotiation over the piano's fate.
- **Axis 3 (Shape of the Sisters' Ending)**: Quiet object-led stillness (closed fallboard, paperweight beside receipt) vs. Explicit verbal agreement to keep the upright instead of selling it.

## Iteration & Critique Ledger

### Round 1

- **Artifacts Built / Updated**: `artifacts/draft-v1.md` (untouched baseline), `artifacts/brief-v1.md` (with measured Voice & Preservation Record), `critiques/clean-round-1.md`, `critiques/round-1.md`.
- **Goal Check**: Baseline Scene 1 (`## 1. The Stairwell and the Key`) already delivers crisp sibling distance and quiet restraint, while Scenes 2 and 3 slipped into overt emotional explanation (six-year resentment summary, explicit guilt label, moralizing final line) and one inaccurate pin-turning gesture.
- **Cold Reader**: Recognized `## 1. The Stairwell and the Key` as a sound scene with nothing important wrong—quoting the stairwell radiator opening, Bea's tape guns and handleless mug, and Clara's maple hammer line. Flagged Scene 2's resentment paragraph and muddy wrench crank plus Scene 3's closing moral as the exact moments where emotional restraint broke.
- **Craft & Counterfactual**: Verified `draft-v1.md` voice metrics (`750` words, `17` paragraphs, mean `44.1`, `3` paragraphs >=60w, `28` straight quotes). Tested removing Scene 2's summary in favor of packing tape snapping behind Clara, swapping the wrench crank for accurate rubber-wedge muting and counter-clockwise pin seating, and ending on the brass paperweight resting beside the folded 1984 receipt.
- **Plain-Language & Contrastive-Why**: Mapped three genuinely distinct revision directions onto the locked axes in `PROPOSALS.md` against the supplied baseline draft with clear everyday cause-and-effect explanations.
- **Changes Planned for Next Round**: Lock `## 1. The Stairwell and the Key` under `untouched_sections`, protect `first_story_line` and two verbatim dialogue anchors under `sacred_lines`, and execute four surgical edits (`E1`–`E4`) via `revisions/round-1-edits.json` to produce `artifacts/draft-v2.md`.

### Round 2

- **Artifacts Built / Updated**: `revisions/round-1-edits.json`, `revisions/round-1-log.md`, `artifacts/draft-v2.md`, `critiques/clean-round-2.md`, `critiques/round-2.md`, `deliverables/draft-v2.md`, `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, `STATE.md`.
- **Goal Check**: Every goal in `request.md` is satisfied cleanly (`710` story words, `17` paragraphs preserved, long paragraphs cut from `3` to `2`, untouched Scene 1 verified byte-identical).
- **Cold Reader**: Reading `clean-round-2.md` cold confirms seamless tonal match between untouched Scene 1 and the revised beats in Scenes 2 and 3; the packing-tape snap, pin-seating motion, smoothed 1984 slip, and closed fallboard carry unspoken forgiveness without a single sermon.
- **Craft & Counterfactual**: All four exact edits passed deterministic checks (`0` forbidden patterns, exact `first_story_line` and sacred quotes, byte-identical Scene 1) without introducing contradictions or flattening the author's dry voice.
- **Plain-Language & Contrastive-Why**: `PROPOSALS.md`, `DECISIONS.md`, `OPEN_QUESTIONS.md`, `SUMMARY.md`, and `deliverables/draft-v2.md` contain zero insider jargon and clear trade-offs comparing all three revision directions against the original draft.
- **Convergence Verdict**: Converged at Round 2 (`2 / 3`) under the Final-Round Stopping Rule; zero remaining flaws or mechanical slips, ready for human review.
