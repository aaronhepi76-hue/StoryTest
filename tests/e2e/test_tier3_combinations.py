"""Tier 3 Opaque-Box E2E Tests: 18 Multi-Step Cross-Feature Interaction Pipelines (T3-INT-01..18)."""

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
    copy_repo_for_mutation,
    delete_h2_section,
    init_and_populate_workspace,
    parse_json_stdout,
    replace_h2_section,
    run_python,
    stage_post_handover_edit_and_diff,
    update_state_field,
    verify_research_pillars,
)


class Tier3CombinationTests(E2ETestCase):
    """18 multi-step cross-feature pipelines exercising subsystem boundaries end-to-end."""

    @e2e_test("T3-INT-01", tier=3, feature="F4", features=("F4", "F5"))
    def test_int_01_init_to_round1_status_to_round2_validate_deliverable_lifecycle(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            init_proc = run_python(
                workflow_tool,
                [
                    "init",
                    "canal-lantern",
                    "--mode",
                    "new-story",
                    "--request",
                    "A lock-keeper finds a stopped pocket watch in a drained chamber.",
                    "--projects-dir",
                    tmp,
                ],
                cwd=self.repo_root,
            )
            self.assertEqual(init_proc.returncode, 0, init_proc.stderr)
            self.require_dir(Path(tmp) / "canal-lantern")

            # Freshly initialized workspace must NOT pass validate-deliverable before Round 2 completion
            early_val = run_python(
                workflow_tool,
                ["validate-deliverable", "canal-lantern", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, early_val, "freshly initialized workspace cannot pass validate-deliverable")
            self.assertFalse(parse_json_stdout(self, early_val, required_keys=("ok",))["ok"])

            # Advance to cold-resumable Round 1 checkpoint -> status passes, validate-deliverable still fails (<2 rounds)
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp) / "p2",
                slug="canal-lantern",
                mode="new-story",
                round_num=1,
            )
            r1_status = run_python(
                workflow_tool, ["status", "canal-lantern", "--projects-dir", str(proj.parent), "--json"], cwd=self.repo_root
            )
            r1_st_json = parse_json_stdout(self, r1_status, required_keys=("ok", "round"))
            self.assertEqual(r1_status.returncode, 0, f"Round 1 checkpoint status failed: {r1_st_json}")
            self.assertTrue(r1_st_json["ok"])
            self.assertEqual(r1_st_json["round"], 1)

            r1_val = run_python(
                workflow_tool,
                ["validate-deliverable", "canal-lantern", "--projects-dir", str(proj.parent), "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, r1_val, "Round 1 checkpoint must fail validate-deliverable (<2 rounds)")
            r1_val_json = parse_json_stdout(self, r1_val, required_keys=("ok", "errors"))
            self.assertFalse(r1_val_json["ok"])
            self.assertRegex("\n".join(r1_val_json["errors"]), r"(?i)round.*2|2.*round")

            # Advance to Round 2 / 3 completion -> both status and validate-project pass
            init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp) / "p3",
                slug="canal-lantern",
                mode="new-story",
                round_num=2,
            )
            r2_status = run_python(
                workflow_tool,
                ["status", "canal-lantern", "--projects-dir", str(Path(tmp) / "p3"), "--json"],
                cwd=self.repo_root,
            )
            r2_st_json = parse_json_stdout(self, r2_status, required_keys=("ok", "round"))
            self.assertEqual(r2_status.returncode, 0, f"Round 2 status failed: {r2_st_json}")
            self.assertTrue(r2_st_json["ok"])
            self.assertEqual(r2_st_json["round"], 2)

            r2_val = run_python(
                workflow_tool,
                ["validate-project", "canal-lantern", "--projects-dir", str(Path(tmp) / "p3"), "--json"],
                cwd=self.repo_root,
            )
            r2_json = parse_json_stdout(self, r2_val, required_keys=("ok", "errors"))
            self.assertEqual(r2_val.returncode, 0, f"Round 2 validate-project failed: {r2_json}")
            self.assertTrue(r2_json["ok"])

    @e2e_test("T3-INT-02", tier=3, feature="F3", features=("F3", "F5"))
    def test_int_02_revise_draft_exact_edits_to_word_count_to_clean_view_to_check_jargon(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self, self.repo_root, Path(tmp), slug="quay-revision", mode="revise-draft"
            )
            v1 = proj / "artifacts" / "draft-v1.md"
            v3 = proj / "artifacts" / "draft-v3.md"
            v1.write_text(
                "# Ferry Quay\n\n"
                "*Draft working copy [from: 06 step 2]*\n\n"
                "## 1. Slipway\n\n"
                "Cold spray blew across twelve stacked herring barrels. [from: 07 step 1]\n\n"
                "Mara gripped the slick mooring hawser tightly.\n\n"
                "## Verify\n\n- Internal audit notes.\n",
                encoding="utf-8",
            )
            order_path = proj / "revisions" / "round1-order.json"
            order_path.write_text(
                json.dumps(
                    {
                        "source": str(v1),
                        "target": str(v3),
                        "edits": [
                            {
                                "id": "R1",
                                "find": "twelve stacked herring barrels",
                                "replace": "nine tarred herring casks",
                                "match": "one",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            ed_proc = run_python(exact_script, ["--edits", str(order_path)], cwd=proj)
            self.assertEqual(ed_proc.returncode, 0, ed_proc.stderr)
            self.assertTrue(v3.is_file(), "apply_exact_edits.py did not create target draft-v3.md")
            v3_txt = v3.read_text(encoding="utf-8")
            self.assertIn("nine tarred herring casks", v3_txt)
            self.assertNotIn("twelve stacked herring barrels", v3_txt)

            cnt_art = run_python(exact_script, ["--count", str(v3)], cwd=self.repo_root)
            self.assertEqual(cnt_art.returncode, 0, cnt_art.stderr)
            m_art = re.search(r":\s*(\d+)\s+words", cnt_art.stdout)
            self.assertIsNotNone(m_art, f"--count output missing word count: {cnt_art.stdout!r}")
            art_words = int(m_art.group(1))
            self.assertEqual(art_words, 15, f"Expected exact 15 story words in edited draft, got {art_words}")

            clean_deliv = proj / "deliverables" / "draft-v3.md"
            cv_proc = run_python(
                workflow_tool, ["clean-view", str(v3), "--output", str(clean_deliv)], cwd=self.repo_root
            )
            self.assertEqual(cv_proc.returncode, 0, cv_proc.stderr)
            self.assertTrue(clean_deliv.is_file(), "clean-view did not create clean deliverable")
            clean_txt = clean_deliv.read_text(encoding="utf-8")
            self.assertIn("nine tarred herring casks", clean_txt)
            self.assertNotIn("## Verify", clean_txt)
            self.assertNotIn("Internal audit notes", clean_txt)
            self.assertNotIn("[from:", clean_txt)

            cnt_deliv = run_python(exact_script, ["--count", str(clean_deliv)], cwd=self.repo_root)
            self.assertEqual(cnt_deliv.returncode, 0, cnt_deliv.stderr)
            m_deliv = re.search(r":\s*(\d+)\s+words", cnt_deliv.stdout)
            self.assertIsNotNone(m_deliv, f"--count output missing word count: {cnt_deliv.stdout!r}")
            deliv_words = int(m_deliv.group(1))
            self.assertEqual(
                art_words, deliv_words, "clean-view must strip provenance/Verify without altering story word count"
            )

            jg_proc = run_python(workflow_tool, ["check-jargon", str(clean_deliv), "--json"], cwd=self.repo_root)
            jg_json = parse_json_stdout(self, jg_proc, required_keys=("ok", "violations"))
            self.assertEqual(jg_proc.returncode, 0, f"Cleaned deliverable failed check-jargon: {jg_json}")
            self.assertTrue(jg_json["ok"])

    @e2e_test("T3-INT-03", tier=3, feature="F3", features=("F3", "F8", "F9"))
    def test_int_03_sacred_line_and_untouched_section_with_three_orthogonal_draft_in_proposals(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self, self.repo_root, Path(tmp), slug="squall-pass", mode="revise-draft"
            )
            v1 = proj / "artifacts" / "draft-v1.md"
            v2_new = proj / "artifacts" / "draft-v2.md"
            v2_new.unlink(missing_ok=True)
            v1.write_text(
                "# North Pier\n\n"
                "## 1. Harbor\n\nThree trawlers rode quietly inside the stone mole.\n\n"
                "## 2. Squall\n\nHe felt very afraid because the wind was extremely loud and dangerous.\n\n"
                "## 3. Mooring\n\nSalt dried white along her knuckles as dawn broke clear.\n",
                encoding="utf-8",
            )
            order = proj / "revisions" / "squall-edit.json"
            order.write_text(
                json.dumps(
                    {
                        "source": str(v1),
                        "target": str(v2_new),
                        "edits": [
                            {
                                "id": "SQ1",
                                "find": "He felt very afraid because the wind was extremely loud and dangerous.",
                                "replace": "Hail drummed the wheelhouse glass while Jonas braced both knees against the helm.",
                            }
                        ],
                        "checks": {
                            "untouched_sections": ["## 1. Harbor"],
                            "sacred_lines": [{"file": str(v1), "position": "last_story_line"}],
                        },
                    }
                ),
                encoding="utf-8",
            )
            ed_proc = run_python(exact_script, ["--edits", str(order)], cwd=proj)
            self.assertEqual(ed_proc.returncode, 0, ed_proc.stderr)
            self.assertTrue(v2_new.is_file(), "apply_exact_edits.py did not create target draft-v2.md")
            new_text = v2_new.read_text(encoding="utf-8")
            self.assertIn(
                "Hail drummed the wheelhouse glass while Jonas braced both knees against the helm.",
                new_text,
            )
            self.assertNotIn("He felt very afraid", new_text)
            self.assertIn("Three trawlers rode quietly inside the stone mole.", new_text)
            self.assertIn("Salt dried white along her knuckles as dawn broke clear.", new_text)
            (proj / "deliverables" / "draft-v2.md").write_text(new_text, encoding="utf-8")

            val_proc = run_python(
                workflow_tool,
                ["validate-deliverable", "squall-pass", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            val_json = parse_json_stdout(self, val_proc, required_keys=("ok", "errors"))
            self.assertEqual(val_proc.returncode, 0, f"Draft-in workspace validation failed: {val_json}")
            self.assertTrue(val_json["ok"])

    @e2e_test("T3-INT-04", tier=3, feature="F5", features=("F5", "F9"))
    def test_int_04_clean_view_rescues_internal_trace_draft_before_check_jargon_gate(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            traced = tmp_path / "draft-v2.md"
            cleaned = tmp_path / "deliverable-v2.md"
            sentences = (
                "Rain ticked against the signalman's brass speaking-tube.",
                "Down the embankment, two red tail-lamps vanished into river mist.",
            )
            traced.write_text(
                f"# Signal Box\n\n## 1. Watch\n\n{sentences[0]} [from: 04 step 3; gap-theory]\n\n"
                f"{sentences[1]} [from: 07 step 2]\n\n## Verify\n\n- provenance: built\n",
                encoding="utf-8",
            )
            raw_jg = run_python(workflow_tool, ["check-jargon", str(traced), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, raw_jg, "unstripped working draft must fail check-jargon")
            self.assertFalse(parse_json_stdout(self, raw_jg, required_keys=("ok",))["ok"])

            cv = run_python(workflow_tool, ["clean-view", str(traced), "--output", str(cleaned)], cwd=self.repo_root)
            self.assertEqual(cv.returncode, 0, cv.stderr)

            clean_jg = run_python(workflow_tool, ["check-jargon", str(cleaned), "--json"], cwd=self.repo_root)
            clean_payload = parse_json_stdout(self, clean_jg, required_keys=("ok", "violations"))
            self.assertEqual(clean_jg.returncode, 0, f"clean-view output failed check-jargon: {clean_payload}")
            self.assertTrue(clean_payload["ok"])
            out_txt = cleaned.read_text(encoding="utf-8")
            for sent in sentences:
                self.assertIn(sent, out_txt)
            self.assertNotIn("## Verify", out_txt)
            self.assertNotIn("[from:", out_txt)

    @e2e_test("T3-INT-05", tier=3, feature="F4", features=("F4", "F5", "F8"))
    def test_int_05_upstream_artifact_update_flags_downstream_staleness_until_rebuilt(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self, self.repo_root, Path(tmp), slug="stale-chain", mode="new-story"
            )
            base_ts = 1_700_000_000
            # Baseline clean check
            st0 = run_python(workflow_tool, ["status", "stale-chain", "--projects-dir", tmp, "--json"], cwd=self.repo_root)
            p0 = parse_json_stdout(self, st0, required_keys=("ok", "errors", "warnings"))
            self.assertEqual(st0.returncode, 0, f"Initial workspace status failed: {p0}")
            self.assertTrue(p0["ok"], f"Initial workspace should be clean: {p0}")
            self.assertEqual(p0["errors"], [], f"Initial workspace should have no errors: {p0}")
            self.assertEqual(p0["warnings"], [], f"Initial workspace should have no warnings: {p0}")

            # Write newer upstream brief-v2.md (t+100) while active draft-v2.md remains at t+30 and Stale Artifacts says None
            brief_v2 = proj / "artifacts" / "brief-v2.md"
            brief_v2.write_text("# Updated Brief v2\n\nChanged antagonist and setting.\n", encoding="utf-8")
            os.utime(brief_v2, (base_ts + 100, base_ts + 100))

            state_path = proj / "STATE.md"
            orig_state_txt = state_path.read_text(encoding="utf-8")
            state_txt = orig_state_txt.replace("`artifacts/brief-v1.md` (v1)", "`artifacts/brief-v2.md` (v2)")
            self.assertNotEqual(state_txt, orig_state_txt, "STATE.md replacement for brief-v2.md was a no-op")
            state_path.write_text(state_txt, encoding="utf-8")

            st_stale = run_python(
                workflow_tool, ["status", "stale-chain", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            assert_clean_failure(
                self,
                st_stale,
                "status --json must fail cleanly when newer upstream brief-v2 invalidates older downstream draft-v2",
            )
            p_stale = parse_json_stdout(self, st_stale, required_keys=("ok", "errors", "warnings"))
            self.assertFalse(p_stale["ok"], f"status --json failed to flag staleness: {p_stale}")
            self.assertTrue(bool(p_stale["errors"]), f"status --json must report staleness error: {p_stale}")
            stale_errs = "\n".join(p_stale["errors"])
            self.assertIn("draft-v2.md", stale_errs)
            self.assertIn("brief-v2.md", stale_errs)

            # Rebuild downstream draft-v3.md (t+120) -> clean status restored
            draft_v3 = proj / "artifacts" / "draft-v3.md"
            draft_v3.write_text("# Rebuilt Draft v3\n\nAligned with Brief v2.\n", encoding="utf-8")
            os.utime(draft_v3, (base_ts + 120, base_ts + 120))
            rebuilt_state = state_txt.replace("`artifacts/draft-v2.md` (v2", "`artifacts/draft-v3.md` (v3")
            self.assertNotEqual(rebuilt_state, state_txt, "STATE.md replacement for draft-v3.md was a no-op")
            state_path.write_text(rebuilt_state, encoding="utf-8")
            st_rebuilt = run_python(
                workflow_tool, ["status", "stale-chain", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            p_rebuilt = parse_json_stdout(self, st_rebuilt, required_keys=("ok", "errors", "warnings"))
            self.assertEqual(st_rebuilt.returncode, 0, f"Rebuilt downstream draft should pass status: {p_rebuilt}")
            self.assertTrue(p_rebuilt["ok"])
            self.assertEqual(p_rebuilt["errors"], [])
            self.assertEqual(p_rebuilt["warnings"], [])

    @e2e_test("T3-INT-06", tier=3, feature="F9", features=("F4", "F5", "F9"))
    def test_int_06_binary_axis_justification_two_proposals_plus_hybrid_vs_unjustified_rejection(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            # Justified 2 proposals + Hybrid option passes per WORKFLOW.md binary-axis exception
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="binary-fork",
                mode="compare-drafts",
                binary_axis=True,
            )
            ok_proc = run_python(
                workflow_tool,
                ["validate-deliverable", "binary-fork", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            ok_json = parse_json_stdout(self, ok_proc, required_keys=("ok", "errors"))
            self.assertEqual(
                ok_proc.returncode,
                0,
                f"2 proposals + binary_axis_justification + Hybrid should pass the WORKFLOW.md binary-axis contract: {ok_json}",
            )
            self.assertTrue(ok_json["ok"])

            prop_p = proj / "PROPOSALS.md"
            notes_p = proj / "NOTES.md"
            orig_prop = prop_p.read_text(encoding="utf-8")
            orig_notes = notes_p.read_text(encoding="utf-8")

            # Removing binary_axis_justification ALONE must fail cleanly
            for fp, orig in ((prop_p, orig_prop), (notes_p, orig_notes)):
                cleaned = re.sub(r"(?im)^.*binary[_ ]axis[_ ]justification.*$\n?", "", orig)
                fp.write_text(cleaned, encoding="utf-8")
            no_just_proc = run_python(
                workflow_tool,
                ["validate-deliverable", "binary-fork", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, no_just_proc, "2 proposals without binary_axis_justification")
            self.assertFalse(parse_json_stdout(self, no_just_proc, required_keys=("ok",))["ok"])

            # Restore and remove ## Hybrid ALONE -> must also fail cleanly
            prop_p.write_text(orig_prop, encoding="utf-8")
            notes_p.write_text(orig_notes, encoding="utf-8")
            prop_p.write_text(delete_h2_section(orig_prop, r"^##\s+Hybrid"), encoding="utf-8")
            no_hybrid_proc = run_python(
                workflow_tool,
                ["validate-deliverable", "binary-fork", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, no_hybrid_proc, "2 proposals without ## Hybrid")
            self.assertFalse(parse_json_stdout(self, no_hybrid_proc, required_keys=("ok",))["ok"])

            # Removing BOTH binary_axis_justification AND ## Hybrid -> must fail cleanly
            for fp in (prop_p, notes_p):
                cleaned = re.sub(r"(?im)^.*binary[_ ]axis[_ ]justification.*$\n?", "", fp.read_text(encoding="utf-8"))
                fp.write_text(cleaned, encoding="utf-8")
            bad_proc = run_python(
                workflow_tool,
                ["validate-deliverable", "binary-fork", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad_proc, "2 proposals without binary_axis_justification + Hybrid")
            self.assertFalse(parse_json_stdout(self, bad_proc, required_keys=("ok",))["ok"])

    @e2e_test("T3-INT-07", tier=3, feature="F7", features=("F4", "F5", "F7"))
    def test_int_07_two_tier_ambiguity_recovery_minor_assumptions_and_major_creative_fork(self):
        wf_txt = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        self.assertRegex(wf_txt, r"(?i)reversible.*assumption")
        self.assertRegex(wf_txt, r"(?i)major creative fork")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            # Verify raw init scaffolding preserves two-tier OPEN_QUESTIONS.md contract before helper population
            scaffold_dir = Path(tmp) / "scaffold"
            scaffold_dir.mkdir()
            raw_init = run_python(
                workflow_tool,
                [
                    "init",
                    "forged-map",
                    "--mode",
                    "new-story",
                    "--request",
                    "Write a script about a forged map.",
                    "--projects-dir",
                    str(scaffold_dir),
                ],
                cwd=self.repo_root,
            )
            self.assertEqual(raw_init.returncode, 0, raw_init.stderr)
            raw_oq = (scaffold_dir / "forged-map" / "OPEN_QUESTIONS.md").read_text(encoding="utf-8")
            self.assertIn("Handled Unaided via Reversible Assumptions", raw_oq)
            self.assertIn("Optional Human Preferences", raw_oq)

            pop_dir = Path(tmp) / "populated"
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                pop_dir,
                slug="forged-map",
                mode="new-story",
                request_text="Write a script about a forged map.",
            )
            oq = (proj / "OPEN_QUESTIONS.md").read_text(encoding="utf-8")
            self.assertIn("Handled Unaided via Reversible Assumptions", oq)

            for subcmd in ("status", "validate-deliverable"):
                proc = run_python(
                    workflow_tool, [subcmd, "forged-map", "--projects-dir", str(pop_dir), "--json"], cwd=self.repo_root
                )
                payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
                self.assertEqual(proc.returncode, 0, payload)
                self.assertTrue(payload["ok"])

            jg = run_python(workflow_tool, ["check-jargon", str(proj), "--json"], cwd=self.repo_root)
            jg_json = parse_json_stdout(self, jg, required_keys=("ok", "violations"))
            self.assertEqual(jg.returncode, 0, jg_json)
            self.assertTrue(jg_json["ok"])

            notes_p = proj / "NOTES.md"
            notes_p.write_text(
                delete_h2_section(notes_p.read_text(encoding="utf-8"), r"^##\s+Working Assumptions"),
                encoding="utf-8",
            )
            bad_st = run_python(
                workflow_tool, ["status", "forged-map", "--projects-dir", str(pop_dir), "--json"], cwd=self.repo_root
            )
            assert_clean_failure(self, bad_st, "deleting Working Assumptions from NOTES.md must fail status")
            self.assertFalse(parse_json_stdout(self, bad_st, required_keys=("ok", "errors"))["ok"])

    @e2e_test("T3-INT-08", tier=3, feature="F8", features=("F2", "F5", "F7", "F8"))
    def test_int_08_compare_drafts_case_11_unknown_vs_known_chronology_pipeline(self):
        case11 = self.require_file("kept-cases/11-two-versions-which-is-better.md").read_text(encoding="utf-8")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="swimmer-medal",
                mode="compare-drafts",
                request_text="Compare Version Blue and Version Grey of the 1986 butterfly medal kitchen scene.",
                chronology_known=False,
            )
            self.assertIn("Blue", case11)
            self.assertIn("Grey", case11)
            (proj / "artifacts" / "version-blue-v1.md").write_text(
                "Claire switches off the kitchen radio when Olympic trials are mentioned.\n", encoding="utf-8"
            )
            (proj / "artifacts" / "version-grey-v1.md").write_text(
                "Claire tells Tess she has swimmer's shoulders before rinsing the tarnished medal.\n", encoding="utf-8"
            )

            ok1 = run_python(
                workflow_tool,
                ["validate-deliverable", "swimmer-medal", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(ok1.returncode, 0, ok1.stdout)
            self.assertTrue(parse_json_stdout(self, ok1, required_keys=("ok",))["ok"])

            # Inject order-assuming wording with Chronology Known: false -> must fail
            sum_p = proj / "SUMMARY.md"
            sum_p.write_text(
                sum_p.read_text(encoding="utf-8") + "\nThe radio beat was cut from the kitchen argument.\n",
                encoding="utf-8",
            )
            bad = run_python(
                workflow_tool,
                ["validate-deliverable", "swimmer-medal", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad, "order-assuming phrase with Chronology Known: false")
            bad_json = parse_json_stdout(self, bad, required_keys=("ok", "errors"))
            self.assertFalse(bad_json["ok"])
            self.assertTrue(bool(bad_json["errors"]), f"Expected non-empty errors on order-assuming phrase: {bad_json}")

            # Set Chronology Known: true -> must pass again
            st_p = proj / "STATE.md"
            st_p.write_text(
                update_state_field(st_p.read_text(encoding="utf-8"), "Chronology Known", "true"),
                encoding="utf-8",
            )
            ok2 = run_python(
                workflow_tool,
                ["validate-deliverable", "swimmer-medal", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(ok2.returncode, 0, ok2.stdout)
            ok2_json = parse_json_stdout(self, ok2, required_keys=("ok", "errors"))
            self.assertTrue(ok2_json["ok"])

    @e2e_test("T3-INT-09", tier=3, feature="F7", features=("F4", "F5", "F7"))
    def test_int_09_opt_in_interactive_run_mode_checkpoint_and_completion(self):
        wf_txt = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        self.assertRegex(wf_txt, r"(?i)interactive")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            # Verify raw init --run-mode interactive writes interactive mode into untouched STATE.md
            raw_init_dir = Path(tmp) / "raw_init"
            raw_init_dir.mkdir()
            raw_init = run_python(
                workflow_tool,
                [
                    "init",
                    "glass-harbor",
                    "--mode",
                    "new-story",
                    "--run-mode",
                    "interactive",
                    "--max-rounds",
                    "3",
                    "--request",
                    "A lighthouse keeper repairs a cracked lantern lens before a winter gale.",
                    "--projects-dir",
                    str(raw_init_dir),
                ],
                cwd=self.repo_root,
            )
            self.assertEqual(raw_init.returncode, 0, raw_init.stderr)
            raw_state = (raw_init_dir / "glass-harbor" / "STATE.md").read_text(encoding="utf-8")
            self.assertRegex(raw_state, r"(?im)run\s+mode.*interactive")

            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="glass-harbor",
                mode="new-story",
                run_mode="interactive",
                max_rounds=3,
                round_num=1,
            )
            state_txt = (proj / "STATE.md").read_text(encoding="utf-8")
            self.assertRegex(state_txt, r"(?i)interactive")

            st = run_python(
                workflow_tool, ["status", "glass-harbor", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            st_json = parse_json_stdout(self, st, required_keys=("ok", "round"))
            self.assertEqual(st.returncode, 0, st_json)
            self.assertTrue(st_json["ok"])
            self.assertEqual(st_json["round"], 1)

            r1_val = run_python(
                workflow_tool,
                ["validate-deliverable", "glass-harbor", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, r1_val, "Round 1 interactive checkpoint must fail validate-deliverable")
            self.assertFalse(parse_json_stdout(self, r1_val, required_keys=("ok", "errors"))["ok"])

            # Advance interactive checkpoint to Round 2 / 3 completion
            init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp) / "done",
                slug="glass-harbor",
                mode="new-story",
                run_mode="interactive",
                max_rounds=3,
                round_num=2,
            )
            val = run_python(
                workflow_tool,
                ["validate-deliverable", "glass-harbor", "--projects-dir", str(Path(tmp) / "done"), "--json"],
                cwd=self.repo_root,
            )
            val_json = parse_json_stdout(self, val, required_keys=("ok", "errors"))
            self.assertEqual(val.returncode, 0, val_json)
            self.assertTrue(val_json["ok"])

    @e2e_test("T3-INT-10", tier=3, feature="F2", features=("F2", "F3", "F5", "F7"))
    def test_int_10_spoiler_free_mode_exact_edits_sealed_proposals_and_summary_leak_guard(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="sealed-surprise",
                mode="revise-draft",
                spoiler_free=True,
            )
            v1 = proj / "artifacts" / "draft-v1.md"
            v3 = proj / "artifacts" / "draft-v3.md"
            secret_sentence = "Seven copper lanterns hung dark beneath the winter cedar eaves."
            v1.write_text(
                f"# Cedar House\n\n## 1. Arrival\n\n{secret_sentence}\n\nThe gate stood unlatched in deep snow.\n",
                encoding="utf-8",
            )
            order = proj / "revisions" / "edit-1.json"
            order.write_text(
                json.dumps(
                    {
                        "source": str(v1),
                        "target": str(v3),
                        "edits": [{"id": "S1", "find": "deep snow", "replace": "drifted frost"}],
                        "checks": {"sacred_lines": [secret_sentence]},
                    }
                ),
                encoding="utf-8",
            )
            ed_proc = run_python(exact_script, ["--edits", str(order)], cwd=proj)
            self.assertEqual(ed_proc.returncode, 0, ed_proc.stderr)
            self.assertTrue(v3.is_file(), "apply_exact_edits.py did not create target draft-v3.md")
            deliv = proj / "deliverables" / "draft-v2.md"
            cv_proc = run_python(workflow_tool, ["clean-view", str(v3), "--output", str(deliv)], cwd=self.repo_root)
            self.assertEqual(cv_proc.returncode, 0, cv_proc.stderr)
            self.assertTrue(deliv.is_file(), "clean-view did not create deliverable draft-v2.md")
            deliv_txt = deliv.read_text(encoding="utf-8")
            self.assertIn("drifted frost", deliv_txt)
            self.assertIn(secret_sentence, deliv_txt)
            self.assertNotIn("deep snow", deliv_txt)

            ok = run_python(
                workflow_tool,
                ["validate-deliverable", "sealed-surprise", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            ok_json = parse_json_stdout(self, ok, required_keys=("ok", "errors"))
            self.assertEqual(ok.returncode, 0, ok_json)
            self.assertTrue(ok_json["ok"])
            self.assertEqual(ok_json["errors"], [])

            # Leaking the 10-word sentence from draft-v1 into SUMMARY.md must fail spoiler-free validation
            sum_p = proj / "SUMMARY.md"
            sum_p.write_text(sum_p.read_text(encoding="utf-8") + f"\n{secret_sentence}\n", encoding="utf-8")
            bad = run_python(
                workflow_tool,
                ["validate-deliverable", "sealed-surprise", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, bad, "9+-word draft sentence leaked into spoiler-free SUMMARY.md")
            bad_json = parse_json_stdout(self, bad, required_keys=("ok", "errors"))
            self.assertFalse(bad_json["ok"])
            self.assertIn("spoiler", " ".join(bad_json["errors"]).lower())

    @e2e_test("T3-INT-11", tier=3, feature="F10", features=("F3", "F5", "F10"))
    def test_int_11_reverify_worked_example_draft_revision_with_count_and_clean_view_idempotence(self):
        proj = self.require_dir("projects/example-draft-revision")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")

        delivs = sorted((proj / "deliverables").glob("*.md"))
        self.assertGreaterEqual(len(delivs), 1, "projects/example-draft-revision/deliverables/ empty")
        final_deliv = delivs[0]

        cnt_before = run_python(exact_script, ["--count", str(final_deliv)], cwd=self.repo_root)
        self.assertEqual(cnt_before.returncode, 0, cnt_before.stderr)
        m_before = re.search(r":\s*(\d+)\s+words", cnt_before.stdout)
        self.assertIsNotNone(m_before, f"--count output missing word count: {cnt_before.stdout!r}")
        words_before = int(m_before.group(1))
        self.assertGreater(words_before, 50, "Worked draft revision deliverable should contain substantial story prose")

        with tempfile.TemporaryDirectory() as tmp:
            recleaned = Path(tmp) / "idempotent.md"
            cv = run_python(
                workflow_tool, ["clean-view", str(final_deliv), "--output", str(recleaned)], cwd=self.repo_root
            )
            self.assertEqual(cv.returncode, 0, cv.stderr)
            self.assertTrue(recleaned.is_file(), "clean-view did not create output file")
            self.assertEqual(
                final_deliv.read_text(encoding="utf-8").strip(),
                recleaned.read_text(encoding="utf-8").strip(),
                "clean-view on clean worked deliverable must be text-idempotent",
            )
            cnt_after = run_python(exact_script, ["--count", str(recleaned)], cwd=self.repo_root)
            self.assertEqual(cnt_after.returncode, 0, cnt_after.stderr)
            m_after = re.search(r":\s*(\d+)\s+words", cnt_after.stdout)
            self.assertIsNotNone(m_after, f"--count output missing word count: {cnt_after.stdout!r}")
            words_after = int(m_after.group(1))
            self.assertEqual(words_before, words_after, "clean-view on clean deliverable must be story-word idempotent")

    @e2e_test("T3-INT-12", tier=3, feature="F8", features=("F5", "F8"))
    def test_int_12_post_handover_human_edit_diff_edits_appends_owner_edits_row(self):
        self.require_file("scripts/workflow_tool.py")
        owner_edits_doc = self.require_file("stages/owner-edits.md").read_text(encoding="utf-8")
        self.assertRegex(owner_edits_doc, r"(?m)^\|\s*Date\s*\|\s*Project\s*\|\s*Stage\s*\|\s*File\s*\|")
        proc, oe_text = stage_post_handover_edit_and_diff(self, self.repo_root, slug="harbor-post-edit")
        assert_no_traceback(self, proc, "diff-edits owner-edits table row")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertNotIn("no post-handover edits detected", (proc.stdout or "").lower())
        self.assertRegex(oe_text, r"(?m)^\|\s*Date\s*\|\s*Project\s*\|", "diff-edits must preserve owner-edits header")
        appended_rows = [
            ln.strip()
            for ln in oe_text.splitlines()
            if ln.strip().startswith("|") and "harbor-post-edit" in ln
        ]
        self.assertGreaterEqual(
            len(appended_rows),
            1,
            f"diff-edits failed to append a ledger row for harbor-post-edit into owner-edits.md:\n{oe_text}",
        )
        self.assertIn("deliverables/draft-v2.md", appended_rows[-1])
        self.assertGreaterEqual(
            appended_rows[-1].count("|"),
            8,
            f"Appended owner-edits row must have 7 markdown columns: {appended_rows[-1]}",
        )

    @e2e_test("T3-INT-13", tier=3, feature="F8", features=("F1", "F5", "F8", "F9"))
    def test_int_13_cross_check_maps_and_check_repo_both_catch_broken_skill_reference(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        check_maps = self.require_file(".claude/skills/add-source/scripts/check_maps.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_repo = copy_repo_for_mutation(self.repo_root, Path(tmp) / "repo", include_projects=True)
            m_ok = run_python(check_maps, [str(tmp_repo)], cwd=self.repo_root)
            r_ok = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            self.assertEqual(m_ok.returncode, 0, f"Baseline check_maps failed:\n{m_ok.stdout}")
            self.assertEqual(r_ok.returncode, 0, f"Baseline check-repo failed:\n{r_ok.stdout}")

            plot_skill = tmp_repo / ".claude" / "skills" / "plot" / "SKILL.md"
            plot_skill.write_text(
                plot_skill.read_text(encoding="utf-8")
                + "\nBroken reference: see [Missing](references/nonexistent-module.md) (`references/nonexistent-module.md`).\n",
                encoding="utf-8",
            )
            m_bad = run_python(check_maps, [str(tmp_repo)], cwd=self.repo_root)
            r_bad = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, m_bad, "check_maps on broken skill reference")
            self.assertIn("nonexistent-module.md", (m_bad.stdout or "") + (m_bad.stderr or ""))
            assert_clean_failure(self, r_bad, "check-repo on broken skill reference")
            r_bad_json = parse_json_stdout(self, r_bad, required_keys=("ok", "errors"))
            self.assertFalse(r_bad_json["ok"])
            self.assertIn("nonexistent-module.md", " ".join(r_bad_json["errors"]))

    @e2e_test("T3-INT-14", tier=3, feature="F10", features=("F1", "F2", "F5", "F10"))
    def test_int_14_full_repository_invariant_sweep_with_live_worked_projects_included(self):
        frozen_script = self.require_file(".claude/skills/error-correction/scripts/check_frozen_files.py")
        maps_script = self.require_file(".claude/skills/add-source/scripts/check_maps.py")
        overlap_script = self.require_file(".claude/skills/add-source/scripts/overlap_check.py")
        sources_readme = self.require_file("sources/README.md")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        self.require_dir("projects/example-new-story")
        self.require_dir("projects/example-draft-revision")

        frz = run_python(frozen_script, [str(self.repo_root)], cwd=self.repo_root)
        self.assertEqual(frz.returncode, 0, frz.stdout + frz.stderr)
        mp = run_python(maps_script, [str(self.repo_root)], cwd=self.repo_root)
        self.assertEqual(mp.returncode, 0, mp.stdout + mp.stderr)
        ov = run_python(overlap_script, ["--check-allowed-list", str(sources_readme)], cwd=self.repo_root)
        self.assertEqual(ov.returncode, 0, ov.stdout + ov.stderr)
        cr = run_python(workflow_tool, ["check-repo", "--root", str(self.repo_root), "--json"], cwd=self.repo_root)
        self.assertEqual(cr.returncode, 0, cr.stdout)
        self.assertTrue(parse_json_stdout(self, cr, required_keys=("ok",))["ok"])

        projects_dir = str(self.repo_root / "projects")
        for slug in ("example-new-story", "example-draft-revision"):
            vp = run_python(
                workflow_tool,
                ["validate-deliverable", slug, "--projects-dir", projects_dir, "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(vp.returncode, 0, vp.stdout)
            self.assertTrue(parse_json_stdout(self, vp, required_keys=("ok",))["ok"])

    @e2e_test("T3-INT-15", tier=3, feature="F8", features=("F2", "F5", "F8"))
    def test_int_15_craft_diagnosis_mode_with_kept_cases_01_and_09_plain_english_translation(self):
        self.require_file("kept-cases/01-danger-the-audience-sees.md")
        self.require_file("kept-cases/09-cheated-or-unsafe.md")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="boathouse-letters",
                mode="craft-diagnosis",
                request_text=(
                    "Diagnose two reader complaints: should I cut the early boathouse flue shot that changes no "
                    "character decision, and why did readers feel cheated by unanswered Pike Street letters?"
                ),
            )
            diag_deliv = proj / "deliverables" / "draft-v2.md"
            diag_deliv.write_text(
                "# Craft Diagnosis — Boathouse Flue & Pike Street Letters\n\n"
                "## 1. Keep the Early Boathouse Flue Shot\n\n"
                "Showing the split metal flue to the audience before the family sits down to dinner puts viewers "
                "ahead of the characters. Judge that shot by the fifteen minutes of dread it creates in the audience, "
                "not by whether a character changes plans.\n\n"
                "## 2. Distinguish Pressed Mystery Promises From Early Broken Safety Assumptions\n\n"
                "Pressing the anonymous Pike Street letters four times promises an answer; leaving them unsolved feels "
                "like a broken mystery promise (either answer who sent them or press them far more lightly). By contrast, "
                "losing the dog in chapter three breaks an assumed safety cushion early so every subsequent threat feels real.\n",
                encoding="utf-8",
            )
            jg = run_python(workflow_tool, ["check-jargon", str(diag_deliv), "--json"], cwd=self.repo_root)
            jg_json = parse_json_stdout(self, jg, required_keys=("ok", "violations"))
            self.assertEqual(jg.returncode, 0, jg_json)
            self.assertTrue(jg_json["ok"])
            self.assertEqual(jg_json["violations"], [])

            st = run_python(
                workflow_tool, ["status", "boathouse-letters", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            st_json = parse_json_stdout(self, st, required_keys=("ok", "mode"))
            self.assertEqual(st.returncode, 0, st_json)
            self.assertTrue(st_json["ok"])
            self.assertEqual(st_json["mode"], "craft-diagnosis")

            val = run_python(
                workflow_tool,
                ["validate-deliverable", "boathouse-letters", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            val_json = parse_json_stdout(self, val, required_keys=("ok", "errors"))
            self.assertEqual(val.returncode, 0, val_json)
            self.assertTrue(val_json["ok"])
            self.assertEqual(val_json["errors"], [])

    @e2e_test("T3-INT-16", tier=3, feature="F2", features=("F2", "F5", "F9"))
    def test_int_16_overlap_check_copyright_guard_plus_check_jargon_plain_language_dual_filter(self):
        overlap_script = self.require_file(".claude/skills/add-source/scripts/overlap_check.py")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source_excerpt = tmp_path / "registered_book.txt"
            source_excerpt.write_text(
                "True character emerges strictly when an irreversible choice strips away every comfortable mask in public.",
                encoding="utf-8",
            )

            # (a) Verbatim 9-word copy fails overlap_check.py
            cand_a = tmp_path / "cand_a.md"
            cand_a.write_text(
                "A scene works when an irreversible choice strips away every comfortable mask before witnesses.\n",
                encoding="utf-8",
            )
            ov_a = run_python(overlap_script, [str(source_excerpt), str(cand_a)], cwd=self.repo_root)
            assert_no_traceback(self, ov_a, "overlap_check.py on verbatim overlap")
            self.assertEqual(ov_a.returncode, 1)

            # (b) Own-words paraphrase packed with workshop jargon passes overlap_check.py, fails check-jargon
            cand_b = tmp_path / "cand_b.md"
            cand_b.write_text(
                "Pressure raises the value charge across the withholding gap on the terror rung.\n",
                encoding="utf-8",
            )
            ov_b = run_python(overlap_script, [str(source_excerpt), str(cand_b)], cwd=self.repo_root)
            assert_no_traceback(self, ov_b, "overlap_check.py on jargon paraphrase")
            self.assertEqual(ov_b.returncode, 0)
            jg_b = run_python(workflow_tool, ["check-jargon", str(cand_b), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, jg_b, "jargon paraphrase must fail check-jargon")
            jg_b_json = parse_json_stdout(self, jg_b, required_keys=("ok", "violations"))
            self.assertFalse(jg_b_json["ok"])
            self.assertGreaterEqual(len(jg_b_json["violations"]), 3)

            # (c) Own-words plain causal English passes BOTH guards
            cand_c = tmp_path / "cand_c.md"
            cand_c.write_text(
                "Readers see who someone really is when a costly decision forces them to choose one loyalty over another.\n",
                encoding="utf-8",
            )
            ov_c = run_python(overlap_script, [str(source_excerpt), str(cand_c)], cwd=self.repo_root)
            assert_no_traceback(self, ov_c, "overlap_check.py on plain English paraphrase")
            self.assertEqual(ov_c.returncode, 0)
            jg_c = run_python(workflow_tool, ["check-jargon", str(cand_c), "--json"], cwd=self.repo_root)
            self.assertEqual(jg_c.returncode, 0, jg_c.stdout)
            jg_c_json = parse_json_stdout(self, jg_c, required_keys=("ok", "violations"))
            self.assertTrue(jg_c_json["ok"])
            self.assertEqual(jg_c_json["violations"], [])

    @e2e_test("T3-INT-17", tier=3, feature="F9", features=("F5", "F6", "F7", "F9"))
    def test_int_17_traceability_between_research_foundations_plain_language_guide_workflow_and_cli(self):
        research = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        guide = self.require_file("stages/plain-language-guide.md").read_text(encoding="utf-8")
        wf = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        workflow_tool = self.require_file("scripts/workflow_tool.py")

        pillars = verify_research_pillars(research)
        self.assertTrue(all(pillars.values()), f"Missing pillars in research-foundations.md: {pillars}")
        self.assertIn("clean-view", wf)
        self.assertIn("PROPOSALS.md", wf)
        self.assertIn("NOTES.md", wf)

        with tempfile.TemporaryDirectory() as tmp:
            probe = Path(tmp) / "probe.md"
            probe.write_text("Check departure gap, terror rung, and value charge.\n", encoding="utf-8")
            proc = run_python(workflow_tool, ["check-jargon", str(probe), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, proc, "check-jargon must exit non-zero on jargon probe")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "violations"))
            self.assertFalse(payload["ok"])
            self.assertGreaterEqual(
                len(payload["violations"]),
                3,
                f"check-jargon must flag all 3 probed terms: {payload}",
            )
            flagged_terms = {str(v.get("term", "")).strip().lower() for v in payload["violations"]}
            for term in ("departure gap", "terror rung", "value charge"):
                self.assertIn(term.lower(), guide.lower(), f"plain-language-guide.md missing term '{term}'")
                self.assertIn(term.lower(), flagged_terms, f"check-jargon failed to flag '{term}': {payload}")
            for v in payload["violations"]:
                self.assertGreaterEqual(len(str(v.get("suggestion", "")).strip()), 5)

    @e2e_test("T3-INT-18", tier=3, feature="F9", features=("F4", "F5", "F8", "F9"))
    def test_int_18_round_cap_convergence_and_final_round_stopping_rule_escalation(self):
        stage09 = self.require_file("stages/09-revision/CONTEXT.md").read_text(encoding="utf-8")
        self.assertRegex(stage09, r"(?i)final[- ]round\s+stopping\s+rule|stopping\s+rule")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="capped-convergence",
                mode="revise-draft",
                max_rounds=3,
                round_num=3,
            )
            v2 = proj / "artifacts" / "draft-v2.md"
            v3 = proj / "artifacts" / "draft-v3.md"
            order = proj / "revisions" / "round3-mechanical-fix.json"
            order.write_text(
                json.dumps(
                    {
                        "source": str(v2),
                        "target": str(v3),
                        "edits": [{"id": "CAP1", "find": "three-inch gap", "replace": "two-inch gap"}],
                    }
                ),
                encoding="utf-8",
            )
            ed_proc = run_python(exact_script, ["--edits", str(order)], cwd=proj)
            self.assertEqual(ed_proc.returncode, 0, ed_proc.stderr)
            self.assertTrue(v3.is_file(), "apply_exact_edits.py did not write draft-v3.md")
            v3_txt = v3.read_text(encoding="utf-8")
            self.assertIn("two-inch gap", v3_txt)
            self.assertNotIn("three-inch gap", v3_txt)
            os.utime(v3, (1_700_000_060, 1_700_000_060))

            notes_p = proj / "NOTES.md"
            notes_txt = notes_p.read_text(encoding="utf-8")
            self.assertIn("### Round 3", notes_txt)

            st = run_python(
                workflow_tool, ["status", "capped-convergence", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            st_json = parse_json_stdout(self, st, required_keys=("ok", "round", "max_rounds"))
            self.assertEqual(st.returncode, 0, st_json)
            self.assertTrue(st_json["ok"], st_json)
            self.assertEqual(st_json["round"], 3)
            self.assertEqual(st_json["max_rounds"], 3)

            val = run_python(
                workflow_tool,
                ["validate-deliverable", "capped-convergence", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            val_json = parse_json_stdout(self, val, required_keys=("ok", "errors"))
            self.assertEqual(val.returncode, 0, val_json)
            self.assertTrue(val_json["ok"])

            # Exceeding max_rounds (4 / 3) must fail cleanly in both status and validate-deliverable
            state_p = proj / "STATE.md"
            state_p.write_text(
                update_state_field(state_p.read_text(encoding="utf-8"), "Iteration Round", "4 / 3"),
                encoding="utf-8",
            )
            for subcmd in ("status", "validate-deliverable"):
                over = run_python(
                    workflow_tool,
                    [subcmd, "capped-convergence", "--projects-dir", tmp, "--json"],
                    cwd=self.repo_root,
                )
                assert_clean_failure(self, over, f"{subcmd} must reject Iteration Round 4 / 3 exceeding max_rounds")
                over_json = parse_json_stdout(self, over, required_keys=("ok", "errors"))
                self.assertFalse(over_json["ok"])
                self.assertIn("out of bounds", " ".join(over_json["errors"]).lower())
