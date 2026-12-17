# Sources

This folder holds the owner's theories, frozen, and the register of every outside work the workshop draws on. The craft skills in `.claude/skills/` are built from these sources. The sources never change to suit a skill.

## Two kinds of source, kept two ways

| Kind | Example | Kept how |
|---|---|---|
| **The owner's own theory** | `bond-theory.md` | Stored here word for word, under a heading and a note saying where it came from. Frozen: never edited. A revised version is added as a new file with a revision number. |
| **Someone else's copyrighted work** | Egri, *The Art of Dramatic Writing* | Registered in the table below, **never stored**. Its ideas go into the craft skills in the workshop's own words. A local copy may sit in `sources/raw/` while it is being read; git ignores that folder, so it is never committed. |

To add a source of any kind, use the `add-source` skill (`.claude/skills/add-source/SKILL.md`).

## The owner's theories

The original four theories were supplied on 23 September 2026; two foundational companion theories (`affective-resonance-theory.md` and `circumstance-and-agency-theory.md`) were approved and frozen on 16 December 2026 to cover the full spectrum of human emotion, temporal emotional maintenance, and diverse circumstances. Each builds on the ones before without modifying the original four.

| File | Central claim, in one line | Builds on | Primary source of |
|---|---|---|---|
| `implied-world-theory.md` | A fictional world is never on the page; the audience infers it from what is shown. | nothing | `story-world`, `screenplay` |
| `gap-theory-of-narrative.md` | A narrative is a stack of five gaps that open and close over time. | Implied World | `plot`, `screenplay` |
| `anticipation-theory.md` | Suspense and fear come from what the audience expects might happen. | Implied World, Gap | `plot` (suspense module) |
| `bond-theory.md` | Audiences care about a character because of the relationship the story builds, not the character's traits. | Anticipation | `character` |
| `affective-resonance-theory.md` | Across grief, joy, humour, longing, shame, anger, awe, and mixed states, audiences feel what an earned bond appraises and the character holds under restraint inside a prepared mood. | Anticipation, Bond | `emotion-and-circumstance`, `screenplay` |
| `circumstance-and-agency-theory.md` | Stories span agonistic duels, impersonal systems, chronic conditions, domestic rituals, collective ensembles, and non-adversarial shifts, where agency lives in every costly choice open inside the world. | Implied World, Gap, Bond, Affective Resonance | `emotion-and-circumstance`, `plot`, `character` |

The `dialogue` and `genre` skills have no single dedicated theory file of their own yet; they are built on what the frozen theories already say about talk and about genre, and say so at the top. The `screenplay` skill builds on the Implied World, Gap, Affective Resonance, and Circumstance and Agency medium corollaries together with `dialogue` and `plot`.


## Registered works (not stored)

"Overlap check" is the result of `.claude/skills/add-source/scripts/overlap_check.py`, which lists every run of 8 or more words in a row that the workshop's files share with the book. The rule is zero runs, apart from names, titles and the author's own short term names.

| Work | Edition read | Supplied | Feeds | Overlap check |
|---|---|---|---|---|
| Lajos Egri, *The Art of Dramatic Writing: Its Basis in the Creative Interpretation of Human Motives* | Touchstone ebook of the 1960 revised edition (© 1942, 1946, 1960) | 23 Sep 2026, with the Bond theory, "for more detail on developing characters in general" | `character`; also `plot` (premise, conflict), `dialogue` and `story-world` | 0 runs of 8+ words across all skills, 23 Sep 2026; rerun on the whole repository, 0, 24 Sep 2026 |
| John Truby, *The Anatomy of Story: 22 Steps to Becoming a Master Storyteller* | ebook, 2011 (first published 2007) | 23 Sep 2026, with the request to finish the job | `plot`, `character`, `story-world`, `dialogue`; also `genre`; and the stages' references | 0 runs of 8+ words apart from one film title (*Once Upon a Time in the West*), 23 Sep 2026; rerun on the whole repository, 0, 24 Sep 2026; rerun on the whole repository with the stages (`CONTEXT.md`, `stages/`, `_config/`), 0, 26 Sep 2026 |
| John Truby, *The Anatomy of Genres: How Story Forms Explain the Way the World Works* | Picador ebook, 2022 (ISBN 9780374722814) | 23 Sep 2026, with the request to finish the job | `genre`; and the stages' references | 0 runs of 8+ words apart from one film title (*Once Upon a Time in the West*), 23 Sep 2026; rerun on the whole repository, 0, 24 Sep 2026; rerun on the whole repository with the stages (`CONTEXT.md`, `stages/`, `_config/`), 0, 26 Sep 2026 |
| Robert McKee, *Dialogue: The Art of Verbal Action for Page, Stage, and Screen* | Grand Central ebook, 2016 (ISBN 9781455591923) | 23 Sep 2026, with the request to finish the job | `dialogue`; also `plot` and `character`; and the stages' references | 0 runs of 8+ words across all skills, 23 Sep 2026; rerun on the whole repository, 0, 24 Sep 2026; rerun on the whole repository with the stages (`CONTEXT.md`, `stages/`, `_config/`), 0, 26 Sep 2026 |
| Jake Van Clief, David McDermott, *Interpretable Context Methodology* (subtitle: *Folder Structure as Agent Architecture*), a research paper | arXiv 2603.16021, version 2, 18 March 2026, as a plain-text copy supplied by the owner | 26 Sep 2026: "Set one more agent to branch and update the repo so that it functions more like this paper. And fill it with details from this book." | the layout of the workshop for making a story, stage by stage (`CONTEXT.md`, `stages/`, `_config/`), not a craft skill | 0 runs of 8+ words across the whole repository, 26 Sep 2026 |
| Julian Jaynes, *The Origin of Consciousness in the Breakdown of the Bicameral Mind* | none read: no copy supplied. The ideas used are those widely summarised (Jaynes 1976), from the workshop's own knowledge, checked against public summaries on 1 October 2026 | 1 Oct 2026: "Just one more addition. Pull from Julian Jaynes book The origin of consciousness in the breakdown of the bicameral mind." | the story run *The Unseen Orchard* only (`projects/unseen-orchard/world-v3.md`, section 10); no skill | NOT RUN: no copy of the book in `sources/raw/`. Nothing is quoted; the run's files use only the book's title, the author's name and the term "bicameral" |

The paper says the method it describes is open source under the MIT licence. That covers the authors' published method files, and not clearly the paper's own text, so the paper is treated like the books: registered, read from `sources/raw/`, and used only in the workshop's own words.

## Other titles the copying check allows

A title named in the skills that is not a registered work, but that the books also name, so the copying check would otherwise report it. Each line: the title, what it is, and where the workshop names it. The allowed list (`.claude/skills/add-source/scripts/overlap-allowed.txt`) may hold only the authors and titles in the table above and the titles here.

- *Once Upon a Time in the West* (a film, 1968): named in the genre skill's Western profile, and in Truby's two books.

Beyond the script, each skill was read against the books by a second reader for close paraphrase (a passage following the author's sentence order, or a list in the author's order). Those passages were rewritten before each skill was committed.

Where a book disagrees with an owner theory, the skill follows the theory and records the book's view as a rival, with the change that would tell the two apart. The book never quietly corrects the theory.

## Revisions

An owner theory is never edited in place. A revision is added as a new file (for example `bond-theory-revision-1.md`) with a note saying what changed. Then every skill that restates the changed claim is checked and brought into line in the same piece of work.
