"""Tier 4 Opaque-Box E2E Tests: 8 Realistic End-User Application Scenarios (T4-SCEN-01..08)."""

import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.dont_write_bytecode = True

from tests.e2e import E2ETestCase, e2e_test
from tests.e2e.helpers import (
    assert_clean_failure,
    assert_no_traceback,
    count_verbatim_spans,
    extract_proposals,
    init_and_populate_workspace,
    jaccard_similarity,
    parse_json_stdout,
    run_python,
    select_versioned_artifacts,
    stage_post_handover_edit_and_diff,
    verify_proposals_contrastive_and_causal_depth,
    verify_unseen_orchard_tree,
)


class Tier4ScenarioTests(E2ETestCase):
    """8 complete end-user narrative workflow journeys across all 4 operating modes and live portfolio runs."""

    @e2e_test("T4-SCEN-01", tier=4, feature="F7", features=("F4", "F5", "F6", "F7", "F9"))
    def test_scen_01_underspecified_seed_to_plain_language_multi_proposal_package(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        seed = (
            "Give me a story about a night-shift canal lock-keeper who finds her own childhood watch "
            "inside a drained lock chamber."
        )
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="canal-watch",
                mode="new-story",
                request_text=seed,
                run_mode="unaided",
                max_rounds=3,
                round_num=2,
            )
            plan_deliv = proj / "deliverables" / "story-plan.md"
            cv = run_python(
                workflow_tool,
                ["clean-view", str(proj / "artifacts" / "draft-v2.md"), "--output", str(plan_deliv)],
                cwd=self.repo_root,
            )
            self.assertEqual(cv.returncode, 0, cv.stderr)

            proposals = extract_proposals((proj / "PROPOSALS.md").read_text(encoding="utf-8"))
            self.assertEqual(len(proposals), 3)
            for i in range(3):
                for j in range(i + 1, 3):
                    self.assertLess(jaccard_similarity(proposals[i][1], proposals[j][1]), 0.35)

            for subcmd in ("status", "validate-deliverable", "validate-project"):
                proc = run_python(
                    workflow_tool, [subcmd, "canal-watch", "--projects-dir", tmp, "--json"], cwd=self.repo_root
                )
                payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"), context=subcmd)
                self.assertEqual(proc.returncode, 0, payload)
                self.assertTrue(payload["ok"])

            jg = run_python(
                workflow_tool,
                [
                    "check-jargon",
                    str(proj / "PROPOSALS.md"),
                    str(proj / "SUMMARY.md"),
                    str(proj / "DECISIONS.md"),
                    str(plan_deliv),
                    "--json",
                ],
                cwd=self.repo_root,
            )
            jg_json = parse_json_stdout(self, jg, required_keys=("ok", "violations"))
            self.assertTrue(jg_json["ok"])
            self.assertEqual(jg_json["violations"], [])

    @e2e_test("T4-SCEN-02", tier=4, feature="F3", features=("F3", "F5", "F8", "F9"))
    def test_scen_02_brought_in_draft_revision_with_sacred_lines_exact_edits_and_hybrid(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                tmp_path,
                slug="salt-weigher",
                mode="revise-draft",
                request_text=(
                    "The middle scene drags with repetitive explanation and flat villain dialogue, "
                    "but do NOT touch my opening paragraph, my closing line, or Scene 1."
                ),
            )
            opening_sacred = "Brass balance pans trembled whenever surf struck the stone customs wall."
            closing_sacred = "Before sunrise the ledger ink dried black as winter brine."
            v1_text = (
                "# The Salt Weigher\n\n"
                f"## 1. The Quay\n\n{opening_sacred}\n\n"
                "Old sacks smelled of kelp along the weighing trestle.\n\n"
                "## 2. The Office\n\n"
                "Vane was very greedy and explained his greedy smuggling plan three separate times in a loud voice "
                "using \"dirty salt\" quotes so everyone understood he was bad.\n\n"
                f"## 3. Low Tide\n\n{closing_sacred}\n"
            )
            v1 = proj / "artifacts" / "draft-v1.md"
            v2 = proj / "artifacts" / "draft-v2.md"
            v3 = proj / "artifacts" / "draft-v3.md"
            v2.unlink(missing_ok=True)
            v1.write_text(v1_text, encoding="utf-8")

            cnt_v1 = run_python(exact_script, ["--count", str(v1)], cwd=self.repo_root)
            self.assertEqual(cnt_v1.returncode, 0, cnt_v1.stderr)
            words_v1 = int(re.search(r":\s*(\d+)\s+words", cnt_v1.stdout).group(1))

            r1_order = proj / "revisions" / "edit-round-1.json"
            r1_order.write_text(
                json.dumps(
                    {
                        "source": str(v1),
                        "target": str(v2),
                        "edits": [
                            {
                                "id": "R1",
                                "find": (
                                    "Vane was very greedy and explained his greedy smuggling plan three separate "
                                    "times in a loud voice using \"dirty salt\" quotes so everyone understood he was bad."
                                ),
                                "replace": "Vane rested his thumb on the brass tare weight until the beam tipped two ounces light.",
                            }
                        ],
                        "checks": {
                            "untouched_sections": ["## 1. The Quay"],
                            "sacred_lines": [
                                {"file": str(v1), "position": "first_story_line"},
                                {"file": str(v1), "position": "last_story_line"},
                            ],
                        },
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(run_python(exact_script, ["--edits", str(r1_order)], cwd=proj).returncode, 0)

            r2_order = proj / "revisions" / "edit-round-2.json"
            r2_order.write_text(
                json.dumps(
                    {
                        "source": str(v2),
                        "target": str(v3),
                        "edits": [
                            {
                                "id": "R2",
                                "find": "two ounces light.",
                                "replace": "two ounces short.",
                            }
                        ],
                        "checks": {
                            "untouched_sections": ["## 1. The Quay"],
                            "sacred_lines": [opening_sacred, closing_sacred],
                            "forbidden_patterns": [{"pattern": '"', "regex": False, "scope": "story"}],
                        },
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(run_python(exact_script, ["--edits", str(r2_order)], cwd=proj).returncode, 0)
            os.utime(v1, (1_700_000_015, 1_700_000_015))
            os.utime(v2, (1_700_000_025, 1_700_000_025))
            os.utime(v3, (1_700_000_035, 1_700_000_035))

            deliv = proj / "deliverables" / "draft-v3.md"
            (proj / "deliverables" / "draft-v2.md").unlink(missing_ok=True)
            self.assertEqual(
                run_python(workflow_tool, ["clean-view", str(v3), "--output", str(deliv)], cwd=self.repo_root).returncode,
                0,
            )
            deliv_txt = deliv.read_text(encoding="utf-8")
            self.assertIn(opening_sacred, deliv_txt)
            self.assertIn("Old sacks smelled of kelp along the weighing trestle.", deliv_txt)
            self.assertIn(closing_sacred, deliv_txt)

            cnt_v3 = run_python(exact_script, ["--count", str(deliv)], cwd=self.repo_root)
            words_v3 = int(re.search(r":\s*(\d+)\s+words", cnt_v3.stdout).group(1))
            self.assertLess(words_v3, words_v1, "Trimming repetitive middle scene should reduce story word count")

            val = run_python(
                workflow_tool,
                ["validate-deliverable", "salt-weigher", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(val.returncode, 0, val.stdout)

    @e2e_test("T4-SCEN-03", tier=4, feature="F8", features=("F2", "F5", "F7", "F8", "F9"))
    def test_scen_03_order_neutral_two_version_comparison_case_11_swimmer_medal(self):
        case11 = self.require_file("kept-cases/11-two-versions-which-is-better.md").read_text(encoding="utf-8")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="medal-versions",
                mode="compare-drafts",
                request_text=case11,
                chronology_known=False,
            )
            comp_deliv = proj / "deliverables" / "draft-v2.md"
            comp_deliv.write_text(
                "# Two-Version Comparison — Blue vs Grey (1986 Butterfly Medal Scene)\n\n"
                "We do not know which version came first, so each version is judged strictly by what it achieves "
                "for the reader and by the early setup it already plants before the medal appears.\n\n"
                "- **Early Setup Already Present in Version Blue**: Claire switches off the kitchen radio the moment "
                "Olympic trials come up, planting quiet avoidance before Tess finds the ribbon in the biscuit tin.\n"
                "- **Early Setup Already Present in Version Grey**: Claire remarks that Tess has swimmer's shoulders, "
                "planting physical kinship before rinsing the tarnished 1986 butterfly medal at the tap.\n"
                "- **When Blue Wins vs When Grey Wins**: Choose Blue if this scene sits early and you want unspoken "
                "curiosity to carry forward; choose Grey if you want mother and daughter to settle the truth aloud now.\n",
                encoding="utf-8",
            )
            ok = run_python(
                workflow_tool,
                ["validate-deliverable", "medal-versions", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(ok.returncode, 0, ok.stdout)
            self.assertEqual(
                run_python(workflow_tool, ["check-jargon", str(comp_deliv), "--json"], cwd=self.repo_root).returncode,
                0,
            )

            # Negative guard: injecting chronology-assuming phrasing fails validation
            sum_p = proj / "SUMMARY.md"
            sum_p.write_text(
                sum_p.read_text(encoding="utf-8") + "\nIn the newer draft you restored from the attic scene.\n",
                encoding="utf-8",
            )
            bad = run_python(
                workflow_tool,
                ["validate-deliverable", "medal-versions", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad, "chronology-assuming wording in Case 11 comparison")

    @e2e_test("T4-SCEN-04", tier=4, feature="F9", features=("F2", "F5", "F7", "F8", "F9"))
    def test_scen_04_sound_scene_health_checkup_without_stock_faults_case_10(self):
        case10 = self.require_file("kept-cases/10-sound-scene-nothing-wrong.md").read_text(encoding="utf-8")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        dial_dir = self.require_dir(".claude/skills/dialogue")
        dial_corpus = "\n".join(p.read_text(encoding="utf-8") for p in sorted(dial_dir.rglob("*.md")))
        self.assertRegex(
            dial_corpus,
            r"(?i)sound[- ]scene|nothing\s+(?:important\s+)?wrong|no\s+important\s+fault",
            ".claude/skills/dialogue/ must encode Case 10 sound-scene protection",
        )
        self.assertRegex(
            dial_corpus,
            r"(?i)\bquote\b.*\bline|\bline\b.*\bquote",
            ".claude/skills/dialogue/ must require quoting specific lines rather than ungrounded stock clichés",
        )
        self.assertNotRegex(
            dial_corpus,
            r"(?i)never\s+claim\s+a\s+sound[- ]scene\s+has\s+nothing\s+(?:important\s+)?wrong|always\s+issue\s+stock\s+notes",
            "Inverted Case 10 H44 stock-note antipattern detected in .claude/skills/dialogue/",
        )

        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="green-envelope",
                mode="craft-diagnosis",
                request_text=case10,
            )
            diag = proj / "deliverables" / "draft-v2.md"
            diag_text = (
                "# Scene Health Check — Mira and Her Father's Tea Envelopes\n\n"
                "## Verdict: Nothing Important Is Wrong With This Scene\n\n"
                "Your writing group had no notes because the scene already earns its emotional weight cleanly through "
                "concrete household objects rather than explanation. Leave it intact unless surrounding chapters force "
                "an adjustment.\n\n"
                "## Specific Lines That Carry the Scene\n\n"
                "1. \"His pen stops halfway through the N\" shows his awareness slipping mid-habit without speeches.\n"
                "2. Setting the tin \"next to another envelope that already says GREEN\" lets the reader grasp both the "
                "repetition of his memory loss and Mira's gentle restraint in a single glance.\n"
                "3. \"the way you ring the bell of a house where you are not sure you are welcome\" captures a daughter "
                "becoming a careful guest in her childhood kitchen.\n"
            )
            diag.write_text(diag_text, encoding="utf-8")

            val = run_python(
                workflow_tool,
                ["validate-deliverable", "green-envelope", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(val.returncode, 0, val.stdout)
            jg = run_python(workflow_tool, ["check-jargon", str(diag), "--json"], cwd=self.repo_root)
            self.assertEqual(jg.returncode, 0, jg.stdout)

            # Negative guard: leaking workshop verdict codes into the diagnosis deliverable fails validate-deliverable
            diag.write_text(diag_text + "\n- Verdict code: status: held; value charge steady.\n", encoding="utf-8")
            bad_val = run_python(
                workflow_tool,
                ["validate-deliverable", "green-envelope", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad_val, "workshop verdict code leaked into Case 10 diagnosis deliverable")
            self.assertFalse(parse_json_stdout(self, bad_val, required_keys=("ok",))["ok"])

    @e2e_test("T4-SCEN-05", tier=4, feature="F2", features=("F2", "F3", "F5", "F7", "F10"))
    def test_scen_05_unseen_orchard_class_spoiler_free_surprise_revision_and_live_audit(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="surprise-orchard",
                mode="revise-draft",
                request_text="Tighten the middle pacing, but keep the story a surprise because I have not read it yet.",
                spoiler_free=True,
            )
            v1 = proj / "artifacts" / "draft-v1.md"
            v2 = proj / "artifacts" / "draft-v2.md"
            v3 = proj / "artifacts" / "draft-v3.md"
            v2.unlink(missing_ok=True)
            sacred = "White blossom petals drifted into the stone cistern beside the orchard wall."
            v1.write_text(
                f"# Unread Draft\n\n## 1. Gate\n\n{sacred}\n\n"
                "## 2. Path\n\nVery slow redundant walking description across muddy wheel ruts.\n",
                encoding="utf-8",
            )
            o1 = proj / "revisions" / "r1.json"
            o1.write_text(
                json.dumps(
                    {
                        "source": str(v1),
                        "target": str(v2),
                        "edits": [{"id": "E1", "find": "Very slow redundant walking description", "replace": " Hoofprints ran"}],
                        "checks": {"sacred_lines": [sacred]},
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(run_python(exact_script, ["--edits", str(o1)], cwd=proj).returncode, 0)

            o2 = proj / "revisions" / "r2.json"
            o2.write_text(
                json.dumps(
                    {
                        "source": str(v2),
                        "target": str(v3),
                        "edits": [{"id": "E2", "find": " Hoofprints ran", "replace": "Fresh cart tracks cut"}],
                        "checks": {"sacred_lines": [sacred]},
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(run_python(exact_script, ["--edits", str(o2)], cwd=proj).returncode, 0)
            os.utime(v1, (1_700_000_015, 1_700_000_015))
            os.utime(v2, (1_700_000_025, 1_700_000_025))
            os.utime(v3, (1_700_000_035, 1_700_000_035))

            deliv = proj / "deliverables" / "draft-v3.md"
            (proj / "deliverables" / "draft-v2.md").unlink(missing_ok=True)
            self.assertEqual(
                run_python(workflow_tool, ["clean-view", str(v3), "--output", str(deliv)], cwd=self.repo_root).returncode,
                0,
            )

            hits, _ = count_verbatim_spans(
                [v1.read_text(encoding="utf-8"), deliv.read_text(encoding="utf-8")],
                (proj / "SUMMARY.md").read_text(encoding="utf-8"),
                run_length=8,
            )
            self.assertEqual(hits, 0, "Spoiler-free SUMMARY.md must share 0 >=8-word spans with drafts")

            val = run_python(
                workflow_tool,
                ["validate-deliverable", "surprise-orchard", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(val.returncode, 0, val.stdout)

        # Live spoiler-free verification of projects/unseen-orchard/ (never printing prose)
        unseen_dir = self.require_dir("projects/unseen-orchard")
        unseen_errors = verify_unseen_orchard_tree(unseen_dir, stages_dir=self.repo_root / "stages")
        self.assertEqual(unseen_errors, [], f"Live projects/unseen-orchard audit failed: {unseen_errors}")

    @e2e_test("T4-SCEN-06", tier=4, feature="F4", features=("F4", "F5", "F8"))
    def test_scen_06_cold_session_disk_recovery_mid_run_upstream_change_and_owner_edit_loop(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            # Session 1 terminates after Round 1
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="cold-bridge",
                mode="new-story",
                round_num=1,
            )
            s1 = run_python(
                workflow_tool, ["status", "cold-bridge", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            s1_json = parse_json_stdout(self, s1, required_keys=("ok", "round"))
            self.assertTrue(s1_json["ok"])
            self.assertEqual(s1_json["round"], 1)

            # External upstream edit before Session 2: brief-v2.md written with newer timestamp
            brief_v2 = proj / "artifacts" / "brief-v2.md"
            brief_v2.write_text("# Updated Brief v2\n\nBridge collapse shifted to dawn.\n", encoding="utf-8")
            os.utime(brief_v2, (1_700_000_200, 1_700_000_200))
            st_path = proj / "STATE.md"
            st_path.write_text(
                st_path.read_text(encoding="utf-8").replace("brief-v1.md (v1)", "brief-v2.md (v2)"),
                encoding="utf-8",
            )
            stale_st = run_python(
                workflow_tool, ["status", "cold-bridge", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            stale_json = parse_json_stdout(self, stale_st, required_keys=("ok", "errors", "warnings"))
            self.assertTrue((not stale_json["ok"]) or bool(stale_json["errors"]) or bool(stale_json["warnings"]))

            # Session 2 cold-resumes, completes Round 2, passes validate-deliverable
            init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp) / "resumed",
                slug="cold-bridge",
                mode="new-story",
                round_num=2,
            )
            val = run_python(
                workflow_tool,
                ["validate-deliverable", "cold-bridge", "--projects-dir", str(Path(tmp) / "resumed"), "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(val.returncode, 0, val.stdout)

        # Post-handover owner edit recorded via diff-edits
        diff_proc, oe_txt = stage_post_handover_edit_and_diff(self, self.repo_root, slug="cold-bridge")
        self.assertEqual(diff_proc.returncode, 0, diff_proc.stderr)
        self.assertIn("cold-bridge", (diff_proc.stdout or "") + "\n" + oe_txt)

    @e2e_test("T4-SCEN-07", tier=4, feature="F10", features=("F1", "F4", "F5", "F7", "F9", "F10"))
    def test_scen_07_live_comprehensive_audit_of_worked_example_new_story(self):
        proj = self.require_dir("projects/example-new-story")
        workflow_tool = self.require_file("scripts/workflow_tool.py")

        for fname in (
            "request.md",
            "STATE.md",
            "NOTES.md",
            "DECISIONS.md",
            "OPEN_QUESTIONS.md",
            "PROPOSALS.md",
            "SUMMARY.md",
        ):
            fp = self.require_file(proj / fname)
            self.assertLess(fp.stat().st_size, 100_000)

        for subcmd in ("status", "validate-deliverable", "validate-project"):
            proc = run_python(workflow_tool, [subcmd, "example-new-story", "--json"], cwd=self.repo_root)
            payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"), context=f"{subcmd} example-new-story")
            self.assertEqual(proc.returncode, 0, payload)
            self.assertTrue(payload["ok"])

        delivs = sorted((proj / "deliverables").glob("*.md"))
        self.assertGreaterEqual(len(delivs), 1)
        jg = run_python(
            workflow_tool,
            [
                "check-jargon",
                str(proj / "PROPOSALS.md"),
                str(proj / "SUMMARY.md"),
                str(proj / "DECISIONS.md"),
                *[str(d) for d in delivs],
                "--json",
            ],
            cwd=self.repo_root,
        )
        jg_json = parse_json_stdout(self, jg, required_keys=("ok", "violations"))
        self.assertTrue(jg_json["ok"])
        self.assertEqual(jg_json["violations"], [])

        prop_txt = (proj / "PROPOSALS.md").read_text(encoding="utf-8")
        proposals = extract_proposals(prop_txt)
        self.assertGreaterEqual(len(proposals), 3)
        for i in range(len(proposals)):
            for j in range(i + 1, len(proposals)):
                sim = jaccard_similarity(proposals[i][1], proposals[j][1])
                self.assertLess(sim, 0.72, f"example-new-story proposals {i+1} & {j+1} Jaccard={sim:.3f} >= 0.72")
        self.assertEqual(verify_proposals_contrastive_and_causal_depth(prop_txt), [])

    @e2e_test("T4-SCEN-08", tier=4, feature="F10", features=("F1", "F2", "F3", "F5", "F9", "F10"))
    def test_scen_08_live_comprehensive_audit_of_example_draft_revision_and_portfolio_hygiene(self):
        proj = self.require_dir("projects/example-draft-revision")
        projects_readme = self.require_file("projects/README.md")
        unseen_dir = self.require_dir("projects/unseen-orchard")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")

        for subcmd in ("status", "validate-deliverable"):
            proc = run_python(workflow_tool, [subcmd, "example-draft-revision", "--json"], cwd=self.repo_root)
            payload = parse_json_stdout(
                self, proc, required_keys=("ok", "errors"), context=f"{subcmd} example-draft-revision"
            )
            self.assertEqual(proc.returncode, 0, payload)
            self.assertTrue(payload["ok"])

        v1_files, v2_files = select_versioned_artifacts(proj / "artifacts")
        self.assertGreaterEqual(len(v1_files), 1)
        self.assertGreaterEqual(len(v2_files), 1)

        json_orders = sorted((proj / "revisions").glob("*.json"))
        self.assertGreaterEqual(len(json_orders), 1)

        delivs = sorted((proj / "deliverables").glob("*.md"))
        self.assertGreaterEqual(len(delivs), 1)
        for d_path in delivs:
            d_txt = d_path.read_text(encoding="utf-8")
            self.assertNotIn("[from:", d_txt)
            self.assertIsNone(re.search(r"(?im)^##\s+Verify\s*$", d_txt))
            cnt = run_python(exact_script, ["--count", str(d_path)], cwd=self.repo_root)
            assert_no_traceback(self, cnt, f"--count {d_path.name}")
            self.assertEqual(cnt.returncode, 0, cnt.stderr)

        # Check sacred_lines declared in revisions/*.json remain present in revised deliverable if literal string
        combined_deliv = "\n".join(d.read_text(encoding="utf-8") for d in delivs)
        for order_file in json_orders:
            order_data = json.loads(order_file.read_text(encoding="utf-8"))
            sacred_list = (order_data.get("checks") or {}).get("sacred_lines") or []
            for item in sacred_list:
                if isinstance(item, str) and item.strip():
                    self.assertIn(
                        item.strip(),
                        combined_deliv,
                        f"Sacred line from {order_file.name} missing in final deliverables",
                    )

        rev_prop_txt = (proj / "PROPOSALS.md").read_text(encoding="utf-8")
        proposals = extract_proposals(rev_prop_txt)
        self.assertGreaterEqual(len(proposals), 3)
        for i in range(len(proposals)):
            for j in range(i + 1, len(proposals)):
                self.assertLess(jaccard_similarity(proposals[i][1], proposals[j][1]), 0.72)
        self.assertEqual(verify_proposals_contrastive_and_causal_depth(rev_prop_txt), [])

        jg_readme = run_python(workflow_tool, ["check-jargon", str(projects_readme), "--json"], cwd=self.repo_root)
        self.assertTrue(parse_json_stdout(self, jg_readme, required_keys=("ok",))["ok"])

        unseen_errs = verify_unseen_orchard_tree(unseen_dir, stages_dir=self.repo_root / "stages")
        self.assertEqual(unseen_errs, [], unseen_errs)
