# Working Brief — The Winter Cableway (Screenplay Adaptation)

- **Project**: `example-story-to-screenplay`
- **Mode**: `story-to-screenplay` (`unaided`)
- **Medium**: `screenplay` (Fountain format)
- **Seeded From**: `example-new-story` (`artifacts/source-story-v1.md`)
- **Length Target**: Short film screenplay (~7–8 formatted script pages, 6 continuous visual scenes)

## Voice and Preservation Record

Measured directly from `artifacts/source-story-v1.md` via `PYTHONDONTWRITEBYTECODE=1 python3 -B stages/09-revision/scripts/apply_exact_edits.py --count projects/example-story-to-screenplay/artifacts/source-story-v1.md`:

- **Measured Source Counts**: `892` words, `21` paragraphs, `42.5` mean words per paragraph, `4` paragraphs of `>= 60` words, `26` straight quotes, `2` italic runs.
- **Core Spine to Preserve**:
  1. Chief wire-rope inspector Maren Solberg's unbleached cotton strip snags **five snapped outer wires** inside one gloved handspan at **Meter 410**—one break shy of automatic condemnation—seconds before Dr. Anja Lind calls over the ridge VHF radio for **two blue cartons of insulin**.
  2. Inside the alcove ledger and counterweight pit, Maren uncovers retired mentor Henrik Dal's spotless **October 14** blue-black ink zero contradicted by **three centimeters** of concrete counterweight stretch and a penciled municipal closure warning (*One quiet season left.*).
  3. Apprentice Tomasz Kowalski silently watches which standard Maren keeps with his calipers and stub of yellow wax crayon.
  4. Maren loads empty **Cabin Two** with gravel bags beside the insulated cooler, creeps the carriage over Tower One and the Meter 900 crosswind from the manual console, snaps the **red lockout padlock** at **07:34**, and inscribes the true condemnation count across from Henrik's tidy zero.
- **Must-Keep Anchors & Sacred Lines**:
  - Opening concrete atmosphere of winter cable grease, pine tar, wet iron, and windblown valley snow.
  - `"Hold drive," Maren said.` -> `HOLD DRIVE.` / spoken short line.
  - `"After," ... "we stop pretending the book is clean."`
- **Hard Adaptation Boundaries**:
  - Zero explanatory voice-over narrator (`(V.O.)`).
  - Zero unfilmable inner-thought prose inside action blocks (every emotional beat—especially Maren's twelve-winter bond with Henrik—must play through objects, camera framing, sound design, posture, and physical consequence).
  - Compact visual action paragraphs (1–4 screen lines per beat; strict adherence verified via `screenplay_tool.py check --strict`).

## Verify

- Source counts match `apply_exact_edits.py --count` output verbatim (`892` words, `21` paragraphs).
- Preserves all factual anchors, character names, measurements, and moral dilemma from `example-new-story`.
- Enforces clean Fountain externalization with zero explanatory voice-over.
