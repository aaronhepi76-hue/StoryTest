# Diagnosing a Screenplay

Use this table in Stage 08 critique or craft diagnosis when screenplay pages look cleanly formatted on the surface yet play flat, slow, prose-bound, or shallow in the mind's eye. Always name the exact scene heading and line before prescribing a cut (`references/fountain-and-page-craft.md`).

---

## 1. Symptom-to-Diagnosis Matrix

| Symptom on the page | Likely visual/adaptation cause | Rival check (tell two causes apart) | First surgical move |
|---|---|---|---|
| **Reads like a condensed novel / prose synopsis** | Action blocks narrate inner motives, past years, or abstract qualities | Test deleting every sentence naming a thought/feeling: does the visual beat vanish? -> missing physical action; stays clear? -> extra narrator fat | Convert cognition into object contact, hesitation, or physical subtext (`references/prose-to-screen-adaptation.md`, section 1) |
| **Actor cannot play the action line** | Verbs describe private judgement ("he secretly resents", "she realizes", "feels relief") | Run `scripts/screenplay_tool.py` (`check --strict`) and underline mental verbs | Replace private clause with visible hand/eye/posture choice + timing |
| **Wall-of-text "action bricks" slow every page** | Multi-beat sequences crammed into 8–14-line unbroken paragraphs | Count lines per action block via `scripts/screenplay_tool.py` | Split into `1–3`-line visual beats matching attention shifts (`references/fountain-and-page-craft.md`, section 2) |
| **"Radio play" talking heads in rooms** | Characters tell each other news or feelings in motionless chair-bound exchanges | Mute all dialogue lines on the page: can a viewer tell who holds power or what shifts? | Put hands in a real physical task; cut lines the image already delivers (the `dialogue` skill, `.claude/skills/dialogue/references/prose-stage-screen.md`) |
| **Adaptation feels smaller or flatter than the prose original** | Open world gaps were over-explained visually, OR systemic pressure got simplified into a cartoon boss | Check the adaptation map gap table against the source prose story | Restore one mystery to offscreen space/sound (`references/prose-to-screen-adaptation.md`, section 2) |
| **Emotional turns feel sudden or melodramatic** | Characters break down aloud too soon OR emotional climate changed without mood priming | Check 2 scenes prior: were small mood cues planted, or did everyone sob out loud? | Dial back speech into ordinary physical restraint (the `emotion-and-circumstance` skill, `.claude/skills/emotion-and-circumstance/references/mood-and-maintenance.md`, section 3) |
| **Runtime bloated above target page budget** | Scenes enter too early, exit too late, or dramatize literal transition travel | Mark exact line where scene question opens and resolves via `scripts/screenplay_tool.py` | Trim polite intros/outros; fuse travel using J-cuts or montage (`references/sequences-and-visual-scenes.md`, section 2) |

---

## 2. Two-Alternative Screenplay Stress-Test

Never recommend adding Voice-Over or extra explanatory dialogue without testing one silent visual alternative beside it:
1. Build a **pure silent version** of the questionable beat (action + prop + offscreen sound, zero dialogue).
2. Build a **lean subtext or counterpoint version** (at most 2–3 spoken lines doing opposite work from the action).
3. Compare what each strengthens and what each sacrifices in pacing, implied world depth, and clarity before committing in the decisions log and editing via `stages/09-revision/scripts/apply_exact_edits.py`.
