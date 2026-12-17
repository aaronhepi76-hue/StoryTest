# Round 2 Revision Log — The Unanswered Rain

## 1. From and To

- **Source**: `projects/the-unanswered-rain/artifacts/screenplay-v3.fountain`
- **Target**: `projects/the-unanswered-rain/artifacts/screenplay-v4.fountain`
- **Clean reader deliverable**: `projects/the-unanswered-rain/deliverables/the-unanswered-rain.fountain`
- **Edit order**: `projects/the-unanswered-rain/revisions/round-2-edits.json`
- **Critique answered**: `projects/the-unanswered-rain/critiques/round-2.md`

The source and all earlier versions remain untouched. The target was created through `apply_exact_edits.py`, and the reader file was generated from it with `workflow_tool.py clean-view`.

## 2. Clashes Settled First

No story findings competed. Round 2 confirmed that the new cuff and cup actions work and introduced no new contradiction. The closing pass therefore rejected all structural or taste changes and limited itself to the two mechanical issues introduced by Round 1: frame-directed phrasing and stale working metadata.

The house, second visit, final visit, and lifetime montage were protected byte-for-byte. Nine key lines and actions were protected verbatim. No alternate ending, new origin, additional grief, or dialogue polish was allowed into the closing pass.

## 3. Findings Table

| ID | Lens and Finding | Verdict | What Changed and Where |
| --- | --- | --- | --- |
| R2-1 | Mechanical: the working draft label should identify the closing target. | Accepted | Title-page line now identifies v4. |
| R2-2 | Mechanical: "enters at the edge of frame" is inconsistent with the script's neutral action style and was introduced in Round 1. | Accepted | Opening action now reads "A blue-mended cuff crosses into view." No visual or story content changed. |
| R2-3 / R2-4 | Mechanical: the internal verification note still described the earlier title-card-only version. | Accepted | Working note now points to both revision logs and distinguishes the v3 check from final v4 checks. It is stripped from the clean reader file. |
| Story structure and new action | No new contradiction was found in the cuff, cup, final observation, or Mio's lifetime. | Accepted; no change | All four named scene sections remained identical to source. |
| Optional polish | No new origin, extra emotion, or alternative ending is justified in the closing pass. | Rejected as out of scope | Possible future directions remain in `OPEN_QUESTIONS.md` and `PROPOSALS.md`. |

## 4. Exact-Edit Receipt and Diff

### Preview and application

The dry run returned `STATUS: DRY RUN (target not written)` with every edit and every check passing. Application then returned `STATUS: WRITTEN` and `screenplay-v4.fountain (11110 bytes)`.

### Applied edits and checks

- R2-1: one match at line 5.
- R2-2: one match at line 23.
- R2-3: one match at line 498.
- R2-4: one match at line 503.
- Forbidden Fountain notes, internal source markers, title-card speaker text, and camera-edge phrase: zero matches.
- All nine sacred lines: present verbatim.
- `INT./EXT. MIO'S HOUSE - LATE AFTERNOON`: identical.
- `EXT. CEDAR HOLLOW - SECOND VISIT - DUSK`: identical.
- `EXT. CEDAR HOLLOW - FINAL VISIT - DUSK`: identical.
- `EXT. CEDAR HOLLOW - YEARS LATER - DAY`: identical.

Story-only counts: source 1,799 words and 196 paragraphs; target 1,796 words and 196 paragraphs. No paragraph count changed, no paragraph reaches 60 words, and no straight double quotes appear. The separate `--count` check confirmed the target figures.

### Unified diff

```diff
--- screenplay-v3.fountain
+++ screenplay-v4.fountain
@@ -3,5 +3,5 @@
 Author: StoryTest Screenplay Workshop
 Format: Fountain Screenplay
-Draft: v3 (Round 1 surgical revision)
+Draft: v4 (Round 2 closing revision)
 
 EXT. CEDAR HOLLOW - LATE AFTERNOON
@@ -21,5 +21,5 @@
 Mio, don't--
 
-A blue-mended cuff enters at the edge of frame. Daichi's body repeats the movement exactly. His eyes follow the cuff.
+A blue-mended cuff crosses into view. Daichi's body repeats the movement exactly. His eyes follow the cuff.
 
 Beyond him, people in garments from other times repeat smaller tasks. A woman winds cloth around one wrist. A man lifts a broken tool toward a stump.
@@ -496,8 +496,9 @@
 /*
 ## Verify
-- v2 changes only the title-card formatting error found by the strict checker; v1 remains preserved.
+- Round 1 findings and exact-edit receipt are recorded in revisions/round-1-log.md.
+- Round 2 closing edits are limited to mechanical slips and recorded in revisions/round-2-log.md.
 - Direct original screenplay follows adaptation-map-v1.md and scene-weave-v1.md.
 - No intentional voice-over or inner-thought narration is used.
 - Rules needed for the final observation are planted before the final visit.
-- Strict syntax and runtime checks will be rerun on this version.
+- Strict syntax and runtime checks passed on v3; final checks will run on v4.
 */
```

