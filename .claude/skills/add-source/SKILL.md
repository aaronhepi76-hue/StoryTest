---
name: add-source
description: Takes a new source into the story workshop the right way - the owner's own theory stored word for word and frozen, a revision added beside the old version, or someone else's book or article registered and turned into the workshop's own words without ever being stored. Use this whenever the owner supplies a theory, a revised theory, a book, an ebook, an article, notes from a course or any other material "for the skills", "to build on", "for more detail", or asks to add, register, replace or update a source, even if they never say the word "source". Also use it before quoting or distilling any copyrighted text into this repository. Not for critiquing or writing a story; the craft skills do that.
---

# Add a source

The workshop's craft skills are only as trustworthy as their sources, and the owner must always be able to tell which words are theirs, which ideas came from which book, and that nothing copyrighted sits in the repository. This skill is the one way in.

## The idea in one example

The owner sends the Bond theory with Egri's *The Art of Dramatic Writing* attached "for more detail on developing characters".

- The Bond theory is the owner's own writing. It goes into `sources/bond-theory.md` exactly as sent, under a heading and a short note on where it came from. From then on it is frozen.
- Egri's book is someone else's and is under copyright. It is registered in `sources/README.md`, read from a local copy in `sources/raw/` that git never sees, and its useful ideas are written into the `character` skill in the workshop's own words. A script then proves no run of 8 words or more was copied.

## Where to look, and when

| You are... | Open | To get |
|---|---|---|
| taking in any source | nothing else: this file | the whole procedure |
| turning an ebook into text to read | `scripts/book_to_text.py` | one plain-text file from an .epub, .azw3 or .mobi |
| checking that nothing was copied | `scripts/overlap_check.py` | every run of 8+ words a file shares with the book |
| checking every skill's map after wiring in | `scripts/check_maps.py` | every module missing from a map, every path or section pointer that lands nowhere, every description over the length limit |
| checking repository integrity and frozen theories | `scripts/workflow_tool.py` (`check-repo`) and `.claude/skills/error-correction/scripts/check_frozen_files.py` | broken links, file sizes, frozen-theory fingerprints, skill maps |
| writing a rule or a rival from a book | `.claude/skills/error-correction/references/writing-rules-and-rivals.md` | the rule card and the rival form |
| deciding which skill a source feeds | `sources/README.md`, then the skill's own map | the register, and each skill's "Where to look" table |

```mermaid
flowchart TD
  S["A source arrives"] --> K{"Whose words are they?"}
  K -->|the owner's, new| O["Store word for word in sources/, frozen"]
  K -->|the owner's, a new version| R["Add a revision file; bring every skill that restates the change into line"]
  K -->|someone else's| C["Register in sources/README.md; local copy in sources/raw/"]
  C --> T["book_to_text.py, then read in chunks"]
  T --> D["Write the ideas into the craft skills, own words"]
  D --> V["overlap_check.py: zero runs of 8+ words"]
  O --> W["Wire into the skill it feeds; update its map"]
  R --> W
  V --> W
  D -.->|each rule and rival| RC["rule card and rival form"]
  W --> CM["Verify: check-repo, check_frozen_files.py, check_maps.py, overlap_check.py"]
  CM --> M["One clean commit per source, with verification notes"]
```

**Keeping the map true.** When a script or step is added, add a row to the table and a node to the graph in the same edit.

## The stance

- **The owner's theories come first.** A book adds detail, method and examples. Where it disagrees with an owner theory, the skill follows the theory and records the book's view as a rival, naming a change to a story that would tell the two apart. A book never quietly corrects the theory.
- **Frozen means frozen.** A stored source is never edited, not even to fix a typo. The skills derived from it may be improved at any time; the source may not.
- **Own words means own words.** Not a paraphrase sentence by sentence, which keeps the author's structure and is still copying. Read a section, close it, and write what it lets a writer *do*, in the shape the skill needs.
- **Register before you distil.** An idea whose book is not in the register has no traceable source, and the owner cannot check it.
- **Plain words.** Explain any term the first time, then keep that one word for that one thing.

