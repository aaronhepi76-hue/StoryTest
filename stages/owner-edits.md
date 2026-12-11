# Your Edits to Stage Outputs

This ledger records changes you make after a stage or finished package is handed over, so recurring adjustments can be traced back to the stage playbook or craft guide that keeps needing them. See [how-stages-work.md](how-stages-work.md) for how edit patterns trigger playbook improvements via [error-correction/SKILL.md](../.claude/skills/error-correction/SKILL.md).

The assistant logs rows automatically with `PYTHONDONTWRITEBYTECODE=1 python3 -B scripts/workflow_tool.py diff-edits <slug>` (comparing saved baseline snapshots in `projects/<slug>/handed-over/` or `.baseline` folders against your edited files); you never need to fill rows in by hand. Existing rows are never deleted—only the **Status** column is updated when a pattern is resolved.

- **Kind:** Plain summary of the change (for example, `"trimmed (-42w)"`, `"made her less articulate"`, or `"moved a reveal later"`), worded consistently so recurring patterns stand out.
- **Marker:** Nearest internal stage or step trace note if present on a working draft, or `none` when comparing clean human-facing deliverables whose internal notes were stripped by `clean-view`.
- **Status:** *one-off* (a personal taste choice for this story only), *watching* (possible recurring pattern), *proposed* (a playbook update was proposed—note where), *changed* (updated—note the commit or error-correction update), or *declined* (you prefer to keep adjusting this by hand).

| Date | Project | Stage | File | Kind | Marker | Status |
|---|---|---|---|---|---|---|
