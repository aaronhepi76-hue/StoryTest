# Story Projects Portfolio

Every story developed or revised in this repository lives inside its own isolated subfolder under `projects/`. Keeping each story in a dedicated workspace lets one writer and one assistant pause, resume from a cold start, compare distinct creative directions in plain English, and produce clean reader-ready manuscripts without mixing notes across stories.

To start a fresh workspace or check an existing one, use [`scripts/workflow_tool.py`](../scripts/workflow_tool.py) (for example, `init`, `status`, `clean-view`, `check-jargon`, and `validate-deliverable`). For the full step-by-step guide, see [`WORKFLOW.md`](../WORKFLOW.md) and the everyday vocabulary reference in [`stages/plain-language-guide.md`](../stages/plain-language-guide.md).

## Worked Reference Runs (Unaided Single-Agent Examples)

These four complete projects show how the workflow operates from start to finish without human intervention in the middle of a pass. Each completes two full critique-and-revision rounds across all four reading lenses, compares three genuinely distinct structural options side by side, explains every choice in everyday cause-and-effect language, and delivers a clean reader-ready manuscript with all working tags stripped out.

| Project Folder | Workflow Mode | What It Demonstrates | Start Here |
| --- | --- | --- | --- |
| [`example-new-story`](example-new-story/) | `new-story` | Building an original short story (*The Winter Cableway*) from an open-ended seed: real domain research on winter aerial tramways, locked creative axes, three contrasting plot proposals with a side-by-side comparison table, full planning artifacts, two clean-room critique rounds, exact line-level revisions, and a clean reader deliverable. | [Executive Summary](example-new-story/SUMMARY.md) · [Proposals](example-new-story/PROPOSALS.md) · [Final Story](example-new-story/deliverables/draft-v2.md) |
| [`example-draft-revision`](example-draft-revision/) | `revise-draft` | Revising a supplied original short story (*The Upright in Room 4B*) while guarding the author's voice: untouched baseline prose, measured voice and paragraph preservation record, three distinct revision paths, sound-scene protection on the opening, verified exact edits that keep sacred lines intact, and a clean reader deliverable. | [Executive Summary](example-draft-revision/SUMMARY.md) · [Proposals](example-draft-revision/PROPOSALS.md) · [Revised Story](example-draft-revision/deliverables/draft-v2.md) |
| [`example-story-to-screenplay`](example-story-to-screenplay/) | `story-to-screenplay` | Adapting [`example-new-story`](example-new-story/) cleanly into an actors-and-camera Fountain screenplay (`--from-project example-new-story`): visual/sound externalization of prose interiority, three orthogonal adaptation proposals, a Stage 10 adaptation map, exact surgical edits locking four sound scenes in `.fountain`, and a strict-checked Fountain deliverable. | [Executive Summary](example-story-to-screenplay/SUMMARY.md) · [Proposals](example-story-to-screenplay/PROPOSALS.md) · [Final Screenplay](example-story-to-screenplay/deliverables/screenplay-v2.fountain) |
| [`the-unanswered-rain`](the-unanswered-rain/) | `new-story` (screenplay) | Building an original ten-minute rural animated horror screenplay (*The Unanswered Rain*) directly from an open-ended prompt: domain grounding in mountain rain and handwork, three distinct story proposals, full planning sheets, a Stage 10 visual adaptation map, two clean-room four-lens critique and exact-edit revision rounds, and a strict-checked Fountain deliverable. | [Executive Summary](the-unanswered-rain/SUMMARY.md) · [Proposals](the-unanswered-rain/PROPOSALS.md) · [Final Screenplay](the-unanswered-rain/deliverables/the-unanswered-rain.fountain) |

## Archived Historical Project (Spoiler-Free)

| Project Folder | Workflow Mode | Preservation & Unread Status | Start Here |
| --- | --- | --- | --- |
| [`unseen-orchard`](unseen-orchard/) | `revise-draft` (archived) | **Spoiler-free unread archive.** This twelve-chapter manuscript was preserved so the author can experience the finished text as an unspoiled surprise. No story events, character actions, or quoted manuscript lines appear in this index or in its state record. Open the three final reading parts in order before inspecting any archived working notes. | [Spoiler-Free Reading Guide](unseen-orchard/README.md) · [Archive State](unseen-orchard/STATE.md) |

## Workspace Layout at a Glance

Inside each active project created by `scripts/workflow_tool.py`:

- `request.md` — the exact original request, pinned unchanged so later passes never quietly shift the goal.
- `STATE.md` — current stage, round counter, active file versions, and readiness checklist for cold resumption.
- `NOTES.md` — working assumptions, real-world subject research, locked creative axes, and the round-by-round four-lens critique ledger.
- `PROPOSALS.md` — three contrasting directions compared side by side, with clear reasons why the recommended path wins and when to pick an alternative instead.
- `DECISIONS.md` — cause-and-effect records of major creative choices, rejected alternatives, and accepted trade-offs.
- `OPEN_QUESTIONS.md` — reversible defaults chosen to keep moving plus optional steering choices for the next pass.
- `SUMMARY.md` — plain-English overview of what was built and what to decide next.
- `artifacts/`, `critiques/`, `revisions/`, and `deliverables/` — versioned working drafts, clean-room reading copies and reviews, exact edit orders and receipts, and clean manuscripts ready to read.