## The procedure

**Step 1 - Decide whose words they are.**
- *The owner's own writing*, new: go to Step 2.
- *A new version of an owner theory*: go to Step 3.
- *Someone else's work* (a book, article, transcript, course notes, a web page): go to Step 4. Treat it as copyrighted unless the owner says otherwise and gives the reason.
If unsure whose words they are, ask. Do not guess.

**Step 2 - Store an owner theory.**
1. File name: `sources/<plain-name>.md`, in lower case with hyphens, named after the theory (`bond-theory.md`).
2. First line: `# <The theory's name>`.
3. Then one italic note saying: who supplied it and when; what it builds on, if the owner said; that it is a frozen source reproduced as supplied; exactly what was added (the heading and this note) and what, if anything, was left out and why (a closing offer such as "want me to test it on a film?" is not part of the theory and is left out, and the note says so); and that craft skills derive from it and do not change it, and a revised version is added as a new revision, not edited in place.
4. A line `---`, then the text exactly as supplied. Keep its headings, tables and emphasis.
5. Compare what you stored with what was supplied, before anything else happens to it. This is the only moment a slip in copying can be caught: the upload is gone after the session. There are two routes, and the log entry says which was used.
   - **Supplied as a file:** the stored text below the note must match the file line for line (`diff <(tail -n +<first line of the text> sources/<plain-name>.md) <supplied file>`). Show the owner the result in one line ("only the heading and note were added; these lines were left out: ...").
   - **Pasted into a message** (as all four theories so far were): there is no file to compare with, and comparing your stored copy with your own reading of the message checks nothing. Show the owner the stored text's first and last lines and anything left out, and ask them to confirm it is complete. Say in the log that a pasted theory cannot be checked by machine, only by the owner.