### Final clean-file verification

The clean-view command produced `deliverables/the-unanswered-rain.fountain` without the internal verification footer.

`screenplay_tool.py check deliverables/the-unanswered-rain.fountain --strict --json` returned `ok: true`, with zero errors, zero warnings, zero inner-thought findings, and zero long action findings. Stats report 12 scenes, 1,368 action words, 339 dialogue words, a 0.199 dialogue ratio, and **10.5 estimated pages/minutes**.

The new cuff and cup passages received the full Round 2 clean-room reading before these closing edits. Only local phrasing and metadata changed afterward, so no additional structural clean-room pass was needed.

## 5. Unmet Goals and Trade-offs

No original goal is unmet. The film remains an original quiet rural animated short with actual time travel, an eternal conscious trap, a humane conflict over the value of mystery, and existential horror at 10.5 estimated minutes.

"Crosses into view" gives up a precise frame-edge description but matches the rest of the script and requires no special camera setup. The final cut before impact still withholds no character choice or pressed answer; it withholds only the sensory comfort of a completed drop.

## 6. Stale Artifacts Resolved

No planning artifact changed. `STATE.md` points to `artifacts/screenplay-v4.fountain` and `deliverables/the-unanswered-rain.fountain`, with `Stale Artifacts: None`. All four named scene protections held exactly.

## 7. Workshop Rules Flagged

None. No finding requires a change outside this project. The edit engine and clean-view process both ran as documented.

## Verification Notes

- **Every finding answered**: Yes, both mechanical findings have accepted verdicts and exact locations; all structural suggestions were rejected as outside the closing scope.
- **Exact-edit mechanical verification**: Yes, dry-run and application checks, exact counts, scene and line protections, unified diff, and final strict Fountain results are recorded.
- **No moving the goalposts**: The final clean script was checked against the verbatim request. No unmet aim or hidden trade-off is claimed.
- **Voice and preservation**: Not a supplied-draft revision. Original sound scenes and the new cup action were protected with exact checks.
- **Convergence and new-prose honesty**: This is the closing Round 2 of 3. New Round 1 action received a full Round 2 clean reading. No structural prose was added afterward; only local phrasing and metadata changed.
- **Final workflow gates**: All required checks ran after package synchronization. The only package-format issue found was corrected without changing story content.

## Delivery Suite Results

- `workflow_tool.py status the-unanswered-rain --json`: `ok: true`; no errors or warnings; `Stale Artifacts: None`.
- `workflow_tool.py check-jargon projects/the-unanswered-rain --json`: `ok: true`; zero violations.
- `workflow_tool.py validate-deliverable the-unanswered-rain --json`: `ok: true`; all eight checks true—cold-resume state, rounds and lenses, request and notes, proposal structure, proposal distinctness, contrastive decisions, mode-specific rules, and clean language.
- `screenplay_tool.py check projects/the-unanswered-rain/deliverables/the-unanswered-rain.fountain --strict --json`: `ok: true`; zero errors, zero warnings, zero inner-thought findings, and zero long action findings.
- `screenplay_tool.py stats projects/the-unanswered-rain/deliverables/the-unanswered-rain.fountain --json`: 12 scenes, 1,368 action words, 339 dialogue words, and 10.5 estimated pages/minutes.
- `workflow_tool.py check-repo --root . --json`: `ok: true`; frozen theories intact, size ceiling met, no forbidden binaries or legacy clutter, no stage outputs, valid Markdown links, and single-agent entrypoints intact.

One validation pass initially reported that the first two proposal demonstrations were hidden inside code fences. The fences were removed without changing their content. The next `validate-deliverable` and `check-jargon` runs both returned `ok: true`. This was a documentation-format repair, not an additional screenplay revision round.
