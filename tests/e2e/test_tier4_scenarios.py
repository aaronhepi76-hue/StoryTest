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
    extract_first_story_prose_line,
    extract_proposals,
    init_and_populate_workspace,
    jaccard_similarity,
    parse_json_stdout,
    run_python,
    select_versioned_artifacts,
    stage_post_handover_edit_and_diff,
    update_state_field,
    verify_markdown_links,
    verify_proposals_contrastive_and_causal_depth,
    verify_unseen_orchard_tree,
)


class Tier4ScenarioTests(E2ETestCase):
    """8 complete end-user narrative workflow journeys across all 4 operating modes and live portfolio runs."""

    @e2e_test("T4-SCEN-01", tier=4, feature="F7", features=("F4", "F5", "F6", "F7", "F9"))
    def test_scen_01_underspecified_seed_to_plain_language_multi_proposal_package(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        wf_txt = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        self.assertRegex(wf_txt, r"(?i)\bunaided\b")
        self.assertRegex(wf_txt, r"(?i)reversible.*assumption")
        self.assertRegex(wf_txt, r"(?i)orthogonal\s+proposals")
        writer_txt = self.require_file("_config/writer.md").read_text(encoding="utf-8")
        self.assertRegex(writer_txt, r"(?i)\bunaided\b")
        self.assertRegex(writer_txt, r"(?i)\b3\b[^\n]{0,40}orthogonal\s+proposals")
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
            self.assertIn(seed, (proj / "request.md").read_text(encoding="utf-8"))
            draft_v2 = proj / "artifacts" / "draft-v2.md"
            draft_v2.write_text(
                draft_v2.read_text(encoding="utf-8").rstrip()
                + " [from: 06 step 2]\n\n## Verify\n\n- Internal audit check.\n",
                encoding="utf-8",
            )
            os.utime(draft_v2, (1_700_000_030, 1_700_000_030))
            raw_jg = run_python(workflow_tool, ["check-jargon", str(draft_v2), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, raw_jg, "unstripped working draft must fail check-jargon")
            raw_jg_json = parse_json_stdout(
                self, raw_jg, required_keys=("ok", "violations"), context="raw check-jargon"
            )
            self.assertFalse(raw_jg_json["ok"])
            self.assertGreaterEqual(len(raw_jg_json["violations"]), 1)

            plan_deliv = proj / "deliverables" / "story-plan.md"
            cv = run_python(
                workflow_tool,
                ["clean-view", str(draft_v2), "--output", str(plan_deliv)],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, cv, "clean-view canal-watch")
            self.assertEqual(cv.returncode, 0, cv.stderr)
            self.assertTrue(plan_deliv.is_file(), "clean-view did not create deliverables/story-plan.md")
            plan_txt = plan_deliv.read_text(encoding="utf-8")
            self.assertIn("heavy iron windlass", plan_txt)
            self.assertIn("childhood brass watch", plan_txt)
            self.assertNotIn("[from:", plan_txt)
            self.assertNotIn("## Verify", plan_txt)
            self.assertNotIn("Internal audit check", plan_txt)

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
                self.assertEqual(payload["errors"], [], f"{subcmd} reported unexpected errors: {payload}")
                if subcmd == "status":
                    self.assertEqual(payload.get("mode"), "new-story")
                    self.assertEqual(payload.get("round"), 2)
                    self.assertEqual(payload.get("max_rounds"), 3)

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
            self.assertEqual(jg.returncode, 0, jg_json)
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
                "using \"dirty salt\" quotes so everyone understood he was bad. [from: 06 step 2]\n\n"
                f"## 3. Low Tide\n\n{closing_sacred}\n\n"
                "## Verify\n\n- Internal draft verification note.\n"
            )
            v1 = proj / "artifacts" / "draft-v1.md"
            v2 = proj / "artifacts" / "draft-v2.md"
            v3 = proj / "artifacts" / "draft-v3.md"
            v2.unlink(missing_ok=True)
            v1.write_text(v1_text, encoding="utf-8")

            cnt_v1 = run_python(exact_script, ["--count", str(v1)], cwd=self.repo_root)
            assert_no_traceback(self, cnt_v1, "--count v1")
            self.assertEqual(cnt_v1.returncode, 0, cnt_v1.stderr)
            m_v1 = re.search(r":\s*(\d+)\s+words", cnt_v1.stdout)
            self.assertIsNotNone(m_v1, f"--count output missing word count: {cnt_v1.stdout!r}")
            words_v1 = int(m_v1.group(1))
            self.assertEqual(words_v1, 57, f"Expected exact 57 story words in v1, got {words_v1}")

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
            r1_proc = run_python(exact_script, ["--edits", str(r1_order)], cwd=proj)
            assert_no_traceback(self, r1_proc, "apply_exact_edits R1")
            self.assertEqual(r1_proc.returncode, 0, r1_proc.stderr)
            self.assertTrue(v2.is_file(), "apply_exact_edits.py did not create target draft-v2.md")
            v2_txt = v2.read_text(encoding="utf-8")
            self.assertIn(
                "Vane rested his thumb on the brass tare weight until the beam tipped two ounces light.",
                v2_txt,
            )
            self.assertNotIn("Vane was very greedy", v2_txt)
            self.assertNotIn("dirty salt", v2_txt)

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
            r2_proc = run_python(exact_script, ["--edits", str(r2_order)], cwd=proj)
            assert_no_traceback(self, r2_proc, "apply_exact_edits R2")
            self.assertEqual(r2_proc.returncode, 0, r2_proc.stderr)
            self.assertTrue(v3.is_file(), "apply_exact_edits.py did not create target draft-v3.md")
            v3_txt = v3.read_text(encoding="utf-8")
            self.assertIn(
                "Vane rested his thumb on the brass tare weight until the beam tipped two ounces short.",
                v3_txt,
            )
            self.assertNotIn("two ounces light.", v3_txt)

            os.utime(v1, (1_700_000_015, 1_700_000_015))
            os.utime(v2, (1_700_000_025, 1_700_000_025))
            os.utime(v3, (1_700_000_035, 1_700_000_035))

            deliv = proj / "deliverables" / "draft-v3.md"
            (proj / "deliverables" / "draft-v2.md").unlink(missing_ok=True)
            cv_proc = run_python(workflow_tool, ["clean-view", str(v3), "--output", str(deliv)], cwd=self.repo_root)
            assert_no_traceback(self, cv_proc, "clean-view salt-weigher")
            self.assertEqual(cv_proc.returncode, 0, cv_proc.stderr)
            self.assertTrue(deliv.is_file(), "clean-view did not create deliverables/draft-v3.md")
            deliv_txt = deliv.read_text(encoding="utf-8")
            self.assertIn(opening_sacred, deliv_txt)
            self.assertIn("Old sacks smelled of kelp along the weighing trestle.", deliv_txt)
            self.assertIn(closing_sacred, deliv_txt)
            self.assertIn(
                "Vane rested his thumb on the brass tare weight until the beam tipped two ounces short.",
                deliv_txt,
            )
            self.assertNotIn("Vane was very greedy", deliv_txt)
            self.assertNotIn("two ounces light.", deliv_txt)
            self.assertNotIn('"', deliv_txt)
            self.assertNotIn("[from:", deliv_txt)
            self.assertNotIn("## Verify", deliv_txt)
            self.assertNotIn("Internal draft verification note", deliv_txt)

            cnt_v3 = run_python(exact_script, ["--count", str(deliv)], cwd=self.repo_root)
            assert_no_traceback(self, cnt_v3, "--count deliv")
            self.assertEqual(cnt_v3.returncode, 0, cnt_v3.stderr)
            m_v3 = re.search(r":\s*(\d+)\s+words", cnt_v3.stdout)
            self.assertIsNotNone(m_v3, f"--count output missing word count: {cnt_v3.stdout!r}")
            words_v3 = int(m_v3.group(1))
            self.assertEqual(words_v3, 46, f"Expected exact 46 story words in revised deliverable, got {words_v3}")
            self.assertLess(words_v3, words_v1, "Trimming repetitive middle scene should reduce story word count")

            val = run_python(
                workflow_tool,
                ["validate-deliverable", "salt-weigher", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            val_json = parse_json_stdout(
                self, val, required_keys=("ok", "errors"), context="validate-deliverable salt-weigher"
            )
            self.assertEqual(val.returncode, 0, val.stdout)
            self.assertTrue(val_json["ok"], val_json)
            self.assertEqual(val_json["errors"], [], val_json)

            jg = run_python(workflow_tool, ["check-jargon", str(deliv), "--json"], cwd=self.repo_root)
            jg_json = parse_json_stdout(
                self, jg, required_keys=("ok", "violations"), context="check-jargon salt-weigher"
            )
            self.assertEqual(jg.returncode, 0, jg_json)
            self.assertTrue(jg_json["ok"], jg_json)
            self.assertEqual(jg_json["violations"], [], jg_json)

            # Negative guard: mutating opening_sacred / untouched section must be rejected without writing draft-v4.md
            v4 = proj / "artifacts" / "draft-v4.md"
            bad_order = proj / "revisions" / "bad-sacred.json"
            bad_order.write_text(
                json.dumps(
                    {
                        "source": str(v3),
                        "target": str(v4),
                        "edits": [{"id": "BAD", "find": opening_sacred, "replace": "Altered opening line."}],
                        "checks": {"untouched_sections": ["## 1. The Quay"], "sacred_lines": [opening_sacred]},
                    }
                ),
                encoding="utf-8",
            )
            bad_ed = run_python(exact_script, ["--edits", str(bad_order)], cwd=proj)
            assert_clean_failure(self, bad_ed, "mutating sacred opening line in untouched section must fail")
            self.assertFalse(v4.exists(), "Rejected edit order must not create target draft-v4.md")

    @e2e_test("T4-SCEN-03", tier=4, feature="F8", features=("F2", "F5", "F7", "F8", "F9"))
    def test_scen_03_order_neutral_two_version_comparison_case_11_swimmer_medal(self):
        case11 = self.require_file("kept-cases/11-two-versions-which-is-better.md").read_text(encoding="utf-8")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        self.assertIn("Women's 200m Butterfly, 1986", case11)
        s08_txt = self.require_file("stages/08-critique/CONTEXT.md").read_text(encoding="utf-8")
        self.assertRegex(s08_txt, r"(?i)order[- ]neutral", "Stage 08 must enforce Case 11 order-neutral comparison")
        wf_txt = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        self.assertRegex(wf_txt, r"(?i)order[- ]neutral", "WORKFLOW.md must encode Case 11 order-neutral comparison")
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
            self.assertIn("Women's 200m Butterfly, 1986", (proj / "request.md").read_text(encoding="utf-8"))
            st = run_python(
                workflow_tool, ["status", "medal-versions", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            st_json = parse_json_stdout(
                self, st, required_keys=("ok", "mode", "errors"), context="status medal-versions"
            )
            self.assertEqual(st.returncode, 0, st_json)
            self.assertTrue(st_json["ok"], st_json)
            self.assertEqual(st_json["mode"], "compare-drafts")
            self.assertEqual(st_json["errors"], [], st_json)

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
            ok_json = parse_json_stdout(
                self, ok, required_keys=("ok", "errors"), context="validate-deliverable medal-versions"
            )
            self.assertEqual(ok.returncode, 0, ok.stdout)
            self.assertTrue(ok_json["ok"], ok_json)
            self.assertEqual(ok_json["errors"], [], ok_json)
            jg = run_python(workflow_tool, ["check-jargon", str(comp_deliv), "--json"], cwd=self.repo_root)
            jg_json = parse_json_stdout(
                self, jg, required_keys=("ok", "violations"), context="check-jargon medal-versions"
            )
            self.assertEqual(jg.returncode, 0, jg_json)
            self.assertTrue(jg_json["ok"], jg_json)
            self.assertEqual(jg_json["violations"], [], jg_json)

            # Negative guard: injecting chronology-assuming phrasing in SUMMARY.md fails validation
            sum_p = proj / "SUMMARY.md"
            orig_sum = sum_p.read_text(encoding="utf-8")
            sum_p.write_text(
                orig_sum + "\nIn the newer draft you restored from the attic scene.\n",
                encoding="utf-8",
            )
            bad = run_python(
                workflow_tool,
                ["validate-deliverable", "medal-versions", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad, "chronology-assuming wording in Case 11 comparison")
            bad_json = parse_json_stdout(
                self, bad, required_keys=("ok", "errors"), context="chronology leak SUMMARY.md"
            )
            self.assertFalse(bad_json["ok"], bad_json)
            self.assertTrue(bool(bad_json["errors"]), bad_json)
            self.assertRegex(
                "\n".join(bad_json["errors"]),
                r"(?i)order[- ]assuming|chronolog|newer\s+draft|restored?\s+from",
            )

            # Negative guard: order-assuming phrasing in PROPOSALS.md must also fail when SUMMARY.md is clean
            sum_p.write_text(orig_sum, encoding="utf-8")
            prop_p = proj / "PROPOSALS.md"
            prop_p.write_text(
                prop_p.read_text(encoding="utf-8") + "\nIn the original draft you cut the kitchen radio beat.\n",
                encoding="utf-8",
            )
            bad_prop = run_python(
                workflow_tool,
                ["validate-deliverable", "medal-versions", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad_prop, "chronology-assuming wording in Case 11 PROPOSALS.md")
            bad_prop_json = parse_json_stdout(
                self, bad_prop, required_keys=("ok", "errors"), context="chronology leak PROPOSALS.md"
            )
            self.assertFalse(bad_prop_json["ok"], bad_prop_json)
            self.assertRegex("\n".join(bad_prop_json["errors"]), r"(?i)PROPOSALS\.md")
            self.assertRegex(
                "\n".join(bad_prop_json["errors"]),
                r"(?i)order[- ]assuming|chronolog|you\s+cut|original\s+draft",
            )

    @e2e_test("T4-SCEN-04", tier=4, feature="F9", features=("F2", "F5", "F7", "F8", "F9"))
    def test_scen_04_sound_scene_health_checkup_without_stock_faults_case_10(self):
        case10 = self.require_file("kept-cases/10-sound-scene-nothing-wrong.md").read_text(encoding="utf-8")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        self.assertIn("already says GREEN", case10)
        self.require_file(".claude/skills/dialogue/SKILL.md")
        s08_txt = self.require_file("stages/08-critique/CONTEXT.md").read_text(encoding="utf-8")
        self.assertRegex(s08_txt, r"(?i)sound[- ]scenes?")
        self.assertRegex(s08_txt, r"(?i)stock\s+notes")
        wf_txt = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        self.assertRegex(wf_txt, r"(?i)nothing\s+(?:important\s+(?:is\s+)?)?wrong|no\s+important\s+fault")
        self.assertRegex(wf_txt, r"(?i)stock\s+notes")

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
            self.assertIn("already says GREEN", (proj / "request.md").read_text(encoding="utf-8"))
            st = run_python(
                workflow_tool, ["status", "green-envelope", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            st_json = parse_json_stdout(
                self, st, required_keys=("ok", "mode", "errors"), context="status green-envelope"
            )
            self.assertEqual(st.returncode, 0, st_json)
            self.assertTrue(st_json["ok"], st_json)
            self.assertEqual(st_json["mode"], "craft-diagnosis")
            self.assertEqual(st_json["errors"], [], st_json)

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
            val_json = parse_json_stdout(
                self, val, required_keys=("ok", "errors"), context="validate-deliverable green-envelope"
            )
            self.assertEqual(val.returncode, 0, val.stdout)
            self.assertTrue(val_json["ok"], val_json)
            self.assertEqual(val_json["errors"], [], val_json)
            jg = run_python(workflow_tool, ["check-jargon", str(diag), "--json"], cwd=self.repo_root)
            jg_json = parse_json_stdout(
                self, jg, required_keys=("ok", "violations"), context="check-jargon green-envelope"
            )
            self.assertEqual(jg.returncode, 0, jg.stdout)
            self.assertTrue(jg_json["ok"], jg_json)
            self.assertEqual(jg_json["violations"], [], jg_json)

            # Negative guard: leaking workshop verdict codes into the diagnosis deliverable fails both validators
            diag.write_text(diag_text + "\n- Verdict code: status: held; value charge steady.\n", encoding="utf-8")
            bad_val = run_python(
                workflow_tool,
                ["validate-deliverable", "green-envelope", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad_val, "workshop verdict code leaked into Case 10 diagnosis deliverable")
            bad_val_json = parse_json_stdout(
                self, bad_val, required_keys=("ok", "errors"), context="polluted Case 10 validate-deliverable"
            )
            self.assertFalse(bad_val_json["ok"], bad_val_json)
            self.assertTrue(bool(bad_val_json["errors"]), bad_val_json)
            self.assertRegex("\n".join(bad_val_json["errors"]), r"(?i)status:\s*held|value\s+charge|jargon")

            bad_jg = run_python(workflow_tool, ["check-jargon", str(diag), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, bad_jg, "check-jargon must reject leaked workshop verdict codes in Case 10")
            bad_jg_json = parse_json_stdout(
                self, bad_jg, required_keys=("ok", "violations"), context="polluted Case 10 check-jargon"
            )
            self.assertFalse(bad_jg_json["ok"], bad_jg_json)
            self.assertGreaterEqual(len(bad_jg_json["violations"]), 2, bad_jg_json)
            found_terms = " | ".join(str(v.get("term", "")).lower() for v in bad_jg_json["violations"])
            self.assertIn("status: held", found_terms)
            self.assertIn("value charge", found_terms)

    @e2e_test("T4-SCEN-05", tier=4, feature="F2", features=("F2", "F3", "F5", "F7", "F10"))
    def test_scen_05_unseen_orchard_class_spoiler_free_surprise_revision_and_live_audit(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            # Verify raw init --spoiler-free writes Spoiler Free: true before helper scaffolding
            raw_sf_dir = Path(tmp) / "raw_sf"
            raw_sf_dir.mkdir()
            raw_init = run_python(
                workflow_tool,
                [
                    "init",
                    "raw-orchard",
                    "--mode",
                    "revise-draft",
                    "--spoiler-free",
                    "--request",
                    "Keep the story a surprise while tightening pacing.",
                    "--projects-dir",
                    str(raw_sf_dir),
                ],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, raw_init, "raw init --spoiler-free")
            self.assertEqual(raw_init.returncode, 0, raw_init.stderr)
            raw_state_path = raw_sf_dir / "raw-orchard" / "STATE.md"
            self.assertTrue(raw_state_path.is_file(), "init --spoiler-free did not create STATE.md")
            self.assertRegex(raw_state_path.read_text(encoding="utf-8"), r"(?im)spoiler\s+free.*true")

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
                "## 2. Path\n\nVery slow redundant walking description across muddy wheel ruts. [from: 06 step 2]\n",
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
            ed1 = run_python(exact_script, ["--edits", str(o1)], cwd=proj)
            assert_no_traceback(self, ed1, "apply_exact_edits surprise-orchard R1")
            self.assertEqual(ed1.returncode, 0, ed1.stderr)
            self.assertTrue(v2.is_file(), "apply_exact_edits.py did not create target draft-v2.md")
            self.assertIn("Hoofprints ran", v2.read_text(encoding="utf-8"))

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
            ed2 = run_python(exact_script, ["--edits", str(o2)], cwd=proj)
            assert_no_traceback(self, ed2, "apply_exact_edits surprise-orchard R2")
            self.assertEqual(ed2.returncode, 0, ed2.stderr)
            self.assertTrue(v3.is_file(), "apply_exact_edits.py did not create target draft-v3.md")
            os.utime(v1, (1_700_000_015, 1_700_000_015))
            os.utime(v2, (1_700_000_025, 1_700_000_025))
            os.utime(v3, (1_700_000_035, 1_700_000_035))

            deliv = proj / "deliverables" / "draft-v3.md"
            (proj / "deliverables" / "draft-v2.md").unlink(missing_ok=True)
            cv = run_python(workflow_tool, ["clean-view", str(v3), "--output", str(deliv)], cwd=self.repo_root)
            assert_no_traceback(self, cv, "clean-view surprise-orchard")
            self.assertEqual(cv.returncode, 0, cv.stderr)
            self.assertTrue(deliv.is_file(), "clean-view did not create deliverables/draft-v3.md")
            deliv_txt = deliv.read_text(encoding="utf-8")
            self.assertIn(sacred, deliv_txt)
            self.assertIn("Fresh cart tracks cut across muddy wheel ruts.", deliv_txt)
            self.assertNotIn("Very slow redundant walking description", deliv_txt)
            self.assertNotIn("[from:", deliv_txt)

            hits, _ = count_verbatim_spans(
                [v1.read_text(encoding="utf-8"), deliv_txt],
                (proj / "SUMMARY.md").read_text(encoding="utf-8"),
                run_length=8,
            )
            self.assertEqual(hits, 0, "Spoiler-free SUMMARY.md must share 0 >=8-word spans with drafts")

            val = run_python(
                workflow_tool,
                ["validate-deliverable", "surprise-orchard", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            val_json = parse_json_stdout(
                self, val, required_keys=("ok", "errors"), context="validate-deliverable surprise-orchard"
            )
            self.assertEqual(val.returncode, 0, val.stdout)
            self.assertTrue(val_json["ok"], val_json)
            self.assertEqual(val_json["errors"], [], val_json)

            # Negative guard: leaking >=8-word verbatim draft prose into SUMMARY.md must fail spoiler-free validation
            sum_path = proj / "SUMMARY.md"
            sum_path.write_text(sum_path.read_text(encoding="utf-8") + f"\n{sacred}\n", encoding="utf-8")
            bad_val = run_python(
                workflow_tool,
                ["validate-deliverable", "surprise-orchard", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad_val, "spoiler leak in spoiler-free SUMMARY.md must fail validation")
            bad_json = parse_json_stdout(
                self, bad_val, required_keys=("ok", "errors"), context="spoiler leak surprise-orchard"
            )
            self.assertFalse(bad_json["ok"], bad_json)
            self.assertIn("spoiler", " ".join(bad_json["errors"]).lower())

        # Live spoiler-free verification of projects/unseen-orchard/ (never printing prose)
        unseen_dir = self.require_dir("projects/unseen-orchard")
        unseen_state = self.require_file(unseen_dir / "STATE.md")
        unseen_readme = self.require_file(unseen_dir / "README.md")
        self.assertRegex(unseen_state.read_text(encoding="utf-8"), r"(?im)spoiler\s+free.*true")
        jg_unseen = run_python(
            workflow_tool,
            ["check-jargon", str(unseen_readme), str(unseen_state), "--json"],
            cwd=self.repo_root,
        )
        jg_unseen_json = parse_json_stdout(
            self, jg_unseen, required_keys=("ok", "violations"), context="check-jargon unseen-orchard"
        )
        self.assertEqual(jg_unseen.returncode, 0, jg_unseen_json)
        self.assertTrue(jg_unseen_json["ok"], jg_unseen_json)
        self.assertEqual(jg_unseen_json["violations"], [], jg_unseen_json)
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
            s1_json = parse_json_stdout(
                self, s1, required_keys=("ok", "round", "errors", "warnings"), context="status Session 1"
            )
            self.assertEqual(s1.returncode, 0, s1_json)
            self.assertTrue(s1_json["ok"])
            self.assertEqual(s1_json["round"], 1)
            self.assertEqual(s1_json["errors"], [], s1_json)
            self.assertEqual(s1_json["warnings"], [], s1_json)

            r1_val = run_python(
                workflow_tool,
                ["validate-deliverable", "cold-bridge", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, r1_val, "Round 1 workspace must fail validate-deliverable")
            self.assertFalse(parse_json_stdout(self, r1_val, required_keys=("ok", "errors"))["ok"])

            # External upstream edit before Session 2: brief-v2.md written with newer timestamp
            brief_v2 = proj / "artifacts" / "brief-v2.md"
            brief_v2.write_text("# Updated Brief v2\n\nBridge collapse shifted to dawn.\n", encoding="utf-8")
            os.utime(brief_v2, (1_700_000_200, 1_700_000_200))
            st_path = proj / "STATE.md"
            orig_st = st_path.read_text(encoding="utf-8")
            upd_st = orig_st.replace("`artifacts/brief-v1.md` (v1)", "`artifacts/brief-v2.md` (v2)")
            self.assertNotEqual(upd_st, orig_st, "STATE.md active artifact update was a no-op")
            st_path.write_text(upd_st, encoding="utf-8")

            stale_st = run_python(
                workflow_tool, ["status", "cold-bridge", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            assert_clean_failure(self, stale_st, "upstream brief-v2.md newer than draft-v2.md must fail status")
            stale_json = parse_json_stdout(
                self, stale_st, required_keys=("ok", "errors", "warnings"), context="stale status cold-bridge"
            )
            self.assertFalse(stale_json["ok"], stale_json)
            self.assertTrue(bool(stale_json["errors"]), stale_json)
            stale_errs = "\n".join(stale_json["errors"])
            self.assertIn("brief-v2.md", stale_errs)
            self.assertIn("draft-v2.md", stale_errs)

            # Session 2 cold-resumes IN-PLACE on the same proj directory, rebuilds draft-v3.md, and completes Round 2
            draft_v3 = proj / "artifacts" / "draft-v3.md"
            draft_v3.write_text(
                "# Cold Bridge — Dawn Revision\n\n## 1. The Approach\n\n"
                "Cold gray dawn broke over the limestone arches as Mara tested the iron windlass before descending.\n\n"
                "## 2. The Watch\n\n"
                "Dark river water hissed through the upper paddle while Mara pried silt from her childhood brass watch.\n",
                encoding="utf-8",
            )
            os.utime(draft_v3, (1_700_000_250, 1_700_000_250))
            (proj / "deliverables" / "draft-v2.md").unlink(missing_ok=True)
            deliv_v3 = proj / "deliverables" / "draft-v3.md"
            cv = run_python(workflow_tool, ["clean-view", str(draft_v3), "--output", str(deliv_v3)], cwd=self.repo_root)
            assert_no_traceback(self, cv, "clean-view cold-bridge Session 2")
            self.assertEqual(cv.returncode, 0, cv.stderr)
            self.assertTrue(deliv_v3.is_file(), "clean-view did not create deliverables/draft-v3.md")
            deliv_v3_txt = deliv_v3.read_text(encoding="utf-8")
            self.assertIn("Cold gray dawn", deliv_v3_txt)
            self.assertIn("Dark river water", deliv_v3_txt)
            os.utime(deliv_v3, (1_700_000_260, 1_700_000_260))

            resumed_st = upd_st.replace("`artifacts/draft-v2.md` (v2", "`artifacts/draft-v3.md` (v3")
            resumed_st = resumed_st.replace("`deliverables/draft-v2.md`", "`deliverables/draft-v3.md`")
            resumed_st = update_state_field(resumed_st, "Iteration Round", "2 / 3")
            self.assertNotEqual(resumed_st, upd_st, "In-place cold resume STATE.md update was a no-op")
            st_path.write_text(resumed_st, encoding="utf-8")

            notes_path = proj / "NOTES.md"
            notes_path.write_text(
                notes_path.read_text(encoding="utf-8").rstrip()
                + "\n\n### Round 2\n\n"
                "- **Goal Check**: Rebuilt draft-v3.md against updated dawn brief-v2.md while preserving constraints.\n"
                "- **Cold Reader**: Verified dawn lighting and bridge tension read clearly without internal notes.\n"
                "- **Craft & Counterfactual (Craft/Counterfactual)**: Confirmed dawn shift improves physical sightlines.\n"
                "- **Plain-Language & Contrastive-Why (Plain-Language/Why-Not)**: Confirmed everyday English trade-offs.\n"
                "- **Revision Action**: Rebuilt `artifacts/draft-v3.md` and refreshed `deliverables/draft-v3.md`.\n",
                encoding="utf-8",
            )

            s2 = run_python(
                workflow_tool, ["status", "cold-bridge", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            s2_json = parse_json_stdout(
                self, s2, required_keys=("ok", "round", "errors", "warnings"), context="status Session 2"
            )
            self.assertEqual(s2.returncode, 0, s2_json)
            self.assertTrue(s2_json["ok"], s2_json)
            self.assertEqual(s2_json["round"], 2)
            self.assertEqual(s2_json["errors"], [], s2_json)
            self.assertEqual(s2_json["warnings"], [], s2_json)

            val = run_python(
                workflow_tool,
                ["validate-deliverable", "cold-bridge", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            val_json = parse_json_stdout(
                self, val, required_keys=("ok", "errors"), context="validate-deliverable cold-bridge"
            )
            self.assertEqual(val.returncode, 0, val.stdout)
            self.assertTrue(val_json["ok"], val_json)
            self.assertEqual(val_json["errors"], [], val_json)

        # Post-handover owner edit recorded via diff-edits
        diff_proc, oe_txt = stage_post_handover_edit_and_diff(self, self.repo_root, slug="cold-bridge")
        assert_no_traceback(self, diff_proc, "diff-edits cold-bridge")
        self.assertEqual(diff_proc.returncode, 0, diff_proc.stderr)
        self.assertNotIn("no post-handover edits detected", (diff_proc.stdout or "").lower())
        appended_rows = [
            ln.strip() for ln in oe_txt.splitlines() if ln.strip().startswith("|") and "cold-bridge" in ln
        ]
        self.assertGreaterEqual(
            len(appended_rows), 1, f"diff-edits did not append a cold-bridge row to owner-edits.md:\n{oe_txt}"
        )
        self.assertIn("deliverables/draft-v2.md", appended_rows[-1])
        self.assertGreaterEqual(appended_rows[-1].count("|"), 8)

    @e2e_test("T4-SCEN-07", tier=4, feature="F10", features=("F1", "F4", "F5", "F7", "F9", "F10"))
    def test_scen_07_live_comprehensive_audit_of_worked_example_new_story(self):
        proj = self.require_dir("projects/example-new-story")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")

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
            size = fp.stat().st_size
            self.assertGreater(size, 0, f"{fname} in example-new-story must be non-empty")
            self.assertLess(size, 100_000)

        for subcmd in ("status", "validate-deliverable", "validate-project"):
            proc = run_python(workflow_tool, [subcmd, "example-new-story", "--json"], cwd=self.repo_root)
            req_keys = ("ok", "errors", "warnings", "round", "mode") if subcmd == "status" else ("ok", "errors")
            payload = parse_json_stdout(self, proc, required_keys=req_keys, context=f"{subcmd} example-new-story")
            self.assertEqual(proc.returncode, 0, payload)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["errors"], [], f"{subcmd} reported unexpected errors: {payload}")
            if subcmd == "status":
                self.assertEqual(payload["mode"], "new-story")
                self.assertGreaterEqual(payload["round"], 2)
                self.assertEqual(payload["warnings"], [], payload)

        v1_files, v2_files = select_versioned_artifacts(proj / "artifacts")
        self.assertGreaterEqual(len(v1_files), 1, "example-new-story missing v1 artifact")
        self.assertGreaterEqual(len(v2_files), 1, "example-new-story missing v2+ artifact")
        crit_files = sorted((proj / "critiques").glob("*.md"))
        self.assertGreaterEqual(len(crit_files), 2, "example-new-story requires >= 2 critique files")

        state_txt = (proj / "STATE.md").read_text(encoding="utf-8")
        self.assertRegex(state_txt, r"(?im)workflow\s+mode.*new-story")
        self.assertRegex(state_txt, r"(?im)run\s+mode.*unaided")
        notes_txt = (proj / "NOTES.md").read_text(encoding="utf-8")
        for pat in (
            r"(?im)^##\s+Pinned\s+Request",
            r"(?im)^##\s+Working\s+Assumptions",
            r"(?im)^##\s+.*(?:Domain|Subject).*Research",
            r"(?im)^##\s+Design[- ]Space\s+Axes",
            r"(?im)^##\s+Iteration.*Ledger",
        ):
            self.assertRegex(notes_txt, pat, f"example-new-story NOTES.md missing section matching {pat}")
        dec_txt = (proj / "DECISIONS.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(
            len(re.findall(r"(?im)^##\s+Decision\s+\d+", dec_txt)),
            2,
            "example-new-story DECISIONS.md requires >= 2 numbered decisions",
        )

        delivs = sorted((proj / "deliverables").glob("*.md"))
        self.assertGreaterEqual(len(delivs), 1)
        for d_path in delivs:
            d_size = d_path.stat().st_size
            self.assertGreater(d_size, 0, f"Deliverable {d_path.name} must be non-empty")
            self.assertLess(d_size, 100_000, f"Deliverable {d_path.name} exceeds 100,000 B ceiling")
            d_txt = d_path.read_text(encoding="utf-8")
            self.assertNotIn("[from:", d_txt, f"Unstripped [from: marker in {d_path.name}")
            self.assertIsNone(re.search(r"(?im)^##\s+Verify(?:\s|$)", d_txt), f"Unstripped ## Verify in {d_path.name}")
            cnt = run_python(exact_script, ["--count", str(d_path)], cwd=self.repo_root)
            assert_no_traceback(self, cnt, f"--count {d_path.name}")
            self.assertEqual(cnt.returncode, 0, cnt.stderr)
            m_cnt = re.search(r":\s*(\d+)\s+words", cnt.stdout)
            self.assertIsNotNone(m_cnt, f"--count output missing word count for {d_path.name}: {cnt.stdout!r}")
            self.assertGreaterEqual(int(m_cnt.group(1)), 20, f"Deliverable {d_path.name} story word count too small")

        jg = run_python(
            workflow_tool,
            [
                "check-jargon",
                str(proj / "PROPOSALS.md"),
                str(proj / "SUMMARY.md"),
                str(proj / "DECISIONS.md"),
                str(proj / "OPEN_QUESTIONS.md"),
                *[str(d) for d in delivs],
                "--json",
            ],
            cwd=self.repo_root,
        )
        jg_json = parse_json_stdout(self, jg, required_keys=("ok", "violations"))
        self.assertEqual(jg.returncode, 0, jg_json)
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
            size = fp.stat().st_size
            self.assertGreater(size, 0, f"{fname} in example-draft-revision must be non-empty")
            self.assertLess(size, 100_000)
        readme_size = projects_readme.stat().st_size
        self.assertGreater(readme_size, 0, "projects/README.md must be non-empty")
        self.assertLess(readme_size, 100_000)

        for subcmd in ("status", "validate-deliverable", "validate-project"):
            proc = run_python(workflow_tool, [subcmd, "example-draft-revision", "--json"], cwd=self.repo_root)
            req_keys = ("ok", "errors", "warnings", "round", "mode") if subcmd == "status" else ("ok", "errors")
            payload = parse_json_stdout(
                self, proc, required_keys=req_keys, context=f"{subcmd} example-draft-revision"
            )
            self.assertEqual(proc.returncode, 0, payload)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["errors"], [], f"{subcmd} reported unexpected errors: {payload}")
            if subcmd == "status":
                self.assertEqual(payload["mode"], "revise-draft")
                self.assertGreaterEqual(payload["round"], 2)
                self.assertEqual(payload["warnings"], [], payload)

        v1_files, v2_files = select_versioned_artifacts(proj / "artifacts")
        self.assertGreaterEqual(len(v1_files), 1)
        self.assertGreaterEqual(len(v2_files), 1)
        self.assertNotEqual(
            v1_files[0].read_text(encoding="utf-8"),
            v2_files[0].read_text(encoding="utf-8"),
            "example-draft-revision v2 draft must differ from v1 draft",
        )
        crit_files = sorted((proj / "critiques").glob("*.md"))
        self.assertGreaterEqual(len(crit_files), 2, "example-draft-revision requires >= 2 critique files")

        json_orders = sorted((proj / "revisions").glob("*.json"))
        self.assertGreaterEqual(len(json_orders), 1)

        delivs = sorted((proj / "deliverables").glob("*.md"))
        self.assertGreaterEqual(len(delivs), 1)
        for d_path in delivs:
            d_size = d_path.stat().st_size
            self.assertGreater(d_size, 0, f"Deliverable {d_path.name} must be non-empty")
            self.assertLess(d_size, 100_000, f"Deliverable {d_path.name} exceeds 100,000 B ceiling")
            d_txt = d_path.read_text(encoding="utf-8")
            self.assertNotIn("[from:", d_txt)
            self.assertIsNone(re.search(r"(?im)^##\s+Verify(?:\s|$)", d_txt))
            cnt = run_python(exact_script, ["--count", str(d_path)], cwd=self.repo_root)
            assert_no_traceback(self, cnt, f"--count {d_path.name}")
            self.assertEqual(cnt.returncode, 0, cnt.stderr)
            m_cnt = re.search(r":\s*(\d+)\s+words", cnt.stdout)
            self.assertIsNotNone(m_cnt, f"--count output missing word count for {d_path.name}: {cnt.stdout!r}")
            self.assertGreater(int(m_cnt.group(1)), 50, f"Deliverable {d_path.name} story word count too small")

        # Verify revisions/*.json edit orders are valid, non-empty, applied, and preserve all declared sacred_lines
        combined_deliv = "\n".join(d.read_text(encoding="utf-8") for d in delivs)
        edits_checked = 0
        sacred_checked = 0
        for order_file in json_orders:
            try:
                order_data = json.loads(order_file.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                self.fail(f"Malformed JSON in {order_file.name}: {exc}")
            self.assertIsInstance(order_data, dict, f"Edit order {order_file.name} must be a JSON object")

            edits = order_data.get("edits")
            self.assertIsInstance(edits, list, f"{order_file.name} 'edits' must be a list")
            self.assertGreaterEqual(len(edits), 1, f"{order_file.name} must declare at least one edit")
            for ed in edits:
                self.assertIsInstance(ed, dict, f"Each edit entry in {order_file.name} must be an object")
                repl = ed.get("replace")
                self.assertIsInstance(repl, str, f"Edit 'replace' in {order_file.name} must be a string")
                self.assertTrue(repl.strip(), f"Edit 'replace' in {order_file.name} must be non-empty")
                self.assertIn(
                    repl.strip(),
                    combined_deliv,
                    f"Replacement prose from {order_file.name} missing in final deliverables",
                )
                edits_checked += 1

            checks = order_data.get("checks")
            self.assertIsInstance(checks, dict, f"{order_file.name} 'checks' must be an object")
            sacred_list = checks.get("sacred_lines")
            self.assertIsInstance(sacred_list, list, f"{order_file.name} 'sacred_lines' must be a list")
            for item in sacred_list:
                if isinstance(item, str) and item.strip():
                    self.assertIn(
                        item.strip(),
                        combined_deliv,
                        f"Sacred line from {order_file.name} missing in final deliverables",
                    )
                    sacred_checked += 1
                elif isinstance(item, dict) and item.get("position") == "first_story_line" and item.get("file"):
                    src_path = (order_file.parent / str(item["file"])).resolve()
                    self.assertTrue(
                        src_path.is_file(),
                        f"Sacred-line source file {item['file']!r} in {order_file.name} does not exist",
                    )
                    first_line = extract_first_story_prose_line(src_path.read_text(encoding="utf-8"))
                    self.assertTrue(first_line, f"Could not extract first story line from {src_path.name}")
                    self.assertIn(
                        first_line,
                        combined_deliv,
                        f"first_story_line from {order_file.name} missing in final deliverables",
                    )
                    sacred_checked += 1
        self.assertGreaterEqual(edits_checked, 1, "No applied edits verified across revisions/*.json")
        self.assertGreaterEqual(sacred_checked, 1, "No sacred_lines verified across revisions/*.json")

        rev_prop_txt = (proj / "PROPOSALS.md").read_text(encoding="utf-8")
        proposals = extract_proposals(rev_prop_txt)
        self.assertGreaterEqual(len(proposals), 3)
        for i in range(len(proposals)):
            for j in range(i + 1, len(proposals)):
                self.assertLess(jaccard_similarity(proposals[i][1], proposals[j][1]), 0.72)
        self.assertEqual(verify_proposals_contrastive_and_causal_depth(rev_prop_txt), [])

        jg_rev = run_python(
            workflow_tool,
            [
                "check-jargon",
                str(proj / "PROPOSALS.md"),
                str(proj / "SUMMARY.md"),
                str(proj / "DECISIONS.md"),
                str(proj / "OPEN_QUESTIONS.md"),
                *[str(d) for d in delivs],
                "--json",
            ],
            cwd=self.repo_root,
        )
        jg_rev_json = parse_json_stdout(
            self, jg_rev, required_keys=("ok", "violations"), context="check-jargon example-draft-revision"
        )
        self.assertEqual(jg_rev.returncode, 0, jg_rev_json)
        self.assertTrue(jg_rev_json["ok"], jg_rev_json)
        self.assertEqual(jg_rev_json["violations"], [], jg_rev_json)

        jg_readme = run_python(workflow_tool, ["check-jargon", str(projects_readme), "--json"], cwd=self.repo_root)
        jg_readme_json = parse_json_stdout(
            self, jg_readme, required_keys=("ok", "violations"), context="check-jargon projects/README.md"
        )
        self.assertEqual(jg_readme.returncode, 0, jg_readme_json)
        self.assertTrue(jg_readme_json["ok"], jg_readme_json)
        self.assertEqual(jg_readme_json["violations"], [], jg_readme_json)
        readme_txt = projects_readme.read_text(encoding="utf-8")
        for expected_proj in ("example-new-story", "example-draft-revision", "unseen-orchard"):
            self.assertIn(expected_proj, readme_txt, f"projects/README.md must document {expected_proj}")
        self.assertRegex(readme_txt, r"(?i)spoiler[- ]free|unread")
        self.assertEqual(verify_markdown_links(self.repo_root, projects_readme), [])

        self.require_file(unseen_dir / "STATE.md")
        self.require_file(unseen_dir / "README.md")
        unseen_errs = verify_unseen_orchard_tree(unseen_dir, stages_dir=self.repo_root / "stages")
        self.assertEqual(unseen_errs, [], unseen_errs)
