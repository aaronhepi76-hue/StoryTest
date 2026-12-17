# Customizing Your Standing Preferences

Your lasting story and workflow preferences live in [writer.md](writer.md). **Every item already has a concrete, non-blocking default**, so the single-agent workflow starts immediately in `unaided` mode without pausing to interview you first.

Edit [writer.md](writer.md) whenever you want to change your standing defaults across future projects, or override any individual preference for one project inside its `projects/<slug>/request.md` file.

**What belongs here versus elsewhere.** Standing preferences about how you like stories built and how the assistant delivers work belong in [writer.md](writer.md). Narrative principles and craft rules live in the frozen owner theories ([../sources/README.md](../sources/README.md)), the stage playbooks (`../stages/`), the craft skills (`../.claude/skills/`), and the plain-language standard ([../stages/plain-language-guide.md](../stages/plain-language-guide.md)).

## Preferences You Can Customize

### About Your Stories

1. **Medium.** What formats you usually write—short stories, novels, feature screenplays, television episodes, stage plays, or interactive fiction—and which format should be assumed if a prompt leaves it open.
2. **Length.** Typical word count, episode length, runtime, or chapter scope for each medium (keeping individual repository text files strictly under `100,000` bytes).
3. **Genres.** Genres you gravitate toward and any you want to avoid by default (see [../.claude/skills/genre/SKILL.md](../.claude/skills/genre/SKILL.md)). By default, runs avoid dystopia unless requested.
4. **Voice, tone, and ideas on the page.** How you want prose to feel, what always rings false to you, and how directly or subtly themes should appear. By default, narrative theories stay off the page and show through concrete story choices.
5. **Audience.** Who you are writing for—whether broad accessibility or a specific readership matters most.
6. **Standing craft rules.** Any personal do's and don'ts every project should honor (for instance, sacred elements, pacing boundaries, or tonal commitments).
7. **Existing writer material.** Where your notes, outlines, or earlier drafts live when you want a run to read them, and whether any of those files may be committed to git.

### About How the Work Runs

8. **Run mode (unaided default, interactive opt-in).** By default, the assistant runs **unaided** from request to verified proposals and deliverables (see [../WORKFLOW.md](../WORKFLOW.md)). Switch to **`interactive`** if you prefer to pause after specific stages to read and steer before continuing.
9. **Iteration depth and clean-room critique.** How many sequential self-critique and revision rounds the assistant runs before delivery, and which reading angles to emphasize. The default is `max_rounds: 3` (at least 2 completed rounds, capped at 3 with the **Final-Round Stopping Rule** so the closing pass fixes only newly introduced contradictions or mechanical slips). Before each critique pass, the assistant strips internal drafting notes and reads the clean copy through four sequential lenses—*Goal Check*, *Cold First-Time Reader*, *Craft & Counterfactual*, and *Plain-Language & Contrastive-Why*. Note here if you want extra emphasis on an optional lens (such as dialogue rhythm, world consistency, or suspense pacing).
10. **Multiple orthogonal proposals.** How many genuinely distinct proposals to build in `PROPOSALS.md` across mapped structural axes. The default is at least **3 distinct proposals** (across all five operating modes, including draft revisions and story-to-screenplay adaptations), compared side by side against a baseline with a recommended direction or hybrid, explicit reasons why the alternatives were not picked as primary, and honest trade-offs.
11. **Plain everyday English.** Every proposal, decision record, open-question log, critique summary, and executive summary is written in clear everyday English following [../stages/plain-language-guide.md](../stages/plain-language-guide.md)—avoiding internal workshop labels and software shorthand, tracing concrete cause and effect (*on the page -> in the reader's mind -> downstream payoff*), and stating why one choice beats the alternatives and what you give up. Note here if you prefer shorter or more detailed explanations in your summaries.
12. **Workspace storage and git commits.** Every project lives cleanly inside `projects/<slug>/` with non-overwriting versions (`v1`, `v2`, `v3`) and clean reader copies in `deliverables/`. State whether you want story files left local (the default) or committed on request.
13. **Asking first (non-blocking recovery boundary).** Any additional situations where you want the assistant to stop and check in before acting. By default, minor missing details become logged reversible assumptions, major forks become multiple proposals, and the assistant pauses only when required source drafts are missing or an action is irreversible.
14. **Spoiler-free mode (opt-in).** By default this is off (`false`). Turn it on (`true`) globally—or request it for any individual story—when you have not read the draft yet and want `SUMMARY.md` and progress reports to omit plot details, twists, and quoted lines while still tracking structural progress and verification checks.
