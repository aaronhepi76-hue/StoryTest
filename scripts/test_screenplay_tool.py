#!/usr/bin/env python3
"""Unit tests for scripts/screenplay_tool.py and story-to-screenplay workflow_tool features."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = REPO_ROOT / "templates"

if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import screenplay_tool  # noqa: E402
import workflow_tool  # noqa: E402


def _w(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def _r(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _run_screenplay_cli(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = screenplay_tool.main(list(argv))
    except SystemExit as exc:
        rc = int(exc.code) if isinstance(exc.code, int) else 1
    return rc, out.getvalue(), err.getvalue()


def _run_workflow_cli(*argv: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = workflow_tool.main(list(argv))
    except SystemExit as exc:
        rc = int(exc.code) if isinstance(exc.code, int) else 1
    return rc, out.getvalue(), err.getvalue()


SAMPLE_VALID_FOUNTAIN = """Title: Salt and Brass
Credit: Written by
Author: Workshop Author

/* Boneyard beat that should not count:
Mara realizes that everything was a mistake.
*/

INT. LIGHTHOUSE WORKSHOP - NIGHT

Rain ticks against the curved glass. [[Mood cue: steady water pulse.]]

MARA (40s) sets two grease-stained ledger pages beside a cold stove. [from: 10 step 2]

MARA
(quietly)
Keep the door unlatched.

TOMAS (O.S.) ^
Only if the gale drops!

.FLASHBACK - EXT. BREAKWATER - DAY

A gull drops a cracked mussel shell onto flat basalt.

TOMAS (V.O.)
Nobody told the harbourmaster.

CUT TO:

## Verify

