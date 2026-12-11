# Scene Weave Worksheet

*Sources: John Truby, The Anatomy of Story (the ordered scene list and multi-stranded drama, covered in the plot craft guide) and The Anatomy of Genres (serial drama and recurring moral decisions); the Gap theory ([gap-theory-of-narrative.md](../../../sources/gap-theory-of-narrative.md), principles 4 and 5, Part 2 on mystery and wonder, writer's question 2) and the Anticipation theory ([anticipation-theory.md](../../../sources/anticipation-theory.md), principle 7 on rising-and-releasing tension) as the narrative frame; plus serial-television planning practice that tracks episode scenes and season arcs together.*

**What is already in the craft guides, and not repeated here.** The scene list columns and how to reorder, merge, cut, and add scenes, plus weaving strands, crosscutting, and ensemble strands live in [.claude/skills/plot/references/scenes.md](../../../.claude/skills/plot/references/scenes.md). The tension chart and its common faults live in [.claude/skills/plot/references/suspense-and-fear.md](../../../.claude/skills/plot/references/suspense-and-fear.md). This worksheet adds the step-by-step order of work (Section 1), the season-above-episode layer for a series (Section 2), and the exact output layout inside `projects/<slug>/artifacts/` (Section 3).

Contents: 1 Order of work. 2 A series: the season and the episode. 3 What the output holds.

## 1. Order of work

1. **From plot jobs to scenes.** Take Stage 04's jobs table and reveal list (`projects/<slug>/artifacts/plot-vN.md`). Turn each event into one or more scenes, summing up each scene in a single plain line naming the concrete thing that happens.
2. **Fill the scene-list columns** ([scenes.md](../../../.claude/skills/plot/references/scenes.md)): strand, plot job served, story question opened or closed, who knows what (reader ahead, learning alongside the character, or kept waiting), and tension level.
3. **Work the list** ([scenes.md](../../../.claude/skills/plot/references/scenes.md)): tighten weak turns, reorder reveals so surprises land fairly, and merge redundant beats. Keep concise scenes whose genuine job is showing the world going about business of its own (Implied World) when they earn their place in the story's attention budget, and keep dramatic-irony scenes where the reader sees danger the characters do not yet see.
4. **Weave the strands** ([scenes.md](../../../.claude/skills/plot/references/scenes.md)): state what each crosscut accomplishes (contrast, tightening time, or echo) and read each strand straight through on its own to make sure no thread stalls or vanishes.
5. **Chart the tension column** and check for rhythm faults ([suspense-and-fear.md](../../../.claude/skills/plot/references/suspense-and-fear.md))—straight climb with no breath, full collapse to zero before the end, or mechanical equal spacing.
6. **Check opening and closing scenes** ([scenes.md](../../../.claude/skills/plot/references/scenes.md)) so the opening hooks cleanly and the ending reframes what came before.
7. **For a series,** add the season-and-episode layer (Section 2 below).

## 2. A series: the season and the episode

A series season tells a story at two scales at once—each individual episode and the full season—so the plan tracks both together:

- **Each strand in an episode carries its own core jobs:** follow the multi-strand guidance in [scenes.md](../../../.claude/skills/plot/references/scenes.md) so subplots turn rather than idle.
- **The season completes the seven core plot jobs across its episodes.** Place the season's hero, desire, opponent, plan, battle, self-revelation, and new equilibrium episode by episode in a season jobs table matching Stage 04's layout, with an added column naming the episode.
- **Every open question belongs to one scale, and its emphasis matches.** In the Gap theory's plain terms, a *mystery* is a promise to answer and a *wonder* is a promise to leave open—and narrative emphasis decides which one the reader expects. A question the story lingers on, investigates, and keeps bringing back is a mystery; one mentioned in passing and never pressed is a wonder ([gap-theory-of-narrative.md](../../../sources/gap-theory-of-narrative.md)). For every open question, state whether this episode closes it, this season closes it, a named later season will close it, or it stays a wonder. A question the plan actively presses cannot be filed away as a wonder: as the Gap theory notes with *Lost*, pressing questions and leaving them unanswered reads to audiences as a broken promise.
- **Moral decisions across the season.** Many long-running serial dramas sustain momentum for years by building a world that repeatedly forces characters into hard moral choices (a practical pattern observed across durable series rather than a universal law). Where the story's central question is a moral one, place the steps of Stage 02's moral line across episodes—one or two per episode—so the season argues its question through action rather than speeches. Where the series is not built around a moral argument, note that plainly.
- **Rising-and-releasing tension across episodes.** Tension climbs in steps with partial releases ([anticipation-theory.md](../../../sources/anticipation-theory.md)); across a season, resolving an episode's immediate threat must not drain the season's larger threat to zero, or the next episode has to start cold.

## 3. What the output holds

Save the scene weave as `projects/<slug>/artifacts/scene-weave-vN.md` (never overwriting an earlier version):

1. **The scene list,** formatted as a clear table with the columns from [scenes.md](../../../.claude/skills/plot/references/scenes.md) (strand, job served, story question changed, who knows what, and tension level).
2. **The strands,** noting what each crosscut achieves and confirming each strand reads cleanly on its own.
3. **The tension chart,** naming any pacing faults found and how they were fixed (or why an intentional exception works for the reader).
4. **For a series:** a season episode table (episode, active strands, season job served, questions opened, and where each closes), followed by one scene list per episode. If the combined file would approach `100,000` bytes ([stages/how-stages-work.md](../../how-stages-work.md)), split per episode with the part suffix **after** `-vN` (`scene-weave-vN-ep01.md`, `scene-weave-vN-ep02.md`, etc.) so `scripts/workflow_tool.py status` tracks staleness automatically.
5. **Working verification footer:** keep optional internal source-trace comments and the trailing `## Verify` block inside `projects/<slug>/artifacts/`, and strip them via `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py clean-view` before Stage 08 critique or human-facing delivery ([stages/plain-language-guide.md](../../plain-language-guide.md#4-stripping-internal-drafting-markers-before-delivery)).
