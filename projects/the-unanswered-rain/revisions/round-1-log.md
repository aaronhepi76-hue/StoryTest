# Round 1 Revision Log — The Unanswered Rain

## 1. From and To

- **Source**: `projects/the-unanswered-rain/artifacts/screenplay-v2.fountain`
- **Target**: `projects/the-unanswered-rain/artifacts/screenplay-v3.fountain`
- **Edit order**: `projects/the-unanswered-rain/revisions/round-1-edits.json`
- **Critique answered**: `projects/the-unanswered-rain/critiques/round-1.md`

The source version remains untouched. The target was created by `apply_exact_edits.py`, not rewritten from memory.

## 2. Clashes Settled First

There were no opposing critique findings. The main choice was between preserving the eye rule through another explicit request and varying the second visit. The first eye test is protected, while the second becomes a cup attempt because the rule is already clear and the new action adds a shared-history consequence.

The sound house scene, safe first return, rescue, first-aid exchange, final observation, Mio's final departure, and cut before impact were explicitly protected. No structural overhaul was authorized.

## 3. Findings Table

| ID | Lens and Finding | Verdict | What Changed and Where |
| --- | --- | --- | --- |
| R1-2 | Cold Reader: the opening eye responses have no visible new stimulus. | Accepted | A blue-mended cuff now enters at the frame's edge. Daichi and the older prisoners orient toward that movement in the opening scene. |
| R1-3 / R1-4 | Cold Reader: the second visit repeats the first eye-signal test. | Accepted | Daichi's cup is planted in Mio's basket in the planning scene. In the second visit, she offers it and his fixed fingers pass over the rim without taking it. |
| R1-5 | Cold Reader: "never settling on command" refers to a command not given in that scene. | Accepted | The next-day action now says only that their eyes follow Mio as she steps closer to Ren. |
| R1-6 | Cold Reader: the seventy-year-old cup placement needs a clear side of the boundary. | Accepted | Mio now steps onto the dry side at forty and sets the cups on the moss there. |
| R1-1 | Version metadata should match the new artifact. | Accepted as mechanical bookkeeping | Title-page draft line now identifies v3. |
| Protected passages | Several scenes were already sound and had no important fault. | Accepted; no change | House and final-visit scene sections were checked byte-identical; six key lines or actions were checked verbatim. |

## 4. Exact-Edit Receipt and Diff

### Preview and application

An initial dry run stopped without writing because two multi-line sacred-line selectors did not match the tool's story-line format. Those selectors were split into individual exact lines. The revised order then passed its dry run before application. No failed check was counted as a pass.

Application returned `STATUS: WRITTEN` and `screenplay-v3.fountain (11028 bytes)`.

### Applied edits and checks

- R1-1: one match at line 5.
- R1-2: one match at line 23.
- R1-3: one match at line 262.
- R1-4: one match at line 277.
- R1-5: one match at line 443.
- R1-6: one match at line 472.
- Forbidden Fountain notes: zero matches.
- Forbidden internal source markers: zero matches.
- Forbidden title-card speaker text: zero matches.
- All eight sacred lines: present verbatim.
- `INT./EXT. MIO'S HOUSE - LATE AFTERNOON`: identical to source.
- `EXT. CEDAR HOLLOW - FINAL VISIT - DUSK`: identical to source.

Story-only counts: source 1,778 words and 196 paragraphs; target 1,799 words and 196 paragraphs. No paragraph reaches 60 words, no straight double quotes appear, and no paragraph count changed. The separate `--count` check confirmed 1,799 words, 196 paragraphs, mean 9.2 words, zero long paragraphs, zero straight quotes, and zero italic runs.

### Unified diff