6. Fingerprint it: `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/skills/error-correction/scripts/check_frozen_files.py --add sources/<plain-name>.md`. (A fingerprint is a short code worked out from the file's exact contents; change one character and the code changes.) From now on the pre-edit protection script (`.claude/hooks/protect_frozen_files.py`) blocks direct edits to it, and running `scripts/workflow_tool.py` (`check-repo`) or `.claude/skills/error-correction/scripts/check_frozen_files.py` verifies its exact byte-for-byte fingerprint. Double-check the added line in `.claude/skills/error-correction/frozen-files.txt` before committing.
7. Add a row to "The owner's theories" in `sources/README.md`.
8. Go to Step 5.

**Step 3 - Add a revision of an owner theory.**
1. Never edit the old file. Add `sources/<plain-name>-revision-<n>.md`, stored, compared and fingerprinted as in Step 2, with the note also saying which file it revises.
2. Every passage in the workshop that rests on a claim the revision changes loses its licence (it may not be relied on) until it is rechecked. Search across `.claude/skills/` and `stages/` by the principle's name, number, and key terms—not just the theory's title—and follow `.claude/skills/error-correction/SKILL.md` and `.claude/skills/error-correction/references/owner-terms.md` to recheck every matching passage.
3. Recheck each and bring it into line, and point any source reference at the new file. Verify every updated passage and quotation with `scripts/workflow_tool.py` (`check-repo`), `.claude/skills/error-correction/scripts/check_owner_quotes.py`, and `scripts/check_maps.py`, and note any open discrepancy clearly for the owner.
4. Update the register. Go to Step 5.

**Step 4 - Take in someone else's work.**
1. **Register it** in "Registered works" in `sources/README.md`: author, full title, the edition actually read, an identifier if there is one, when and why it was supplied (in the owner's words where possible), and which skills it will feed. Overlap check: *pending*. If the title or the author's name will be named in the skills and the copying check would report it (a title of 8 words or more, or one the book repeats), add it to `.claude/skills/add-source/scripts/overlap-allowed.txt` after adding the register row in `sources/README.md`. The allowlist may hold only whole author names and whole titles listed in `sources/README.md`; verify it with `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/skills/add-source/scripts/overlap_check.py --check-allowed-list sources/README.md`.
2. **Make a local copy to read.** Put the file in `sources/raw/`. For an ebook: `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/skills/add-source/scripts/book_to_text.py <book> sources/raw/<author-short-title>.txt`. Run `git status` and confirm nothing under `sources/raw/` is listed.
3. **Read it in chunks** of roughly 10,000 to 20,000 words, split at chapter breaks. For each chunk write working notes, in your own words, in a scratch folder outside the repository: each idea, the author's reason for it (or "stated without backing" or "drawn from examples"), how a writer would use it, and how it stands to each owner theory (agrees, extends, conflicts, no link). Notes are working material and are not committed.
4. **Write the ideas into the skills** they serve, from the notes, not from the book. Put book material in reference modules named for what they help with (for example the character skill's `references/building-a-cast.md`), not for the book. Start each module with a line naming its sources. Keep what does work for the skill; a skill is not a summary of the book, and it should never be able to stand in for reading it. Put every rule through the rule card and every disagreement with an owner theory through the rival form (`.claude/skills/error-correction/references/writing-rules-and-rivals.md`): what the rule rests on (the owner theory; the book, noting whether the author drew it from past stories, reasoned it from how the effect works, or stated it without backing; or the workshop's own reading, labelled plainly); what a writer would do differently without it; which of its numbers and examples are loose; and whether the owner theory's own cases survive it.
5. **Check for copying.** Run `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/skills/add-source/scripts/overlap_check.py sources/raw/<file>.txt .` from the repository folder (it reads every file with a text ending, `.md`, `.txt`, `.py` and the others it lists). Every span it reports must be rewritten, except the author's own short term names (four words or fewer), titles of works, and names of people and characters. Run it again until the only spans left are those. Then read the modules against the book by eye for close paraphrase, which the script cannot see: a passage that follows the author's sentence order, or a list in the author's order and wording. Do this as a separate cold clean-room pass—step back from drafting, read the new module side by side against the source chapters specifically hunting for close sentence-order or list-order paraphrase, and rewrite any passage that mirrors the author's structure. When the first craft skills were built, most first drafts that the script passed at zero still had such passages, and a cold second pass found them.
6. **Record the result** in the register: "0 runs of 8+ words (titles and term names only), <date>".

**Step 5 - Wire it in.**
1. In each skill it feeds, add a row to the "Where to look, and when" table and a node to the graph for any new module.
2. Say in the skill how the new material stands to the owner theory it serves: fills in, extends, or rival.
3. Run all four single-agent verification checks until every one exits `0`: `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py check-repo`, `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/skills/error-correction/scripts/check_frozen_files.py`, `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/skills/add-source/scripts/check_maps.py`, and `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/skills/add-source/scripts/overlap_check.py --check-allowed-list sources/README.md` (plus `PYTHONDONTWRITEBYTECODE=1 python3 -B .claude/skills/add-source/scripts/overlap_check.py sources/raw/<file>.txt .` for any copyrighted work). Put right every reported problem until all checks pass cleanly.
4. Run a cold clean-room check of your own changes against the frozen owner theories in `sources/` (and walk any changed procedure on a concrete test case plus the relevant benchmarks in `kept-cases/`), then record which commands ran and what changed in plain English in your verification note or commit message.
5. Commit one source per commit. The message says in one line what the source claims and which skill it feeds, and, for a copyrighted work, that it is registered and distilled, not stored.

## Traps

- **Editing a frozen source.** Even a typo fix. Add a revision or leave it.
- **Committing the book.** Anything under `sources/raw/`, a long quotation, the author's example scenes or dialogue, or a chapter-by-chapter summary. Check `git status` before every commit.
- **Paraphrasing line by line.** The script passes it; it is still copying. Write from notes, in the skill's shape.
- **Letting the book win.** A craft book's rules are mostly drawn from past stories. Mark them so, and keep the owner's theory as the frame.
- **Distilling without registering.** The idea then has no source anyone can check.
- **A module nobody can reach.** A reference file with no row in its skill's map is dead. Add the row or remove the file.
- **Leaving out what was left out.** If you drop anything from an owner text, the note must say what and why.
