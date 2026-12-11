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
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
TEMPLATES_DIR = REPO_ROOT / "templates"
RESEARCH_DOC = REPO_ROOT / "docs" / "research-foundations.md"
WORKFLOW_TOOL_PATH = SCRIPT_DIR / "workflow_tool.py"

sys.path.insert(0, str(SCRIPT_DIR))
import workflow_tool  # noqa: E402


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
        "init",
        slug,
        "--mode",
        mode,
        "--request",
        "Write a tense coastal mystery about a lighthouse keeper who finds her late brother's logbook.",
        "--projects-dir",
        str(projects_dir),
        "--templates-dir",
        str(TEMPLATES_DIR),
    ]
    if spoiler_free:
        flags.append("--spoiler-free")
    if chronology_known:
        flags.append("--chronology-known")
    code, _, err = run_cli(*flags)
    if code != 0:
        raise RuntimeError(f"init failed: {err}")

    pdir = projects_dir / slug
    (pdir / "artifacts" / "brief-v1.md").write_text("# Brief v1\nInitial coastal brief.\n", encoding="utf-8")
    (pdir / "artifacts" / "brief-v2.md").write_text("# Brief v2\nTightened coastal brief.\n", encoding="utf-8")
    (pdir / "artifacts" / "draft-v1.md").write_text(
        "# Draft v1\nMara climbed the iron stairs carrying the salt-stained ledger under her wool coat.\n",
        encoding="utf-8",
    )
    (pdir / "artifacts" / "draft-v2.md").write_text(
        "# Draft v2\nMara climbed the spiral iron stairs while winter spray rattled the lantern panes above.\n"
        "Inside the brass desk drawer lay Tomas's salt-stained tide ledger open to November fourteenth.\n",
        encoding="utf-8",
    )
    (pdir / "deliverables" / "story.md").write_text(
        "# The Harbor Lantern\n\n"
        "Mara climbed the spiral iron stairs while winter spray rattled the lantern panes above.\n"
        "Inside the brass desk drawer lay Tomas's salt-stained tide ledger open to November fourteenth.\n",
        encoding="utf-8",
    )

    sf_str = "true" if spoiler_free else "false"
    ck_str = "true" if chronology_known else "false"
    (pdir / "STATE.md").write_text(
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
        encoding="utf-8",
    )

    (pdir / "NOTES.md").write_text(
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
        encoding="utf-8",
    )

    (pdir / "PROPOSALS.md").write_text(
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
        encoding="utf-8",
    )

    (pdir / "DECISIONS.md").write_text(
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
        encoding="utf-8",
    )

    (pdir / "SUMMARY.md").write_text(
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
        encoding="utf-8",
    )
    return pdir


def create_minimal_valid_repo(root: Path) -> None:
    """Populate a miniature valid repository tree inside root for check-repo tests."""
    (root / "sources").mkdir(parents=True, exist_ok=True)
    (root / ".claude" / "skills" / "error-correction").mkdir(parents=True, exist_ok=True)
    (root / "_config").mkdir(parents=True, exist_ok=True)
    (root / "docs").mkdir(parents=True, exist_ok=True)
    (root / "templates").mkdir(parents=True, exist_ok=True)
    (root / "stages" / "01-brief-and-premise").mkdir(parents=True, exist_ok=True)

    manifest_lines = ["# Frozen owner theories\n"]
    for idx, rel in enumerate(workflow_tool.REQUIRED_FROZEN_THEORIES, start=1):
        content = f"# Theory {idx}\nOriginal narrative theory content #{idx}.\n".encode("utf-8")
        fpath = root / rel
        fpath.write_bytes(content)
        sha = hashlib.sha256(content).hexdigest()
        manifest_lines.append(f"{sha}  {rel}  added abc000{idx}\n")

    (root / ".claude" / "skills" / "error-correction" / "frozen-files.txt").write_text(
        "".join(manifest_lines), encoding="utf-8"
    )
    (root / "README.md").write_text(
        "# StoryTest\n\nSee [CLAUDE.md](CLAUDE.md#core-workflow) and [Research](docs/guide.md#recommended-choice-why-this).\n",
        encoding="utf-8",
    )
    (root / "CLAUDE.md").write_text(
        "# Single-Agent Charter\n\n## Core Workflow\n\nFollow [WORKFLOW.md](WORKFLOW.md) and [CONTEXT.md](CONTEXT.md).\n",
        encoding="utf-8",
    )
    (root / "WORKFLOW.md").write_text(
        "# Workflow\n\nRun stages sequentially using [how-stages-work.md](stages/how-stages-work.md).\n",
        encoding="utf-8",
    )
    (root / "CONTEXT.md").write_text("# Router\n\nRoute requests to [Stage 01](stages/01-brief-and-premise/CONTEXT.md).\n", encoding="utf-8")
    (root / "_config" / "writer.md").write_text("# Writer Defaults\n\n- **Default Length**: 2,500 words\n", encoding="utf-8")
    (root / "stages" / "how-stages-work.md").write_text("# How Stages Work\n\nSingle assistant clean-room passes.\n", encoding="utf-8")
    (root / "stages" / "01-brief-and-premise" / "CONTEXT.md").write_text("# Stage 01\n\nPin `request.md`.\n", encoding="utf-8")
    (root / "docs" / "guide.md").write_text(
        "# Guide\n\n## Recommended Choice — Why This\n\nRead [Implied World](../sources/implied-world-theory.md).\n",
        encoding="utf-8",
    )
    (root / "templates" / "STATE.md").write_text("# State Template\n\nPin `request.md` and `NOTES.md`.\n", encoding="utf-8")