```diff
--- screenplay-v2.fountain
+++ screenplay-v3.fountain
@@ -3,5 +3,5 @@
 Author: StoryTest Screenplay Workshop
 Format: Fountain Screenplay
-Draft: v2 (mechanical title-card correction)
+Draft: v3 (Round 1 surgical revision)
 
 EXT. CEDAR HOLLOW - LATE AFTERNOON
@@ -21,9 +21,9 @@
 Mio, don't--
 
-His body repeats the movement exactly. His eyes take a different direction.
+A blue-mended cuff enters at the edge of frame. Daichi's body repeats the movement exactly. His eyes follow the cuff.
 
 Beyond him, people in garments from other times repeat smaller tasks. A woman winds cloth around one wrist. A man lifts a broken tool toward a stump.
 
-Their eyes turn toward the path too.
+Their eyes turn toward the same small movement.
 
 The title appears: THE UNANSWERED RAIN.
@@ -260,5 +260,5 @@
 While the light holds.
 
-Mio folds a dry garment into her visiting basket. She puts the mended cuff on top.
+Mio folds a dry garment into her visiting basket. She puts the mended cuff and Daichi's chipped cup on top.
 
 EXT. CEDAR HOLLOW - SECOND VISIT - DUSK
@@ -275,10 +275,10 @@
 Mio, don't--
 
-Mio kneels beside him.
-
-MIO
-Daichi. Look at me twice.
-
-His eyes follow a drop sliding down her sleeve. They do not return to her face on request.
+Mio takes Daichi's chipped cup from her basket and holds it beneath his rising hand.
+
+MIO
+It still pours straight.
+
+His fingers pass over the rim without closing. The cup stays in Mio's hand.
 
 Mio sits down beyond the rope.
@@ -441,5 +441,5 @@
 Their bodies repeat.
 
-Mio stops between them. Their eyes follow her movement, never settling on command.
+Mio stops between them. Their eyes follow her as she steps closer to Ren.
 
 MIO
@@ -470,9 +470,9 @@
 The same half-step. The same reaching step.
 
-At seventy, Mio's hands are knotted at the joints. She sets the cups down carefully. One has a new hairline beside its old chip.
-
-Mio looks from Daichi to Ren. Then she feeds her own cord through her palm and leaves at forty.
-
-The cups remain on dry moss.
+At seventy, Mio's hands are knotted at the joints. One cup has a new hairline beside its old chip.
+
+Mio looks from Daichi to Ren. Then she steps onto the dry side at forty and sets the cups down on the moss.
+
+The cups remain where she leaves them.
 
 Seasons pass over them. Rain spots the clay. Moss reaches the rims. New rope replaces the rope Mio tied, then greys and frays.
```

### Post-edit Fountain verification

`screenplay_tool.py check artifacts/screenplay-v3.fountain --strict --json` returned `ok: true`, zero errors, zero warnings, zero inner-thought findings, and zero long action findings. Stats report 12 scenes, 1,372 action words, 339 dialogue words, a 0.198 dialogue ratio, and 10.5 estimated pages/minutes.

The small new action passages affect physical blocking, so `critiques/clean-round-2.fountain` was generated for a full new-prose clean-room pass rather than relying only on the diff.

## 5. Unmet Goals and Trade-offs

No original goal is unmet after this round. The film remains an original quiet rural anime short with actual time travel, an eternal conscious trap, a humane question about investigation, and existential horror at 10.5 estimated minutes.

The accepted trade-off is that the second visit gives less dialogue emphasis to the eye rule. The first request, the moving-hand response, and the final reset observation still carry that rule. In exchange, Daichi now fails to take a familiar cup, adding a new physical fact and a personal consequence without extending runtime.

## 6. Stale Artifacts Resolved

All findings were local to the screenplay. No upstream planning artifact was changed and no downstream file was marked stale. `STATE.md` now points to `artifacts/screenplay-v3.fountain` and lists `Stale Artifacts: None`.

## 7. Workshop Rules Flagged

None. No defect in the workshop's rules or scripts caused the three story findings. The dry-run selector mismatch was handled by correcting the edit order, not by altering any workshop file.

## Verification Notes

- **Every finding answered**: Yes, each is logged above as accepted with its exact location; no finding was silently dropped.
- **Exact-edit mechanical verification**: Yes, the dry run, application receipt, check results, story counts, and unified diff are recorded. The new target passed strict Fountain validation with zero errors and zero warnings.
- **No moving the goalposts**: The revised work was checked against the verbatim request; no unmet aim or hidden trade-off is claimed.
- **Voice and preservation**: Not a supplied-draft revision. Original sound passages were protected by exact-line and scene checks instead.
- **Convergence and new-prose honesty**: This is Round 1 of 3. The new blue-cuff and cup actions receive a full Round 2 clean-room reading, not a claimed pass from the edit receipt alone.
- **CLI gates at this stage**: `status` and `check-jargon` passed before the edit. Final `validate-deliverable` and all closing gates remain pending Round 2 and are not claimed here.