- Playable visuals: checked.
"""


class TestScreenplayTool(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_valid_fountain_check_stats_and_clean_view(self) -> None:
        sp = _w(self.tmp / "valid.fountain", SAMPLE_VALID_FOUNTAIN)
        rc, out, err = _run_screenplay_cli("check", str(sp), "--strict", "--json")
        self.assertEqual(rc, 0, msg=err + out)
        payload = json.loads(out)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["errors"], [])
        self.assertEqual(payload["unfilmables"], [])
        st = payload["stats"]
        self.assertEqual(st["scene_count"], 2)
        self.assertEqual(st["dialogue_blocks"], 3)
        self.assertGreater(st["estimated_pages"], 0.0)
        self.assertEqual(st["speakers"]["MARA"], 1)
        self.assertEqual(st["speakers"]["TOMAS"], 2)

        clean_out = self.tmp / "clean.fountain"
        rc_cv, _, err_cv = _run_screenplay_cli("clean-view", str(sp), "--output", str(clean_out))
        self.assertEqual(rc_cv, 0, msg=err_cv)
        ct = _r(clean_out)
        self.assertNotIn("Boneyard beat", ct)
        self.assertNotIn("[[Mood cue", ct)
        self.assertNotIn("[from:", ct)
        self.assertNotIn("## Verify", ct)
        self.assertIn("INT. LIGHTHOUSE WORKSHOP - NIGHT", ct)

        rc_st, st_out, _ = _run_screenplay_cli("stats", str(sp), "--json")
        self.assertEqual(rc_st, 0)
        self.assertEqual(json.loads(st_out)["scene_count"], 2)

    def test_unfilmable_leaks_and_structural_errors_rejected(self) -> None:
        bad = (
            "EXT. PIER - DAY\n\n"
            "Mara realizes that the boat never arrived.\n\n"
            "Tomas feels a deep wave of grief as the fog lifts.\n\n"
            "For the past twenty years, she had been avoiding this dock.\n\n"
            "MARA\n\n"
            "(whispering to no one)\n"
            "Gulls wheel overhead.\n"
        )
        sp = _w(self.tmp / "bad.fountain", bad)
        rc, out, _ = _run_screenplay_cli("check", str(sp), "--json")
        self.assertEqual(rc, 1)
        data = json.loads(out)
        self.assertFalse(data["ok"])
        self.assertEqual(len(data["unfilmables"]), 3)
        joined = "\n".join(data["errors"])
        self.assertIn("no spoken dialogue", joined)
        self.assertIn("Orphaned parenthetical", joined)

        no_slug = _w(self.tmp / "noslug.fountain", "Just a paragraph with no scene heading.\n")
        rc2, out2, _ = _run_screenplay_cli("check", str(no_slug), "--json")
        self.assertEqual(rc2, 1)
        self.assertIn("No valid Fountain scene headings", json.loads(out2)["errors"][0])

    def test_action_brick_warning_vs_strict_failure(self) -> None:
        lines_7 = " ".join(["She coils the wet hemp rope carefully along the deck plank."] * 10)
        lines_12 = " ".join(["She sorts every rusted lantern part across the table in steady silence."] * 14)
        p7 = _w(self.tmp / "warn7.fountain", f"INT. DECK - DAY\n\n{lines_7}\n")
        p12 = _w(self.tmp / "fail12.fountain", f"INT. DECK - DAY\n\n{lines_12}\n")

        rc_w, out_w, _ = _run_screenplay_cli("check", str(p7), "--json")
        self.assertEqual(rc_w, 0)
        self.assertGreaterEqual(len(json.loads(out_w)["long_action_blocks"]), 1)

        rc_s0, _, _ = _run_screenplay_cli("check", str(p12), "--json")
        self.assertEqual(rc_s0, 0)
        rc_s1, out_s1, _ = _run_screenplay_cli("check", str(p12), "--strict", "--json")
        self.assertEqual(rc_s1, 1)
        self.assertFalse(json.loads(out_s1)["ok"])


class TestWorkflowStoryToScreenplay(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)
        self.projects_dir = self.tmp / "projects"
        self.projects_dir.mkdir(parents=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _seed_prose_project(self, slug: str = "prose-origin") -> Path:
        rc, _, err = _run_workflow_cli(
            "init",
            slug,
            "--mode",
            "new-story",
            "--projects-dir",
            str(self.projects_dir),
            "--templates-dir",
            str(TEMPLATES_DIR),
            "--request",
            "Write a quiet harbor repair story.",
        )
        self.assertEqual(rc, 0, msg=err)
        pdir = self.projects_dir / slug
        _w(pdir / "artifacts" / "premise-v1.md", "# Premise\nTwo sisters repair a tidal lock.\n")
        _w(pdir / "artifacts" / "cast-v1.md", "# Cast\nMara and Tomas.\n")
        _w(pdir / "artifacts" / "world-v1.md", "# World\nSalt marshes and zinc sheds.\n")
        _w(pdir / "artifacts" / "plot-v1.md", "# Plot\nArrival, silence, shared repair.\n")
        _w(pdir / "artifacts" / "scene-weave-v1.md", "# Weave\n1. Shed\n2. Breakwater\n")
        _w(pdir / "deliverables" / "README.md", "# Deliverables index\n")
        _w(
            pdir / "deliverables" / "draft-v2.md",
            "# Harbor Lock\n\n*Clean header note. [from: 01]*\n\nMara wipes the brass gauge with an oily rag. [from: 07]\n\n## Verify\n\n- Agree.\n",
        )
        return pdir

    def test_from_project_imports_cleanly_and_preserves_source(self) -> None:
        src_dir = self._seed_prose_project("prose-origin")
        before = {
            p.relative_to(src_dir).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(src_dir.rglob("*")) if p.is_file()
        }

        rc, out, err = _run_workflow_cli(
            "init",
            "screen-adapt",
            "--mode",
            "story-to-screenplay",
            "--from-project",
            "prose-origin",
            "--projects-dir",
            str(self.projects_dir),
            "--templates-dir",
            str(TEMPLATES_DIR),
        )
        self.assertEqual(rc, 0, msg=err + out)

        after = {
            p.relative_to(src_dir).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(src_dir.rglob("*")) if p.is_file()
        }
        self.assertEqual(before, after)

        dst_dir = self.projects_dir / "screen-adapt"
        src_story = _r(dst_dir / "artifacts" / "source-story-v1.md")
        self.assertIn("Mara wipes the brass gauge", src_story)
        self.assertNotIn("[from:", src_story)
        self.assertNotIn("## Verify", src_story)
        for copied in ("premise-v1.md", "cast-v1.md", "world-v1.md", "plot-v1.md", "scene-weave-v1.md"):
            self.assertTrue((dst_dir / "artifacts" / copied).is_file(), msg=f"Missing {copied}")
        self.assertIn("prose-origin", _r(dst_dir / "NOTES.md"))
        self.assertIn("artifacts/source-story-v1.md", _r(dst_dir / "STATE.md"))

        rc_st, st_out, _ = _run_workflow_cli("status", "screen-adapt", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(rc_st, 0, msg=st_out)
        self.assertEqual(json.loads(st_out)["mode"], "story-to-screenplay")

    def test_from_project_error_guards(self) -> None:
        self._seed_prose_project("prose-origin")
        # Wrong mode with --from-project
        rc_m, _, _ = _run_workflow_cli(
            "init", "bad-mode", "--mode", "new-story", "--from-project", "prose-origin",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        self.assertEqual(rc_m, 1)
        self.assertFalse((self.projects_dir / "bad-mode").exists())

        # Missing source project
        rc_n, _, _ = _run_workflow_cli(
            "init", "bad-src", "--mode", "story-to-screenplay", "--from-project", "missing-slug",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        self.assertEqual(rc_n, 1)
        self.assertFalse((self.projects_dir / "bad-src").exists())

        # Source project without prose draft (even with deliverables/README.md)
        _run_workflow_cli(
            "init", "empty-src", "--mode", "new-story", "--request", "Empty.",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        _w(self.projects_dir / "empty-src" / "deliverables" / "README.md", "# Index only\n")
        rc_e, _, _ = _run_workflow_cli(
            "init", "bad-empty", "--mode", "story-to-screenplay", "--from-project", "empty-src",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        self.assertEqual(rc_e, 1)
        self.assertFalse((self.projects_dir / "bad-empty").exists())

    def test_clean_view_and_jargon_on_fountain(self) -> None:
        ft = _w(
            self.tmp / "check.fountain",
            "INT. DOCK - DAY\n\n[[Internal rhythm note]]\n/* Cut line */\nShe carries an unfilmable secret inside a sthayibhava beat.\n",
        )
        cleaned = workflow_tool.clean_view_text(_r(ft))
        self.assertNotIn("Internal rhythm note", cleaned)
        self.assertNotIn("Cut line", cleaned)
        self.assertIn("INT. DOCK - DAY", cleaned)

        rc_j, j_out, _ = _run_workflow_cli("check-jargon", str(ft), "--json")
        self.assertEqual(rc_j, 1)
        terms = {v["term"].lower() for v in json.loads(j_out)["violations"]}
        self.assertIn("unfilmable", terms)
        self.assertIn("sthayibhava", terms)

    def test_validate_deliverable_story_to_screenplay_checks(self) -> None:
        self._seed_prose_project("prose-origin")
        _run_workflow_cli(
            "init", "adapt-check", "--mode", "story-to-screenplay", "--from-project", "prose-origin",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR), "--spoiler-free",
        )
        pdir = self.projects_dir / "adapt-check"
        _w(pdir / "artifacts" / "brief-v1.md", "# Brief\nAdapt prose-origin into a 5-minute Fountain script.\n")
        _w(pdir / "artifacts" / "adaptation-map-v1.md", "# Adaptation Map\nTurn inner gauge checks into brass oil wipe.\n")
        _w(
            pdir / "artifacts" / "screenplay-v1.fountain",
            "INT. LOCKHOUSE - NIGHT\n\nMARA (40s) oils a rusted tide valve.\n\nMARA\nHold the lantern lower.\n",
        )
        _w(
            pdir / "artifacts" / "screenplay-v2.fountain",
            "INT. LOCKHOUSE - NIGHT\n\nMARA (40s) wipes sea salt from a brass barometer with calm precision.\n\nMARA\nHold the lantern lower.\n",
        )
        _w(pdir / "deliverables" / "screenplay-v2.fountain", _r(pdir / "artifacts" / "screenplay-v2.fountain"))

        _w(
            pdir / "STATE.md",
            "# State: adapt-check\n\n- **Project**: `adapt-check`\n- **Workflow Mode**: story-to-screenplay\n- **Run Mode**: unaided\n"
            "- **Spoiler Free**: true\n- **Chronology Known**: false\n- **Current Stage**: 09-revision\n- **Iteration Round**: 2 / 3\n"
            "- **Next Action**: Deliver final Fountain script.\n\n"
            "## Active Artifacts\n\n| Role | File | Upstream Versions Read | Status |\n|---|---|---|---|\n"
            "| Screenplay | `artifacts/screenplay-v2.fountain` | `adaptation-map-v1.md` | current |\n\n"
            "## Stale Artifacts\n\n- (none)\n\n## Readiness & Gate Checklist\n\n- Ready for handover.\n",
        )
        _w(
            pdir / "NOTES.md",
            "# Working Notes\n\n"
            "## Pinned Request & Hard Constraints\n\n- Adapt prose-origin into playable Fountain pages.\n\n"
            "## Working Assumptions\n\n- Assume quiet visual restraint throughout.\n\n"
            "## Design-Space Axes\n\n- Interiority Strategy | Structure | Sound Gaps\n\n"
            "## Iteration & Critique Ledger\n\n"
            "### Round 1\n- Goal Check: Checked against brief.\n- Cold Reader: Felt opening hesitation.\n- Craft / Counterfactual: Swapped dialogue for oil wipe.\n- Plain-Language / Why-Not: Explained in plain words.\n\n"
            "### Round 2\n- Goal Check: Aligned with short runtime.\n- Cold Reader: Clean entrance and mood cues.\n- Craft / Counterfactual: Confirmed zero unfilmables.\n- Plain-Language / Why-Not: Verified final balance.\n",
        )
        _w(
            pdir / "PROPOSALS.md",
            "# Proposals\n\n## Overview\nThree adaptation designs share the same lockhouse foundation while testing distinct openings, cuts, and sound cues.\n\n"
            "## Proposal 1: Silent Workshop Cut\n\n"
            "**Design-Space Coordinates:** Interiority=Physical; Structure=Single Location; Sound=Minimalist\n"
            "**Core Idea:** Open inside the tidal lockhouse during routine maintenance before mentioning the storm.\n"
            "**Step-by-Step:** Establish brass gauges first, let Tomas knock from offscreen rain, then end on the open hatch.\n"
            "**Concrete Sample:** Mara tests the seal with cold water rather than speaking her fear aloud.\n"
            "**Why This Choice Works:** Sustained physical routine earns emotional release without exposition.\n"
            "**Why Choose This Over Alternatives:** Stronger atmospheric focus than Proposal 2 or Proposal 3.\n"
            "**What You Give Up:** Loses wide harbor geography shown in Proposal 3.\n\n"
            "## Proposal 2: Counterpoint Narration\n\n"
            "**Design-Space Coordinates:** Interiority=Voice-Over; Structure=Dual Timeline; Sound=Memory Score\n"
            "**Core Idea:** Pair archival radio dispatches against silent repair scenes across two winters.\n"
            "**Step-by-Step:** Intercut summer blueprint study with night storm inspection using recurring gauge shots.\n"
            "**Concrete Sample:** Voice-over claims the mechanism held while screen shows hairline cracks.\n"
            "**Why This Choice Works:** Irony between memory and rusted metal sharpens appraisal.\n"
            "**Why Choose This Over Alternatives:** Surfaces deeper backstory faster than Proposal 1.\n"
            "**What You Give Up:** Trades immediate real-time tension for flashback jumps.\n\n"
            "## Proposal 3: Harbor Ensemble Cross-Cut\n\n"
            "**Design-Space Coordinates:** Interiority=Ensemble Action; Structure=Multi-Location; Sound=Harbor Ambient\n"
            "**Core Idea:** Cross-cut the lockhouse with the lighthouse keeper and pier watchman before dawn.\n"
            "**Step-by-Step:** Track one radio warning across three stations converging on the breakwater gate.\n"
            "**Concrete Sample:** Foghorns answer across the bay as three switches throw together.\n"
            "**Why This Choice Works:** Widens shared community stakes across the coastline.\n"
            "**Why Choose This Over Alternatives:** Larger collective scale than Proposal 1 or Proposal 2.\n"
            "**What You Give Up:** Splits intimate focus on Mara and Tomas.\n\n"
            "## Side-by-Side Comparison\n\n| Criterion | Proposal 1 | Proposal 2 | Proposal 3 |\n|---|---|---|---|\n"
            "| Focus | Single room | Dual timeline | Coastline ensemble |\n| Visual Playability | Pure action | Memory counterpoint | Intercut tasks |\n"
            "| Soundscape | Water and iron | Radio logs | Distant foghorns |\n| Runtime Fit | Tight 5 pages | 7 pages | 9 pages |\n\n"
            "## Recommendation\n\n**Recommended Choice:** Proposal 1 wins because immediate present-tense tactile craft fits a short screenplay cleanly.\n"
            "**Why Not Proposal 2:** Proposal 2 was rejected because voice-over dilutes the silent lockhouse tension.\n"
            "**Why Not Proposal 3:** Proposal 3 was not selected because harbor cross-cuts split the intimacy needed for a short piece.\n"
            "**When to Pick an Alternative:** Choose Proposal 2 if backstory contrast becomes essential, or Proposal 3 for a multi-station feature.\n\n"
            "## Easy Knobs\n\n- Adjust opening wind level or closing fade timing in two lines.\n",
        )
        _w(
            pdir / "DECISIONS.md",
            "# Decisions\n\n## Decision 1: Physical Action Over Narration\n\n"
            "**Chosen Path:** Proposal 1 physical gauge inspection.\n**Reader Effect:** Viewers watch hands under pressure rather than hearing explanations.\n"
            "**Alternatives Rejected:** Proposal 2 counterpoint narration.\n**Trade-Off Accepted:** Explicit family history remains offscreen.\n\n"
            "## Decision 2: Single Location Night Storm\n\n"
            "**Chosen Path:** Keep camera inside the lockhouse before dawn.\n**Reader Effect:** Tight space intensifies every drip and hinge creak.\n"
            "**Alternatives Rejected:** Proposal 3 harbor cross-cutting.\n**Trade-Off Accepted:** Harbor town stays audible only by distant horn.\n",
        )
        _w(pdir / "SUMMARY.md", "# Summary\n\nTwo relatives prepare an aging tidal gate before dawn in tight real-time visual scenes.\n")

        # 1. Valid case passes even when seeded prose sheets have older mtime than adaptation brief/map/screenplay
        base_ts = (pdir / "artifacts" / "brief-v1.md").stat().st_mtime
        for seeded_name in ("source-story-v1.md", "premise-v1.md", "cast-v1.md", "world-v1.md", "plot-v1.md", "scene-weave-v1.md"):
            os.utime(pdir / "artifacts" / seeded_name, (base_ts - 10, base_ts - 10))
        for downstream_name in ("brief-v1.md", "adaptation-map-v1.md", "screenplay-v2.fountain"):
            os.utime(pdir / "artifacts" / downstream_name, (base_ts, base_ts))
        rc_st_ok, st_ok_out, _ = _run_workflow_cli("status", "adapt-check", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(rc_st_ok, 0, msg=st_ok_out)
        self.assertTrue(json.loads(st_ok_out)["ok"])

        rc_ok, ok_out, _ = _run_workflow_cli("validate-deliverable", "adapt-check", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(rc_ok, 0, msg=ok_out)
        self.assertTrue(json.loads(ok_out)["ok"])

        # 2. Unfilmable leak in deliverable .fountain fails mode_specific
        orig_deliv = _r(pdir / "deliverables" / "screenplay-v2.fountain")
        _w(pdir / "deliverables" / "screenplay-v2.fountain", orig_deliv + "\nMara realizes that the sea will break the door.\n")
        rc_uf, uf_out, _ = _run_workflow_cli("validate-deliverable", "adapt-check", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(rc_uf, 1, msg=uf_out)
        self.assertFalse(json.loads(uf_out)["checks"]["mode_specific"])
        _w(pdir / "deliverables" / "screenplay-v2.fountain", orig_deliv)

        # 3. Spoiler leak from artifacts/screenplay-v2.fountain into SUMMARY.md fails spoiler_free
        orig_sum = _r(pdir / "SUMMARY.md")
        _w(pdir / "SUMMARY.md", orig_sum + "\nMara wipes sea salt from a brass barometer with calm precision.\n")
        rc_sp, sp_out, _ = _run_workflow_cli("validate-deliverable", "adapt-check", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(rc_sp, 1, msg=sp_out)
        self.assertIn("Spoiler-free violation", "\n".join(json.loads(sp_out)["errors"]))
        _w(pdir / "SUMMARY.md", orig_sum)

        # 4. Missing adaptation map fails mode_specific
        (pdir / "artifacts" / "adaptation-map-v1.md").unlink()
        rc_am, am_out, _ = _run_workflow_cli("validate-deliverable", "adapt-check", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(rc_am, 1, msg=am_out)
        self.assertFalse(json.loads(am_out)["checks"]["mode_specific"])


if __name__ == "__main__":
    unittest.main()
