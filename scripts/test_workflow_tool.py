#!/usr/bin/env python3
"""Isolated unit and planted-fault test suite for scripts/workflow_tool.py.

Every test executes inside its own tempfile.TemporaryDirectory() fixture with zero
mutation of or coupling to the live repository working tree.
"""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = REPO_ROOT / "templates"
RESEARCH_DOC = REPO_ROOT / "docs" / "research-foundations.md"
WORKFLOW_TOOL_PATH = SCRIPT_DIR / "workflow_tool.py"

sys.path.insert(0, str(SCRIPT_DIR))
import workflow_tool  # noqa: E402


def _w(path: Path, content: str) -> Path:
    path.write_text(content, encoding="utf-8")
    return path


def _r(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def run_cli(*argv: str) -> tuple[int, str, str]:
    """Invoke workflow_tool.main(argv) in-process, capturing exit code, stdout, and stderr."""
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            code = workflow_tool.main(list(argv))
    except SystemExit as exc:
        code = int(exc.code) if isinstance(exc.code, int) else 1
    return code, out_buf.getvalue(), err_buf.getvalue()


def run_subprocess(*argv: str) -> subprocess.CompletedProcess[str]:
    """Invoke workflow_tool.py as an external child process to verify real OS exit codes."""
    return subprocess.run(
        [sys.executable, "-B", str(WORKFLOW_TOOL_PATH), *argv],
        capture_output=True,
        text=True,
        check=False,
    )


def populate_valid_completed_project(
    projects_dir: Path,
    slug: str = "harbor-lantern",
    mode: str = "new-story",
    spoiler_free: bool = False,
    chronology_known: bool = False,
) -> Path:
    """Create and populate a complete, genuine 2-round converged project workspace fixture."""
    flags = [
        "init", slug, "--mode", mode,
        "--request", "Write a tense coastal mystery about a lighthouse keeper who finds her late brother's logbook.",
        "--projects-dir", str(projects_dir), "--templates-dir", str(TEMPLATES_DIR),
    ]
    if spoiler_free:
        flags.append("--spoiler-free")
    if chronology_known:
        flags.append("--chronology-known")
    code, _, err = run_cli(*flags)
    if code != 0:
        raise RuntimeError(f"init failed: {err}")

    pdir = projects_dir / slug
    _w(pdir / "artifacts" / "brief-v1.md", "# Brief v1\nInitial coastal brief.\n")
    _w(pdir / "artifacts" / "brief-v2.md", "# Brief v2\nTightened coastal brief.\n")
    _w(pdir / "artifacts" / "draft-v1.md", "# Draft v1\nMara climbed the iron stairs carrying the salt-stained ledger under her wool coat.\n")
    _w(
        pdir / "artifacts" / "draft-v2.md",
        "# Draft v2\nMara climbed the spiral iron stairs while winter spray rattled the lantern panes above.\n"
        "Inside the brass desk drawer lay Tomas's salt-stained tide ledger open to November fourteenth.\n",
    )
    _w(
        pdir / "deliverables" / "story.md",
        "# The Harbor Lantern\n\n"
        "Mara climbed the spiral iron stairs while winter spray rattled the lantern panes above.\n"
        "Inside the brass desk drawer lay Tomas's salt-stained tide ledger open to November fourteenth.\n",
    )

    sf_str = "true" if spoiler_free else "false"
    ck_str = "true" if chronology_known else "false"
    _w(
        pdir / "STATE.md",
        f"# Project State\n\n"
        f"- **Project**: {slug}\n"
        f"- **Workflow Mode**: {mode}\n"
        f"- **Run Mode**: unaided\n"
        f"- **Spoiler Free**: {sf_str}\n"
        f"- **Chronology Known**: {ck_str}\n"
        f"- **Current Stage**: 09-revision\n"
        f"- **Iteration Round**: 2 / 3\n"
        f"- **Next Action**: Hand over final plain-language proposals and deliverables for writer selection.\n\n"
        f"## Active Artifact Versions\n\n"
        f"| Role | Active File | Upstream Dependencies | Status |\n"
        f"| --- | --- | --- | --- |\n"
        f"| Brief | `artifacts/brief-v2.md` | — | active |\n"
        f"| Draft | `artifacts/draft-v2.md` | `artifacts/brief-v2.md` | active |\n\n"
        f"## Stale Artifacts\n\n- None\n\n"
        f"## Readiness Checklist\n\n- [x] Ready for human review\n",
    )

    _w(
        pdir / "NOTES.md",
        "# Working Notes & Iteration Ledger\n\n"
        "## Pinned Request & Hard Constraints\n\n"
        "- **Verbatim Request**: Coastal mystery about a lighthouse keeper finding her brother's logbook.\n"
        "- **Hard Constraints**: Preserve atmospheric maritime realism and clear emotional stakes.\n\n"
        "## Working Assumptions\n\n"
        "- Short story scope (~2,500 words) set on a northern tidal headland in 1924; reversible if modern era preferred.\n\n"
        "## Domain & Subject Research\n\n"
        "- 1920s Fresnel lens clockwork weights required winding every four hours during gale watches.\n\n"
        "## Design-Space Axes\n\n"
        "- **Axis 1 (Information Timing)**: Early reader warning vs. delayed logbook deciphering\n"
        "- **Axis 2 (Moral Pressure)**: Personal family cover-up vs. harbor board conspiracy\n\n"
        "## Iteration & Critique Ledger\n\n"
        "### Round 1\n\n"
        "- **Artifacts Built / Updated**: `artifacts/brief-v1.md`, `artifacts/draft-v1.md`\n"
        "- **Goal Check**: Matches the lighthouse keeper and late brother's logbook prompt directly.\n"
        "- **Cold Reader**: Opening climb establishes mood, but Tomas's absence needs an earlier concrete anchor.\n"
        "- **Craft & Counterfactual**: Removing the logbook date collapses the central timeline contradiction.\n"
        "- **Plain-Language & Contrastive-Why**: Stripped all internal shorthand and clarified comparative costs.\n"
        "- **Changes Planned for Next Round**: Plant the November tide entry in paragraph two.\n\n"
        "### Round 2\n\n"
        "- **Artifacts Built / Updated**: `artifacts/brief-v2.md`, `artifacts/draft-v2.md`, `deliverables/story.md`\n"
        "- **Goal Check**: Every element of `request.md` is honored without drifted goals.\n"
        "- **Cold Reader**: First-time reader immediately tracks the missing supply boat and Mara's dilemma.\n"
        "- **Craft & Counterfactual**: Swapping the clockwork weight failure weakens physical urgency; kept intact.\n"
        "- **Plain-Language & Contrastive-Why**: Verified all proposals and decisions use clear everyday English.\n"
        "- **Convergence Verdict**: Converged cleanly after Round 2.\n",
    )

    _w(
        pdir / "PROPOSALS.md",
        "# Story Proposals & Comparative Trade-Offs\n\n"
        "## Putting the Pieces Together\n\n"
        "All three paths honor your lighthouse keeper premise and Tomas's logbook while diverging across two "
        "structural choices: when the audience learns what the missing entry hides, and whether the threat "
        "comes from Mara's own family loyalty or corrupt harbor officials.\n\n"
        "## Side-by-Side Comparison\n\n"
        "| Criterion | Baseline / Straightforward Default | Proposal 1: The Altered Tide Table | Proposal 2: The Inspector's Launch | Proposal 3: The Silent Bell Buoy |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Immediate reader grip & tension | Slow atmospheric opening | Tight personal dread from page one | Brisk cat-and-mouse questioning | Eerie puzzle curiosity during storm |\n"
        "| Reader investment in the characters | Sympathetic mourning | Deep conflicted loyalty toward Tomas | Protective worry as Mara bluffs | Shared investigative focus with Mara |\n"
        "| Clarity without heavy explanation | Relies on flashback summary | Physical tide numbers show the lie | Dialogue duel reveals harbor politics | Sound and light bearings prove tampering |\n"
        "| Ending payoff & lasting resonance | Quiet confession | Painful choice whether to burn the page | Public exposure at high personal risk | Rescue of incoming vessel at dawn |\n"
        "| Scope of work & main trade-off | Low risk, mild impact | Intimate cast, smaller public scale | Broader cast, less solitary mood | Technical seamanship focus |\n\n"
        "## Proposal 1: The Altered Tide Table\n\n"
        "- **Design-Space Coordinates**: Axis 1 = early reader warning; Axis 2 = personal family cover-up\n\n"
        "### Core Idea\n\n"
        "Let the reader see on page two that Tomas falsified the November soundings in his own handwriting "
        "to shield a local smuggling skiff, forcing Mara to decide whether exposing the truth destroys her "
        "family's name before the midnight steamer crosses the reef.\n\n"
        "### Step-by-Step: Connecting the Pieces\n\n"
        "Scene one opens with Mara winding the lens drive and spotting razor-cut ink revisions in Tomas's ledger. "
        "Scene two pairs an approaching fog signal with her mother's plea onshore. Scene three forces Mara to "
        "re-aim the red sector glass to warn the steamer even though doing so triggers an official inquiry.\n\n"
        "### Concrete Sample / Demonstration\n\n"
        "Beneath the dried salt crust, the numeral four had been scraped thin with a pocketknife and inked over "
        "as a seven — Tomas's unmistakable downward hook on the stem.\n\n"
        "### Why This Choice Works\n\n"
        "Showing the forged numeral early lets a first-time reader feel immediate worry every time the foghorn "
        "sounds offshore, turning technical lighthouse routine into intimate emotional pressure.\n\n"
        "### Why Choose This Over the Alternatives & What You Give Up\n\n"
        "Choose Proposal 1 over Proposals 2 and 3 when intimate family tragedy matters most; what you give up "
        "is the external cat-and-mouse confrontation of an arriving inspector.\n\n"
        "## Proposal 2: The Inspector's Launch\n\n"
        "- **Design-Space Coordinates**: Axis 1 = early reader warning; Axis 2 = harbor board conspiracy\n\n"
        "### Core Idea\n\n"
        "Bring district marine surveyor Hale onto the rock unannounced during dusk watch while Mara hides the "
        "recovered logbook inside the oil cabinet, turning the story into a tense two-person chamber duel.\n\n"
        "### Step-by-Step: Connecting the Pieces\n\n"
        "Hale arrives claiming a routine lamp audit yet asks pointedly about missing autumn coal tallies. "
        "While Hale inspects the gallery brass, Mara compares his official manifest against Tomas's marginalia "
        "and realizes the board ordered the beacon dimmed for insurance salvage.\n\n"
        "### Concrete Sample / Demonstration\n\n"
        "Hale set his wet oilskin cap beside the mercury bath and smiled without looking at the glass. "
        "'Your brother kept remarkably tidy books, Miss Voss — right up until the second week of November.'\n\n"
        "### Why This Choice Works\n\n"
        "Putting a polite adversary inside the cramped lantern room gives every glance toward the cabinet "
        "immediate physical danger and sharp spoken subtext.\n\n"
        "### Why Choose This Over the Alternatives & What You Give Up\n\n"
        "Choose Proposal 2 over Proposals 1 and 3 for brisk interpersonal friction and dialogue; what you give "
        "up is the lonely, windswept solitude of a solo night watch.\n\n"
        "## Proposal 3: The Silent Bell Buoy\n\n"
        "- **Design-Space Coordinates**: Axis 1 = delayed logbook deciphering; Axis 2 = harbor board conspiracy\n\n"
        "### Core Idea\n\n"
        "Hold back the meaning of Tomas's coded bearing numbers until Mara hears the outer channel bell buoy "
        "ringing from the wrong compass quarter during a rising gale.\n\n"
        "### Step-by-Step: Connecting the Pieces\n\n"
        "At first Tomas's rows of compass degrees look like ordinary drift observations. When the storm shifts "
        "wind direction, Mara times the bell intervals against the flash cycle, decodes the mooring chain "
        "relocation, and fires distress rockets to halt an incoming freighter.\n\n"
        "### Concrete Sample / Demonstration\n\n"
        "Three iron tolls rode the northeast squall — twelve degrees east of where the shoal marker had "
        "anchored for forty winters.\n\n"
        "### Why This Choice Works\n\n"
        "Letting the reader piece together physical sea clues alongside Mara delivers an earned moment of "
        "discovery right as the freighter's masthead lamps appear.\n\n"
        "### Why Choose This Over the Alternatives & What You Give Up\n\n"
        "Choose Proposal 3 over Proposals 1 and 2 if you want an investigative maritime puzzle; what you give "
        "up is early moral anguish over Tomas's complicity.\n\n"
        "## Recommended Choice — Why This and Why Not the Others\n\n"
        "- **Recommended Path**: **Proposal 1 (The Altered Tide Table)** gives the strongest emotional heart "
        "because the logbook discovery immediately binds external shipwreck danger to Mara's grief for Tomas.\n"
        "- **Why Not the Other Proposals as the Primary Recommendation**:\n"
        "  - **Why Not Proposal 2**: Introducing Surveyor Hale shifts attention onto institutional corruption "
        "and crowds out Mara's private reckoning with her brother's memory.\n"
        "  - **Why Not Proposal 3**: Delaying what the bearing numbers mean keeps the opening third cooler and "
        "more puzzle-driven than emotionally gripping.\n"
        "- **When You Should Pick an Alternative Instead**:\n"
        "  - **Pick Proposal 2 instead if**: You want sharp spoken cat-and-mouse suspense in a confined room.\n"
        "  - **Pick Proposal 3 instead if**: You prefer a mystery reveal where Tomas turns out to be a whistleblower.\n\n"
        "## What We Assumed & Easy Knobs to Turn\n\n"
        "- **Defaults Assumed for This Run**: 1920s oil-vapor Fresnel beacon, single night-watch timeline.\n"
        "- **Easy Knobs for Your Next Pass**: Shift to contemporary automated beacon maintenance, or blend "
        "Proposal 1's forged entry with Proposal 2's arriving inspector.\n",
    )

    _w(
        pdir / "DECISIONS.md",
        "# Creative & Editorial Decisions\n\n"
        "## Decision 1: Reveal the Ledger Tampering in Scene One\n\n"
        "- **Question**: Should the altered November sounding appear immediately or stay encrypted until the climax?\n"
        "- **Chosen Path**: Show the knife-scraped numeral in Scene One so the reader grasps the human cost early.\n"
        "- **How It Works on the Page & Reader Effect**: Seeing Tomas's handwriting on the altered depth figure "
        "makes the reader worry across every subsequent foghorn beat, paying off when Mara resets the red sector.\n"
        "- **Alternatives Rejected (and Why Not)**: Holding back the tampered number until the final page was "
        "rejected because the middle watch scenes felt like routine weather description without personal stakes.\n"
        "- **Trade-Off Accepted**: Trades away a late whodunit twist in exchange for sustained emotional tension.\n\n"
        "## Decision 2: Confine the Action to a Single Gale Watch\n\n"
        "- **Question**: Span three weeks of archive research ashore or stay inside one dusk-to-dawn watch?\n"
        "- **Chosen Path**: Keep the entire story inside one rising storm watch in the tower.\n"
        "- **How It Works on the Page & Reader Effect**: Unbroken clockwork winding intervals act as a physical "
        "countdown for the reader, sharpening urgency before the midnight steamer arrives.\n"
        "- **Alternatives Rejected (and Why Not)**: Multi-week town interviews were rejected because leaving "
        "the headland bled away claustrophobia and urgency.\n"
        "- **Trade-Off Accepted**: Limits supporting cast interactions onshore.\n",
    )

    _w(
        pdir / "SUMMARY.md",
        "# Executive Summary\n\n"
        "## What Was Requested & What We Built\n\n"
        "We completed two full drafting and clean-room critique passes for your coastal lighthouse mystery, "
        "producing three distinct structural proposals in `PROPOSALS.md` and a clean sample in `deliverables/story.md`.\n\n"
        "## How the Pieces Fit Together\n\n"
        "The options map two core creative forks — early emotional dread versus delayed clue discovery, and "
        "private family loyalty versus harbor board corruption — while preserving tactile 1920s lighthouse work.\n\n"
        "## Recommended Direction & Next Step\n\n"
        "We recommend Proposal 1 for maximum emotional weight, accepting a smaller cast in exchange for "
        "intimate tension; pick Proposal 2 for dialogue confrontation or Proposal 3 for a maritime puzzle.\n",
    )
    return pdir


def create_minimal_valid_repo(root: Path) -> None:
    """Populate a miniature valid repository tree inside root for check-repo tests."""
    for rel in ("sources", ".claude/skills/error-correction", "_config", "docs", "templates", "stages/01-brief-and-premise"):
        (root / rel).mkdir(parents=True, exist_ok=True)

    manifest_lines = ["# Frozen owner theories\n"]
    for idx, rel in enumerate(workflow_tool.REQUIRED_FROZEN_THEORIES, start=1):
        content = f"# Theory {idx}\nOriginal narrative theory content #{idx}.\n".encode("utf-8")
        (root / rel).write_bytes(content)
        manifest_lines.append(f"{hashlib.sha256(content).hexdigest()}  {rel}  added abc000{idx}\n")

    _w(root / ".claude" / "skills" / "error-correction" / "frozen-files.txt", "".join(manifest_lines))
    _w(root / "README.md", "# StoryTest\n\nSee [CLAUDE.md](CLAUDE.md#core-workflow) and [Research](docs/guide.md#recommended-choice-why-this).\n")
    _w(root / "CLAUDE.md", "# Single-Agent Charter\n\n## Core Workflow\n\nFollow [WORKFLOW.md](WORKFLOW.md) and [CONTEXT.md](CONTEXT.md).\n")
    _w(root / "WORKFLOW.md", "# Workflow\n\nRun stages sequentially using [how-stages-work.md](stages/how-stages-work.md).\n")
    _w(root / "CONTEXT.md", "# Router\n\nRoute requests to [Stage 01](stages/01-brief-and-premise/CONTEXT.md).\n")
    _w(root / "_config" / "writer.md", "# Writer Defaults\n\n- **Default Length**: 2,500 words\n")
    _w(root / "stages" / "how-stages-work.md", "# How Stages Work\n\nSingle assistant clean-room passes.\n")
    _w(root / "stages" / "01-brief-and-premise" / "CONTEXT.md", "# Stage 01\n\nPin `request.md`.\n")
    _w(root / "docs" / "guide.md", "# Guide\n\n## Recommended Choice — Why This\n\nRead [Implied World](../sources/implied-world-theory.md).\n")
    _w(root / "templates" / "STATE.md", "# State Template\n\nPin `request.md` and `NOTES.md`.\n")


class WorkflowToolTestSuite(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.projects_dir = self.tmp_path / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _init(self, slug: str, mode: str = "new-story", *extra: str) -> tuple[int, str, str]:
        return run_cli(
            "init", slug, "--mode", mode,
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR), *extra,
        )

    def _proj(
        self, slug: str = "harbor-lantern", mode: str = "new-story",
        spoiler_free: bool = False, chronology_known: bool = False,
    ) -> Path:
        return populate_valid_completed_project(
            self.projects_dir, slug=slug, mode=mode, spoiler_free=spoiler_free, chronology_known=chronology_known,
        )

    def _status_json(self, slug: str, expect_rc: int | None = None) -> tuple[int, dict]:
        rc, out, _ = run_cli("status", slug, "--projects-dir", str(self.projects_dir), "--json")
        if expect_rc is not None:
            self.assertEqual(rc, expect_rc, out)
        return rc, json.loads(out)

    def _val_json(self, slug: str, expect_rc: int | None = None, cmd: str = "validate-deliverable") -> tuple[int, dict]:
        rc, out, _ = run_cli(cmd, slug, "--projects-dir", str(self.projects_dir), "--json")
        if expect_rc is not None:
            self.assertEqual(rc, expect_rc, out)
        return rc, json.loads(out)

    def _repo(self, name: str = "syn-repo") -> Path:
        root = self.tmp_path / name
        create_minimal_valid_repo(root)
        return root

    def _check_repo_json(self, root: Path, expect_rc: int | None = None) -> tuple[int, dict]:
        rc, out, _ = run_cli("check-repo", "--root", str(root), "--json")
        if expect_rc is not None:
            self.assertEqual(rc, expect_rc, out)
        return rc, json.loads(out)

    def _jargon_json(self, *paths: Path | str, expect_rc: int | None = None) -> tuple[int, dict]:
        rc, out, _ = run_cli("check-jargon", *(str(p) for p in paths), "--json")
        if expect_rc is not None:
            self.assertEqual(rc, expect_rc, out)
        return rc, json.loads(out)

    def _binary_props(self, pdir: Path, hybrid_body: str = "") -> str:
        notes = pdir / "NOTES.md"
        if "binary_axis_justification" not in _r(notes):
            _w(notes, _r(notes) + "\n- **binary_axis_justification**: Single irreversible dramatic fork between burning or publishing the ledger.\n")
        txt = _r(pdir / "PROPOSALS.md")
        body = f"{hybrid_body}\n\n" if hybrid_body else ""
        return (
            "# Story Proposals & Comparative Trade-Offs\n\n## Putting the Pieces Together\n\nTwo-fork synthesis.\n\n## Side-by-Side Comparison\n\n"
            "| Criterion | Proposal 1 | Proposal 2 |\n| --- | --- | --- |\n| Grip | High | Brisk |\n| Bond | Deep | Tense |\n| Clarity | Direct | Spoken |\n| Cost | Private | Public |\n\n"
            + txt[txt.index("## Proposal 1:") : txt.index("## Proposal 3:")]
            + f"### Hybrid Option\n\n{body}## Recommended Choice — Why This and Why Not the Others\n\n"
            "- **Recommended Path**: Proposal 1 wins on emotional depth.\n- **Why Not Proposal 2**: Loses solitary lighthouse atmosphere.\n"
            "- **Pick Proposal 2 instead if**: You prefer a dialogue duel.\n\n## What We Assumed & Easy Knobs to Turn\n\n- Single watch assumed.\n"
        )

    # ------------------------------------------------------------------
    # 1. init & status tests
    # ------------------------------------------------------------------

    def test_01_init_scaffolds_workspace_and_immediately_passes_status(self) -> None:
        code, _, err = self._init("my-story", "new-story", "--request", "A botanist discovers an orchard that blooms only during eclipses.")
        self.assertEqual(code, 0, err)
        pdir = self.projects_dir / "my-story"
        expected_entries = {
            "request.md", "STATE.md", "NOTES.md", "DECISIONS.md",
            "OPEN_QUESTIONS.md", "PROPOSALS.md", "SUMMARY.md",
            "artifacts", "critiques", "revisions", "deliverables",
        }
        self.assertEqual({p.name for p in pdir.iterdir()}, expected_entries)
        self.assertEqual(_r(pdir / "request.md"), "A botanist discovers an orchard that blooms only during eclipses.\n")

        # status MUST pass immediately after init
        _, s_data = self._status_json("my-story", 0)
        self.assertTrue(s_data["ok"])
        self.assertEqual(s_data["slug"], "my-story")
        self.assertEqual(s_data["mode"], "new-story")
        self.assertEqual(s_data["round"], 1)
        self.assertEqual(s_data["max_rounds"], 3)
        self.assertEqual(s_data["errors"], [])

        # validate-deliverable MUST fail immediately after init (round 1 & unpopulated proposals)
        _, v_data = self._val_json("my-story", 1)
        self.assertFalse(v_data["ok"])

    def test_02_init_without_request_still_passes_status_with_warning(self) -> None:
        code, _, _ = self._init("seedless-run", "craft-diagnosis")
        self.assertEqual(code, 0)
        _, s_data = self._status_json("seedless-run", 0)
        self.assertTrue(s_data["ok"])
        self.assertTrue(any("request.md" in w for w in s_data["warnings"]))

    def test_03_init_rejects_invalid_and_path_traversal_slugs(self) -> None:
        bad_slugs = ["", "../escape", "Bad_Slug", "UPPER", "a/b", "space slug", ".hidden"]
        for bad in bad_slugs:
            code, _, _ = self._init(bad, "new-story")
            self.assertNotEqual(code, 0, f"Expected failure for slug {bad!r}")
        # Leading hyphen passed after `--`
        code_dash, _, _ = run_cli(
            "init", "--mode", "new-story", "--projects-dir", str(self.projects_dir),
            "--templates-dir", str(TEMPLATES_DIR), "--", "-leading-dash",
        )
        self.assertNotEqual(code_dash, 0)
        # Invalid --max-rounds 0
        code_rounds, _, _ = self._init("valid-slug", "new-story", "--max-rounds", "0")
        self.assertEqual(code_rounds, 1)
        self.assertEqual(list(self.projects_dir.iterdir()), [])

    def test_04_init_refuses_overwrite_without_force_and_allows_force(self) -> None:
        self._init("dup-slug", "new-story", "--request", "First prompt")
        code2, _, _ = self._init("dup-slug", "revise-draft", "--request", "Second prompt")
        self.assertEqual(code2, 1)
        self.assertIn("First prompt", _r(self.projects_dir / "dup-slug" / "request.md"))

        code3, _, _ = self._init("dup-slug", "revise-draft", "--request", "Second prompt", "--force")
        self.assertEqual(code3, 0)
        self.assertIn("Second prompt", _r(self.projects_dir / "dup-slug" / "request.md"))

    def test_05_init_supports_request_file_and_all_four_modes(self) -> None:
        req_file = _w(self.tmp_path / "seed.txt", "Compare two endings of our station play.\n")
        for idx, mode in enumerate(workflow_tool.VALID_MODES):
            slug = f"mode-{idx}"
            code, _, err = self._init(slug, mode, "--request-file", str(req_file), "--run-mode", "interactive", "--max-rounds", "2", "--spoiler-free")
            self.assertEqual(code, 0, err)
            _, info = self._status_json(slug, 0)
            self.assertEqual(info["mode"], mode)
            self.assertEqual(info["max_rounds"], 2)

        # Missing request-file fails cleanly with exit 1
        bad_code, _, _ = self._init("missing-req", "new-story", "--request-file", str(self.tmp_path / "nonexistent.md"))
        self.assertEqual(bad_code, 1)

    def test_06_status_rejects_raw_templates_and_invalid_state_fields(self) -> None:
        raw_dir = self.projects_dir / "raw-copy"
        raw_dir.mkdir(parents=True)
        for name in ("STATE.md", "NOTES.md"):
            _w(raw_dir / name, _r(TEMPLATES_DIR / name))
        _, data = self._status_json("raw-copy", 1)
        self.assertFalse(data["ok"])
        self.assertGreaterEqual(len(data["errors"]), 4)

        # Out-of-range round (4 / 3 and 0 / 3) & placeholder stage
        self._init("bad-round", "new-story", "--request", "Test")
        st_file = self.projects_dir / "bad-round" / "STATE.md"
        orig = _r(st_file)
        for bad_rep in (
            orig.replace("1 / 3", "4 / 3"),
            orig.replace("1 / 3", "0 / 3"),
            orig.replace("01-brief-and-premise", "<stage>"),
            orig.replace("unaided", "autopilot"),
        ):
            _w(st_file, bad_rep)
            c, _, _ = run_cli("status", "bad-round", "--projects-dir", str(self.projects_dir))
            self.assertEqual(c, 1)

    def test_07_status_rejects_artifact_version_monotonicity_gaps(self) -> None:
        self._init("ver-gap", "new-story", "--request", "Test")
        art = self.projects_dir / "ver-gap" / "artifacts"
        # v2 without v1
        _w(art / "draft-v2.md", "v2 without v1\n")
        _, d1 = self._status_json("ver-gap", 1)
        self.assertTrue(any("v1" in e for e in d1["errors"]))

        # Add v1 so draft passes, then plant plot-v1 + plot-v3 missing plot-v2
        _w(art / "draft-v1.md", "v1\n")
        _w(art / "plot-v1.md", "p1\n")
        _w(art / "plot-v3.md", "p3\n")
        _, d2 = self._status_json("ver-gap", 1)
        self.assertTrue(any("v2" in e for e in d2["errors"]))

    def test_08_status_detects_unmarked_stale_downstream_and_accepts_marked_stale(self) -> None:
        pdir = self._proj("stale-check")
        art = pdir / "artifacts"
        # Fast alphabetical v1 creation (draft-v1 before world-v1 within microseconds) must NOT false-positive
        _w(art / "world-v1.md", "w1\n")
        _w(art / "world-v2.md", "w2\n")
        base_ns = (art / "draft-v2.md").stat().st_mtime_ns
        os.utime(art / "world-v2.md", ns=(base_ns + 500_000, base_ns + 500_000))  # +0.5ms (< 20ms tolerance)
        self._status_json("stale-check", 0)

        # Now modify upstream brief-v2.md +2 seconds AFTER downstream draft-v2.md without marking stale
        os.utime(art / "brief-v2.md", ns=(base_ns + 2_000_000_000, base_ns + 2_000_000_000))
        _, d_stale = self._status_json("stale-check", 1)
        self.assertTrue(any("stale" in e.lower() for e in d_stale["errors"]))

        # Mark draft-v2.md and world-v2.md stale in STATE.md -> status passes with warnings, validate-deliverable still fails
        st_path = pdir / "STATE.md"
        _w(st_path, _r(st_path).replace("## Stale Artifacts\n\n- None", "## Stale Artifacts\n\n- `draft-v2.md`\n- `world-v2.md`"))
        _, d_marked = self._status_json("stale-check", 0)
        self.assertGreaterEqual(len(d_marked["warnings"]), 1)

        self._val_json("stale-check", 1)

    # ------------------------------------------------------------------
    # 2. clean-view tests
    # ------------------------------------------------------------------

    def test_09_clean_view_strips_all_from_tag_variants_and_preserves_italics(self) -> None:
        src = _w(
            self.tmp_path / "draft-raw.md",
            "# Chapter One\n\n"
            "*Brought in at stage 01. [from: 01 step 3; request]*\n\n"
            "*Revised at stage 09.* [from: 09 step 4]\n\n"
            "[from: 03 step 4; standalone marker line]\n\n"
            "Elena crossed the courtyard [from: 06 step 2] before dawn. [from: 07\nstep 1]\n\n"
            "*She kept the key hidden.*\n",
        )
        code, out, err = run_cli("clean-view", str(src))
        self.assertEqual(code, 0, err)
        self.assertNotIn("[from:", out)
        self.assertIn("*Brought in at stage 01.*", out)
        self.assertIn("*Revised at stage 09.*", out)
        self.assertIn("Elena crossed the courtyard before dawn.", out)
        self.assertIn("*She kept the key hidden.*", out)
        self.assertNotIn("\n\n\n", out)

    def test_10_clean_view_strips_single_and_multiline_html_comments(self) -> None:
        src = _w(
            self.tmp_path / "commented.md",
            "<!-- skill fingerprints: abc123 -->\n"
            "# Scene\n\n"
            "He opened <!-- internal staging note --> the iron gate.\n\n"
            "<!--\nMulti-line workshop metadata\nblock to remove\n-->\n\n"
            "Rain fell on the cobbles.\n",
        )
        code, out, _ = run_cli("clean-view", str(src))
        self.assertEqual(code, 0)
        self.assertNotIn("<!--", out)
        self.assertIn("He opened the iron gate.", out)
        self.assertIn("Rain fell on the cobbles.", out)
        self.assertNotIn("\n\n\n", out)

    def test_11_clean_view_strips_verify_footer_preserving_verify_chapter_and_post_verify_h2(self) -> None:
        out_file = self.tmp_path / "out" / "cleaned.md"
        src = _w(
            self.tmp_path / "verify-edge.md",
            "# Mystery Draft\n\n"
            "## Verify the Alibi\n\n"
            "Detective Lin checked the ferry ledger.\n\n"
            "## Verify [from: 08 step 1]\n\n"
            "### Internal Checks\n"
            "- Word count: 412\n\n"
            "## Appendix Note\n\n"
            "Kept post-verify H2 section.\n",
        )
        code, _, _ = run_cli("clean-view", str(src), "--output", str(out_file))
        self.assertEqual(code, 0)
        cleaned = _r(out_file)
        self.assertIn("## Verify the Alibi", cleaned)
        self.assertIn("Detective Lin checked the ferry ledger.", cleaned)
        self.assertNotIn("Internal Checks", cleaned)
        self.assertNotIn("Word count: 412", cleaned)
        self.assertIn("## Appendix Note", cleaned)

        # Non-existent input exits non-zero
        bad_code, _, _ = run_cli("clean-view", str(self.tmp_path / "missing.md"))
        self.assertEqual(bad_code, 1)

    # ------------------------------------------------------------------
    # 3. check-jargon tests
    # ------------------------------------------------------------------

    def test_12_check_jargon_passes_clean_prose_and_everyday_english_words(self) -> None:
        clean_md = _w(
            self.tmp_path / "clean.md",
            "# Clean Story Notes\n\n"
            "The opening hook lands because she held the brass key, noticed a fingerprint on the glass, "
            "and stepped over a loose floorboard on an idle afternoon. He built the shed, wore a fitted coat, "
            "offered a small token of trust, and now bears the cost of that breach of trust.\n",
        )
        _, res = self._jargon_json(clean_md, expect_rc=0)
        self.assertTrue(res["ok"])
        self.assertEqual(res["violations"], [])

    def test_13_check_jargon_catches_single_and_multiline_trace_brackets(self) -> None:
        f = _w(
            self.tmp_path / "traces.md",
            "Line one clean.\n"
            "Line two leaks [from: 04 step 2; plot-worksheet].\n"
            "Line three wraps [from: 05\nstep 9] across lines.\n",
        )
        _, res = self._jargon_json(f, expect_rc=1)
        viols = res["violations"]
        self.assertEqual([v["line"] for v in viols], [2, 3])
        self.assertTrue(all("page" in v["suggestion"].lower() for v in viols))

    def test_14_check_jargon_catches_all_software_and_repo_process_terms(self) -> None:
        terms = [
            "LLM", "LLMs", "subagent", "subagents", "context window", "Layer 0", "Layer 3",
            "ICM", "sha256", "commit gate", "githook", "githooks", "review receipt",
            "regex", "heuristic", "proxy metric",
        ]
        f = self.tmp_path / "soft.md"
        for term in terms:
            _w(f, f"This proposal mentions {term} directly.\n")
            _, res = self._jargon_json(f, expect_rc=1)
            self.assertGreaterEqual(len(res["violations"]), 1, f"Failed to catch {term!r}")

    def test_15_check_jargon_catches_semantics_and_verdict_codes_with_span_dedup(self) -> None:
        terms = [
            "Claude Fable Semantics", "Popperian", "edit-signature", "admitted edit",
            "codomain", "held if", "does not bear yet", "provenance: fitted",
            "provenance: built", "provenance: asserted", "status: held", "status: loose",
            "status: idle", "status: two routes", "standing: does not bear",
        ]
        f = self.tmp_path / "sem.md"
        for term in terms:
            _w(f, f"Verdict note: {term} in scene two.\n")
            _, res = self._jargon_json(f, expect_rc=1)
            self.assertEqual(len(res["violations"]), 1, f"Failed to catch {term!r}")

        # Overlapping span deduplication: 'status: held if' must emit 1 violation, not 2
        dedup_f = _w(self.tmp_path / "dedup.md", "Choice verdict — status: held if the ending stays tragic.\n")
        _, d_res = self._jargon_json(dedup_f, expect_rc=1)
        self.assertEqual(len(d_res["violations"]), 1)

    def test_16_check_jargon_catches_all_insider_workshop_and_narratology_labels(self) -> None:
        terms = [
            "departure gap", "withholding gap", "perspective gap", "knowledge position",
            "terror rung", "horror rung", "dread rung", "suspense rung", "iceberg ratio",
            "value charge", "pivot word", "visible lever", "fabula", "syuzhet",
            "diegetic", "non-diegetic", "parasocial", "anomalous suspense", "`departure gap`",
        ]
        f = self.tmp_path / "workshop.md"
        for term in terms:
            _w(f, f"The scene widens the {term} too early.\n")
            _, res = self._jargon_json(f, expect_rc=1)
            self.assertGreaterEqual(len(res["violations"]), 1, f"Failed to catch {term!r}")

    def test_17_check_jargon_project_workspace_scoping_and_missing_path(self) -> None:
        pdir = self._proj("jargon-scope")
        # Raw user jargon in request.md and [from: ...] in internal artifacts/ must NOT trip workspace scan
        _w(pdir / "request.md", "User wrote: fix the LLM departure gap in my draft.\n")
        _w(pdir / "artifacts" / "draft-v2.md", "Scene line. [from: 06 step 1]\n")
        self._jargon_json(pdir, expect_rc=0)

        # Planted jargon in deliverables/story.md MUST fail workspace scan
        _w(pdir / "deliverables" / "story.md", "A sudden withholding gap appears.\n")
        _, bad_res = self._jargon_json(pdir, expect_rc=1)
        self.assertEqual(len(bad_res["violations"]), 1)

        # Missing target path fails with exit 1
        self._jargon_json(self.tmp_path / "no-such-file.md", expect_rc=1)

    def test_18_check_jargon_passes_owned_templates_and_research_foundations(self) -> None:
        _, res = self._jargon_json(TEMPLATES_DIR, RESEARCH_DOC, expect_rc=0)
        self.assertTrue(res["ok"])

    # ------------------------------------------------------------------
    # 4. validate-deliverable & validate-project tests
    # ------------------------------------------------------------------

    def test_19_validate_deliverable_and_alias_pass_complete_project_and_both_table_orientations(self) -> None:
        pdir = self._proj("full-pass")
        for subcmd in ("validate-deliverable", "validate-project"):
            _, res = self._val_json("full-pass", 0, cmd=subcmd)
            self.assertTrue(res["ok"])
            self.assertTrue(all(res["checks"].values()))

        # Swap comparison table to Proposals-as-rows x >= 4 criteria columns orientation -> must also pass
        props_path = pdir / "PROPOSALS.md"
        orig_props = _r(props_path)
        row_table = (
            "| Proposal | Reader Grip | Character Investment | Clarity | Ending Payoff |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Proposal 1 | Immediate dread | Deep family loyalty | Physical numbers | Intimate cost |\n"
            "| Proposal 2 | Spoken duel | Protective worry | Sharp subtext | Public exposure |\n"
            "| Proposal 3 | Storm puzzle | Shared inquiry | Sea bearings | Freighter rescue |"
        )
        old_tbl_start = orig_props.index("| Criterion |")
        old_tbl_end = orig_props.index("\n\n## Proposal 1:")
        _w(props_path, orig_props[:old_tbl_start] + row_table + orig_props[old_tbl_end:])
        self._val_json("full-pass", 0)

    def test_20_validate_deliverable_rejects_round_1_or_missing_critique_lens(self) -> None:
        pdir = self._proj("round-fault")
        st = pdir / "STATE.md"
        orig_st = _r(st)
        _w(st, orig_st.replace("2 / 3", "1 / 3"))
        _, r1 = self._val_json("round-fault", 1)
        self.assertFalse(r1["checks"]["iteration_rounds_and_lenses"])
        _w(st, orig_st)

        # Remove Cold Reader lens from NOTES.md
        notes = pdir / "NOTES.md"
        _w(notes, "\n".join(ln for ln in _r(notes).splitlines() if "Cold Reader" not in ln) + "\n")
        _, r2 = self._val_json("round-fault", 1)
        self.assertFalse(r2["checks"]["iteration_rounds_and_lenses"])

    def test_21_validate_deliverable_rejects_empty_request_or_missing_axes(self) -> None:
        pdir = self._proj("notes-fault")
        _w(pdir / "request.md", "")
        _, r1 = self._val_json("notes-fault", 1)
        self.assertFalse(r1["checks"]["request_and_notes"])

        _w(pdir / "request.md", "Restored request.\n")
        notes = pdir / "NOTES.md"
        _w(notes, _r(notes).replace("## Design-Space Axes", "## Deleted Section").replace("Axis 1", "Item 1").replace("Axis 2", "Item 2"))
        _, r2 = self._val_json("notes-fault", 1)
        self.assertFalse(r2["checks"]["request_and_notes"])

    def test_22_validate_deliverable_rejects_one_or_two_proposals_without_binary_justification(self) -> None:
        pdir = self._proj("count-fault")
        props = pdir / "PROPOSALS.md"
        txt = _r(props)
        # Cut Proposal 3 (leaving 2 proposals without binary_axis_justification + Hybrid)
        cut_p3 = (txt[: txt.index("## Proposal 3:")] + txt[txt.index("## Recommended Choice") :]).replace("Proposal 3", "Proposal 2")
        _w(props, cut_p3)
        _, r2 = self._val_json("count-fault", 1)
        self.assertFalse(r2["checks"]["proposals_structure"])

        # Cut Proposal 2 as well (leaving only 1 proposal) -> always rejected
        _w(props, cut_p3[: cut_p3.index("## Proposal 2:")] + cut_p3[cut_p3.index("## Recommended Choice") :])
        self._val_json("count-fault", 1)

    def test_23_validate_deliverable_accepts_binary_axis_with_justification_and_hybrid_only(self) -> None:
        pdir = self._proj("binary-fallback")
        props = pdir / "PROPOSALS.md"
        # Keep Proposals 1 & 2, remove Proposal 3 column/section, and add ### Hybrid Option
        two_prop_txt = self._binary_props(
            pdir, "Combine Proposal 1's early forged-sounding discovery with Proposal 2's arriving surveyor at dawn."
        )
        _w(props, two_prop_txt)
        self._val_json("binary-fallback", 0)

        # Removing ### Hybrid Option MUST fail
        _w(props, two_prop_txt.replace("### Hybrid Option", "### Extra Note"))
        self._val_json("binary-fallback", 1)

    def test_24_validate_deliverable_rejects_homogenized_proposals_jaccard_ge_072(self) -> None:
        pdir = self._proj("homog-fault")
        props = pdir / "PROPOSALS.md"
        txt = _r(props)
        p1_block = txt[txt.index("## Proposal 1:") : txt.index("## Proposal 2:")]
        # Duplicate Proposal 1 body into Proposal 2 with different coordinates
        p2_clone = (
            p1_block.replace("## Proposal 1: The Altered Tide Table", "## Proposal 2: The Inspector's Launch")
            .replace("Axis 2 = personal family cover-up", "Axis 2 = harbor board conspiracy")
        )
        _w(props, txt[: txt.index("## Proposal 2:")] + p2_clone + txt[txt.index("## Proposal 3:") :])
        _, res = self._val_json("homog-fault", 1)
        self.assertFalse(res["checks"]["proposals_distinctness"])
        self.assertTrue(any("jaccard" in e.lower() for e in res["errors"]))

    def test_25_validate_deliverable_rejects_duplicate_axis_coordinates(self) -> None:
        pdir = self._proj("dup-coords")
        props = pdir / "PROPOSALS.md"
        # Give Proposal 2 the exact same coordinates as Proposal 1 (reordered clauses)
        _w(
            props,
            _r(props).replace(
                "Axis 1 = early reader warning; Axis 2 = harbor board conspiracy",
                "Axis 2 = personal family cover-up; Axis 1 = early reader warning",
            ),
        )
        _, res = self._val_json("dup-coords", 1)
        self.assertFalse(res["checks"]["proposals_distinctness"])

    def test_26_validate_deliverable_rejects_missing_proposal_parts_tradeoff_or_small_table(self) -> None:
        pdir = self._proj("parts-fault")
        props = pdir / "PROPOSALS.md"
        orig = _r(props)

        # 1. Omit 'What You Give Up' trade-off from Proposal 1 heading
        _w(props, orig.replace("### Why Choose This Over the Alternatives & What You Give Up", "### Why Choose This Over the Alternatives", 1))
        self._val_json("parts-fault", 1)

        # 2. Omit Concrete Sample subsection
        _w(props, orig.replace("### Concrete Sample / Demonstration", "### Additional Notes", 1))
        self._val_json("parts-fault", 1)

        # 3. Shrink Side-by-Side Comparison table to only 3 criteria rows (< 4 required)
        shrunk = [ln for ln in orig.splitlines() if not ln.startswith("| Ending payoff") and not ln.startswith("| Scope of work")]
        _w(props, "\n".join(shrunk) + "\n")
        self._val_json("parts-fault", 1)

    def test_27_validate_deliverable_rejects_incomplete_recommendation(self) -> None:
        pdir = self._proj("rec-fault")
        props = pdir / "PROPOSALS.md"
        orig = _r(props)
        rec_idx = orig.index("## Recommended Choice")
        knobs_idx = orig.index("## What We Assumed")

        # Praises Proposal 1 only, omitting Proposal 2 & Proposal 3 Why-Not rationale
        bad_rec = (
            "## Recommended Choice — Why This and Why Not the Others\n\n"
            "We recommend Proposal 1 because it is vivid, emotional, and faithful to the prompt.\n\n"
        )
        _w(props, orig[:rec_idx] + bad_rec + orig[knobs_idx:])
        _, res = self._val_json("rec-fault", 1)
        self.assertFalse(res["checks"]["proposals_structure"])

    def test_28_validate_deliverable_rejects_fewer_than_two_or_incomplete_decisions(self) -> None:
        pdir = self._proj("dec-fault")
        dec = pdir / "DECISIONS.md"
        orig = _r(dec)

        # Only 1 decision
        _w(dec, orig[: orig.index("## Decision 2:")])
        _, r1 = self._val_json("dec-fault", 1)
        self.assertFalse(r1["checks"]["decisions_contrastive"])

        # 2 decisions but missing Trade-Off Accepted
        _w(dec, orig.replace("**Trade-Off Accepted**", "**Minor Note**", 1))
        _, r2 = self._val_json("dec-fault", 1)
        self.assertFalse(r2["checks"]["decisions_contrastive"])

    def test_29_validate_deliverable_compare_drafts_chronology_guard(self) -> None:
        pdir = self._proj("cmp-order", mode="compare-drafts", chronology_known=False)
        # Clean order-neutral comparison passes
        self._val_json("cmp-order", 0)

        sum_path = pdir / "SUMMARY.md"
        orig_sum = _r(sum_path)
        for phrase in (
            "The confession scene was cut from Draft B.",
            "Draft B restored from the earlier notebook.",
            "The story originally had a prologue.",
            "In the newer draft the pacing tightens.",
        ):
            _w(sum_path, orig_sum + f"\n{phrase}\n")
            _, res = self._val_json("cmp-order", 1)
            self.assertFalse(res["checks"]["mode_specific"], f"Failed to reject {phrase!r}")

        # When Chronology Known is explicitly true, chronology references are permitted
        st = pdir / "STATE.md"
        _w(st, _r(st).replace("Chronology Known**: false", "Chronology Known**: true"))
        self._val_json("cmp-order", 0)

    def test_30_validate_deliverable_spoiler_free_8_word_verbatim_leak_guard(self) -> None:
        pdir = self._proj("spoiler-guard", spoiler_free=True)
        # Clean non-quoting summary passes spoiler_free
        self._val_json("spoiler-guard", 0)

        # Leak an 8-word verbatim quote from deliverables/story.md into SUMMARY.md
        sum_path = pdir / "SUMMARY.md"
        _w(sum_path, _r(sum_path) + "\nSample line: “Mara climbed the spiral iron stairs while winter spray” appears early.\n")
        _, res = self._val_json("spoiler-guard", 1)
        self.assertFalse(res["checks"]["mode_specific"])
        self.assertTrue(any("spoiler-free" in e.lower() for e in res["errors"]))

    def test_31_validate_deliverable_rejects_jargon_in_deliverables(self) -> None:
        pdir = self._proj("deliv-jargon")
        _w(pdir / "deliverables" / "story.md", "Mara climbed the stairs [from: 07 step 2] widening the departure gap.\n")
        _, res = self._val_json("deliv-jargon", 1)
        self.assertFalse(res["checks"]["jargon_clean"])

    # ------------------------------------------------------------------
    # 5. diff-edits tests
    # ------------------------------------------------------------------

    def test_32_diff_edits_clean_when_no_snapshots_or_no_changes(self) -> None:
        pdir = self._proj("diff-clean")
        c1, out1, _ = run_cli("diff-edits", "diff-clean", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c1, 0)
        self.assertIn("No post-handover edits detected", out1)

        # Create identical baseline snapshot in handed-over/
        (pdir / "handed-over").mkdir()
        _w(pdir / "handed-over" / "story.md", _r(pdir / "deliverables" / "story.md"))
        c2, out2, _ = run_cli("diff-edits", "diff-clean", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c2, 0)
        self.assertIn("No post-handover edits detected", out2)

    def test_33_diff_edits_detects_edits_formats_7_col_row_and_isolates_live_repo(self) -> None:
        pdir = self._proj("diff-active")
        (pdir / "handed-over").mkdir()
        _w(
            pdir / "handed-over" / "story.md",
            "Mara climbed the iron stairs slowly through the cold dark tower. [from: 07 step 3]\n"
            "She paused on the landing and listened to the wind.\n",
        )
        _w(pdir / "deliverables" / "story.md", "Mara ran up the stairs.\n")

        owner_ledger = self.tmp_path / "owner-edits.md"
        live_ledger = REPO_ROOT / "stages" / "owner-edits.md"
        live_before = live_ledger.read_bytes() if live_ledger.is_file() else None

        code, out, err = run_cli("diff-edits", "diff-active", "--projects-dir", str(self.projects_dir), "--owner-edits", str(owner_ledger))
        self.assertEqual(code, 0, err)
        self.assertIn("| diff-active |", out)
        self.assertIn("`[from: 07 step 3]`", out)
        self.assertIn("*watching*", out)
        self.assertTrue(owner_ledger.is_file())
        row_lines = [ln for ln in _r(owner_ledger).splitlines() if "diff-active" in ln]
        self.assertEqual(len(row_lines), 1)
        # Verify 7-column Markdown table row (8 pipe characters)
        self.assertEqual(row_lines[0].count("|"), 8)
        if live_before is not None:
            self.assertEqual(live_ledger.read_bytes(), live_before)

    # ------------------------------------------------------------------
    # 6. check-repo & subprocess CLI tests
    # ------------------------------------------------------------------

    def test_34_check_repo_passes_clean_synthetic_repo_and_skips_hidden_dot_dirs(self) -> None:
        syn_repo = self._repo("syn-repo")
        # Populate hidden top-level dot-directory with oversized file, binary, and broken link -> MUST be skipped
        hidden_dir = syn_repo / ".workspace_cache"
        hidden_dir.mkdir()
        _w(hidden_dir / "huge.md", "x" * 150_000 + "\n[broken](nope.md)\n")
        (hidden_dir / "book.epub").write_bytes(b"PK\x03\x04fake")

        _, res = self._check_repo_json(syn_repo, 0)
        self.assertTrue(res["ok"])
        self.assertTrue(all(res["checks"].values()))

    def test_35_check_repo_rejects_tampered_or_missing_frozen_theory(self) -> None:
        syn_repo = self._repo("frozen-tamper")
        bond = syn_repo / "sources" / "bond-theory.md"
        orig = bond.read_bytes()
        bond.write_bytes(orig + b" ")
        _, r1 = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r1["checks"]["frozen_theories"])

        # Restore bond, delete gap-theory
        bond.write_bytes(orig)
        (syn_repo / "sources" / "gap-theory-of-narrative.md").unlink()
        _, r2 = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r2["checks"]["frozen_theories"])

    def test_36_check_repo_rejects_100kb_text_file_and_ebook_binaries(self) -> None:
        syn_repo = self._repo("size-bin")
        big_file = _w(syn_repo / "docs" / "oversized.txt", "a" * 100_000)
        _, r1 = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r1["checks"]["file_size_ceiling"])
        big_file.unlink()

        for ext in (".epub", ".mobi", ".azw3", ".pdf"):
            bfile = syn_repo / "sources" / f"sample{ext}"
            bfile.write_bytes(b"%binary%")
            _, rb = self._check_repo_json(syn_repo, 1)
            self.assertFalse(rb["checks"]["no_ebook_binaries"], f"Failed to reject {ext}")
            bfile.unlink()

    def test_37_check_repo_rejects_legacy_clutter_and_stage_outputs(self) -> None:
        syn_repo = self._repo("clutter-repo")

        for root_file in ("27 Corrections.md", "22 Questions on draft.md", "StoryTest - project story.md"):
            p = _w(syn_repo / root_file, "legacy\n")
            _, r = self._check_repo_json(syn_repo, 1)
            self.assertFalse(r["checks"]["no_legacy_clutter"])
            p.unlink()

        for rel_dir in ("foundations", "iteration-data", ".githooks", ".claude/reviews", ".claude/agents"):
            d = syn_repo / rel_dir
            d.mkdir(parents=True, exist_ok=True)
            _, r = self._check_repo_json(syn_repo, 1)
            self.assertFalse(r["checks"]["no_legacy_clutter"], f"Failed to reject {rel_dir}")
            d.rmdir()

        (syn_repo / "stages" / "01-brief-and-premise" / "output").mkdir()
        _, rs = self._check_repo_json(syn_repo, 1)
        self.assertFalse(rs["checks"]["no_stage_outputs"])

    def test_38_check_repo_validates_markdown_links_and_anchors_ignoring_fences_and_inline_code(self) -> None:
        syn_repo = self._repo("links-repo")
        doc = _w(
            syn_repo / "docs" / "links.md",
            "# Links Test\n\n"
            "Valid link: [Charter](../CLAUDE.md#core-workflow)\n"
            "Inline code ignored: `[example](missing.md#no-anchor)`\n"
            "<!-- Commented link ignored: [old](deleted.md) -->\n\n"
            "```markdown\n"
            "[fenced example](also-missing.md#nope)\n"
            "```\n",
        )
        self._check_repo_json(syn_repo, 0)

        # Plant broken heading anchor
        _w(doc, "# Links\n\n[Bad Anchor](../CLAUDE.md#nonexistent-section)\n")
        _, r_anc = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r_anc["checks"]["markdown_links"])

        # Plant broken relative file target
        _w(doc, "# Links\n\n[Missing File](../stages/no-such-file.md)\n")
        _, r_fil = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r_fil["checks"]["markdown_links"])

    def test_39_check_repo_rejects_multi_agent_directives_and_to_confirm_and_cli_exit_codes(self) -> None:
        syn_repo = self._repo("entrypoints-repo")

        claude_md = syn_repo / "CLAUDE.md"
        orig_claude = _r(claude_md)
        for directive in (
            "Nobody grades their own work.",
            "Critique must be run by an agent that did not write it.",
            "Spawn critics, one agent each, none of whom wrote the target.",
        ):
            _w(claude_md, orig_claude + f"\n{directive}\n")
            _, r = self._check_repo_json(syn_repo, 1)
            self.assertFalse(r["checks"]["single_agent_entrypoints"])
        _w(claude_md, orig_claude)

        _w(syn_repo / "_config" / "writer.md", "# Writer\n\n- **Audience**: *to confirm*\n")
        _, rw = self._check_repo_json(syn_repo, 1)
        self.assertFalse(rw["checks"]["single_agent_entrypoints"])

        # Verify real OS subprocess exit codes 0, 1, and 2
        self.assertEqual(run_subprocess("check-jargon", str(RESEARCH_DOC), "--json").returncode, 0)
        self.assertEqual(run_subprocess("clean-view", str(self.tmp_path / "does-not-exist.md")).returncode, 1)
        self.assertEqual(run_subprocess("init", "bad-cli-call-missing-mode").returncode, 2)

    # ------------------------------------------------------------------
    # 7. Challenger Iteration-1 Regression Tests (C1-D1..D10 & C2-D1..D5)
    # ------------------------------------------------------------------

    def test_40_c1_d1_status_and_validate_reject_empty_zero_byte_state_md(self) -> None:
        pdir = self._proj("empty-state")
        for empty_payload in ("", "   \n\t\n"):
            _w(pdir / "STATE.md", empty_payload)
            _, sdata = self._status_json("empty-state", 1)
            self.assertFalse(sdata["ok"])
            self.assertGreaterEqual(len(sdata["errors"]), 5)
            self.assertGreaterEqual(len(sdata["warnings"]), 3)

            _, vdata = self._val_json("empty-state", 1)
            self.assertFalse(vdata["ok"])
            self.assertFalse(vdata["checks"]["status_cold_resume"])

    def test_41_c1_d2_clean_view_preserves_prose_between_html_comments_and_catches_spoiler_leak(self) -> None:
        story_text = (
            "<!-- Stage 07 scene note --> Mara stepped onto the wet pier at midnight.\n\n"
            "Three paragraphs of vital story prose live here.\n"
            "She unlocked the iron boathouse and found the missing brass compass.\n\n"
            "<!-- standalone a --> <!-- standalone b -->\n\n"
            "The lantern flickered out. <!-- trailing beat note -->\n"
        )
        src = _w(self.tmp_path / "cv-wipe.md", story_text)
        rc, out, err = run_cli("clean-view", str(src))
        self.assertEqual(rc, 0, err)
        self.assertNotIn("<!--", out)
        self.assertIn("Mara stepped onto the wet pier at midnight.", out)
        self.assertIn("Three paragraphs of vital story prose live here.", out)
        self.assertIn("She unlocked the iron boathouse and found the missing brass compass.", out)
        self.assertIn("The lantern flickered out.", out)

        # Compounded Spoiler-Free draft probe (P3.5d): HTML comments on draft-v2.md must NOT blind 8-gram check
        pdir = self._proj("commented-spoiler", spoiler_free=True)
        (pdir / "deliverables" / "story.md").unlink()
        _w(pdir / "artifacts" / "draft-v2.md", story_text)
        sum_path = pdir / "SUMMARY.md"
        _w(sum_path, _r(sum_path) + "\nKey beat: She unlocked the iron boathouse and found the missing brass compass.\n")
        _, vres = self._val_json("commented-spoiler", 1)
        self.assertFalse(vres["checks"]["mode_specific"])
        self.assertTrue(any("spoiler-free" in e.lower() for e in vres["errors"]))

    def test_42_c1_d3_clean_view_preserves_spaces_around_quotes_and_inline_italics(self) -> None:
        cases = [
            ("*Brought in at stage 01. [from: 01 step 3]*", "*Brought in at stage 01.*"),
            ("*[from: 01 step 3] Brought in at stage 01.*", "*Brought in at stage 01.*"),
            ('"Run," [from: 06-dialogue] she said.', '"Run," she said.'),
            ('She said, [from: 06-dialogue] "Run."', 'She said, "Run."'),
            ("“Wait,” [from: 06-dialogue] he whispered.", "“Wait,” he whispered."),
            ("He whispered, [from: 06-dialogue] “Wait.”", "He whispered, “Wait.”"),
            ("She held the *lantern* [from: 05-world] steady.", "She held the *lantern* steady."),
            ("She held a [from: 05-world] *lantern* steady.", "She held a *lantern* steady."),
            ('*She froze,* [from: 06-beat] *"Who is there?"*', '*She froze,* *"Who is there?"*'),
        ]
        src = _w(self.tmp_path / "cv-quotes.md", "\n\n".join(inp for inp, _ in cases) + "\n")
        rc, out, err = run_cli("clean-view", str(src))
        self.assertEqual(rc, 0, err)
        self.assertEqual([ln for ln in out.splitlines() if ln.strip()], [exp for _, exp in cases])

    def test_43_c1_d4_active_artifact_table_stale_status_populates_stale_set_and_blocks_deliverable(self) -> None:
        pdir = self._proj("stale-table-bypass")
        st_path = pdir / "STATE.md"
        _w(
            st_path,
            _r(st_path).replace(
                "| Draft | `artifacts/draft-v2.md` | `artifacts/brief-v2.md` | active |",
                "| Draft | `artifacts/draft-v1.md` | `artifacts/brief-v1.md` | stale |",
            ),
        )
        # Touch upstream brief-v2.md newer than draft-v2.md to confirm no contradictory warning+error in status
        base_ns = (pdir / "artifacts" / "draft-v2.md").stat().st_mtime_ns
        os.utime(pdir / "artifacts" / "brief-v2.md", ns=(base_ns + 2_000_000_000, base_ns + 2_000_000_000))

        _, sdata = self._status_json("stale-table-bypass", 0)
        self.assertTrue(sdata["ok"])
        self.assertEqual(sdata["errors"], [])
        self.assertGreaterEqual(len(sdata["warnings"]), 1)

        _, vdata = self._val_json("stale-table-bypass", 1)
        self.assertFalse(vdata["ok"])
        self.assertFalse(vdata["checks"]["status_cold_resume"])
        self.assertTrue(any("stale" in e.lower() for e in vdata["errors"]))

    def test_44_c1_d5_recommendation_requires_why_not_for_every_rejected_proposal(self) -> None:
        pdir = self._proj("rec-partial-whynot")
        props = pdir / "PROPOSALS.md"
        orig = _r(props)
        rec_idx = orig.index("## Recommended Choice")
        knobs_idx = orig.index("## What We Assumed")

        # Explains Why Not Proposal 2 (even mentioning Proposal 1 in body), but omits Why Not Proposal 3
        partial_rec = (
            "## Recommended Choice — Why This and Why Not the Others\n\n"
            "- **Recommended Path**: **Proposal 1** anchors the emotional cost immediately.\n"
            "- **Why Not the Other Proposals as the Primary Recommendation**:\n"
            "  - **Why Not Proposal 2**: Unlike Proposal 1, Surveyor Hale shifts focus onto harbor politics.\n"
            "- **When You Should Pick an Alternative Instead**:\n"
            "  - **Pick Proposal 2 instead if**: You want sharp two-person dialogue tension.\n"
            "  - **Pick Proposal 3 instead if**: You prefer an investigative maritime puzzle.\n\n"
        )
        _w(props, orig[:rec_idx] + partial_rec + orig[knobs_idx:])
        _, vres = self._val_json("rec-partial-whynot", 1)
        self.assertFalse(vres["checks"]["proposals_structure"])
        self.assertTrue(any("proposal 3" in e.lower() for e in vres["errors"]))

        # Hybrid primary recommendation: requires Why Not for all 3 standalone proposals
        hybrid_incomplete = (
            "## Recommended Choice — Why This and Why Not the Others\n\n"
            "- **Recommended Path**: A **Hybrid** combining Proposal 1's opening ledger with Proposal 2's dawn launch.\n"
            "- **Why Not Proposal 1**: Pure Proposal 1 lacks an arriving human foil at dawn.\n"
            "- **Why Not Proposal 2**: Pure Proposal 2 loses the quiet grief of the solitary opening watch.\n"
            "- **Pick Proposal 3 instead if**: You want a technical bell-buoy bearing puzzle.\n\n"
        )
        _w(props, orig[:rec_idx] + hybrid_incomplete + orig[knobs_idx:])
        self._val_json("rec-partial-whynot", 1)

        hybrid_complete = hybrid_incomplete.replace(
            "- **Pick Proposal 3 instead if**:",
            "- **Why Not Proposal 3**: Delaying the bearing code keeps the first half too emotionally cool.\n"
            "- **Pick Proposal 3 instead if**:",
        )
        _w(props, orig[:rec_idx] + hybrid_complete + orig[knobs_idx:])
        self._val_json("rec-partial-whynot", 0)

    def test_45_c1_d6_comparison_table_rejects_3_criteria_rows_even_with_proposal_mentions_in_cells(self) -> None:
        pdir = self._proj("table-3row-bypass")
        props = pdir / "PROPOSALS.md"
        orig = _r(props)
        tbl_start = orig.index("| Criterion |")
        tbl_end = orig.index("\n\n## Proposal 1:")

        sneaky_3row = (
            "| Criterion | Baseline | Proposal 1 | Proposal 2 | Proposal 3 |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Grip | Slow | Proposal 1 dread | Proposal 2 duel | Proposal 3 puzzle |\n"
            "| Bond | Mild | Proposal 1 loyalty | Proposal 2 bluff | Proposal 3 inquiry |\n"
            "| Payoff | Quiet | Proposal 1 sacrifice | Proposal 2 exposure | Proposal 3 rescue |"
        )
        _w(props, orig[:tbl_start] + sneaky_3row + orig[tbl_end:])
        _, r1 = self._val_json("table-3row-bypass", 1)
        self.assertFalse(r1["checks"]["proposals_structure"])

        # Transposed table with 'Notes' metadata column and only 3 criteria columns must also fail
        sneaky_transposed = (
            "| Proposal | Notes | Reader Grip | Clarity | Payoff |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Proposal 1 | Solo | High | Numbers | Intimate |\n"
            "| Proposal 2 | Duel | Brisk | Subtext | Public |\n"
            "| Proposal 3 | Storm | Eerie | Bearings | Rescue |"
        )
        _w(props, orig[:tbl_start] + sneaky_transposed + orig[tbl_end:])
        _, r2 = self._val_json("table-3row-bypass", 1)
        self.assertFalse(r2["checks"]["proposals_structure"])

    def test_46_c1_d7_d8_blank_coordinates_and_delimiter_spacing_duplicate_coordinates(self) -> None:
        pdir = self._proj("coord-edge")
        props = pdir / "PROPOSALS.md"
        orig = _r(props)

        # C1-D7: Blank '- **Design-Space Coordinates**:' followed by '\n\n### Core Idea: Distinct Title'
        _w(
            props,
            orig.replace("- **Design-Space Coordinates**: Axis 1 = early reader warning; Axis 2 = personal family cover-up", "- **Design-Space Coordinates**:")
            .replace("### Core Idea\n\nLet the reader", "### Core Idea: Forged Ledger\n\nLet the reader"),
        )
        _, r7 = self._val_json("coord-edge", 1)
        self.assertFalse(r7["checks"]["proposals_distinctness"])

        # C1-D8: Duplicate coordinates disguised by '=' spacing, ':' vs '=', and bold/backtick formatting
        _w(
            props,
            orig.replace(
                "Axis 1 = early reader warning; Axis 2 = harbor board conspiracy",
                "**Axis 1**: early reader warning, `Axis 2`=personal family cover-up",
            ),
        )
        _, r8 = self._val_json("coord-edge", 1)
        self.assertFalse(r8["checks"]["proposals_distinctness"])

    def test_47_c1_d9_d10_empty_hybrid_heading_and_spoiler_free_summary_heading_leak(self) -> None:
        # C1-D9: 2-proposal binary-axis project with empty '### Hybrid Option' heading
        pdir = self._proj("empty-hybrid")
        _w(pdir / "PROPOSALS.md", self._binary_props(pdir, ""))
        _, r9 = self._val_json("empty-hybrid", 1)
        self.assertFalse(r9["checks"]["proposals_structure"])

        # C1-D10: Spoiler Free: true with >= 8-word verbatim quote placed inside a SUMMARY.md heading
        sf_dir = self._proj("heading-spoiler", spoiler_free=True)
        sum_p = sf_dir / "SUMMARY.md"
        _w(sum_p, _r(sum_p) + "\n### “Mara climbed the spiral iron stairs while winter spray”\n\nHigh-level structural note.\n")
        _, r10 = self._val_json("heading-spoiler", 1)
        self.assertFalse(r10["checks"]["mode_specific"])

    def test_48_c2_d1_check_jargon_markdown_verdicts_softwraps_hyphens_and_inline_emphasis(self) -> None:
        adversarial_snippets = [
            "- **Status**: Two Routes\n",
            "- **Status:** *held*\n",
            "- Status: `loose`\n",
            "Status: **idle**\n",
            "- **Provenance**: Asserted\n",
            "- **Provenance:** *fitted*\n",
            "Provenance: `built`\n",
            "| Scene 2 | **Status** | Two Routes |\n",
            "The opening paragraph widens the departure\ngap before the reader settles in.\n",
            "Scene three creates a withholding\ngap around the missing letter.\n",
            "We evaluated the scene using Fable\nSemantics to test every beat.\n",
            "This complaint does not\nbear yet on the opening chapter.\n",
            "The flashback is held\nif the ending remains tragic.\n",
            "Keeping the whole draft inside the context\nwindow avoids drift.\n",
            "Start by reading Layer\n0 before opening playbooks.\n",
            "Verdict on scene four — Status:\nTwo Routes.\n",
            "Verdict on world rule — Provenance:\nAsserted.\n",
            "Even on reread, anomalous\nsuspense keeps the storm tense.\n",
            "The scene opens a departure-gap on page one.\n",
            "The scene opens a *departure* *gap* or **withholding** gap.\n",
        ]
        probe_file = self.tmp_path / "adv_jargon.md"
        for snip in adversarial_snippets:
            _w(probe_file, "Clean intro line.\n" + snip)
            _, res = self._jargon_json(probe_file, expect_rc=1)
            viols = res["violations"]
            self.assertGreaterEqual(len(viols), 1, f"No violations for {snip!r}")
            self.assertEqual(viols[0]["line"], 2, f"Wrong line number for {snip!r}: {viols}")

        # Confirm zero false positives on natural literary prose and benign tables
        literary = _w(
            self.tmp_path / "literary.md",
            "# The Orchard Lease\n\n"
            "No one questioned the provenance of the chapel bell or the legal status of the orchard lease.\n"
            "A thin layer of frost coated the gap in the fence where two routes led down to the river.\n"
            "She held the lantern steady over the loose latch on an idle Sunday, grateful the fitted shutters\n"
            "her father built still stood.\n\n"
            "| Relic | Provenance | History |\n"
            "| --- | --- | --- |\n"
            "| Bell | Built in 1924 by local founders | Kept in tower |\n",
        )
        _, l_res = self._jargon_json(literary, expect_rc=0)
        self.assertEqual(l_res["violations"], [])

    def test_49_c2_d2_check_repo_catches_nested_dot_dir_violations_while_skipping_top_level_dot_dirs(self) -> None:
        syn_repo = self._repo("nested-dot-repo")
        # Top-level dot-dir is skipped
        top_hidden = syn_repo / ".local_scratch"
        top_hidden.mkdir()
        (top_hidden / "pirated.epub").write_bytes(b"ebook")
        _w(top_hidden / "huge.md", "x" * 120_000)
        self._check_repo_json(syn_repo, 0)

        # Nested dot-dir inside sources/ MUST be scanned and caught
        nested_hidden = syn_repo / "sources" / ".hidden_stash"
        nested_hidden.mkdir()
        epub_p = nested_hidden / "pirated.epub"
        epub_p.write_bytes(b"ebook")
        _, r1 = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r1["checks"]["no_ebook_binaries"])
        epub_p.unlink()

        _w(nested_hidden / "oversized.md", "y" * 105_000)
        _, r2 = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r2["checks"]["file_size_ceiling"])

    def test_50_c2_d3_check_repo_commonmark_link_precedence_titles_multiline_and_underscore_anchors(self) -> None:
        syn_repo = self._repo("cm-links-repo")
        _w(syn_repo / "docs" / "targets.md", "# Targets\n\n## _Italic_ and __Bold__ Section\n\nText.\n\n## Tool workflow_tool_v2\n\nText.\n")
        probe = syn_repo / "docs" / "probe.md"

        # 1. Valid double-backtick span, paren-in-title link, and GFM underscore-emphasis + intraword-underscore anchors
        _w(
            probe,
            "# Probe\n\n"
            "Double backtick: `` `[fake](missing.md)` ``.\n"
            'Paren in title: [Charter](../CLAUDE.md "Charter (Single-Agent)").\n'
            "Emphasis anchor: [Underscore](targets.md#italic-and-bold-section).\n"
            "Intraword anchor: [Tool](targets.md#tool-workflow_tool_v2).\n",
        )
        self._check_repo_json(syn_repo, 0)

        # 2. Unclosed `<!--` in inline code MUST NOT swallow subsequent real broken link
        _w(probe, "Doc explains stripping `<!--` tags.\n\n[Swallowed](totally-missing-file.md)\n\n<!-- comment -->\n")
        _, r_ic = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r_ic["checks"]["markdown_links"])

        # 3. Unclosed `<!--` inside fenced code block MUST NOT invert fence tracking
        _w(probe, "```html\n<!-- unclosed comment in fence\n```\n\n[After Fence](missing-after-fence.md)\n\n<!-- end -->\n")
        _, r_fc = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r_fc["checks"]["markdown_links"])

        # 4. Multiline link label MUST be extracted and validated
        _w(probe, "# Wrapped\n\n[Broken Link\nWrapped Across Lines](missing-wrapped.md)\n")
        _, r_ml = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r_ml["checks"]["markdown_links"])

    def test_51_c2_d4_d5_check_repo_multiline_entrypoint_directives_to_confirm_and_invalid_utf8_json(self) -> None:
        syn_repo = self._repo("ep-utf8-repo")

        wf = syn_repo / "WORKFLOW.md"
        orig_wf = _r(wf)
        _w(wf, orig_wf + "\nEach check must be run by an agent\nthat did not write it.\n")
        _, r1 = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r1["checks"]["single_agent_entrypoints"])
        _w(wf, orig_wf)

        cl = syn_repo / "CLAUDE.md"
        orig_cl = _r(cl)
        _w(cl, orig_cl + "\nNobody grades\ntheir own work.\n")
        _, r2 = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r2["checks"]["single_agent_entrypoints"])
        _w(cl, orig_cl)

        wr = syn_repo / "_config" / "writer.md"
        orig_wr = _r(wr)
        _w(wr, "# Writer\n\n- **Tone**: *To  Confirm*\n")
        _, r3 = self._check_repo_json(syn_repo, 1)
        self.assertFalse(r3["checks"]["single_agent_entrypoints"])
        _w(wr, orig_wr)

        # C2-D5: Invalid UTF-8 bytes in CLAUDE.md and frozen-files.txt must still emit valid JSON with --json
        cl.write_bytes(b"# Charter\nInvalid byte: \xff\xfe\n")
        proc_ep = run_subprocess("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(proc_ep.returncode, 1)
        ep_json = json.loads(proc_ep.stdout)
        self.assertFalse(ep_json["ok"])
        self.assertFalse(ep_json["checks"]["single_agent_entrypoints"])
        _w(cl, orig_cl)

        manifest = syn_repo / ".claude" / "skills" / "error-correction" / "frozen-files.txt"
        manifest.write_bytes(b"\xff\xfecorrupt manifest\n")
        proc_mf = run_subprocess("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(proc_mf.returncode, 1)
        mf_json = json.loads(proc_mf.stdout)
        self.assertFalse(mf_json["ok"])
        self.assertFalse(mf_json["checks"]["frozen_theories"])

    # ------------------------------------------------------------------
    # 8. Challenger Iteration-2 Regression Tests (C3-D1..D7 & C4-D1..D5)
    # ------------------------------------------------------------------

    def _ck(self, sl: str, rc: int, k: str) -> bool:
        return self._val_json(sl, rc)[1]["checks"][k]

    def _ml(self, rp: Path) -> bool:
        return self._check_repo_json(rp, 1)[1]["checks"]["markdown_links"]

    def test_52_c3_d1_recommendation_rejects_over_because_spillover_and_choose_if(self) -> None:
        pp = self._proj("c3-d1-rec") / "PROPOSALS.md"
        base = _r(pp)
        r0, k0 = base.index("## Recommended Choice"), base.index("## What We Assumed")
        P1, P2, P3 = "Proposal 1", "Proposal 2", "Proposal 3"
        hdr, R = "## Recommended Choice — Why This and Why Not the Others\n\n", "- **Recommended Path**: "
        p1 = f"{hdr}{R}**{P1}** anchors Mara's grief on page one.\n"
        w2, w3 = f"- **Why Not {P2}**: ", f"- **Why Not {P3}**: "
        alt = f"- **Pick {P2} instead if**: You want sharp dialogue.\n- **Pick {P3} instead if**: You prefer a maritime puzzle.\n\n"
        for nm, br in (
            ("d5d", f"{hdr}{R}We recommend **{P1}** over {P2} and {P3} because it anchors Mara's grief on page one.\n{alt}"),
            ("d5e", f"{hdr}{R}**{P1}** wins on emotional weight even though it sacrifices a large cast, unlike {P2} and {P3}.\n{alt}"),
            ("d5f", f"{hdr}{R}**{P1}** anchors grief early.\n{w2}Hale crowds out Mara's private reckoning.\n- **Choose {P3} if**: You prefer a solitary maritime puzzle where Mara lacks a confidant.\n\n"),
            ("taut", f"{p1}{w2}{P2} was not chosen.\n{w3}{P3} was not selected as the primary recommendation.\n{alt}"),
            ("act_taut", f"{p1}{w2}We ruled out {P2} as primary.\n{w3}{P3} was passed over for the primary slot.\n{alt}"),
            ("zbleed", f"{hdr}{R}{P1} anchors grief early.\n- **Why Not**:\n\n{P2} and {P3} are the other proposals we drafted in this workspace.\n{alt}"),
            ("in_fav", f"{p1}{w2}We ruled out {P2} as our primary choice.\n{w3}We rejected {P3} in favor of {P1}.\n{alt}"),
            ("chose_ov", f"{p1}{w2}We chose {P1} over {P2}.\n{w3}We preferred {P1} over {P3}.\n{alt}"),
            ("neg_no_alt", f"{p1}{w2}We did not pick {P2}. {P2} shifts focus onto harbor politics and crowds out Mara's grief.\n{w3}We ruled out {P3} because delaying the ledger reveal keeps the opening procedural.\n\n"),
            ("pass_taut", f"{p1}{w2}{P1} was chosen over {P2}.\n{w3}{P1} was selected instead of {P3}.\n{alt}"),
            ("went_pri", f"{p1}{w2}We went with {P1} over {P2}.\n{w3}We picked {P1} as our primary choice.\n{alt}"),
            ("hyb_curly", f"{p1}{w2}We rejected {P2} in favor of the hybrid.\n{w3}We didn\u2019t choose {P3}.\n{alt}"),
        ):
            with self.subTest(bad=nm):
                _w(pp, base[:r0] + br + base[k0:])
                self.assertFalse(self._ck("c3-d1-rec", 1, "proposals_structure"))
        for nm, gr in (
            ("prose", f"{hdr}We recommend {P1} as the strongest path because showing the altered tide entry early binds shipwreck danger to Mara's grief.\n\nWe rejected {P2} and {P3} as primary options because {P2} shifts focus onto harbor politics while {P3} keeps the opening third too procedural.\n\nChoose {P2} if you want brisk dialogue tension, or pick {P3} instead if you prefer a seamanship puzzle.\n\n"),
            ("orig", base[r0:k0]),
            ("zreset", f"{hdr}{R}{P1} anchors Mara's grief on page one.\n- **When You Should Pick an Alternative**: Pick {P2} instead if you want sharp dialogue, or {P3} for a maritime puzzle.\n\n{P2} shifts focus onto harbor politics and crowds out Mara's private reckoning, while {P3} delays the central emotional turn until the storm breaks.\n\n"),
            ("act_rsn", f"{p1}{w2}We ruled out {P2} as primary because it shifts focus onto harbor politics.\n{w3}{P3} was passed over for the primary slot since it delays the storm turn.\n{alt}"),
            ("neg_bul", f"{p1}{w2}We didn't choose {P2} because Hale crowds out Mara's grief.\n{w3}We did not pick {P3} because delaying the reveal keeps the opening procedural.\n{alt}"),
            ("neg_pr", f"{hdr}We recommend {P1} because it binds shipwreck danger to Mara's grief.\n\nWe did not choose {P2} because it shifts focus onto politics, and we didn\u2019t pick {P3} because it keeps the opening procedural.\n\nChoose {P2} if you want sharp dialogue, or pick {P3} instead if you prefer a puzzle.\n\n"),
        ):
            with self.subTest(good=nm):
                _w(pp, base[:r0] + gr + base[k0:])
                self.assertTrue(self._ck("c3-d1-rec", 0, "proposals_structure"))

    def test_53_c3_d2_spoiler_free_catches_single_and_curly_quoted_leaks(self) -> None:
        sf = self._proj("c3-d2-spoil", spoiler_free=True)
        st, sp = sf / "deliverables" / "story.md", sf / "SUMMARY.md"
        _w(st, _r(st) + "\n'Keep the brass lantern lit until the ferry clears the shoal,' Mara whispered.\n")
        bs, mc = _r(sp), "Mara climbed the spiral iron stairs while winter"
        self.assertEqual(workflow_tool.normalize_words_for_overlap("Inside Tomas's 'salt-stained' \u2018ledger\u2019"), ["inside", "tomas's", "salt", "stained", "ledger"])
        _w(sp, bs + "\nTone centers on Tomas's ledger without reproducing any draft lines.\n")
        self._val_json("c3-d2-spoil", 0)
        for nm, lk in (
            ("curly", f"\n### \u2018{mc} spray\u2019\n"),
            ("straight", f"\nOpening: '{mc}' sets mood.\n"),
            ("quote", "\nKey quote: 'Keep the brass lantern lit until the ferry clears the shoal' sets stakes.\n"),
            ("cmt", "\nOpening: Mara climbed the spiral <!-- note --> iron stairs while winter.\n"),
            ("apos", "\nNote: 'Inside the brass desk drawer lay Tomas's salt-stained tide' opens act one.\n"),
        ):
            with self.subTest(case=nm):
                _w(sp, bs + lk)
                _, res = self._val_json("c3-d2-spoil", 1)
                self.assertFalse(res["checks"]["mode_specific"])
                self.assertTrue(any("spoiler-free" in e.lower() for e in res["errors"]))

    def test_54_c3_d3_comparison_table_rejects_blank_rows_bad_delim_and_merged_header(self) -> None:
        pp = self._proj("c3-d3-tbl") / "PROPOSALS.md"
        base = _r(pp)
        t0, t1 = base.index("| Criterion |"), base.index("\n\n## Proposal 1:")
        hdr, sep = "| Criterion | Baseline | Proposal 1 | Proposal 2 | Proposal 3 |\n", "| --- | --- | --- | --- | --- |\n"
        r1, r2 = "| Grip | Slow | Dread | Duel | Puzzle |\n", "| Bond | Mild | Loyal | Bluff | Shared |\n"
        r34 = "| Clarity | Flash | Ink | Duel | Buoy |\n| Payoff | Quiet | Burn | Expose | Rescue |"
        for nm, tbl in (
            ("blank_pad", f"{hdr}{sep}{r1}| | | | | |\n| | | | | |\n| | | | | |"),
            ("colon_del", f"{hdr}| : | ::: | --- | --- | --- |\n{r1}{r2}{r34}"),
            ("merged_hdr", "| Criterion | Notes | Summary | Proposal 1 / Proposal 2 / Proposal 3 |\n| --- | --- | --- | --- |\n| Grip | a | b | c |\n| Bond | a | b | c |\n| Clarity | a | b | c |\n| Cost | a | b | c |"),
            ("blank_tr", f"| Proposal | Grip | Bond | Clarity | Payoff |\n{sep}| Proposal 1 | Dread | Loyal | Ink | Burn |\n| Proposal 2 | Duel |  | Subtext | Expose |\n| Proposal 3 | Puzzle | Shared | Buoy | Rescue |"),
            ("blank_std", f"{hdr}{sep}{r1}| Bond | | | | |\n{r34}"),
            ("dup_std", f"{hdr}{sep}{r1}| **Grip** | Mild | Loyal | Bluff | Shared |\n| *Grip* | Flash | Ink | Duel | Buoy |\n| `Grip` | Quiet | Burn | Expose | Rescue |"),
            ("dup_tr", f"| Proposal | Grip | **Grip** | *Grip* | `Grip` |\n{sep}| Proposal 1 | Dread | Loyal | Ink | Burn |\n| Proposal 2 | Duel | Bluff | Subtext | Expose |\n| Proposal 3 | Puzzle | Inquiry | Buoy | Rescue |"),
            ("space_del", f"{hdr}| - - - | : - : | --- | --- | --- |\n{r1}{r2}{r34}"),
        ):
            with self.subTest(case=nm):
                _w(pp, base[:t0] + tbl + base[t1:])
                self.assertFalse(self._ck("c3-d3-tbl", 1, "proposals_structure"))

    def test_55_c3_d4_coordinates_reject_empty_or_placeholder_axis_values(self) -> None:
        pp = self._proj("c3-d4-coords") / "PROPOSALS.md"
        base, orig = _r(pp), "Axis 1 = early reader warning; Axis 2 = personal family cover-up"
        for bad in ("Axis 1 = ; Axis 2 = ", "Axis 1: , Axis 2: early", "Axis 1 = <pole>; Axis 2 = board"):
            with self.subTest(coords=bad):
                _w(pp, base.replace(orig, bad))
                self.assertFalse(self._ck("c3-d4-coords", 1, "proposals_distinctness"))

    def test_56_c3_d5_comment_heading_and_dash_stubs_rejected_across_workspace(self) -> None:
        hyb = self._proj("c3-d5-hyb")
        ht = self._binary_props(hyb, "{BODY}")
        _w(hyb / "PROPOSALS.md", ht.replace("{BODY}", "Combine Proposal 1's opening ledger discovery with Proposal 2's arriving surveyor at dawn."))
        self._val_json("c3-d5-hyb", 0)
        for nm, stub in (("cmt", "<!-- fill hybrid later -->"), ("hdr", "#### Blending Notes"), ("dash", "---")):
            with self.subTest(surface="hybrid", case=nm):
                _w(hyb / "PROPOSALS.md", ht.replace("{BODY}", stub))
                self.assertFalse(self._ck("c3-d5-hyb", 1, "proposals_structure"))

        ws = self._proj("c3-d5-ws")
        sp, dp, np = ws / "SUMMARY.md", ws / "DECISIONS.md", ws / "NOTES.md"
        os_, od, on, es = _r(sp), _r(dp), _r(np), "Executive Summary of the Story"
        self.assertTrue(workflow_tool.contains_placeholder("```markdown\n```"))
        for nm, body in (
            ("cmt", "<!-- empty -->"), ("hdr", "## Overview"), ("dash", "---"),
            ("bq_h", "> ## Executive Overview of the Story"), ("t_bc", f"- [ ] **{es}:**"),
            ("bq_bc", f"> - **{es}:**"), ("pl_tbl", "Field Name | Reader Effect | Notes\n--- | --- | ---"),
            ("sx2", f"{es}\n---"), ("bq_sx2", f"> {es}\n> ---"),
        ):
            with self.subTest(surface="summary", case=nm):
                _w(sp, f"# Executive Summary\n\n{body}\n")
                self.assertFalse(self._ck("c3-d5-ws", 1, "request_and_notes"))
        for ok_s in ("Mara weighs the torn ledger before dawn.\n\n---\n", "> Mara weighs the torn ledger before dawn.\n---\n"):
            _w(sp, f"# Executive Summary\n\n{ok_s}")
            self.assertTrue(self._ck("c3-d5-ws", 0, "request_and_notes"))
        _w(sp, os_)

        tt = "Trades away a late whodunit twist in exchange for sustained emotional tension."
        for nm, bd in (("dash", od.replace(tt, "\u2014")), ("cmt", od.replace(tt, "<!-- todo -->")), ("hdr", "# Decisions\n\n## Decision 1: One\n\n### Details\n\n## Decision 2: Two\n\n### Details\n"), ("dup1", od.replace("## Decision 2:", "## Decision 1:"))):
            with self.subTest(surface="decisions", case=nm):
                _w(dp, bd)
                self.assertFalse(self._ck("c3-d5-ws", 1, "decisions_contrastive"))
        _w(dp, od)

        for nm, (a, b) in (("cmt", ("<!-- c -->", "<!-- c -->")), ("hdr", ("### Details", "### Scope")), ("dash", ("---", "\u2014"))):
            with self.subTest(surface="notes", case=nm):
                _w(np, f"# Notes\n\n## Pinned Request & Hard Constraints\n\n{a}\n\n## Working Assumptions\n\n{b}\n")
                self.assertFalse(self._status_json("c3-d5-ws", 1)[1]["ok"])
                self.assertFalse(self._ck("c3-d5-ws", 1, "status_cold_resume"))
        _w(np, on)

    def test_57_c3_d6_critique_lenses_reject_empty_bold_colon_bullets(self) -> None:
        notes = self._proj("c3-d6-lens") / "NOTES.md"
        orig = _r(notes)
        for nm, pat, rep in (("empty_bc", r"(- \*\*Goal Check)\*\*:[^\n]+", r"\1:**"), ("cmt_tl", r"(- \*\*Cold Reader)\*\*:[^\n]+", r"\1:** <!-- pending -->"), ("dash_tl", r"(- \*\*Craft & Counterfactual)\*\*:[^\n]+", "\\1:** \u2014")):
            with self.subTest(case=nm):
                _w(notes, re.sub(pat, rep, orig))
                self.assertFalse(self._ck("c3-d6-lens", 1, "iteration_rounds_and_lenses"))

        l0, hdr = orig.index("## Iteration & Critique Ledger"), "## Iteration & Critique Ledger\n\n### Round 1\n\n"
        r2 = "\n\n### Round 2\n\nRevisions converged across both brief and scene draft.\n"
        lh = "Goal Check | Cold Reader | Craft & Counterfactual | Plain-Language & Why-Not"
        g, c, f, l = lh.split(" | ")
        pl_rows = f"{c} | Opening mood works\n{f} | Cutting ledger breaks stakes\n{l} | Everyday English used"
        for nm, tbl in (
            ("blank6", f"| Round | {lh} | Revisions Made |\n| --- | --- | --- | --- | --- | --- |\n| 1 | | | | | |"),
            ("sp6", f"| Round | {lh} | **Revisions Made** |\n| - - - | - - - | - - - | - - - | - - - | - - - |\n| 1 | | | | | |"),
            ("hdronly", f"| Round | {lh} | Action Taken |"),
            ("blankpl", f"Lens | Findings\n--- | ---\n{g} | \n{pl_rows}"),
            ("bare_emp", f"{g}:\n{c}:\n{f}:\n{l}:\nRevisions Made:"),
            ("multi_r", f"Lens | Findings\n--- | ---\n{lh.replace(' | ', ', ')} | All clear overall"),
        ):
            with self.subTest(bad_tbl=nm):
                _w(notes, orig[:l0] + hdr + tbl + r2)
                self.assertFalse(self._ck("c3-d6-lens", 1, "iteration_rounds_and_lenses"))
        for nm, tbl in (
            ("ok5", f"| Round | {lh} |\n| --- | --- | --- | --- | --- |\n| Round 1 | Prompt honored | Opening mood works | Cutting ledger breaks stakes | Everyday English used |"),
            ("okpl", f"Lens | Findings\n--- | ---\n{g} | Prompt honored\n{pl_rows}"),
            ("okbare", f"{g}:\nPrompt honored.\n{c}:\nOpening mood works.\n{f}:\nCutting ledger breaks stakes.\n{l}:\nEveryday English used."),
        ):
            with self.subTest(good_tbl=nm):
                _w(notes, orig[:l0] + hdr + tbl + r2)
                self.assertTrue(self._ck("c3-d6-lens", 0, "iteration_rounds_and_lenses"))

    def test_58_c3_d7_critique_ledger_rejects_duplicate_round_1_headings(self) -> None:
        notes = self._proj("c3-d7-rnd") / "NOTES.md"
        _w(notes, _r(notes).replace("### Round 2", "### Round 1"))
        _, res = self._val_json("c3-d7-rnd", 1)
        self.assertFalse(res["checks"]["iteration_rounds_and_lenses"])
        self.assertTrue(any("duplicate" in e.lower() for e in res["errors"]))

    def test_59_c4_d1_no_redos_on_unclosed_links_headings_or_trace_markers(self) -> None:
        repo, tp = self._repo("redos-repo"), self.tmp_path
        ls = "stages/09-revision/references/" + ("very-long-segment-" * 4) + "guide.md"
        _w(repo / "docs" / "redos.md", f"## Section [Draft]({ls}\n\nSee [Reference]({ls} for details).\n" + ("<!-- note " * 4000) + "\n")
        _w(repo / "docs" / "htag.md", "# Intro\n\n[Intro](#intro)\n\n## <a" + " " * 16000 + "X\n")
        wm = repo / "_config" / "writer.md"
        _w(wm, _r(wm) + "\n" + "*" * 16000 + "\n")
        def _fast(fn):
            t = time.process_time()
            r = fn()
            self.assertLess(time.process_time() - t, 0.5)
            return r
        _fast(lambda: self._check_repo_json(repo, 0))
        _fast(lambda: self._jargon_json(_w(tp / "uf.md", ("[from: note " * 4000) + "\n"), expect_rc=0))
        self.assertEqual(_fast(lambda: run_cli("clean-view", str(_w(tp / "uc.md", ("<!-- note " * 4000) + "\n"))))[0], 0)
        for nm, txt, exp in (
            ("stray", ("--> " * 10000) + "<!-- real -->\nVisible.\n", "Visible."),
            ("inln", "word <!-- c --> next\n" * 4000, "word next\n"),
            ("step", ("step a --> step b\n" * 4000) + "<!-- trailing note -->\n", "step a --> step b\n"),
            ("fsp", "[from:" + " " * 16000 + "X\n[ok]\n", "[ok]\n"),
            ("c3d1", ("<!-- x\n" * 8000) + "--> trailing\n", "trailing\n"),
            ("c4d2", ("<!--\n" * 4000) + "--> X\n", "X\n"),
        ):
            with self.subTest(cv=nm):
                rc, out, _ = _fast(lambda: run_cli("clean-view", str(_w(tp / f"{nm}.md", txt))))
                self.assertEqual(rc, 0)
                self.assertIn(exp, out)
                self.assertNotIn("<!--", out)
        self.assertEqual(workflow_tool.clean_view_text("a<!-- 1 --><!-- 2 -->b\na<!-- 1 --> <!-- 2 -->b\nword <!-- 1 --><!-- 2 --> next\n**<!-- x -->**\n"), "ab\na b\nword next\n")
        for nm, pfx in (("f", "[from:"), ("s", "status:"), ("p", "provenance:"), ("t", "standing:")):
            with self.subTest(jargon=nm):
                _fast(lambda: self._jargon_json(_w(tp / f"j_{nm}.md", pfx + " " * 16000 + "X\n"), expect_rc=0))
        ml = _w(tp / "ml.md", ("LLM " * 16000) + "\n")
        self.assertEqual(len(_fast(lambda: workflow_tool.scan_file_for_jargon(ml, "ml.md"))), 16000)
        _, jr = _fast(lambda: self._jargon_json(_w(tp / "ml4.md", ("LLM " * 4000) + "\n"), expect_rc=1))
        self.assertEqual(len(jr["violations"]), 4000)
        rw = self._proj("redos-ws")
        _w(rw / "STATE.md", "| Key | " + " " * 1000 + "X\n- **Next Action** a" + " " * 16000 + "b\nNext Action: a" + " " * 16000 + "b\n" + _r(rw / "STATE.md"))
        _fast(lambda: self._status_json("redos-ws", 0))
        _w(rw / "NOTES.md", _r(rw / "NOTES.md").replace("### Round 1\n", "### Round 1\n- **Goal Check** " + " " * 8000 + "X\n", 1))
        _w(rw / "PROPOSALS.md", _r(rw / "PROPOSALS.md").replace("## What We Assumed", "Note" + " " * 8000 + "X. Proposal 2 " + ("recommend " * 2000) + "X. " + ("Proposal 2 was rejected " * 2000) + "X.\n\n## What We Assumed", 1))
        _fast(lambda: self._val_json("redos-ws", 0))
        self.assertFalse(_fast(lambda: workflow_tool._has_hybrid("## a" + " " * 16000 + "b\n")))
        wt = workflow_tool
        self.assertFalse(_fast(lambda: wt._has_hybrid(" " * 32000 + "X\n")))
        self.assertIsNone(_fast(lambda: wt._GRP_L.search("Proposals 1" + ", Proposal 2" * 4000 + " X.")))
        self.assertEqual(len(_fast(lambda: wt.parse_stale_set("## Stale\n- " + "a" * 32000))), 1)
        self.assertEqual(_fast(lambda: wt.parse_active_artifact_rows("## Active Artifact\n| X | `a-v2.md` | " + "non-" * 8000 + " |"))[0][1], [])

    def test_60_c4_d2_check_jargon_underscores_snake_case_table_colon_quotes_blockquotes(self) -> None:
        probe = self.tmp_path / "c4_d2.md"
        for snip in (
            "Avoid _LLM_, __subagent__, _ICM_, _sha256_, _Popperian_, _fabula_, _syuzhet_, _diegetic_, _parasocial_, _codomain_, _regex_, _heuristic_.\n",
            "Scene opens a _departure gap_ and departure _gap_.\n",
            "Uses __Claude Fable Semantics__, _context window_, _anomalous suspense_, _held if_, _does not bear yet_.\n",
            "- __Status__: Two Routes\n", "- **Status**: _held_\n", "- _Status_: _loose_\n",
            "- __Provenance__: __Asserted__\n", "- __Standing__: _bears_\n",
            "Leaked departure_gap, context_window, edit_signature, and iceberg_ratio identifiers.\n",
            "| **Status:** | Two Routes |\n", "| Provenance: | *asserted* |\n",
            '- **Status**: "Two Routes"\n', "- **Provenance**: 'asserted'\n", "- **Status**: \u201cTwo Routes\u201d\n",
            "> The opening paragraph widens the departure\n> gap before the reader settles.\n",
            ">> Nested quote widens the withholding\n>> gap on page two.\n",
            "Wrapped italic widens the departure\n*gap* on page two.\n",
        ):
            with self.subTest(snip=snip.strip()):
                _w(probe, "Clean first line.\n" + snip)
                self.assertEqual(self._jargon_json(probe, expect_rc=1)[1]["violations"][0]["line"], 2)
        lit = _w(self.tmp_path / "lit_underscore.md", "No one doubted the _provenance_ of the bell, her _standing_ ashore, or the __status__ of the lease.\nShe _held_ the rope--if barely--over the _loose_ plank on an _idle_ afternoon, and _bears_ the cost.\n> They spoke before departure\n>\n> Gap in the wall was mended.\n| Relic | Provenance | Notes |\n| --- | --- | --- |\n| Bell | Built in 1924 by founders | Intact |\n")
        self.assertEqual(self._jargon_json(lit, expect_rc=0)[1]["violations"], [])

    def test_61_c4_d3_check_repo_bracket_colon_prose_and_multiline_links(self) -> None:
        repo = self._repo("c4-d3-links")
        doc = _w(repo / "docs" / "c4_d3.md", "# Stage Guide\n\n[Stage 01]: Read the user's request carefully before drafting.\n[Note]: Always protect frozen theories.\n")
        self._check_repo_json(repo, 0)
        for nm, bd in (("ref", "# Ref\n\n[broken-ref]:\n  missing.md\n"), ("inln", "# Inline\n\n[Broken](\n  missing.md\n)\n")):
            with self.subTest(case=nm):
                _w(doc, bd)
                self.assertFalse(self._ml(repo))

    def test_62_c4_d4_check_repo_gfm_code_span_angle_and_underscore_anchors(self) -> None:
        repo = self._repo("c4-d4-gfm")
        dd = repo / "docs"
        anc = _w(dd / "a.md", '# GFM\n\n## `_config/writer.md` Defaults\n\nT.\n\n## Non-Blocking _config Defaults\n\nT.\n\n## Project Workspace `projects/<slug>/`\n\nT.\n\n## The `__init__` Helper\n\nT.\n\nCode: `<a id="fake"></a>`.\n')
        cal = _w(dd / "c.md", "# C\n\n- [W](a.md#_configwritermd-defaults)\n- [C](a.md#non-blocking-_config-defaults)\n- [P](a.md#project-workspace-projectsslug)\n- [I](a.md#the-__init__-helper)\n")
        self._check_repo_json(repo, 0)
        _w(cal, "# C\n\n[F](a.md#fake)\n")
        self.assertFalse(self._ml(repo))
        _w(anc, _r(anc) + "\n<!--\n## Ghost ATX\n\nGhost Setext\n============\n-->\n")
        for g in ("#ghost-atx", "#ghost-setext"):
            with self.subTest(ghost=g):
                _w(cal, f"# C\n\n[G](a.md{g})\n")
                self.assertFalse(self._ml(repo))

    def test_63_c4_d5_check_repo_4_space_list_fences_no_fp_or_comment_bleed(self) -> None:
        repo = self._repo("c4-d5-fence")
        doc = _w(repo / "docs" / "lf.md", "# LF\n\n- Step:\n\n    ```markdown\n    First para.\n\n    [Ex](nonexistent.md)\n    ```\n")
        self._check_repo_json(repo, 0)
        _w(doc, "# LF2\n\n- HTML:\n\n    ```html\n    <!-- unclosed\n\n    still fenced\n    ```\n\n[Broken](missing.md)\n\n<!-- close -->\n")
        self.assertFalse(self._ml(repo))

    def test_64_w2_c1_d1_fence_isolation_across_notes_decisions_and_proposals(self) -> None:
        sn = "fence-iso"
        ws = self._proj(sn)
        np, dp, pp, sp = ws / "NOTES.md", ws / "DECISIONS.md", ws / "PROPOSALS.md", ws / "STATE.md"
        on, od, op, os_, ih, fm = _r(np), _r(dp), _r(pp), _r(sp), "## Iteration & Critique Ledger", "```markdown\n"
        l0 = on.index(ih)
        _w(np, f"{on[:l0]}{ih}\n\n{fm}{on[l0 + len(ih) + 1:]}\n```\n")
        self.assertFalse(self._ck(sn, 1, "iteration_rounds_and_lenses"))
        _w(np, f"# Notes\n\n## Pinned Request & Hard Constraints\n\n{fm}Pinned.\n```\n\n## Working Assumptions\n\n{fm}Assumed.\n```\n")
        self.assertFalse(self._status_json(sn, 1)[1]["ok"])
        _w(np, on)
        d2 = od.index("## Decision 2:")
        _w(dp, f"{od[:d2]}{fm}{od[d2:].strip()}\n```\n")
        self.assertFalse(self._ck(sn, 1, "decisions_contrastive"))
        _w(dp, od)
        t0, t1 = op.index("| Criterion |"), op.index("\n\n## Proposal 1:")
        _w(pp, f"{op[:t0]}{fm}{op[t0:t1]}\n```{op[t1:]}")
        self.assertFalse(self._ck(sn, 1, "proposals_structure"))
        w0, w1 = op.index("  - **Why Not Proposal 2**"), op.index("- **When You Should Pick")
        _w(pp, f"{op[:w0]}{fm}{op[w0:w1].rstrip()}\n```\n{op[w1:]}")
        self.assertFalse(self._ck(sn, 1, "proposals_structure"))
        _w(pp, op)
        nst = os_.replace("## Stale Artifacts\n\n- None", f"## Stale Artifacts\n\n- None\n\n{fm}- `brief-v2.md`\n```").replace("## Active Artifact Versions\n\n", f"## Active Artifact Versions\n\n{fm}| Ex | `artifacts/missing-v1.md` | `request.md` | active |\n```\n\n")
        self.assertIn(f"{fm}- `brief-v2.md`", nst)
        self.assertIn("missing-v1.md", nst)
        _w(sp, nst)
        self.assertTrue(self._ck(sn, 0, "status_cold_resume"))

    def test_65_w2_c1_d4_slug_traversal_rejected_and_dir_not_active_artifact(self) -> None:
        pdir, es = self._proj("valid-base"), "../outside-escape"
        esc = populate_valid_completed_project(self.tmp_path, "outside-escape")
        _w(esc / "STATE.md", _r(esc / "STATE.md").replace("outside-escape", es))
        (esc / "handed-over").mkdir(exist_ok=True)
        _w(esc / "handed-over" / "story.md", "Baseline.\n")
        _w(esc / "deliverables" / "story.md", "Edited.\n")
        self.assertFalse(self._status_json(es, 1)[1]["ok"])
        self.assertFalse(self._val_json(es, 1)[1]["ok"])
        oe, pd_ = self.tmp_path / "blocked-oe.md", str(self.projects_dir)
        de = lambda s: run_cli("diff-edits", s, "--projects-dir", pd_, "--owner-edits", str(oe))[0]
        self.assertEqual(de(es), 1)
        self.assertFalse(oe.exists())
        (self.projects_dir / "sibling-link").symlink_to(pdir)
        self.assertEqual(de("sibling-link"), 1)
        self.assertEqual(run_cli("init", "sibling-link", "--mode", "new-story", "--projects-dir", pd_, "--templates-dir", str(TEMPLATES_DIR), "--force")[0], 1)
        self.assertFalse(oe.exists())
        (pdir / "handed-over").mkdir(exist_ok=True)
        ext, ho, dl = _w(self.tmp_path / "outside_secret.md", "Secret.\n"), pdir / "handed-over" / "story.md", pdir / "deliverables" / "story.md"
        ho.symlink_to(ext)
        self.assertEqual(de("valid-base"), 0)
        self.assertFalse(oe.exists())
        ho.unlink()
        _w(ho, "Different.\n")
        dl.unlink()
        dl.symlink_to(ext)
        self.assertEqual(de("valid-base"), 0)
        self.assertFalse(oe.exists())
        st_p = pdir / "STATE.md"
        _w(st_p, _r(st_p).replace("`artifacts/brief-v2.md`", "`artifacts`", 1))
        self.assertFalse(self._status_json("valid-base", 1)[1]["ok"])


if __name__ == "__main__":
    unittest.main()
