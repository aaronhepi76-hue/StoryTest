# Screenplay & Story-to-Screenplay Adaptation Worksheet

Use this worksheet inside `Stage 10` (`artifacts/adaptation-map-v1.md` + `artifacts/screenplay-v1.fountain`) to bridge prose craft and playable cinema/television cleanly without losing open world depth or emotional nuance.

---

## 1. Adaptation Map Template (`artifacts/adaptation-map-vN.md`)

When adapting from `artifacts/source-story-v1.md` (or a finished Stage `09` prose story), complete all four tables before drafting sluglines:

### A. Interiority & Commentary Audit
| Prose Beat / Paragraph Ref | Inner Thought, Memory, or Narrator Comment | Underlying Stake / Appraisal | Screen Translation (Physical Action, Prop, Reaction, Sound, or Cut) |
|---|---|---|---|
| `<scene or line>` | `<what only the narrator states>` | `<what shifts in value/dignity/threat>` | `<visible behaviour / offscreen sound / deliberate V.O. counterpoint>` |

### B. Implied World Open-Gap Decisions
| Open Prose Gap / Mystery / Departure | Choice (`Specify` / `Trim` / `Hold Offscreen`) | Exact Visual or Acoustic Execution | Risk & Cost Accepted |
|---|---|---|---|
| `<world element>` | `<Hold Offscreen>` | `<e.g., wet footprints and unanswered radio tone>` | `<viewer sees less detail; dread stays active>` |

### C. Time Compression & Sequence Spine
| Prose Sequence / Summary Span | Screen Sequence / Container | Time-Bridge Tool (`Real time`, `Montage`, `J-cut`, `Match cut`) | Estimated Pages |
|---|---|---|---|
| `<prose span>` | `Seq 1: <title>` | `<bridge>` | `<e.g., 2.5p>` |

### D. Mood Cues & Restraint Transfer
- **Steady emotional current:** `<what enduring emotional tone carries the whole piece>`
- **Contrasting emotional ripples:** `<1–2 brief opposite moments keeping the nervous system open>`
- **Recurring sensory cues & props:** `<sound, light, object carrying memory cleanly>`
- **Restraint anchor beats:** `<moments where composure inside a task replaces weeping/explaining>`

---

## 2. Screenplay Scene Card Template (Both Adaptation and Original Screenplays)

Before typing Fountain lines, verify every scene in one compact line:
- **Slugline:** `INT./EXT. SPECIFIC PLACE - DAY/NIGHT`
- **Late Entry -> Early Exit:** Enter at `<middle of active task>`, cut at `<exact turn before polite exit>`
- **Silent Test:** If all spoken lines were muted, what physical shift still proves who changed or what risked breaking?
- **Visual/Sonic Contrast:** `<what onscreen action collides with offscreen sound or prop>`

---

## 3. Pre-Critique Screenplay Checklist

1. Strip `[[notes]]`, `/* boneyard */`, `[from: ...]`, and `## Verify` cleanly before reading as a cold audience (`workflow_tool.py clean-view` or `screenplay_tool.py clean-view`).
2. Confirm `scripts/screenplay_tool.py check --strict` exits `0` with zero leaked cognition verbs or oversized action paragraphs.
3. Confirm `scripts/workflow_tool.py check-jargon` reports zero violations on the deliverable `.fountain` file.
4. Check Courier page/minute budget (`scripts/screenplay_tool.py stats`) matches `brief-v1.md` target length and every `.fountain` file is `< 100,000` bytes.