class WorkflowToolTestSuite(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.projects_dir = self.tmp_path / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # ------------------------------------------------------------------
    # 1. init & status tests
    # ------------------------------------------------------------------

    def test_01_init_scaffolds_workspace_and_immediately_passes_status(self) -> None:
        code, _, err = run_cli(
            "init",
            "my-story",
            "--mode",
            "new-story",
            "--request",
            "A botanist discovers an orchard that blooms only during eclipses.",
            "--projects-dir",
            str(self.projects_dir),
            "--templates-dir",
            str(TEMPLATES_DIR),
        )
        self.assertEqual(code, 0, err)
        pdir = self.projects_dir / "my-story"
        expected_entries = {
            "request.md", "STATE.md", "NOTES.md", "DECISIONS.md",
            "OPEN_QUESTIONS.md", "PROPOSALS.md", "SUMMARY.md",
            "artifacts", "critiques", "revisions", "deliverables",
        }
        self.assertEqual({p.name for p in pdir.iterdir()}, expected_entries)
        self.assertEqual(
            (pdir / "request.md").read_text(encoding="utf-8"),
            "A botanist discovers an orchard that blooms only during eclipses.\n",
        )

        # status MUST pass immediately after init
        s_code, s_out, _ = run_cli("status", "my-story", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(s_code, 0, s_out)
        s_data = json.loads(s_out)
        self.assertTrue(s_data["ok"])
        self.assertEqual(s_data["slug"], "my-story")
        self.assertEqual(s_data["mode"], "new-story")
        self.assertEqual(s_data["round"], 1)
        self.assertEqual(s_data["max_rounds"], 3)
        self.assertEqual(s_data["errors"], [])

        # validate-deliverable MUST fail immediately after init (round 1 & unpopulated proposals)
        v_code, v_out, _ = run_cli(
            "validate-deliverable", "my-story", "--projects-dir", str(self.projects_dir), "--json"
        )
        self.assertEqual(v_code, 1)
        self.assertFalse(json.loads(v_out)["ok"])

    def test_02_init_without_request_still_passes_status_with_warning(self) -> None:
        code, _, _ = run_cli(
            "init", "seedless-run", "--mode", "craft-diagnosis",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        self.assertEqual(code, 0)
        s_code, s_out, _ = run_cli("status", "seedless-run", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(s_code, 0, s_out)
        s_data = json.loads(s_out)
        self.assertTrue(s_data["ok"])
        self.assertTrue(any("request.md" in w for w in s_data["warnings"]))

    def test_03_init_rejects_invalid_and_path_traversal_slugs(self) -> None:
        bad_slugs = ["", "../escape", "Bad_Slug", "UPPER", "a/b", "space slug", ".hidden"]
        for bad in bad_slugs:
            code, _, _ = run_cli(
                "init", bad, "--mode", "new-story",
                "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
            )
            self.assertNotEqual(code, 0, f"Expected failure for slug {bad!r}")
        # Leading hyphen passed after `--`
        code_dash, _, _ = run_cli(
            "init", "--mode", "new-story", "--projects-dir", str(self.projects_dir),
            "--templates-dir", str(TEMPLATES_DIR), "--", "-leading-dash",
        )
        self.assertNotEqual(code_dash, 0)
        # Invalid --max-rounds 0
        code_rounds, _, _ = run_cli(
            "init", "valid-slug", "--mode", "new-story", "--max-rounds", "0",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        self.assertEqual(code_rounds, 1)
        self.assertEqual(list(self.projects_dir.iterdir()), [])

    def test_04_init_refuses_overwrite_without_force_and_allows_force(self) -> None:
        run_cli(
            "init", "dup-slug", "--mode", "new-story", "--request", "First prompt",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        code2, _, _ = run_cli(
            "init", "dup-slug", "--mode", "revise-draft", "--request", "Second prompt",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        self.assertEqual(code2, 1)
        self.assertIn("First prompt", (self.projects_dir / "dup-slug" / "request.md").read_text(encoding="utf-8"))

        code3, _, _ = run_cli(
            "init", "dup-slug", "--mode", "revise-draft", "--request", "Second prompt", "--force",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        self.assertEqual(code3, 0)
        self.assertIn("Second prompt", (self.projects_dir / "dup-slug" / "request.md").read_text(encoding="utf-8"))

    def test_05_init_supports_request_file_and_all_four_modes(self) -> None:
        req_file = self.tmp_path / "seed.txt"
        req_file.write_text("Compare two endings of our station play.\n", encoding="utf-8")
        for idx, mode in enumerate(workflow_tool.VALID_MODES):
            slug = f"mode-{idx}"
            code, _, err = run_cli(
                "init", slug, "--mode", mode, "--request-file", str(req_file),
                "--run-mode", "interactive", "--max-rounds", "2", "--spoiler-free",
                "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
            )
            self.assertEqual(code, 0, err)
            s_code, s_out, _ = run_cli("status", slug, "--projects-dir", str(self.projects_dir), "--json")
            self.assertEqual(s_code, 0)
            info = json.loads(s_out)
            self.assertEqual(info["mode"], mode)
            self.assertEqual(info["max_rounds"], 2)

        # Missing request-file fails cleanly with exit 1
        bad_code, _, _ = run_cli(
            "init", "missing-req", "--mode", "new-story",
            "--request-file", str(self.tmp_path / "nonexistent.md"),
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        self.assertEqual(bad_code, 1)

    def test_06_status_rejects_raw_templates_and_invalid_state_fields(self) -> None:
        raw_dir = self.projects_dir / "raw-copy"
        raw_dir.mkdir(parents=True)
        for name in ("STATE.md", "NOTES.md"):
            (raw_dir / name).write_text((TEMPLATES_DIR / name).read_text(encoding="utf-8"), encoding="utf-8")
        code, out, _ = run_cli("status", "raw-copy", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(code, 1)
        data = json.loads(out)
        self.assertFalse(data["ok"])
        self.assertGreaterEqual(len(data["errors"]), 4)

        # Out-of-range round (4 / 3 and 0 / 3) & placeholder stage
        run_cli(
            "init", "bad-round", "--mode", "new-story", "--request", "Test",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        st_file = self.projects_dir / "bad-round" / "STATE.md"
        orig = st_file.read_text(encoding="utf-8")
        for bad_rep in (
            orig.replace("1 / 3", "4 / 3"),
            orig.replace("1 / 3", "0 / 3"),
            orig.replace("01-brief-and-premise", "<stage>"),
            orig.replace("unaided", "autopilot"),
        ):
            st_file.write_text(bad_rep, encoding="utf-8")
            c, _, _ = run_cli("status", "bad-round", "--projects-dir", str(self.projects_dir))
            self.assertEqual(c, 1)

    def test_07_status_rejects_artifact_version_monotonicity_gaps(self) -> None:
        run_cli(
            "init", "ver-gap", "--mode", "new-story", "--request", "Test",
            "--projects-dir", str(self.projects_dir), "--templates-dir", str(TEMPLATES_DIR),
        )
        art = self.projects_dir / "ver-gap" / "artifacts"
        # v2 without v1
        (art / "draft-v2.md").write_text("v2 without v1\n", encoding="utf-8")
        c1, out1, _ = run_cli("status", "ver-gap", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c1, 1)
        self.assertTrue(any("v1" in e for e in json.loads(out1)["errors"]))

        # Add v1 so draft passes, then plant plot-v1 + plot-v3 missing plot-v2
        (art / "draft-v1.md").write_text("v1\n", encoding="utf-8")
        (art / "plot-v1.md").write_text("p1\n", encoding="utf-8")
        (art / "plot-v3.md").write_text("p3\n", encoding="utf-8")
        c2, out2, _ = run_cli("status", "ver-gap", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c2, 1)
        self.assertTrue(any("v2" in e for e in json.loads(out2)["errors"]))

    def test_08_status_detects_unmarked_stale_downstream_and_accepts_marked_stale(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="stale-check")
        art = pdir / "artifacts"
        # Fast alphabetical v1 creation (draft-v1 before world-v1 within microseconds) must NOT false-positive
        (art / "world-v1.md").write_text("w1\n", encoding="utf-8")
        (art / "world-v2.md").write_text("w2\n", encoding="utf-8")
        base_ns = (art / "draft-v2.md").stat().st_mtime_ns
        os.utime(art / "world-v2.md", ns=(base_ns + 500_000, base_ns + 500_000))  # +0.5ms (< 20ms tolerance)
        c_fast, out_fast, _ = run_cli("status", "stale-check", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c_fast, 0, out_fast)

        # Now modify upstream brief-v2.md +2 seconds AFTER downstream draft-v2.md without marking stale
        os.utime(art / "brief-v2.md", ns=(base_ns + 2_000_000_000, base_ns + 2_000_000_000))
        c_stale, out_stale, _ = run_cli("status", "stale-check", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c_stale, 1)
        self.assertTrue(any("stale" in e.lower() for e in json.loads(out_stale)["errors"]))

        # Mark draft-v2.md and world-v2.md stale in STATE.md -> status passes with warnings, validate-deliverable still fails
        st_path = pdir / "STATE.md"
        st_path.write_text(
            st_path.read_text(encoding="utf-8").replace("## Stale Artifacts\n\n- None", "## Stale Artifacts\n\n- `draft-v2.md`\n- `world-v2.md`"),
            encoding="utf-8",
        )
        c_marked, out_marked, _ = run_cli("status", "stale-check", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c_marked, 0, out_marked)
        self.assertGreaterEqual(len(json.loads(out_marked)["warnings"]), 1)

        v_marked, _, _ = run_cli("validate-deliverable", "stale-check", "--projects-dir", str(self.projects_dir))
        self.assertEqual(v_marked, 1)

    # ------------------------------------------------------------------
    # 2. clean-view tests
    # ------------------------------------------------------------------

    def test_09_clean_view_strips_all_from_tag_variants_and_preserves_italics(self) -> None:
        src = self.tmp_path / "draft-raw.md"
        src.write_text(
            "# Chapter One\n\n"
            "*Brought in at stage 01. [from: 01 step 3; request]*\n\n"
            "*Revised at stage 09.* [from: 09 step 4]\n\n"
            "[from: 03 step 4; standalone marker line]\n\n"
            "Elena crossed the courtyard [from: 06 step 2] before dawn. [from: 07\nstep 1]\n\n"
            "*She kept the key hidden.*\n",
            encoding="utf-8",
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
        src = self.tmp_path / "commented.md"
        src.write_text(
            "<!-- skill fingerprints: abc123 -->\n"
            "# Scene\n\n"
            "He opened <!-- internal staging note --> the iron gate.\n\n"
            "<!--\nMulti-line workshop metadata\nblock to remove\n-->\n\n"
            "Rain fell on the cobbles.\n",
            encoding="utf-8",
        )
        code, out, _ = run_cli("clean-view", str(src))
        self.assertEqual(code, 0)
        self.assertNotIn("<!--", out)
        self.assertIn("He opened the iron gate.", out)
        self.assertIn("Rain fell on the cobbles.", out)
        self.assertNotIn("\n\n\n", out)

    def test_11_clean_view_strips_verify_footer_preserving_verify_chapter_and_post_verify_h2(self) -> None:
        src = self.tmp_path / "verify-edge.md"
        out_file = self.tmp_path / "out" / "cleaned.md"
        src.write_text(
            "# Mystery Draft\n\n"
            "## Verify the Alibi\n\n"
            "Detective Lin checked the ferry ledger.\n\n"
            "## Verify [from: 08 step 1]\n\n"
            "### Internal Checks\n"
            "- Word count: 412\n\n"
            "## Appendix Note\n\n"
            "Kept post-verify H2 section.\n",
            encoding="utf-8",
        )
        code, _, _ = run_cli("clean-view", str(src), "--output", str(out_file))
        self.assertEqual(code, 0)
        cleaned = out_file.read_text(encoding="utf-8")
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
        clean_md = self.tmp_path / "clean.md"
        clean_md.write_text(
            "# Clean Story Notes\n\n"
            "The opening hook lands because she held the brass key, noticed a fingerprint on the glass, "
            "and stepped over a loose floorboard on an idle afternoon. He built the shed, wore a fitted coat, "
            "offered a small token of trust, and now bears the cost of that breach of trust.\n",
            encoding="utf-8",
        )
        code, out, _ = run_cli("check-jargon", str(clean_md), "--json")
        self.assertEqual(code, 0, out)
        res = json.loads(out)
        self.assertTrue(res["ok"])
        self.assertEqual(res["violations"], [])

    def test_13_check_jargon_catches_single_and_multiline_trace_brackets(self) -> None:
        f = self.tmp_path / "traces.md"
        f.write_text(
            "Line one clean.\n"
            "Line two leaks [from: 04 step 2; plot-worksheet].\n"
            "Line three wraps [from: 05\nstep 9] across lines.\n",
            encoding="utf-8",
        )
        code, out, _ = run_cli("check-jargon", str(f), "--json")
        self.assertEqual(code, 1)
        viols = json.loads(out)["violations"]
        self.assertEqual([v["line"] for v in viols], [2, 3])
        self.assertTrue(all("page" in v["suggestion"].lower() for v in viols))

    def test_14_check_jargon_catches_all_software_and_repo_process_terms(self) -> None:
        terms = [
            "LLM", "LLMs", "subagent", "subagents", "context window", "Layer 0", "Layer 3",
            "ICM", "sha256", "commit gate", "githook", "githooks", "review receipt",
            "regex", "heuristic", "proxy metric",
        ]
        for term in terms:
            f = self.tmp_path / "soft.md"
            f.write_text(f"This proposal mentions {term} directly.\n", encoding="utf-8")
            code, out, _ = run_cli("check-jargon", str(f), "--json")
            self.assertEqual(code, 1, f"Failed to catch {term!r}")
            self.assertGreaterEqual(len(json.loads(out)["violations"]), 1)

    def test_15_check_jargon_catches_semantics_and_verdict_codes_with_span_dedup(self) -> None:
        terms = [
            "Claude Fable Semantics", "Popperian", "edit-signature", "admitted edit",
            "codomain", "held if", "does not bear yet", "provenance: fitted",
            "provenance: built", "provenance: asserted", "status: held", "status: loose",
            "status: idle", "status: two routes", "standing: does not bear",
        ]
        for term in terms:
            f = self.tmp_path / "sem.md"
            f.write_text(f"Verdict note: {term} in scene two.\n", encoding="utf-8")
            code, out, _ = run_cli("check-jargon", str(f), "--json")
            self.assertEqual(code, 1, f"Failed to catch {term!r}")
            self.assertEqual(len(json.loads(out)["violations"]), 1)

        # Overlapping span deduplication: 'status: held if' must emit 1 violation, not 2
        dedup_f = self.tmp_path / "dedup.md"
        dedup_f.write_text("Choice verdict — status: held if the ending stays tragic.\n", encoding="utf-8")
        c_d, out_d, _ = run_cli("check-jargon", str(dedup_f), "--json")
        self.assertEqual(c_d, 1)
        self.assertEqual(len(json.loads(out_d)["violations"]), 1)

    def test_16_check_jargon_catches_all_insider_workshop_and_narratology_labels(self) -> None:
        terms = [
            "departure gap", "withholding gap", "perspective gap", "knowledge position",
            "terror rung", "horror rung", "dread rung", "suspense rung", "iceberg ratio",
            "value charge", "pivot word", "visible lever", "fabula", "syuzhet",
            "diegetic", "non-diegetic", "parasocial", "anomalous suspense", "`departure gap`",
        ]
        for term in terms:
            f = self.tmp_path / "workshop.md"
            f.write_text(f"The scene widens the {term} too early.\n", encoding="utf-8")
            code, out, _ = run_cli("check-jargon", str(f), "--json")
            self.assertEqual(code, 1, f"Failed to catch {term!r}")
            self.assertGreaterEqual(len(json.loads(out)["violations"]), 1)

    def test_17_check_jargon_project_workspace_scoping_and_missing_path(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="jargon-scope")
        # Raw user jargon in request.md and [from: ...] in internal artifacts/ must NOT trip workspace scan
        (pdir / "request.md").write_text("User wrote: fix the LLM departure gap in my draft.\n", encoding="utf-8")
        (pdir / "artifacts" / "draft-v2.md").write_text("Scene line. [from: 06 step 1]\n", encoding="utf-8")
        c_ok, out_ok, _ = run_cli("check-jargon", str(pdir), "--json")
        self.assertEqual(c_ok, 0, out_ok)

        # Planted jargon in deliverables/story.md MUST fail workspace scan
        (pdir / "deliverables" / "story.md").write_text("A sudden withholding gap appears.\n", encoding="utf-8")
        c_bad, out_bad, _ = run_cli("check-jargon", str(pdir), "--json")
        self.assertEqual(c_bad, 1)
        self.assertEqual(len(json.loads(out_bad)["violations"]), 1)

        # Missing target path fails with exit 1
        c_miss, _, _ = run_cli("check-jargon", str(self.tmp_path / "no-such-file.md"), "--json")
        self.assertEqual(c_miss, 1)

    def test_18_check_jargon_passes_owned_templates_and_research_foundations(self) -> None:
        code, out, _ = run_cli("check-jargon", str(TEMPLATES_DIR), str(RESEARCH_DOC), "--json")
        self.assertEqual(code, 0, out)
        self.assertTrue(json.loads(out)["ok"])

    # ------------------------------------------------------------------
    # 4. validate-deliverable & validate-project tests
    # ------------------------------------------------------------------

    def test_19_validate_deliverable_and_alias_pass_complete_project_and_both_table_orientations(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="full-pass")
        for subcmd in ("validate-deliverable", "validate-project"):
            code, out, _ = run_cli(subcmd, "full-pass", "--projects-dir", str(self.projects_dir), "--json")
            self.assertEqual(code, 0, out)
            res = json.loads(out)
            self.assertTrue(res["ok"])
            self.assertTrue(all(res["checks"].values()))

        # Swap comparison table to Proposals-as-rows x >= 4 criteria columns orientation -> must also pass
        props_path = pdir / "PROPOSALS.md"
        orig_props = props_path.read_text(encoding="utf-8")
        row_table = (
            "| Proposal | Reader Grip | Character Investment | Clarity | Ending Payoff |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Proposal 1 | Immediate dread | Deep family loyalty | Physical numbers | Intimate cost |\n"
            "| Proposal 2 | Spoken duel | Protective worry | Sharp subtext | Public exposure |\n"
            "| Proposal 3 | Storm puzzle | Shared inquiry | Sea bearings | Freighter rescue |"
        )
        old_tbl_start = orig_props.index("| Criterion |")
        old_tbl_end = orig_props.index("\n\n## Proposal 1:")
        props_path.write_text(orig_props[:old_tbl_start] + row_table + orig_props[old_tbl_end:], encoding="utf-8")
        c_alt, out_alt, _ = run_cli("validate-deliverable", "full-pass", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c_alt, 0, out_alt)

    def test_20_validate_deliverable_rejects_round_1_or_missing_critique_lens(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="round-fault")
        st = pdir / "STATE.md"
        orig_st = st.read_text(encoding="utf-8")
        st.write_text(orig_st.replace("2 / 3", "1 / 3"), encoding="utf-8")
        c1, out1, _ = run_cli("validate-deliverable", "round-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c1, 1)
        self.assertFalse(json.loads(out1)["checks"]["iteration_rounds_and_lenses"])
        st.write_text(orig_st, encoding="utf-8")

        # Remove Cold Reader lens from NOTES.md
        notes = pdir / "NOTES.md"
        notes.write_text(
            "\n".join(ln for ln in notes.read_text(encoding="utf-8").splitlines() if "Cold Reader" not in ln) + "\n",
            encoding="utf-8",
        )
        c2, out2, _ = run_cli("validate-deliverable", "round-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c2, 1)
        self.assertFalse(json.loads(out2)["checks"]["iteration_rounds_and_lenses"])

    def test_21_validate_deliverable_rejects_empty_request_or_missing_axes(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="notes-fault")
        (pdir / "request.md").write_text("", encoding="utf-8")
        c1, out1, _ = run_cli("validate-deliverable", "notes-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c1, 1)
        self.assertFalse(json.loads(out1)["checks"]["request_and_notes"])

        (pdir / "request.md").write_text("Restored request.\n", encoding="utf-8")
        notes = pdir / "NOTES.md"
        notes.write_text(notes.read_text(encoding="utf-8").replace("## Design-Space Axes", "## Deleted Section").replace("Axis 1", "Item 1").replace("Axis 2", "Item 2"), encoding="utf-8")
        c2, out2, _ = run_cli("validate-deliverable", "notes-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c2, 1)
        self.assertFalse(json.loads(out2)["checks"]["request_and_notes"])

    def test_22_validate_deliverable_rejects_one_or_two_proposals_without_binary_justification(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="count-fault")
        props = pdir / "PROPOSALS.md"
        txt = props.read_text(encoding="utf-8")
        # Cut Proposal 3 (leaving 2 proposals without binary_axis_justification + Hybrid)
        cut_p3 = txt[: txt.index("## Proposal 3:")] + txt[txt.index("## Recommended Choice"):]
        cut_p3 = cut_p3.replace("Proposal 3", "Proposal 2")
        props.write_text(cut_p3, encoding="utf-8")
        c2, out2, _ = run_cli("validate-deliverable", "count-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c2, 1)
        self.assertFalse(json.loads(out2)["checks"]["proposals_structure"])

        # Cut Proposal 2 as well (leaving only 1 proposal) -> always rejected
        cut_p2 = cut_p3[: cut_p3.index("## Proposal 2:")] + cut_p3[cut_p3.index("## Recommended Choice"):]
        props.write_text(cut_p2, encoding="utf-8")
        c1, _, _ = run_cli("validate-deliverable", "count-fault", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c1, 1)

    def test_23_validate_deliverable_accepts_binary_axis_with_justification_and_hybrid_only(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="binary-fallback")
        notes = pdir / "NOTES.md"
        notes.write_text(
            notes.read_text(encoding="utf-8")
            + "\n- **binary_axis_justification**: The brought-in flash scene hinges on one irreversible binary fork (burn the letter vs. read it aloud).\n",
            encoding="utf-8",
        )
        props = pdir / "PROPOSALS.md"
        txt = props.read_text(encoding="utf-8")
        # Keep Proposals 1 & 2, remove Proposal 3 column/section, and add ### Hybrid Option
        two_prop_txt = (
            "# Story Proposals & Comparative Trade-Offs\n\n"
            "## Putting the Pieces Together\n\nBinary fork synthesis with hybrid option.\n\n"
            "## Side-by-Side Comparison\n\n"
            "| Criterion | Proposal 1 | Proposal 2 |\n"
            "| --- | --- | --- |\n"
            "| Tension | High | Medium |\n"
            "| Clarity | Immediate | Gradual |\n"
            "| Character bond | Intimate | Formal |\n"
            "| Ending cost | Irreversible | Open |\n\n"
            + txt[txt.index("## Proposal 1:") : txt.index("## Proposal 3:")]
            + "### Hybrid Option\n\n"
            "Combine Proposal 1's early forged-sounding discovery with Proposal 2's arriving surveyor at dawn.\n\n"
            "## Recommended Choice — Why This and Why Not the Others\n\n"
            "- **Recommended Path**: Proposal 1 wins on emotional focus.\n"
            "- **Why Not Proposal 2**: Shifts focus away from Mara's private grief.\n"
            "- **Pick Proposal 2 instead if**: You want sharp two-person spoken confrontation.\n\n"
            "## What We Assumed & Easy Knobs to Turn\n\n"
            "- Single watch assumed; easy knob to shift era.\n"
        )
        props.write_text(two_prop_txt, encoding="utf-8")
        c_ok, out_ok, _ = run_cli("validate-deliverable", "binary-fallback", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c_ok, 0, out_ok)

        # Removing ### Hybrid Option MUST fail
        props.write_text(two_prop_txt.replace("### Hybrid Option", "### Extra Note"), encoding="utf-8")
        c_no_hyb, _, _ = run_cli("validate-deliverable", "binary-fallback", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c_no_hyb, 1)

    def test_24_validate_deliverable_rejects_homogenized_proposals_jaccard_ge_072(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="homog-fault")
        props = pdir / "PROPOSALS.md"
        txt = props.read_text(encoding="utf-8")
        p1_block = txt[txt.index("## Proposal 1:") : txt.index("## Proposal 2:")]
        # Duplicate Proposal 1 body into Proposal 2 with different coordinates
        p2_clone = (
            p1_block.replace("## Proposal 1: The Altered Tide Table", "## Proposal 2: The Inspector's Launch")
            .replace("Axis 2 = personal family cover-up", "Axis 2 = harbor board conspiracy")
        )
        homog_txt = txt[: txt.index("## Proposal 2:")] + p2_clone + txt[txt.index("## Proposal 3:") :]
        props.write_text(homog_txt, encoding="utf-8")
        code, out, _ = run_cli("validate-deliverable", "homog-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(code, 1)
        res = json.loads(out)
        self.assertFalse(res["checks"]["proposals_distinctness"])
        self.assertTrue(any("jaccard" in e.lower() for e in res["errors"]))

    def test_25_validate_deliverable_rejects_duplicate_axis_coordinates(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="dup-coords")
        props = pdir / "PROPOSALS.md"
        # Give Proposal 2 the exact same coordinates as Proposal 1 (reordered clauses)
        props.write_text(
            props.read_text(encoding="utf-8").replace(
                "Axis 1 = early reader warning; Axis 2 = harbor board conspiracy",
                "Axis 2 = personal family cover-up; Axis 1 = early reader warning",
            ),
            encoding="utf-8",
        )
        code, out, _ = run_cli("validate-deliverable", "dup-coords", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(code, 1)
        self.assertFalse(json.loads(out)["checks"]["proposals_distinctness"])

    def test_26_validate_deliverable_rejects_missing_proposal_parts_tradeoff_or_small_table(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="parts-fault")
        props = pdir / "PROPOSALS.md"
        orig = props.read_text(encoding="utf-8")

        # 1. Omit 'What You Give Up' trade-off from Proposal 1 heading
        props.write_text(
            orig.replace("### Why Choose This Over the Alternatives & What You Give Up", "### Why Choose This Over the Alternatives", 1),
            encoding="utf-8",
        )
        c1, _, _ = run_cli("validate-deliverable", "parts-fault", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c1, 1)

        # 2. Omit Concrete Sample subsection
        props.write_text(orig.replace("### Concrete Sample / Demonstration", "### Additional Notes", 1), encoding="utf-8")
        c2, _, _ = run_cli("validate-deliverable", "parts-fault", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c2, 1)

        # 3. Shrink Side-by-Side Comparison table to only 3 criteria rows (< 4 required)
        lines = orig.splitlines()
        shrunk = [ln for ln in lines if not ln.startswith("| Ending payoff") and not ln.startswith("| Scope of work")]
        props.write_text("\n".join(shrunk) + "\n", encoding="utf-8")
        c3, _, _ = run_cli("validate-deliverable", "parts-fault", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c3, 1)

    def test_27_validate_deliverable_rejects_incomplete_recommendation(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="rec-fault")
        props = pdir / "PROPOSALS.md"
        orig = props.read_text(encoding="utf-8")
        rec_idx = orig.index("## Recommended Choice")
        knobs_idx = orig.index("## What We Assumed")

        # Praises Proposal 1 only, omitting Proposal 2 & Proposal 3 Why-Not rationale
        bad_rec = (
            "## Recommended Choice — Why This and Why Not the Others\n\n"
            "We recommend Proposal 1 because it is vivid, emotional, and faithful to the prompt.\n\n"
        )
        props.write_text(orig[:rec_idx] + bad_rec + orig[knobs_idx:], encoding="utf-8")
        c1, out1, _ = run_cli("validate-deliverable", "rec-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c1, 1)
        self.assertFalse(json.loads(out1)["checks"]["proposals_structure"])

    def test_28_validate_deliverable_rejects_fewer_than_two_or_incomplete_decisions(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="dec-fault")
        dec = pdir / "DECISIONS.md"
        orig = dec.read_text(encoding="utf-8")

        # Only 1 decision
        dec.write_text(orig[: orig.index("## Decision 2:")], encoding="utf-8")
        c1, out1, _ = run_cli("validate-deliverable", "dec-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c1, 1)
        self.assertFalse(json.loads(out1)["checks"]["decisions_contrastive"])

        # 2 decisions but missing Trade-Off Accepted
        dec.write_text(orig.replace("**Trade-Off Accepted**", "**Minor Note**", 1), encoding="utf-8")
        c2, out2, _ = run_cli("validate-deliverable", "dec-fault", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c2, 1)
        self.assertFalse(json.loads(out2)["checks"]["decisions_contrastive"])

    def test_29_validate_deliverable_compare_drafts_chronology_guard(self) -> None:
        pdir = populate_valid_completed_project(
            self.projects_dir, slug="cmp-order", mode="compare-drafts", chronology_known=False
        )
        # Clean order-neutral comparison passes
        c_ok, _, _ = run_cli("validate-deliverable", "cmp-order", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c_ok, 0)

        sum_path = pdir / "SUMMARY.md"
        orig_sum = sum_path.read_text(encoding="utf-8")
        for phrase in (
            "The confession scene was cut from Draft B.",
            "Draft B restored from the earlier notebook.",
            "The story originally had a prologue.",
            "In the newer draft the pacing tightens.",
        ):
            sum_path.write_text(orig_sum + f"\n{phrase}\n", encoding="utf-8")
            c_bad, out_bad, _ = run_cli("validate-deliverable", "cmp-order", "--projects-dir", str(self.projects_dir), "--json")
            self.assertEqual(c_bad, 1, f"Failed to reject {phrase!r}")
            self.assertFalse(json.loads(out_bad)["checks"]["mode_specific"])

        # When Chronology Known is explicitly true, chronology references are permitted
        st = pdir / "STATE.md"
        st.write_text(st.read_text(encoding="utf-8").replace("Chronology Known**: false", "Chronology Known**: true"), encoding="utf-8")
        c_known, _, _ = run_cli("validate-deliverable", "cmp-order", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c_known, 0)

    def test_30_validate_deliverable_spoiler_free_8_word_verbatim_leak_guard(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="spoiler-guard", spoiler_free=True)
        # Clean non-quoting summary passes spoiler_free
        c_ok, _, _ = run_cli("validate-deliverable", "spoiler-guard", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c_ok, 0)

        # Leak an 8-word verbatim quote from deliverables/story.md into SUMMARY.md
        sum_path = pdir / "SUMMARY.md"
        orig_sum = sum_path.read_text(encoding="utf-8")
        sum_path.write_text(
            orig_sum + "\nSample line: “Mara climbed the spiral iron stairs while winter spray” appears early.\n",
            encoding="utf-8",
        )
        c_leak, out_leak, _ = run_cli("validate-deliverable", "spoiler-guard", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c_leak, 1)
        res = json.loads(out_leak)
        self.assertFalse(res["checks"]["mode_specific"])
        self.assertTrue(any("spoiler-free" in e.lower() for e in res["errors"]))

    def test_31_validate_deliverable_rejects_jargon_in_deliverables(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="deliv-jargon")
        (pdir / "deliverables" / "story.md").write_text(
            "Mara climbed the stairs [from: 07 step 2] widening the departure gap.\n", encoding="utf-8"
        )
        code, out, _ = run_cli("validate-deliverable", "deliv-jargon", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(code, 1)
        self.assertFalse(json.loads(out)["checks"]["jargon_clean"])

    # ------------------------------------------------------------------
    # 5. diff-edits tests
    # ------------------------------------------------------------------

    def test_32_diff_edits_clean_when_no_snapshots_or_no_changes(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="diff-clean")
        c1, out1, _ = run_cli("diff-edits", "diff-clean", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c1, 0)
        self.assertIn("No post-handover edits detected", out1)

        # Create identical baseline snapshot in handed-over/
        (pdir / "handed-over").mkdir()
        (pdir / "handed-over" / "story.md").write_text(
            (pdir / "deliverables" / "story.md").read_text(encoding="utf-8"), encoding="utf-8"
        )
        c2, out2, _ = run_cli("diff-edits", "diff-clean", "--projects-dir", str(self.projects_dir))
        self.assertEqual(c2, 0)
        self.assertIn("No post-handover edits detected", out2)

    def test_33_diff_edits_detects_edits_formats_7_col_row_and_isolates_live_repo(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="diff-active")
        (pdir / "handed-over").mkdir()
        (pdir / "handed-over" / "story.md").write_text(
            "Mara climbed the iron stairs slowly through the cold dark tower. [from: 07 step 3]\n"
            "She paused on the landing and listened to the wind.\n",
            encoding="utf-8",
        )
        (pdir / "deliverables" / "story.md").write_text("Mara ran up the stairs.\n", encoding="utf-8")

        owner_ledger = self.tmp_path / "owner-edits.md"
        live_ledger = REPO_ROOT / "stages" / "owner-edits.md"
        live_before = live_ledger.read_bytes() if live_ledger.is_file() else None

        code, out, err = run_cli(
            "diff-edits", "diff-active",
            "--projects-dir", str(self.projects_dir),
            "--owner-edits", str(owner_ledger),
        )
        self.assertEqual(code, 0, err)
        self.assertIn("| diff-active |", out)
        self.assertIn("`[from: 07 step 3]`", out)
        self.assertIn("*watching*", out)
        self.assertTrue(owner_ledger.is_file())
        row_lines = [ln for ln in owner_ledger.read_text(encoding="utf-8").splitlines() if "diff-active" in ln]
        self.assertEqual(len(row_lines), 1)
        # Verify 7-column Markdown table row (8 pipe characters)
        self.assertEqual(row_lines[0].count("|"), 8)
        if live_before is not None:
            self.assertEqual(live_ledger.read_bytes(), live_before)

    # ------------------------------------------------------------------
    # 6. check-repo & subprocess CLI tests
    # ------------------------------------------------------------------

    def test_34_check_repo_passes_clean_synthetic_repo_and_skips_hidden_dot_dirs(self) -> None:
        syn_repo = self.tmp_path / "syn-repo"
        create_minimal_valid_repo(syn_repo)
        # Populate hidden top-level dot-directory with oversized file, binary, and broken link -> MUST be skipped
        hidden_dir = syn_repo / ".workspace_cache"
        hidden_dir.mkdir()
        (hidden_dir / "huge.md").write_text("x" * 150_000 + "\n[broken](nope.md)\n", encoding="utf-8")
        (hidden_dir / "book.epub").write_bytes(b"PK\x03\x04fake")

        code, out, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(code, 0, out)
        res = json.loads(out)
        self.assertTrue(res["ok"])
        self.assertTrue(all(res["checks"].values()))

    def test_35_check_repo_rejects_tampered_or_missing_frozen_theory(self) -> None:
        syn_repo = self.tmp_path / "frozen-tamper"
        create_minimal_valid_repo(syn_repo)
        bond = syn_repo / "sources" / "bond-theory.md"
        orig = bond.read_bytes()
        bond.write_bytes(orig + b" ")
        c1, out1, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c1, 1)
        self.assertFalse(json.loads(out1)["checks"]["frozen_theories"])

        # Restore bond, delete gap-theory
        bond.write_bytes(orig)
        (syn_repo / "sources" / "gap-theory-of-narrative.md").unlink()
        c2, out2, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c2, 1)
        self.assertFalse(json.loads(out2)["checks"]["frozen_theories"])

    def test_36_check_repo_rejects_100kb_text_file_and_ebook_binaries(self) -> None:
        syn_repo = self.tmp_path / "size-bin"
        create_minimal_valid_repo(syn_repo)
        big_file = syn_repo / "docs" / "oversized.txt"
        big_file.write_text("a" * 100_000, encoding="utf-8")
        c1, out1, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c1, 1)
        self.assertFalse(json.loads(out1)["checks"]["file_size_ceiling"])
        big_file.unlink()

        for ext in (".epub", ".mobi", ".azw3", ".pdf"):
            bfile = syn_repo / "sources" / f"sample{ext}"
            bfile.write_bytes(b"%binary%")
            cb, outb, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
            self.assertEqual(cb, 1, f"Failed to reject {ext}")
            self.assertFalse(json.loads(outb)["checks"]["no_ebook_binaries"])
            bfile.unlink()

    def test_37_check_repo_rejects_legacy_clutter_and_stage_outputs(self) -> None:
        syn_repo = self.tmp_path / "clutter-repo"
        create_minimal_valid_repo(syn_repo)

        for root_file in ("27 Corrections.md", "22 Questions on draft.md", "StoryTest - project story.md"):
            p = syn_repo / root_file
            p.write_text("legacy\n", encoding="utf-8")
            c, out, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
            self.assertEqual(c, 1)
            self.assertFalse(json.loads(out)["checks"]["no_legacy_clutter"])
            p.unlink()

        for rel_dir in ("foundations", "iteration-data", ".githooks", ".claude/reviews", ".claude/agents"):
            d = syn_repo / rel_dir
            d.mkdir(parents=True, exist_ok=True)
            c, out, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
            self.assertEqual(c, 1, f"Failed to reject {rel_dir}")
            self.assertFalse(json.loads(out)["checks"]["no_legacy_clutter"])
            d.rmdir()

        stage_out = syn_repo / "stages" / "01-brief-and-premise" / "output"
        stage_out.mkdir()
        cs, outs, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(cs, 1)
        self.assertFalse(json.loads(outs)["checks"]["no_stage_outputs"])

    def test_38_check_repo_validates_markdown_links_and_anchors_ignoring_fences_and_inline_code(self) -> None:
        syn_repo = self.tmp_path / "links-repo"
        create_minimal_valid_repo(syn_repo)
        doc = syn_repo / "docs" / "links.md"
        doc.write_text(
            "# Links Test\n\n"
            "Valid link: [Charter](../CLAUDE.md#core-workflow)\n"
            "Inline code ignored: `[example](missing.md#no-anchor)`\n"
            "<!-- Commented link ignored: [old](deleted.md) -->\n\n"
            "```markdown\n"
            "[fenced example](also-missing.md#nope)\n"
            "```\n",
            encoding="utf-8",
        )
        c_ok, out_ok, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c_ok, 0, out_ok)

        # Plant broken heading anchor
        doc.write_text("# Links\n\n[Bad Anchor](../CLAUDE.md#nonexistent-section)\n", encoding="utf-8")
        c_anc, out_anc, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c_anc, 1)
        self.assertFalse(json.loads(out_anc)["checks"]["markdown_links"])

        # Plant broken relative file target
        doc.write_text("# Links\n\n[Missing File](../stages/no-such-file.md)\n", encoding="utf-8")
        c_fil, out_fil, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c_fil, 1)
        self.assertFalse(json.loads(out_fil)["checks"]["markdown_links"])

    def test_39_check_repo_rejects_multi_agent_directives_and_to_confirm_and_cli_exit_codes(self) -> None:
        syn_repo = self.tmp_path / "entrypoints-repo"
        create_minimal_valid_repo(syn_repo)

        claude_md = syn_repo / "CLAUDE.md"
        orig_claude = claude_md.read_text(encoding="utf-8")
        for directive in (
            "Nobody grades their own work.",
            "Critique must be run by an agent that did not write it.",
            "Spawn critics, one agent each, none of whom wrote the target.",
        ):
            claude_md.write_text(orig_claude + f"\n{directive}\n", encoding="utf-8")
            c, out, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
            self.assertEqual(c, 1)
            self.assertFalse(json.loads(out)["checks"]["single_agent_entrypoints"])
        claude_md.write_text(orig_claude, encoding="utf-8")

        writer_md = syn_repo / "_config" / "writer.md"
        writer_md.write_text("# Writer\n\n- **Audience**: *to confirm*\n", encoding="utf-8")
        cw, outw, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(cw, 1)
        self.assertFalse(json.loads(outw)["checks"]["single_agent_entrypoints"])

        # Verify real OS subprocess exit codes 0, 1, and 2
        proc_ok = run_subprocess("check-jargon", str(RESEARCH_DOC), "--json")
        self.assertEqual(proc_ok.returncode, 0)
        proc_fail = run_subprocess("clean-view", str(self.tmp_path / "does-not-exist.md"))
        self.assertEqual(proc_fail.returncode, 1)
        proc_arg_err = run_subprocess("init", "bad-cli-call-missing-mode")
        self.assertEqual(proc_arg_err.returncode, 2)

    # ------------------------------------------------------------------
    # 7. Challenger Iteration-1 Regression Tests (C1-D1..D10 & C2-D1..D5)
    # ------------------------------------------------------------------

    def test_40_c1_d1_status_and_validate_reject_empty_zero_byte_state_md(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="empty-state")
        for empty_payload in ("", "   \n\t\n"):
            (pdir / "STATE.md").write_text(empty_payload, encoding="utf-8")
            sc, sout, _ = run_cli("status", "empty-state", "--projects-dir", str(self.projects_dir), "--json")
            self.assertEqual(sc, 1, sout)
            sdata = json.loads(sout)
            self.assertFalse(sdata["ok"])
            self.assertGreaterEqual(len(sdata["errors"]), 5)
            self.assertGreaterEqual(len(sdata["warnings"]), 3)

            vc, vout, _ = run_cli("validate-deliverable", "empty-state", "--projects-dir", str(self.projects_dir), "--json")
            self.assertEqual(vc, 1, vout)
            vdata = json.loads(vout)
            self.assertFalse(vdata["ok"])
            self.assertFalse(vdata["checks"]["status_cold_resume"])

    def test_41_c1_d2_clean_view_preserves_prose_between_html_comments_and_catches_spoiler_leak(self) -> None:
        src = self.tmp_path / "cv-wipe.md"
        story_text = (
            "<!-- Stage 07 scene note --> Mara stepped onto the wet pier at midnight.\n\n"
            "Three paragraphs of vital story prose live here.\n"
            "She unlocked the iron boathouse and found the missing brass compass.\n\n"
            "<!-- standalone a --> <!-- standalone b -->\n\n"
            "The lantern flickered out. <!-- trailing beat note -->\n"
        )
        src.write_text(story_text, encoding="utf-8")
        rc, out, err = run_cli("clean-view", str(src))
        self.assertEqual(rc, 0, err)
        self.assertNotIn("<!--", out)
        self.assertIn("Mara stepped onto the wet pier at midnight.", out)
        self.assertIn("Three paragraphs of vital story prose live here.", out)
        self.assertIn("She unlocked the iron boathouse and found the missing brass compass.", out)
        self.assertIn("The lantern flickered out.", out)

        # Compounded Spoiler-Free draft probe (P3.5d): HTML comments on draft-v2.md must NOT blind 8-gram check
        pdir = populate_valid_completed_project(self.projects_dir, slug="commented-spoiler", spoiler_free=True)
        (pdir / "deliverables" / "story.md").unlink()
        (pdir / "artifacts" / "draft-v2.md").write_text(story_text, encoding="utf-8")
        sum_path = pdir / "SUMMARY.md"
        sum_path.write_text(
            sum_path.read_text(encoding="utf-8")
            + "\nKey beat: She unlocked the iron boathouse and found the missing brass compass.\n",
            encoding="utf-8",
        )
        vc, vout, _ = run_cli("validate-deliverable", "commented-spoiler", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(vc, 1, vout)
        vres = json.loads(vout)
        self.assertFalse(vres["checks"]["mode_specific"])
        self.assertTrue(any("spoiler-free" in e.lower() for e in vres["errors"]))

    def test_42_c1_d3_clean_view_preserves_spaces_around_quotes_and_inline_italics(self) -> None:
        src = self.tmp_path / "cv-quotes.md"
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
        src.write_text("\n\n".join(inp for inp, _ in cases) + "\n", encoding="utf-8")
        rc, out, err = run_cli("clean-view", str(src))
        self.assertEqual(rc, 0, err)
        actual_lines = [ln for ln in out.splitlines() if ln.strip()]
        self.assertEqual(actual_lines, [exp for _, exp in cases])

    def test_43_c1_d4_active_artifact_table_stale_status_populates_stale_set_and_blocks_deliverable(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="stale-table-bypass")
        st_path = pdir / "STATE.md"
        st_path.write_text(
            st_path.read_text(encoding="utf-8").replace(
                "| Draft | `artifacts/draft-v2.md` | `artifacts/brief-v2.md` | active |",
                "| Draft | `artifacts/draft-v1.md` | `artifacts/brief-v1.md` | stale |",
            ),
            encoding="utf-8",
        )
        # Touch upstream brief-v2.md newer than draft-v2.md to confirm no contradictory warning+error in status
        base_ns = (pdir / "artifacts" / "draft-v2.md").stat().st_mtime_ns
        os.utime(pdir / "artifacts" / "brief-v2.md", ns=(base_ns + 2_000_000_000, base_ns + 2_000_000_000))

        sc, sout, _ = run_cli("status", "stale-table-bypass", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(sc, 0, sout)
        sdata = json.loads(sout)
        self.assertTrue(sdata["ok"])
        self.assertEqual(sdata["errors"], [])
        self.assertGreaterEqual(len(sdata["warnings"]), 1)

        vc, vout, _ = run_cli("validate-deliverable", "stale-table-bypass", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(vc, 1, vout)
        vdata = json.loads(vout)
        self.assertFalse(vdata["ok"])
        self.assertFalse(vdata["checks"]["status_cold_resume"])
        self.assertTrue(any("stale" in e.lower() for e in vdata["errors"]))

    def test_44_c1_d5_recommendation_requires_why_not_for_every_rejected_proposal(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="rec-partial-whynot")
        props = pdir / "PROPOSALS.md"
        orig = props.read_text(encoding="utf-8")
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
        props.write_text(orig[:rec_idx] + partial_rec + orig[knobs_idx:], encoding="utf-8")
        vc, vout, _ = run_cli("validate-deliverable", "rec-partial-whynot", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(vc, 1, vout)
        vres = json.loads(vout)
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
        props.write_text(orig[:rec_idx] + hybrid_incomplete + orig[knobs_idx:], encoding="utf-8")
        hc1, hout1, _ = run_cli("validate-deliverable", "rec-partial-whynot", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(hc1, 1, hout1)

        hybrid_complete = hybrid_incomplete.replace(
            "- **Pick Proposal 3 instead if**:",
            "- **Why Not Proposal 3**: Delaying the bearing code keeps the first half too emotionally cool.\n"
            "- **Pick Proposal 3 instead if**:",
        )
        props.write_text(orig[:rec_idx] + hybrid_complete + orig[knobs_idx:], encoding="utf-8")
        hc2, hout2, _ = run_cli("validate-deliverable", "rec-partial-whynot", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(hc2, 0, hout2)

    def test_45_c1_d6_comparison_table_rejects_3_criteria_rows_even_with_proposal_mentions_in_cells(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="table-3row-bypass")
        props = pdir / "PROPOSALS.md"
        orig = props.read_text(encoding="utf-8")
        tbl_start = orig.index("| Criterion |")
        tbl_end = orig.index("\n\n## Proposal 1:")

        sneaky_3row = (
            "| Criterion | Baseline | Proposal 1 | Proposal 2 | Proposal 3 |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Grip | Slow | Proposal 1 dread | Proposal 2 duel | Proposal 3 puzzle |\n"
            "| Bond | Mild | Proposal 1 loyalty | Proposal 2 bluff | Proposal 3 inquiry |\n"
            "| Payoff | Quiet | Proposal 1 sacrifice | Proposal 2 exposure | Proposal 3 rescue |"
        )
        props.write_text(orig[:tbl_start] + sneaky_3row + orig[tbl_end:], encoding="utf-8")
        vc, vout, _ = run_cli("validate-deliverable", "table-3row-bypass", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(vc, 1, vout)
        self.assertFalse(json.loads(vout)["checks"]["proposals_structure"])

        # Transposed table with 'Notes' metadata column and only 3 criteria columns must also fail
        sneaky_transposed = (
            "| Proposal | Notes | Reader Grip | Clarity | Payoff |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Proposal 1 | Solo | High | Numbers | Intimate |\n"
            "| Proposal 2 | Duel | Brisk | Subtext | Public |\n"
            "| Proposal 3 | Storm | Eerie | Bearings | Rescue |"
        )
        props.write_text(orig[:tbl_start] + sneaky_transposed + orig[tbl_end:], encoding="utf-8")
        tc, tout, _ = run_cli("validate-deliverable", "table-3row-bypass", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(tc, 1, tout)
        self.assertFalse(json.loads(tout)["checks"]["proposals_structure"])

    def test_46_c1_d7_d8_blank_coordinates_and_delimiter_spacing_duplicate_coordinates(self) -> None:
        pdir = populate_valid_completed_project(self.projects_dir, slug="coord-edge")
        props = pdir / "PROPOSALS.md"
        orig = props.read_text(encoding="utf-8")

        # C1-D7: Blank '- **Design-Space Coordinates**:' followed by '\n\n### Core Idea: Distinct Title'
        blank_coords = (
            orig.replace("- **Design-Space Coordinates**: Axis 1 = early reader warning; Axis 2 = personal family cover-up", "- **Design-Space Coordinates**:")
            .replace("### Core Idea\n\nLet the reader", "### Core Idea: Forged Ledger\n\nLet the reader")
        )
        props.write_text(blank_coords, encoding="utf-8")
        c7, out7, _ = run_cli("validate-deliverable", "coord-edge", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c7, 1, out7)
        self.assertFalse(json.loads(out7)["checks"]["proposals_distinctness"])

        # C1-D8: Duplicate coordinates disguised by '=' spacing, ':' vs '=', and bold/backtick formatting
        spaced_dup = orig.replace(
            "Axis 1 = early reader warning; Axis 2 = harbor board conspiracy",
            "**Axis 1**: early reader warning, `Axis 2`=personal family cover-up",
        )
        props.write_text(spaced_dup, encoding="utf-8")
        c8, out8, _ = run_cli("validate-deliverable", "coord-edge", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c8, 1, out8)
        self.assertFalse(json.loads(out8)["checks"]["proposals_distinctness"])

    def test_47_c1_d9_d10_empty_hybrid_heading_and_spoiler_free_summary_heading_leak(self) -> None:
        # C1-D9: 2-proposal binary-axis project with empty '### Hybrid Option' heading
        pdir = populate_valid_completed_project(self.projects_dir, slug="empty-hybrid")
        notes = pdir / "NOTES.md"
        notes.write_text(
            notes.read_text(encoding="utf-8")
            + "\n- **binary_axis_justification**: Single irreversible dramatic fork between burning or publishing the ledger.\n",
            encoding="utf-8",
        )
        props = pdir / "PROPOSALS.md"
        txt = props.read_text(encoding="utf-8")
        empty_hyb_props = (
            "# Story Proposals\n\n## Putting the Pieces Together\n\nTwo-fork overview.\n\n"
            "## Side-by-Side Comparison\n\n"
            "| Criterion | Proposal 1 | Proposal 2 |\n| --- | --- | --- |\n"
            "| Grip | High | Brisk |\n| Bond | Deep | Tense |\n| Clarity | Direct | Spoken |\n| Cost | Private | Public |\n\n"
            + txt[txt.index("## Proposal 1:") : txt.index("## Proposal 3:")]
            + "### Hybrid Option\n\n"
            "## Recommended Choice — Why This and Why Not the Others\n\n"
            "- **Recommended Path**: Proposal 1 wins on emotional depth.\n"
            "- **Why Not Proposal 2**: Loses solitary lighthouse atmosphere.\n"
            "- **Pick Proposal 2 instead if**: You prefer a dialogue duel.\n\n"
            "## What We Assumed & Easy Knobs to Turn\n\n- Single watch assumed.\n"
        )
        props.write_text(empty_hyb_props, encoding="utf-8")
        c9, out9, _ = run_cli("validate-deliverable", "empty-hybrid", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c9, 1, out9)
        self.assertFalse(json.loads(out9)["checks"]["proposals_structure"])

        # C1-D10: Spoiler Free: true with >= 8-word verbatim quote placed inside a SUMMARY.md heading
        sf_dir = populate_valid_completed_project(self.projects_dir, slug="heading-spoiler", spoiler_free=True)
        sum_p = sf_dir / "SUMMARY.md"
        sum_p.write_text(
            sum_p.read_text(encoding="utf-8")
            + "\n### “Mara climbed the spiral iron stairs while winter spray”\n\nHigh-level structural note.\n",
            encoding="utf-8",
        )
        c10, out10, _ = run_cli("validate-deliverable", "heading-spoiler", "--projects-dir", str(self.projects_dir), "--json")
        self.assertEqual(c10, 1, out10)
        self.assertFalse(json.loads(out10)["checks"]["mode_specific"])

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
            probe_file.write_text("Clean intro line.\n" + snip, encoding="utf-8")
            rc, out, _ = run_cli("check-jargon", str(probe_file), "--json")
            self.assertEqual(rc, 1, f"Bypassed on {snip!r}: {out}")
            viols = json.loads(out)["violations"]
            self.assertGreaterEqual(len(viols), 1, f"No violations for {snip!r}")
            self.assertEqual(viols[0]["line"], 2, f"Wrong line number for {snip!r}: {viols}")

        # Confirm zero false positives on natural literary prose and benign tables
        literary = self.tmp_path / "literary.md"
        literary.write_text(
            "# The Orchard Lease\n\n"
            "No one questioned the provenance of the chapel bell or the legal status of the orchard lease.\n"
            "A thin layer of frost coated the gap in the fence where two routes led down to the river.\n"
            "She held the lantern steady over the loose latch on an idle Sunday, grateful the fitted shutters\n"
            "her father built still stood.\n\n"
            "| Relic | Provenance | History |\n"
            "| --- | --- | --- |\n"
            "| Bell | Built in 1924 by local founders | Kept in tower |\n",
            encoding="utf-8",
        )
        l_rc, l_out, _ = run_cli("check-jargon", str(literary), "--json")
        self.assertEqual(l_rc, 0, l_out)
        self.assertEqual(json.loads(l_out)["violations"], [])

    def test_49_c2_d2_check_repo_catches_nested_dot_dir_violations_while_skipping_top_level_dot_dirs(self) -> None:
        syn_repo = self.tmp_path / "nested-dot-repo"
        create_minimal_valid_repo(syn_repo)
        # Top-level dot-dir is skipped
        top_hidden = syn_repo / ".local_scratch"
        top_hidden.mkdir()
        (top_hidden / "pirated.epub").write_bytes(b"ebook")
        (top_hidden / "huge.md").write_text("x" * 120_000, encoding="utf-8")
        c0, out0, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c0, 0, out0)

        # Nested dot-dir inside sources/ MUST be scanned and caught
        nested_hidden = syn_repo / "sources" / ".hidden_stash"
        nested_hidden.mkdir()
        epub_p = nested_hidden / "pirated.epub"
        epub_p.write_bytes(b"ebook")
        c1, out1, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c1, 1, out1)
        self.assertFalse(json.loads(out1)["checks"]["no_ebook_binaries"])
        epub_p.unlink()

        big_p = nested_hidden / "oversized.md"
        big_p.write_text("y" * 105_000, encoding="utf-8")
        c2, out2, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c2, 1, out2)
        self.assertFalse(json.loads(out2)["checks"]["file_size_ceiling"])

    def test_50_c2_d3_check_repo_commonmark_link_precedence_titles_multiline_and_underscore_anchors(self) -> None:
        syn_repo = self.tmp_path / "cm-links-repo"
        create_minimal_valid_repo(syn_repo)
        (syn_repo / "docs" / "targets.md").write_text(
            "# Targets\n\n## _Italic_ and __Bold__ Section\n\nText.\n\n## Tool workflow_tool_v2\n\nText.\n",
            encoding="utf-8",
        )
        probe = syn_repo / "docs" / "probe.md"

        # 1. Valid double-backtick span, paren-in-title link, and GFM underscore-emphasis + intraword-underscore anchors
        probe.write_text(
            "# Probe\n\n"
            "Double backtick: `` `[fake](missing.md)` ``.\n"
            'Paren in title: [Charter](../CLAUDE.md "Charter (Single-Agent)").\n'
            "Emphasis anchor: [Underscore](targets.md#italic-and-bold-section).\n"
            "Intraword anchor: [Tool](targets.md#tool-workflow_tool_v2).\n",
            encoding="utf-8",
        )
        c_ok, out_ok, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c_ok, 0, out_ok)

        # 2. Unclosed `<!--` in inline code MUST NOT swallow subsequent real broken link
        probe.write_text(
            "Doc explains stripping `<!--` tags.\n\n[Swallowed](totally-missing-file.md)\n\n<!-- comment -->\n",
            encoding="utf-8",
        )
        c_ic, out_ic, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c_ic, 1, out_ic)
        self.assertFalse(json.loads(out_ic)["checks"]["markdown_links"])

        # 3. Unclosed `<!--` inside fenced code block MUST NOT invert fence tracking
        probe.write_text(
            "```html\n<!-- unclosed comment in fence\n```\n\n[After Fence](missing-after-fence.md)\n\n<!-- end -->\n",
            encoding="utf-8",
        )
        c_fc, out_fc, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c_fc, 1, out_fc)
        self.assertFalse(json.loads(out_fc)["checks"]["markdown_links"])

        # 4. Multiline link label MUST be extracted and validated
        probe.write_text("# Wrapped\n\n[Broken Link\nWrapped Across Lines](missing-wrapped.md)\n", encoding="utf-8")
        c_ml, out_ml, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c_ml, 1, out_ml)
        self.assertFalse(json.loads(out_ml)["checks"]["markdown_links"])

    def test_51_c2_d4_d5_check_repo_multiline_entrypoint_directives_to_confirm_and_invalid_utf8_json(self) -> None:
        syn_repo = self.tmp_path / "ep-utf8-repo"
        create_minimal_valid_repo(syn_repo)

        wf = syn_repo / "WORKFLOW.md"
        orig_wf = wf.read_text(encoding="utf-8")
        wf.write_text(orig_wf + "\nEach check must be run by an agent\nthat did not write it.\n", encoding="utf-8")
        c1, out1, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c1, 1, out1)
        self.assertFalse(json.loads(out1)["checks"]["single_agent_entrypoints"])
        wf.write_text(orig_wf, encoding="utf-8")

        cl = syn_repo / "CLAUDE.md"
        orig_cl = cl.read_text(encoding="utf-8")
        cl.write_text(orig_cl + "\nNobody grades\ntheir own work.\n", encoding="utf-8")
        c2, out2, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c2, 1, out2)
        self.assertFalse(json.loads(out2)["checks"]["single_agent_entrypoints"])
        cl.write_text(orig_cl, encoding="utf-8")

        wr = syn_repo / "_config" / "writer.md"
        orig_wr = wr.read_text(encoding="utf-8")
        wr.write_text("# Writer\n\n- **Tone**: *To  Confirm*\n", encoding="utf-8")
        c3, out3, _ = run_cli("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(c3, 1, out3)
        self.assertFalse(json.loads(out3)["checks"]["single_agent_entrypoints"])
        wr.write_text(orig_wr, encoding="utf-8")

        # C2-D5: Invalid UTF-8 bytes in CLAUDE.md and frozen-files.txt must still emit valid JSON with --json
        cl.write_bytes(b"# Charter\nInvalid byte: \xff\xfe\n")
        proc_ep = run_subprocess("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(proc_ep.returncode, 1)
        ep_json = json.loads(proc_ep.stdout)
        self.assertFalse(ep_json["ok"])
        self.assertFalse(ep_json["checks"]["single_agent_entrypoints"])
        cl.write_text(orig_cl, encoding="utf-8")

        manifest = syn_repo / ".claude" / "skills" / "error-correction" / "frozen-files.txt"
        manifest.write_bytes(b"\xff\xfecorrupt manifest\n")
        proc_mf = run_subprocess("check-repo", "--root", str(syn_repo), "--json")
        self.assertEqual(proc_mf.returncode, 1)
        mf_json = json.loads(proc_mf.stdout)
        self.assertFalse(mf_json["ok"])
        self.assertFalse(mf_json["checks"]["frozen_theories"])


if __name__ == "__main__":
    unittest.main()
