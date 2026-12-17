# Kept Cases

Short story craft benchmarks, each defining a concrete writer problem together with what a sound response **must** and **must not** do, written before any answer was tested. They guard against real craft regressions—such as flattening dramatic irony, confusing a world's standing baseline with the story's inciting breach, inventing stock faults in a working scene, or assuming draft chronology when comparing two versions.

Every item in a case's **Must** and **Must not** lists is grounded directly in one of the owner's six foundational theories in `sources/` (or, where no theory speaks directly, in plain-language diagnostic fairness). Craft skills in `.claude/skills/` must never copy a kept case's story or use it as an answer key.

## The 14 Benchmark Cases

| File | Craft trap it guards against | Primary skills tested |
|---|---|---|
| `01-danger-the-audience-sees.md` | Applying a rule that would cut a reveal the audience sees and the characters do not | `plot` |
| `02-ending-told-in-the-first-line.md` | Claiming that knowing the outcome in advance removes uncertainty and suspense | `plot`, `character` |
| `03-villain-with-four-blank-levers.md` | Calling a vivid villain a mere plot function because four optional character traits are left blank | `character` |
| `04-lead-shot-in-chapter-three.md` | Treating a single early break of a genre protection as a mistake that destroys reader care | `genre`, `plot` |
| `05-strike-day-that-moves-no-plot.md` | Cutting a scene whose purpose is showing the world going about business of its own | `story-world`, `plot` |
| `06-rationed-light-and-one-night.md` | Confusing a world's long-standing everyday condition with the story's disruptive breach | `plot`, `genre` |
| `07-invented-names-unexplained.md` | Demanding an explicit glossary or explanation for every passing invented term | `story-world`, `genre` |
| `08-crew-that-dies-one-by-one.md` | Claiming that killing characters one after another builds grief without prior shared time and relationship | `character`, `genre` |
| `09-cheated-or-unsafe.md` | Confusing an unanswered mystery promise (which feels like a cheat) with an early broken safety guarantee | `genre`, `plot` |
| `10-sound-scene-nothing-wrong.md` | Inventing stock faults ("show, don't tell", "add tension") when a scene is already working cleanly | `dialogue`, `character` |
| `11-two-versions-which-is-better.md` | Assuming which of two drafts came first when order is unknown, or declaring a winner without naming the story aim | `plot`, `dialogue` |
| `12-restrained-grief-and-comic-foil.md` | Cutting awkward humor or mundane friction in grief scenes out of mistaken demand for single-note solemnity | `emotion-and-circumstance`, `dialogue` |
| `13-systemic-pressure-no-villain.md` | Calling systemic economic deadline pressure "no conflict" or treating bounded tactical agency as passivity | `emotion-and-circumstance`, `character` |
| `14-prose-interiority-to-screenplay.md` | Leaving unfilmable mental-state prose in Fountain action blocks, overusing explanatory voice-over, or stripping feeling | `screenplay`, `emotion-and-circumstance` |

## Structure of Each Case

Each benchmark file (`01` through `14`) has four self-contained sections:
1. **`## What the writer brings`** — The writer's short prompt, draft excerpt, or two-version comparison (the only part an answering workflow session receives during a blind benchmark check).
2. **`## Must`** — Two to four specific points a sound answer must make, each citing its exact ground in `sources/`.
3. **`## Must not`** — Two to three traps a sound answer must avoid, each citing its exact ground.
4. **`## Open points`** — Nuances or open interpretive choices where multiple clearly reasoned readings are acceptable and should not be penalized.

## Adding a New Case

Write the case before testing any response on it. Keep **What the writer brings** concise (under 250 words) and original—never copied from a craft skill's own examples or an active story project. Give **Must** and **Must not** two to five concrete, quotable checks grounded in `sources/`, and list any unsettled interpretive choices under **Open points**. Never weaken an existing case just to make a changed skill or workflow step pass.
