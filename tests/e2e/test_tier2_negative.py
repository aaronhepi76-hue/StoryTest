"""Tier 2 Opaque-Box E2E Tests: 60 Boundary, Corner & Negative Tests (6 per Feature F1-F10).

Every mutation, oversized file, planted binary, broken link, or invalid workspace is executed
strictly inside tempfile.TemporaryDirectory() — zero bytes in repo_root are ever modified.
"""

import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

sys.dont_write_bytecode = True

from tests.e2e import E2ETestCase, e2e_test
from tests.e2e.helpers import (
    BANNED_EBOOK_EXTENSIONS,
    EXPECTED_STAGES,
    SUBAGENT_DIRECTIVE_PATTERNS,
    assert_clean_failure,
    assert_no_traceback,
    copy_dir_for_mutation,
    copy_repo_for_mutation,
    delete_h2_section,
    extract_first_story_prose_line,
    extract_proposals,
    has_comparative_rationale,
    init_and_populate_workspace,
    make_tree_writable,
    normalize_pre_m3_entrypoints_in_temp_repo,
    parse_json_stdout,
    replace_h2_section,
    run_python,
    select_versioned_artifacts,
    update_state_field,
    verify_kept_case_craft_invariants,
    verify_kept_cases_dir,
    verify_research_pillars,
    verify_unseen_orchard_tree,
)


class Tier2NegativeTests(E2ETestCase):
    """60 isolated negative, boundary, and corner-case tests across Features F1-F10."""

    def _prepare_clean_temp_repo(self, tmp_dir: Path, normalize_pre_m3: bool = False) -> tuple:
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        tmp_repo = copy_repo_for_mutation(self.repo_root, tmp_dir / "repo_copy", include_projects=True)
        if normalize_pre_m3:
            normalize_pre_m3_entrypoints_in_temp_repo(tmp_repo)
        base_proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
        base_json = parse_json_stdout(
            self, base_proc, required_keys=("ok", "errors"), context="baseline check-repo on temp mirror"
        )
        self.assertTrue(
            base_json["ok"],
            f"Baseline repository must pass check-repo before single-fault negative probe: {base_json['errors']}",
        )
        return workflow_tool, tmp_repo

    def _copy_and_verify_deliverable_baseline(self, slug: str, tmp_dir: Path) -> tuple:
        src_proj = self.require_dir(f"projects/{slug}")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        dst_proj = tmp_dir / slug
        copy_dir_for_mutation(src_proj, dst_proj)
        base_proc = run_python(
            workflow_tool,
            ["validate-deliverable", slug, "--projects-dir", str(tmp_dir), "--json"],
            cwd=self.repo_root,
        )
        base_json = parse_json_stdout(
            self,
            base_proc,
            required_keys=("ok", "errors"),
            context=f"baseline validate-deliverable on copied projects/{slug}",
        )
        self.assertEqual(
            base_proc.returncode,
            0,
            f"Baseline projects/{slug} must pass validate-deliverable before single-fault negative probe: {base_json['errors']}",
        )
        self.assertTrue(
            base_json["ok"],
            f"Baseline projects/{slug} must report ok=True before single-fault negative probe: {base_json['errors']}",
        )
        return workflow_tool, dst_proj

    # =========================================================================
    # Feature F1 — Repo De-Cluttering & Legacy Gate Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F1-01", tier=2, feature="F1")
    def test_neg_f1_01_check_repo_rejects_oversized_file_at_or_above_100000_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            boundary_ok = tmp_repo / "boundary-under-limit.md"
            boundary_ok.write_bytes(b"a" * 99_999)
            ok_proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            ok_json = parse_json_stdout(self, ok_proc, required_keys=("ok", "errors"), context="99,999B boundary")
            self.assertEqual(ok_proc.returncode, 0, f"99,999B file should pass <100,000B ceiling: {ok_json}")
            self.assertTrue(ok_json["ok"])
            boundary_ok.unlink()

            exact_ceiling = tmp_repo / "exact-100000.md"
            exact_ceiling.write_bytes(b"x" * 100_000)
            exact_proc = run_python(
                workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root
            )
            assert_clean_failure(self, exact_proc, "exact 100,000B boundary file must fail <100,000B ceiling")
            exact_json = parse_json_stdout(self, exact_proc, required_keys=("ok", "errors"))
            self.assertFalse(exact_json["ok"])
            self.assertTrue(
                any("exact-100000.md" in err for err in exact_json["errors"]),
                f"Expected exact-100000.md in errors: {exact_json['errors']}",
            )
            exact_ceiling.unlink()

            oversized = tmp_repo / "oversized.md"
            oversized.write_bytes(b"x" * 100_001)
            bad_proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, bad_proc, "100,001B oversized file")
            bad_json = parse_json_stdout(self, bad_proc, required_keys=("ok", "errors"))
            self.assertFalse(bad_json["ok"])
            self.assertTrue(
                any("oversized.md" in err for err in bad_json["errors"]),
                f"Expected oversized.md in errors: {bad_json['errors']}",
            )

    @e2e_test("T2-F1-02", tier=2, feature="F1")
    def test_neg_f1_02_check_repo_rejects_copyrighted_ebook_binaries(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            for ext in BANNED_EBOOK_EXTENSIONS:
                planted = tmp_repo / f"contraband{ext}"
                planted.write_bytes(b"PK\x03\x04dummy-ebook-payload")
                try:
                    proc = run_python(
                        workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root
                    )
                    assert_clean_failure(self, proc, f"planted {ext}")
                    payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
                    self.assertFalse(payload["ok"], f"check-repo failed to reject {ext} binary")
                finally:
                    planted.unlink(missing_ok=True)

    @e2e_test("T2-F1-03", tier=2, feature="F1")
    def test_neg_f1_03_check_repo_rejects_reintroduced_root_historical_diaries_and_legacy_dirs(self):
        clutter_items = (
            ("27 Corrections.md", False),
            ("StoryTest - project story.md", False),
            ("foundations/claude-fable-semantics.md", False),
            ("iteration-data/old.csv", False),
            (".githooks/pre-commit", False),
            (".claude/reviews/r1.txt", False),
            (".claude/agents/critic.md", False),
        )
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            for rel_item, _ in clutter_items:
                target = tmp_repo / rel_item
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("legacy clutter probe\n", encoding="utf-8")
                try:
                    proc = run_python(
                        workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root
                    )
                    assert_clean_failure(self, proc, f"reintroduced {rel_item}")
                    payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
                    self.assertFalse(payload["ok"], f"check-repo failed to reject reintroduced {rel_item}")
                finally:
                    target.unlink(missing_ok=True)
                    top_part = rel_item.split("/")[0]
                    if "/" in rel_item and top_part not in {".claude"}:
                        shutil.rmtree(tmp_repo / top_part, ignore_errors=True)
                    elif rel_item.startswith(".claude/"):
                        shutil.rmtree(tmp_repo / ".claude" / rel_item.split("/")[1], ignore_errors=True)

    @e2e_test("T2-F1-04", tier=2, feature="F1")
    def test_neg_f1_04_check_repo_rejects_stages_output_directory_reappearance(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            leaked = tmp_repo / "stages" / "07-dialogue" / "output" / "test-run" / "draft-v1.md"
            leaked.parent.mkdir(parents=True, exist_ok=True)
            leaked.write_text("legacy stage output\n", encoding="utf-8")
            proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, proc, "stages/07-dialogue/output")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
            self.assertFalse(payload["ok"])

    @e2e_test("T2-F1-05", tier=2, feature="F1")
    def test_neg_f1_05_check_repo_skips_hidden_non_claude_dot_dirs_but_enforces_dot_claude(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            hidden_dir = tmp_repo / ".hidden_scratch"
            hidden_dir.mkdir()
            huge_hidden = hidden_dir / "huge.md"
            huge_hidden.write_text("[Broken](does-not-exist.md)\n" + ("z" * 150_000), encoding="utf-8")

            ok_proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            ok_payload = parse_json_stdout(self, ok_proc, required_keys=("ok", "errors"))
            self.assertEqual(
                ok_proc.returncode,
                0,
                f"check-repo must generically ignore top-level hidden non-.claude dot-dirs: {ok_payload}",
            )
            self.assertTrue(ok_payload["ok"])

            claude_huge = tmp_repo / ".claude" / "skills" / "huge.md"
            shutil.move(str(huge_hidden), str(claude_huge))
            bad_proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, bad_proc, ".claude/skills/huge.md must NOT be ignored")
            bad_payload = parse_json_stdout(self, bad_proc, required_keys=("ok", "errors"))
            self.assertFalse(bad_payload["ok"])

    @e2e_test("T2-F1-06", tier=2, feature="F1")
    def test_neg_f1_06_check_repo_rejects_broken_internal_relative_file_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            wf_path = tmp_repo / "WORKFLOW.md"
            wf_path.write_text(
                wf_path.read_text(encoding="utf-8") + "\n\nSee [Missing Stage](stages/99-nonexistent/CONTEXT.md).\n",
                encoding="utf-8",
            )
            proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, proc, "broken link in WORKFLOW.md")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
            self.assertFalse(payload["ok"])
            self.assertTrue(
                any("99-nonexistent" in err for err in payload["errors"]),
                f"Expected '99-nonexistent' in errors, got {payload['errors']}",
            )

    # =========================================================================
    # Feature F2 — Frozen Theories, Copyright & Unseen Orchard Negatives
    # =========================================================================

    @e2e_test("T2-F2-01", tier=2, feature="F2")
    def test_neg_f2_01_single_byte_tamper_in_frozen_theory_rejected_by_both_checkers(self):
        frozen_script = self.require_file(".claude/skills/error-correction/scripts/check_frozen_files.py")
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            bond = tmp_repo / "sources" / "bond-theory.md"
            raw = bond.read_bytes()
            flipped = (b"X" if raw[:1] != b"X" else b"Y") + raw[1:]
            bond.write_bytes(flipped)

            f_proc = run_python(frozen_script, [str(tmp_repo)], cwd=self.repo_root)
            assert_clean_failure(self, f_proc, "check_frozen_files.py 1-byte tamper")
            self.assertIn("sources/bond-theory.md", f_proc.stdout)

            r_proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, r_proc, "check-repo 1-byte tamper")
            r_json = parse_json_stdout(self, r_proc, required_keys=("ok", "errors"))
            self.assertFalse(r_json["ok"])
            self.assertTrue(any("bond-theory.md" in err for err in r_json["errors"]))

    @e2e_test("T2-F2-02", tier=2, feature="F2")
    def test_neg_f2_02_missing_frozen_theory_and_unregistered_extra_source_file_rejected(self):
        frozen_script = self.require_file(".claude/skills/error-correction/scripts/check_frozen_files.py")
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            antic = tmp_repo / "sources" / "anticipation-theory.md"
            saved = antic.read_bytes()
            antic.unlink()

            f_missing = run_python(frozen_script, [str(tmp_repo)], cwd=self.repo_root)
            assert_clean_failure(self, f_missing, "missing anticipation-theory.md")
            self.assertIn("anticipation-theory.md", f_missing.stdout)

            r_missing = run_python(
                workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root
            )
            assert_clean_failure(self, r_missing, "check-repo missing anticipation-theory.md")

            antic.write_bytes(saved)
            rogue = tmp_repo / "sources" / "rogue-unregistered-theory.md"
            rogue.write_text("# Unregistered Theory\n", encoding="utf-8")
            f_rogue = run_python(frozen_script, [str(tmp_repo)], cwd=self.repo_root)
            assert_clean_failure(self, f_rogue, "unregistered file under sources/")
            self.assertIn("should be frozen but is not on the list", f_rogue.stdout)

    @e2e_test("T2-F2-03", tier=2, feature="F2")
    def test_neg_f2_03_overlap_check_rejects_8_word_verbatim_span_and_missing_source_exits_3(self):
        overlap_script = self.require_file(".claude/skills/add-source/scripts/overlap_check.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            book_src = tmp_path / "book_source.txt"
            note = tmp_path / "skill_note.md"
            book_src.write_text(
                "A protagonist discovers their deepest moral weakness only inside the final arena.",
                encoding="utf-8",
            )
            note.write_text(
                "In strong tragedy a protagonist discovers their deepest moral weakness only inside severe pressure.",
                encoding="utf-8",
            )
            bad = run_python(overlap_script, [str(book_src), str(note)], cwd=self.repo_root)
            assert_no_traceback(self, bad, "overlap_check.py 8-word copy")
            self.assertEqual(bad.returncode, 1, f"Expected exit 1 on 8-word overlap:\n{bad.stdout}")
            self.assertIn("PROBLEM", bad.stdout)

            not_run = run_python(overlap_script, [str(tmp_path / "nonexistent_book.txt"), str(note)], cwd=self.repo_root)
            assert_no_traceback(self, not_run, "overlap_check.py missing source")
            self.assertEqual(not_run.returncode, 3, f"Expected EXIT_NOT_RUN=3, got {not_run.returncode}")
            self.assertIn("NOT RUN", not_run.stdout)

    @e2e_test("T2-F2-04", tier=2, feature="F2")
    def test_neg_f2_04_overlap_check_allowed_list_rejects_unregistered_phrase_smuggling(self):
        overlap_script = self.require_file(".claude/skills/add-source/scripts/overlap_check.py")
        live_readme = self.require_file("sources/README.md")
        live_allowed = self.require_file(".claude/skills/add-source/scripts/overlap-allowed.txt")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            tmp_readme = tmp_path / "README.md"
            tmp_allowed = tmp_path / "overlap-allowed.txt"
            shutil.copy2(live_readme, tmp_readme)
            shutil.copy2(live_allowed, tmp_allowed)
            make_tree_writable(tmp_path)

            base_proc = run_python(
                overlap_script, ["--check-allowed-list", str(tmp_readme), str(tmp_allowed)], cwd=self.repo_root
            )
            assert_no_traceback(self, base_proc, "overlap_check.py --check-allowed-list baseline")
            self.assertEqual(
                base_proc.returncode,
                0,
                f"Baseline overlap-allowed.txt must pass --check-allowed-list before smuggling probe:\n{base_proc.stdout}\n{base_proc.stderr}",
            )

            tmp_allowed.write_text(
                tmp_allowed.read_text(encoding="utf-8") + "\nsmuggled unregistered eight word book phrase here\n",
                encoding="utf-8",
            )
            proc = run_python(
                overlap_script, ["--check-allowed-list", str(tmp_readme), str(tmp_allowed)], cwd=self.repo_root
            )
            assert_no_traceback(self, proc, "overlap_check.py --check-allowed-list tampered")
            self.assertEqual(proc.returncode, 1, f"Expected exit 1 on smuggled phrase:\n{proc.stdout}")

    @e2e_test("T2-F2-05", tier=2, feature="F2")
    def test_neg_f2_05_kept_cases_integrity_guard_catches_missing_must_or_must_not_criteria(self):
        kept_src = self.require_dir("kept-cases")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_kept = Path(tmp) / "kept-cases"
            copy_dir_for_mutation(kept_src, tmp_kept)
            self.assertEqual(
                verify_kept_cases_dir(tmp_kept, check_digests=False),
                [],
                "Baseline kept-cases copy must pass integrity check before single-fault negative probes",
            )

            c11 = tmp_kept / "11-two-versions-which-is-better.md"
            c11_txt = c11.read_text(encoding="utf-8")
            c11.write_text(c11_txt.split("## Must not")[0] + "## Must not\n\n", encoding="utf-8")
            errs_empty = verify_kept_cases_dir(tmp_kept, check_digests=False)
            self.assertTrue(
                any("11-two-versions-which-is-better.md" in e for e in errs_empty),
                f"Failed to catch emptied ## Must not section: {errs_empty}",
            )

            (tmp_kept / "04-lead-shot-in-chapter-three.md").unlink()
            errs_missing = verify_kept_cases_dir(tmp_kept, check_digests=False)
            self.assertTrue(any("04-lead-shot-in-chapter-three.md" in e for e in errs_missing))

    @e2e_test("T2-F2-06", tier=2, feature="F2")
    def test_neg_f2_06_spoiler_free_validator_rejects_8_word_verbatim_draft_quote_in_summary(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="orchard-probe",
                mode="revise-draft",
                spoiler_free=True,
            )
            full_draft_line = "Beneath the silver plum trees the stone bell rang three times at dusk."
            seven_word_span = "Beneath the silver plum trees the stone"
            exact_eight_word_span = "Beneath the silver plum trees the stone bell"
            (proj / "deliverables" / "draft-v2.md").write_text(
                f"# Silver Orchard\n\n## 1. Dusk\n\n{full_draft_line}\n",
                encoding="utf-8",
            )
            summary_path = proj / "SUMMARY.md"
            base_summary = summary_path.read_text(encoding="utf-8")

            # Boundary pass: 7 consecutive words (< 8) must pass spoiler-free validation
            summary_path.write_text(
                base_summary + f"\nBrief motif: {seven_word_span}.\n",
                encoding="utf-8",
            )
            ok_proc = run_python(
                workflow_tool,
                ["validate-deliverable", "orchard-probe", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            ok_payload = parse_json_stdout(self, ok_proc, required_keys=("ok", "errors"), context="7-word span (<8)")
            self.assertEqual(ok_proc.returncode, 0, f"7-word span should pass <8-word spoiler limit: {ok_payload}")
            self.assertTrue(ok_payload["ok"])

            # Exact boundary failure: 8 consecutive words (>= 8) must fail spoiler-free validation
            summary_path.write_text(
                base_summary + f"\nQuoted highlight: {exact_eight_word_span}.\n",
                encoding="utf-8",
            )
            proc = run_python(
                workflow_tool,
                ["validate-deliverable", "orchard-probe", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, proc, "exact 8-word spoiler-free verbatim leak in SUMMARY.md")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
            self.assertFalse(payload["ok"])

    # =========================================================================
    # Feature F3 — Hardened Exact-Edit Prose Engine Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F3-01", tier=2, feature="F3")
    def test_neg_f3_01_empty_and_whitespace_section_selectors_fail_cleanly_without_traceback(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            draft = tmp_path / "draft-v1.md"
            draft.write_text("## 1. Opening\n\nLanterns burned along the stone pier.\n", encoding="utf-8")

            for bad_sel in ("", "   "):
                p_cnt = run_python(script, ["--count", str(draft), "--section", bad_sel], cwd=tmp_path)
                assert_clean_failure(self, p_cnt, f"--count --section {bad_sel!r}")
                self.assertNotIn("IndexError", p_cnt.stderr)

            for idx, untouched_val in enumerate(([""], [{"section": "   "}])):
                target_name = f"out-{idx}.md"
                order_path = tmp_path / f"order-{idx}.json"
                order_path.write_text(
                    json.dumps(
                        {
                            "source": "draft-v1.md",
                            "target": target_name,
                            "edits": [{"id": "E1", "find": "stone pier", "replace": "timber jetty"}],
                            "checks": {"untouched_sections": untouched_val},
                        }
                    ),
                    encoding="utf-8",
                )
                p_ed = run_python(script, ["--edits", str(order_path)], cwd=tmp_path)
                assert_clean_failure(self, p_ed, f"untouched_sections={untouched_val!r}")
                self.assertNotIn("IndexError", p_ed.stderr)
                self.assertFalse((tmp_path / target_name).exists())

    @e2e_test("T2-F3-02", tier=2, feature="F3")
    def test_neg_f3_02_count_section_verify_footer_and_nonexistent_section_exit_nonzero(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            draft = Path(tmp) / "draft-v1.md"
            draft.write_text(
                "## 1. Opening\n\nStory words stand here.\n\n## Verify\n\n- Against brief: agrees.\n",
                encoding="utf-8",
            )
            for bad_sec in ("## Verify", "## Verify [from: 06]", "## 99. Missing"):
                proc = run_python(script, ["--count", str(draft), "--section", bad_sec], cwd=self.repo_root)
                assert_clean_failure(self, proc, f"--count --section {bad_sec!r}")

    @e2e_test("T2-F3-03", tier=2, feature="F3")
    def test_neg_f3_03_refuses_zero_match_ambiguous_multi_match_and_wrong_expected_count(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "draft-v1.md").write_text(
                "## 1. Scene\n\nThe bell rang once.\n\nThe bell rang twice.\n",
                encoding="utf-8",
            )
            bad_edits = (
                [{"id": "Z1", "find": "absent phrase", "replace": "new", "match": "one"}],
                [{"id": "A1", "find": "The bell rang", "replace": "A horn sounded", "match": "one"}],
                [{"id": "C1", "find": "The bell rang", "replace": "A horn sounded", "match": "all", "expected_count": 4}],
            )
            for idx, edits in enumerate(bad_edits):
                tgt = tmp_path / f"target-{idx}.md"
                order = tmp_path / f"order-{idx}.json"
                order.write_text(
                    json.dumps({"source": "draft-v1.md", "target": tgt.name, "edits": edits}),
                    encoding="utf-8",
                )
                proc = run_python(script, ["--edits", str(order)], cwd=tmp_path)
                assert_clean_failure(self, proc, f"invalid match case #{idx}")
                self.assertFalse(tgt.exists())

    @e2e_test("T2-F3-04", tier=2, feature="F3")
    def test_neg_f3_04_refuses_noop_edit_and_reintroduced_replaced_phrase(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "draft-v1.md").write_text(
                "## 1. Gate\n\nThe watchman nodded. Later the sentry waited.\n",
                encoding="utf-8",
            )
            cases = (
                [{"id": "N1", "find": "watchman", "replace": "watchman"}],
                [
                    {"id": "R1", "find": "watchman", "replace": "gatekeeper", "match": "all"},
                    {"id": "R2", "find": "sentry", "replace": "watchman", "match": "one"},
                ],
            )
            for idx, edits in enumerate(cases):
                tgt = tmp_path / f"out-{idx}.md"
                order = tmp_path / f"ord-{idx}.json"
                order.write_text(
                    json.dumps({"source": "draft-v1.md", "target": tgt.name, "edits": edits}),
                    encoding="utf-8",
                )
                proc = run_python(script, ["--edits", str(order)], cwd=tmp_path)
                assert_clean_failure(self, proc, f"no-op/reintroduced case #{idx}")
                self.assertFalse(tgt.exists())

    @e2e_test("T2-F3-05", tier=2, feature="F3")
    def test_neg_f3_05_refuses_target_overwrite_same_source_target_and_dangling_symlink(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "draft-v1.md"
            src.write_text("## 1. Quay\n\nRope coiled neatly.\n", encoding="utf-8")

            existing = tmp_path / "existing.md"
            existing.write_text("DO NOT OVERWRITE\n", encoding="utf-8")

            dangling_target = tmp_path / "nowhere" / "ghost.md"
            dangling_link = tmp_path / "dangling.md"
            os.symlink(str(dangling_target), str(dangling_link))

            for idx, tgt_name in enumerate(("existing.md", "draft-v1.md", "dangling.md")):
                order = tmp_path / f"ow-{idx}.json"
                order.write_text(
                    json.dumps(
                        {
                            "source": "draft-v1.md",
                            "target": tgt_name,
                            "edits": [{"id": "O1", "find": "neatly", "replace": "loosely"}],
                        }
                    ),
                    encoding="utf-8",
                )
                proc = run_python(script, ["--edits", str(order)], cwd=tmp_path)
                assert_clean_failure(self, proc, f"overwrite guard {tgt_name}")

            self.assertEqual(existing.read_text(encoding="utf-8"), "DO NOT OVERWRITE\n")
            self.assertFalse(dangling_target.exists())

    @e2e_test("T2-F3-06", tier=2, feature="F3")
    def test_neg_f3_06_refuses_sacred_line_tamper_verify_echo_bypass_and_untouched_section_mutation(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "draft-v1.md").write_text(
                "## 1. Opening\n\nSilver frost coated the iron lock beam.\n\n"
                "## 2. Middle\n\nMara lifted her brass lantern.\n\n"
                "## Verify\n\n- Notes.\n",
                encoding="utf-8",
            )
            orders = (
                # (a) Delete sacred line from story while echoing it inside ## Verify
                {
                    "source": "draft-v1.md",
                    "target": "bad-a.md",
                    "edits": [
                        {"id": "A1", "find": "Silver frost coated the iron lock beam.", "replace": "Rain fell."},
                        {"id": "A2", "find": "- Notes.", "replace": "Silver frost coated the iron lock beam."},
                    ],
                    "checks": {"sacred_lines": ["Silver frost coated the iron lock beam."]},
                },
                # (b) Append extra words onto an exact sacred line
                {
                    "source": "draft-v1.md",
                    "target": "bad-b.md",
                    "edits": [
                        {
                            "id": "B1",
                            "find": "Silver frost coated the iron lock beam.",
                            "replace": "Silver frost coated the iron lock beam at midnight.",
                        }
                    ],
                    "checks": {"sacred_lines": ["Silver frost coated the iron lock beam."]},
                },
                # (c) Mutate a section protected by untouched_sections
                {
                    "source": "draft-v1.md",
                    "target": "bad-c.md",
                    "edits": [{"id": "C1", "find": "iron lock beam", "replace": "oak balance beam"}],
                    "checks": {"untouched_sections": ["## 1. Opening"]},
                },
            )
            for idx, payload in enumerate(orders):
                op = tmp_path / f"tamper-{idx}.json"
                op.write_text(json.dumps(payload), encoding="utf-8")
                proc = run_python(script, ["--edits", str(op)], cwd=tmp_path)
                assert_clean_failure(self, proc, f"sacred/untouched tamper #{idx}")
                self.assertFalse((tmp_path / payload["target"]).exists())

    # =========================================================================
    # Feature F4 — Cold-Resumable Project Workspace Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F4-01", tier=2, feature="F4")
    def test_neg_f4_01_status_rejects_missing_or_placeholder_state_fields(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="bad-state", mode="new-story")
            state_path = proj / "STATE.md"
            good_state = state_path.read_text(encoding="utf-8")

            mutations = (
                update_state_field(good_state, "Next Action", "TODO"),
                update_state_field(good_state, "Next Action", "<concrete cold-resumable instruction>"),
                update_state_field(good_state, "Iteration Round", "0 / 3"),
                update_state_field(good_state, "Iteration Round", "5 / 3"),
            )
            for idx, bad_state in enumerate(mutations):
                state_path.write_text(bad_state, encoding="utf-8")
                proc = run_python(
                    workflow_tool, ["status", "bad-state", "--projects-dir", tmp, "--json"], cwd=self.repo_root
                )
                assert_clean_failure(self, proc, f"STATE.md mutation #{idx}")
                payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
                self.assertFalse(payload["ok"])

    @e2e_test("T2-F4-02", tier=2, feature="F4")
    def test_neg_f4_02_status_rejects_missing_pinned_constraints_or_working_assumptions_in_notes(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="bad-notes", mode="new-story")
            notes_path = proj / "NOTES.md"
            good_notes = notes_path.read_text(encoding="utf-8")

            for sec_pat, heading in (
                (r"^##\s+Pinned Request", "## Pinned Request & Hard Constraints"),
                (r"^##\s+Working Assumptions", "## Working Assumptions"),
            ):
                notes_path.write_text(replace_h2_section(good_notes, sec_pat, heading, ""), encoding="utf-8")
                proc = run_python(
                    workflow_tool, ["status", "bad-notes", "--projects-dir", tmp, "--json"], cwd=self.repo_root
                )
                assert_clean_failure(self, proc, f"emptied {heading}")
                payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
                self.assertFalse(payload["ok"])

    @e2e_test("T2-F4-03", tier=2, feature="F4")
    def test_neg_f4_03_status_rejects_non_monotonic_artifact_versions_v2_without_v1(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="skip-v1", mode="new-story")
            (proj / "artifacts" / "draft-v1.md").unlink()
            proc = run_python(
                workflow_tool, ["status", "skip-v1", "--projects-dir", tmp, "--json"], cwd=self.repo_root
            )
            assert_clean_failure(self, proc, "draft-v2 without draft-v1")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
            self.assertFalse(payload["ok"])

    @e2e_test("T2-F4-04", tier=2, feature="F4")
    def test_neg_f4_04_validate_deliverable_rejects_single_round_or_missing_clean_room_lens(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="round-lens", mode="new-story")
            state_path = proj / "STATE.md"
            good_state = state_path.read_text(encoding="utf-8")

            # (a) Round 1 / 3 (< 2 completed passes)
            state_path.write_text(update_state_field(good_state, "Iteration Round", "1 / 3"), encoding="utf-8")
            p_round1 = run_python(
                workflow_tool,
                ["validate-deliverable", "round-lens", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_round1, "round < 2")
            self.assertFalse(parse_json_stdout(self, p_round1, required_keys=("ok",))["ok"])

            # (b) Restore Round 2 / 3 but strip Cold Reader lens from NOTES.md and critiques/
            state_path.write_text(good_state, encoding="utf-8")
            notes_path = proj / "NOTES.md"
            stripped_notes = re.sub(
                r"(?im)^[^\n]*(?:cold|first[- ]time)(?:[\s-]+first[- ]time)?\s+reader[^\n]*$\n?",
                "",
                notes_path.read_text(encoding="utf-8"),
            )
            notes_path.write_text(stripped_notes, encoding="utf-8")
            for cf in (proj / "critiques").glob("*cold-reader*"):
                cf.unlink()

            p_nolens = run_python(
                workflow_tool,
                ["validate-deliverable", "round-lens", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_nolens, "missing Cold Reader lens")
            self.assertFalse(parse_json_stdout(self, p_nolens, required_keys=("ok",))["ok"])

    @e2e_test("T2-F4-05", tier=2, feature="F4")
    def test_neg_f4_05_validate_deliverable_rejects_empty_request_or_missing_design_space_axes(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="req-axes", mode="new-story")
            req_path = proj / "request.md"
            saved_req = req_path.read_text(encoding="utf-8")
            req_path.write_text("   \n", encoding="utf-8")
            p_req = run_python(
                workflow_tool,
                ["validate-deliverable", "req-axes", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_req, "whitespace request.md")
            self.assertFalse(parse_json_stdout(self, p_req, required_keys=("ok",))["ok"])

            req_path.write_text(saved_req, encoding="utf-8")
            notes_path = proj / "NOTES.md"
            notes_path.write_text(
                delete_h2_section(notes_path.read_text(encoding="utf-8"), r"^##\s+Design-Space Axes"),
                encoding="utf-8",
            )
            p_axes = run_python(
                workflow_tool,
                ["validate-deliverable", "req-axes", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_axes, "missing Design-Space Axes")
            self.assertFalse(parse_json_stdout(self, p_axes, required_keys=("ok",))["ok"])

    @e2e_test("T2-F4-06", tier=2, feature="F4")
    def test_neg_f4_06_validate_deliverable_rejects_fewer_than_two_decisions_or_missing_tradeoff_in_decisions_md(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="dec-check", mode="new-story")
            dec_path = proj / "DECISIONS.md"
            good_dec = dec_path.read_text(encoding="utf-8")

            # (a) Only 1 decision
            dec_path.write_text(delete_h2_section(good_dec, r"^##\s+Decision\s+2\b"), encoding="utf-8")
            p_one = run_python(
                workflow_tool,
                ["validate-deliverable", "dec-check", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_one, "<2 decisions in DECISIONS.md")
            self.assertFalse(parse_json_stdout(self, p_one, required_keys=("ok",))["ok"])

            # (b) Two decisions, but strip Trade-Off Accepted ONLY from Decision 2 (keeping Decision 1 intact)
            m_d2 = re.search(r"(?im)^##\s+Decision\s+2\b", good_dec)
            self.assertIsNotNone(m_d2, "Expected ## Decision 2 heading in baseline DECISIONS.md")
            d1_slice = good_dec[: m_d2.start()]
            d2_slice = good_dec[m_d2.start() :]
            self.assertRegex(d1_slice, r"(?i)Trade[- ]Off\s+Accepted")
            d2_no_tradeoff = re.sub(r"(?im)^-\s*\*\*Trade[- ]Off Accepted\*\*.*$\n?", "", d2_slice)
            dec_path.write_text(d1_slice + d2_no_tradeoff, encoding="utf-8")
            p_notrade = run_python(
                workflow_tool,
                ["validate-deliverable", "dec-check", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_notrade, "missing Trade-Off Accepted in Decision 2 of DECISIONS.md")
            self.assertFalse(parse_json_stdout(self, p_notrade, required_keys=("ok",))["ok"])

    # =========================================================================
    # Feature F5 — Deterministic Workflow CLI Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F5-01", tier=2, feature="F5")
    def test_neg_f5_01_init_rejects_empty_uppercase_spaces_and_path_traversal_slugs(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        bad_slugs = ("", "../escape", "a/b", "Bad_Slug", "-leading-dash", ".dotstart", "two words")
        with tempfile.TemporaryDirectory() as tmp:
            projects_dir = Path(tmp) / "sandbox" / "projects"
            projects_dir.mkdir(parents=True)
            for bad in bad_slugs:
                proc = run_python(
                    workflow_tool,
                    ["init", bad, "--mode", "new-story", "--projects-dir", str(projects_dir)],
                    cwd=self.repo_root,
                )
                assert_clean_failure(self, proc, f"invalid slug {bad!r}")
            self.assertFalse((Path(tmp) / "sandbox" / "escape").exists(), "Path traversal escaped projects-dir!")

    @e2e_test("T2-F5-02", tier=2, feature="F5")
    def test_neg_f5_02_init_refuses_overwriting_existing_workspace_without_force(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            p1 = run_python(
                workflow_tool,
                ["init", "river-lock", "--mode", "new-story", "--projects-dir", tmp],
                cwd=self.repo_root,
            )
            self.assertEqual(p1.returncode, 0, p1.stderr)
            notes = self.require_file(Path(tmp) / "river-lock" / "NOTES.md")
            sentinel = "CUSTOM USER RESEARCH SENTINEL 98172\n"
            notes.write_text(sentinel, encoding="utf-8")

            p2 = run_python(
                workflow_tool,
                ["init", "river-lock", "--mode", "new-story", "--projects-dir", tmp],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p2, "duplicate init without --force")
            self.assertEqual(notes.read_text(encoding="utf-8"), sentinel, "init overwrote NOTES.md without --force")

    @e2e_test("T2-F5-03", tier=2, feature="F5")
    def test_neg_f5_03_init_rejects_invalid_mode_invalid_run_mode_and_nonpositive_max_rounds(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            invalid_arg_sets = (
                ["init", "s1", "--mode", "unknown-mode", "--projects-dir", tmp],
                ["init", "s2", "--mode", "new-story", "--run-mode", "multi-agent", "--projects-dir", tmp],
                ["init", "s3", "--mode", "new-story", "--max-rounds", "0", "--projects-dir", tmp],
                ["init", "s4", "--mode", "new-story", "--max-rounds", "-2", "--projects-dir", tmp],
            )
            for argv in invalid_arg_sets:
                proc = run_python(workflow_tool, argv, cwd=self.repo_root)
                assert_clean_failure(self, proc, f"invalid init flags {argv}")

    @e2e_test("T2-F5-04", tier=2, feature="F5")
    def test_neg_f5_04_clean_view_and_check_jargon_fail_on_nonexistent_input_paths(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "does-not-exist.md"
            for subcmd in ("clean-view", "check-jargon"):
                proc = run_python(workflow_tool, [subcmd, str(missing)], cwd=self.repo_root)
                assert_clean_failure(self, proc, f"{subcmd} on missing file")

    @e2e_test("T2-F5-05", tier=2, feature="F5")
    def test_neg_f5_05_status_validate_deliverable_and_diff_edits_fail_on_missing_project_slug(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            for subcmd in ("status", "validate-deliverable", "diff-edits"):
                proc = run_python(workflow_tool, [subcmd, "ghost-slug", "--projects-dir", tmp], cwd=self.repo_root)
                assert_clean_failure(self, proc, f"{subcmd} ghost-slug")

    @e2e_test("T2-F5-06", tier=2, feature="F5")
    def test_neg_f5_06_unknown_subcommand_and_missing_required_args_exit_nonzero(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        for argv in ([], ["frobnicate"], ["init"]):
            proc = run_python(workflow_tool, argv, cwd=self.repo_root)
            assert_clean_failure(self, proc, f"workflow_tool.py {argv}")

    # =========================================================================
    # Feature F6 — Research Foundations Guide Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F6-01", tier=2, feature="F6")
    def test_neg_f6_01_research_foundations_contains_zero_raw_trace_tags_or_formal_semantics_codes(self):
        text = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        banned_patterns = (
            r"\[from:\s*[^\]]+\]",
            r"\bClaude Fable Semantics\b",
            r"\bedit-signature\b",
            r"\bcodomain\b",
            r"provenance:\s*(?:fitted|built|asserted)",
            r"status:\s*(?:held|loose|idle|two routes)",
            r"\bdoes not bear yet\b",
        )
        for pat in banned_patterns:
            self.assertIsNone(
                re.search(pat, text, re.I),
                f"docs/research-foundations.md contains formal-semantics / trace jargon matching '{pat}'",
            )

    @e2e_test("T2-F6-02", tier=2, feature="F6")
    def test_neg_f6_02_check_repo_catches_broken_anchor_or_link_in_research_foundations(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp), normalize_pre_m3=True)
            doc = tmp_repo / "docs" / "research-foundations.md"
            orig = doc.read_text(encoding="utf-8")

            for broken in (
                "[Broken Anchor](../WORKFLOW.md#nonexistent-section-xyz)",
                "[Broken File](../stages/missing-guide.md)",
            ):
                doc.write_text(orig + f"\n\n{broken}\n", encoding="utf-8")
                proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
                assert_clean_failure(self, proc, f"planted {broken}")
                payload = parse_json_stdout(self, proc, required_keys=("ok", "errors"))
                self.assertFalse(payload["ok"])

    @e2e_test("T2-F6-03", tier=2, feature="F6")
    def test_neg_f6_03_pillar_completeness_detector_rejects_omitted_research_pillar(self):
        live_text = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        live_res = verify_research_pillars(live_text)
        self.assertTrue(all(live_res.values()), f"Live research-foundations.md failed pillar check: {live_res}")

        scrub_rules = {
            "R1_single_agent_icm": r"2603\.16021|Van\s+Clief|Interpretable\s+Context\s+Methodology",
            "R2_orthogonal_design_space": r"2606\.10302|Parallel\s+Prototyping|Dow\b|Set[- ]Based",
            "R3_clean_room_critique": r"clean[- ]room|multi[- ]lens|four\s+[^\n]{0,60}lenses|4\s+[^\n]{0,60}lenses",
            "R4_pinned_external_notes": r"Re3\b|Yang\b|context\s+engineering|Anthropic|summarization|drift",
            "R5_pugh_and_contrastive_y": r"\bPugh\b",
            "R6_iso_plain_language_causal": r"24495|ISO\b",
        }
        for key, pat in scrub_rules.items():
            mutated = re.sub(pat, "omitted", live_text, flags=re.I)
            res = verify_research_pillars(mutated)
            self.assertFalse(res[key], f"Pillar completeness audit failed to detect omission of {key}")

    @e2e_test("T2-F6-04", tier=2, feature="F6")
    def test_neg_f6_04_contrastive_rationale_audit_rejects_non_comparative_research_summary(self):
        live_text = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        self.assertTrue(has_comparative_rationale(live_text), "Live research-foundations.md lacks comparative rationale")
        flat_summary = "# Research Notes\n\nWe use progressive context files and structured project notes.\n"
        self.assertFalse(has_comparative_rationale(flat_summary))

        # Lumping comparative words into only Pillar R6 while stripping contrast from Pillars R1-R5 must also fail
        pad = " ".join(["Detailed factual method summary describing internal workflow mechanics cleanly."] * 8)
        lumped_r6_only = (
            "# Research\n\nRefs: `WORKFLOW.md`, `workflow_tool.py`, `PROPOSALS.md`, `NOTES.md`, `STATE.md`.\n\n"
            f"## R1\n\nVan Clief 2603.16021 single-agent progressive scoped context. {pad}\n\n"
            f"## R2\n\nDow 2606.10302 Parallel Prototyping orthogonal design-space axes. {pad}\n\n"
            f"## R3\n\nHuang clean-room multi-lens self-critique for self-bias. {pad}\n\n"
            f"## R4\n\nYang Re3 pinned external note-taking in STATE.md and NOTES.md. {pad}\n\n"
            f"## R5\n\nPugh Y-statement decision tables in PROPOSALS.md. {pad}\n\n"
            f"## R6\n\nISO 24495 Kintsch causal bridging beats alternatives rather than alternatives instead of alternatives versus alternatives. {pad}\n"
        )
        self.assertFalse(
            has_comparative_rationale(lumped_r6_only),
            "Per-pillar comparative rationale audit must reject contrastive rationale lumped into only 1 of 6 pillars",
        )

    @e2e_test("T2-F6-05", tier=2, feature="F6")
    def test_neg_f6_05_research_foundations_avoids_over_100kb_bloat_and_fabricated_urls(self):
        doc = self.require_file("docs/research-foundations.md")
        self.assertLess(doc.stat().st_size, 100_000)
        text = doc.read_text(encoding="utf-8")
        for dead in ("27 Corrections.md", "StoryTest - project story.md", "foundations/claude-fable-semantics.md"):
            self.assertNotIn(dead, text, f"docs/research-foundations.md references deleted file '{dead}'")

    @e2e_test("T2-F6-06", tier=2, feature="F6")
    def test_neg_f6_06_research_foundations_does_not_contradict_single_agent_rule(self):
        text = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?i)single[- ]agent")
        self.assertNotIn(".claude/agents", text)
        for pat in SUBAGENT_DIRECTIVE_PATTERNS:
            self.assertIsNone(pat.search(text), f"research-foundations.md endorses retired subagent rule: {pat.pattern}")

    # =========================================================================
    # Feature F7 — Entrypoints & Autonomous Modes Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F7-01", tier=2, feature="F7")
    def test_neg_f7_01_active_entrypoints_contain_zero_mandatory_subagent_directives(self):
        for rel in ("CLAUDE.md", "WORKFLOW.md", "CONTEXT.md", "_config/writer.md"):
            txt = self.require_file(rel).read_text(encoding="utf-8")
            for pat in SUBAGENT_DIRECTIVE_PATTERNS:
                self.assertIsNone(pat.search(txt), f"{rel} still contains mandatory subagent directive '{pat.pattern}'")

        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp))
            claude_md = tmp_repo / "CLAUDE.md"
            claude_md.write_text(
                claude_md.read_text(encoding="utf-8") + "\nRule: Nobody grades their own work.\n",
                encoding="utf-8",
            )
            proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, proc, "planted subagent directive in CLAUDE.md")
            self.assertFalse(parse_json_stdout(self, proc, required_keys=("ok",))["ok"])

    @e2e_test("T2-F7-02", tier=2, feature="F7")
    def test_neg_f7_02_writer_config_contains_zero_to_confirm_stopgaps_and_check_repo_enforces_it(self):
        writer_txt = self.require_file("_config/writer.md").read_text(encoding="utf-8")
        self.assertNotIn("*to confirm*", writer_txt)

        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp))
            cfg = tmp_repo / "_config" / "writer.md"
            cfg.write_text(cfg.read_text(encoding="utf-8") + "\n- **Length**: *to confirm*\n", encoding="utf-8")
            proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, proc, "planted *to confirm* in _config/writer.md")
            self.assertFalse(parse_json_stdout(self, proc, required_keys=("ok",))["ok"])

    @e2e_test("T2-F7-03", tier=2, feature="F7")
    def test_neg_f7_03_entrypoints_ban_mandatory_per_stage_human_review_stops_by_default(self):
        for rel in ("CLAUDE.md", "WORKFLOW.md", "CONTEXT.md", "_config/writer.md", "stages/how-stages-work.md"):
            txt = self.require_file(rel).read_text(encoding="utf-8")
            self.assertNotRegex(
                txt,
                r"(?i)after\s+every\s+stage\s*\(the\s+default\)|after\s+every\s+stage\s+the\s+agent\s+stops",
                f"{rel} still enforces mandatory per-stage human review stops by default",
            )

    @e2e_test("T2-F7-04", tier=2, feature="F7")
    def test_neg_f7_04_entrypoints_handle_missing_attached_draft_gracefully_without_hallucinating(self):
        wf = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        ctx = self.require_file("CONTEXT.md").read_text(encoding="utf-8")
        combined = wf + "\n" + ctx
        self.assertRegex(
            combined,
            r"(?i)(?:missing|forgot|omitted|not\s+supplied|not\s+provided|without\s+a\s+draft|no\s+draft)",
            "WORKFLOW.md/CONTEXT.md must define graceful missing-draft boundary without inventing user prose",
        )

    @e2e_test("T2-F7-05", tier=2, feature="F7")
    def test_neg_f7_05_check_repo_rejects_broken_links_in_readme_claude_context_and_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp))
            for rel in ("CONTEXT.md", "README.md"):
                target = tmp_repo / rel
                orig = target.read_text(encoding="utf-8")
                target.write_text(orig + "\n[Dead](_config/nonexistent-prefs.md)\n", encoding="utf-8")
                try:
                    proc = run_python(
                        workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root
                    )
                    assert_clean_failure(self, proc, f"broken link in {rel}")
                    self.assertFalse(parse_json_stdout(self, proc, required_keys=("ok",))["ok"])
                finally:
                    target.write_text(orig, encoding="utf-8")

    @e2e_test("T2-F7-06", tier=2, feature="F7")
    def test_neg_f7_06_check_jargon_rejects_jargon_injected_into_temp_copy_of_readme(self):
        readme = self.require_file("README.md")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            bad_readme = Path(tmp) / "README.md"
            orig_readme = readme.read_text(encoding="utf-8")
            bad_readme.write_text(orig_readme, encoding="utf-8")
            base_proc = run_python(workflow_tool, ["check-jargon", str(bad_readme), "--json"], cwd=self.repo_root)
            base_payload = parse_json_stdout(
                self, base_proc, required_keys=("ok", "violations"), context="baseline check-jargon on README copy"
            )
            self.assertEqual(
                base_proc.returncode,
                0,
                f"Baseline README.md copy must pass check-jargon before jargon injection: {base_payload}",
            )
            self.assertTrue(
                base_payload["ok"],
                f"Baseline README.md copy must report ok=True before jargon injection: {base_payload}",
            )

            bad_readme.write_text(
                orig_readme
                + "\nThe subagent passes the departure gap through the LLM context window [from: 01 step 2].\n",
                encoding="utf-8",
            )
            proc = run_python(workflow_tool, ["check-jargon", str(bad_readme), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, proc, "check-jargon on polluted README copy")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "violations"))
            self.assertFalse(payload["ok"])
            self.assertGreaterEqual(len(payload["violations"]), 3)
            for v in payload["violations"]:
                self.assertGreaterEqual(int(v["line"]), 1)
                self.assertTrue(bool(str(v.get("suggestion", "")).strip()), f"Empty suggestion in violation: {v}")

    # =========================================================================
    # Feature F8 — Self-Contained Stage Playbooks Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F8-01", tier=2, feature="F8")
    def test_neg_f8_01_zero_subagent_spawning_directives_across_all_nine_stages_and_check_repo_enforces(self):
        stages_dir = self.require_dir("stages")
        for md in sorted(stages_dir.rglob("*.md")):
            txt = md.read_text(encoding="utf-8")
            self.assertNotIn(".claude/agents", txt, f"{md.relative_to(self.repo_root)} cites deleted .claude/agents")
            for pat in SUBAGENT_DIRECTIVE_PATTERNS:
                self.assertIsNone(
                    pat.search(txt), f"{md.relative_to(self.repo_root)} contains subagent directive '{pat.pattern}'"
                )

        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, tmp_repo = self._prepare_clean_temp_repo(Path(tmp))
            s08 = tmp_repo / "stages" / "08-critique" / "CONTEXT.md"
            s08.write_text(
                s08.read_text(encoding="utf-8") + "\nEach pass must be run by an agent that did not write it.\n",
                encoding="utf-8",
            )
            proc = run_python(workflow_tool, ["check-repo", "--root", str(tmp_repo), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, proc, "subagent directive in stages/08-critique/CONTEXT.md")
            self.assertFalse(parse_json_stdout(self, proc, required_keys=("ok",))["ok"])

    @e2e_test("T2-F8-02", tier=2, feature="F8")
    def test_neg_f8_02_zero_unstored_sources_raw_book_not_present_blockers_in_stages(self):
        stages_dir = self.require_dir("stages")
        for md in sorted(stages_dir.rglob("*.md")):
            txt = md.read_text(encoding="utf-8")
            self.assertNotRegex(
                txt,
                r"(?i)book\s+not\s+present",
                f"{md.relative_to(self.repo_root)} still blocks on unstored 'book not present' sources/raw/ checks",
            )

    @e2e_test("T2-F8-03", tier=2, feature="F8")
    def test_neg_f8_03_zero_dead_story_critique_or_legacy_stage_output_paths_in_stages(self):
        for folder in ("stages", ".claude/skills"):
            base = self.require_dir(folder)
            for md in sorted(base.rglob("*.md")):
                txt = md.read_text(encoding="utf-8")
                self.assertNotIn("story-critique", txt, f"{md.relative_to(self.repo_root)} references story-critique")
                self.assertNotRegex(
                    txt,
                    r"stages/\d{2}-[^/\s]+/output/",
                    f"{md.relative_to(self.repo_root)} references retired stages/*/output/ path",
                )

    @e2e_test("T2-F8-04", tier=2, feature="F8")
    def test_neg_f8_04_compare_drafts_rejects_order_assuming_verbs_when_chronology_unknown(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        banned_phrases = (
            "was cut from",
            "restored from",
            "originally had",
            "the newer draft",
            "you cut",
            "you added",
            "in the revision",
            "the new ending",
        )
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(
                self,
                self.repo_root,
                Path(tmp),
                slug="catch-compare",
                mode="compare-drafts",
                chronology_known=False,
            )
            summary_path = proj / "SUMMARY.md"
            proposals_path = proj / "PROPOSALS.md"
            clean_summary = summary_path.read_text(encoding="utf-8")
            clean_proposals = proposals_path.read_text(encoding="utf-8")

            for target_name, target_path, clean_body in (
                ("SUMMARY.md", summary_path, clean_summary),
                ("PROPOSALS.md", proposals_path, clean_proposals),
            ):
                for phrase in banned_phrases:
                    target_path.write_text(
                        clean_body + f"\nIn Version B this exchange ({phrase}) alters the attic opening.\n",
                        encoding="utf-8",
                    )
                    bad = run_python(
                        workflow_tool,
                        ["validate-deliverable", "catch-compare", "--projects-dir", tmp, "--json"],
                        cwd=self.repo_root,
                    )
                    assert_clean_failure(
                        self, bad, f"compare-drafts order-assuming phrase '{phrase}' in {target_name}"
                    )
                    self.assertFalse(parse_json_stdout(self, bad, required_keys=("ok",))["ok"])
                target_path.write_text(clean_body, encoding="utf-8")

            # Explicitly declaring Chronology Known: true permits chronological phrasing
            summary_path.write_text(
                clean_summary + "\nIn the newer draft this exchange was cut from the attic opening.\n",
                encoding="utf-8",
            )
            state_path = proj / "STATE.md"
            state_path.write_text(
                update_state_field(state_path.read_text(encoding="utf-8"), "Chronology Known", "true"),
                encoding="utf-8",
            )
            ok_proc = run_python(
                workflow_tool,
                ["validate-deliverable", "catch-compare", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            ok_json = parse_json_stdout(self, ok_proc, required_keys=("ok", "errors"))
            self.assertEqual(ok_proc.returncode, 0, f"Chronology Known: true should allow chronological verbs: {ok_json}")
            self.assertTrue(ok_json["ok"])

    @e2e_test("T2-F8-05", tier=2, feature="F8")
    def test_neg_f8_05_kept_cases_01_to_11_historical_error_antipatterns_absent_from_skills_and_stages(self):
        craft_errors = verify_kept_case_craft_invariants(self.repo_root)
        self.assertEqual(
            craft_errors,
            [],
            f"Kept-cases 01..11 craft invariant or Must-Not antipattern violations: {craft_errors}",
        )

    @e2e_test("T2-F8-06", tier=2, feature="F8")
    def test_neg_f8_06_check_maps_fails_on_unmapped_reference_broken_section_pointer_or_desynced_shared_block(self):
        check_maps = self.require_file(".claude/skills/add-source/scripts/check_maps.py")
        with tempfile.TemporaryDirectory() as tmp:
            _, tmp_repo = self._prepare_clean_temp_repo(Path(tmp))

            base_maps = run_python(check_maps, [str(tmp_repo)], cwd=self.repo_root)
            assert_no_traceback(self, base_maps, "baseline check_maps.py on temp mirror")
            self.assertEqual(
                base_maps.returncode,
                0,
                f"Baseline repo must pass check_maps.py before single-fault negative probes:\n{base_maps.stdout}\n{base_maps.stderr}",
            )

            # (a) Orphan reference file under plot/references/
            orphan = tmp_repo / ".claude" / "skills" / "plot" / "references" / "orphan-module.md"
            orphan.write_text("# Orphan Reference\n", encoding="utf-8")
            p_orphan = run_python(check_maps, [str(tmp_repo)], cwd=self.repo_root)
            assert_clean_failure(self, p_orphan, "unmapped orphan reference")
            orphan_out = p_orphan.stdout + "\n" + p_orphan.stderr
            self.assertIn(
                "orphan-module.md",
                orphan_out,
                f"check_maps.py failure must specifically cite planted orphan-module.md:\n{orphan_out}",
            )
            orphan.unlink()

            # (b) Broken section 99 pointer in character/SKILL.md
            char_skill = tmp_repo / ".claude" / "skills" / "character" / "SKILL.md"
            orig_char = char_skill.read_text(encoding="utf-8")
            char_skill.write_text(orig_char + "\nSee `references/opponents.md`, section 99.\n", encoding="utf-8")
            p_sec = run_python(check_maps, [str(tmp_repo)], cwd=self.repo_root)
            assert_clean_failure(self, p_sec, "broken section 99 pointer")
            sec_out = p_sec.stdout + "\n" + p_sec.stderr
            self.assertIn(
                "opponents.md",
                sec_out,
                f"check_maps.py failure must specifically cite opponents.md:\n{sec_out}",
            )
            self.assertIn(
                "section 99",
                sec_out,
                f"check_maps.py failure must specifically cite section 99:\n{sec_out}",
            )
            char_skill.write_text(orig_char, encoding="utf-8")

            # (c) Desynchronized <!-- shared: ... --> block across character/SKILL.md and dialogue/SKILL.md
            dial_skill = tmp_repo / ".claude" / "skills" / "dialogue" / "SKILL.md"
            orig_dial = dial_skill.read_text(encoding="utf-8")
            char_skill.write_text(
                orig_char
                + "\n<!-- shared: probe-sync; carried by: character/SKILL.md, dialogue/SKILL.md -->\nVersion Alpha.\n<!-- /shared -->\n",
                encoding="utf-8",
            )
            dial_skill.write_text(
                orig_dial
                + "\n<!-- shared: probe-sync; carried by: character/SKILL.md, dialogue/SKILL.md -->\nVersion Beta Mismatch.\n<!-- /shared -->\n",
                encoding="utf-8",
            )
            p_shared = run_python(check_maps, [str(tmp_repo)], cwd=self.repo_root)
            assert_clean_failure(self, p_shared, "desynchronized shared block")
            shared_out = p_shared.stdout + "\n" + p_shared.stderr
            self.assertIn(
                "probe-sync",
                shared_out,
                f"check_maps.py failure must specifically cite planted probe-sync block:\n{shared_out}",
            )

    # =========================================================================
    # Feature F9 — Plain-Language & Multi-Proposal Engine Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F9-01", tier=2, feature="F9")
    def test_neg_f9_01_check_jargon_rejects_raw_trace_brackets_and_software_ai_jargon(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        planted_lines = [
            "Opening note [from: 03 step 2; implied-world].",
            "The LLM subagent overflowed its context window in Layer 3 under ICM.",
            "A sha256 commit gate githook ran a regex heuristic proxy metric.",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "tech-jargon.md"
            target.write_text("\n".join(planted_lines) + "\n", encoding="utf-8")
            proc = run_python(workflow_tool, ["check-jargon", str(target), "--json"], cwd=self.repo_root)
            assert_clean_failure(self, proc, "trace brackets + software/AI jargon")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "violations"))
            self.assertFalse(payload["ok"])
            lines_flagged = {int(v["line"]) for v in payload["violations"]}
            self.assertEqual(lines_flagged, {1, 2, 3}, f"Expected violations on lines 1, 2, 3: {payload}")
            for v in payload["violations"]:
                self.assertTrue(bool(str(v.get("suggestion", "")).strip()), f"Missing suggestion: {v}")

    @e2e_test("T2-F9-02", tier=2, feature="F9")
    def test_neg_f9_02_check_jargon_rejects_formal_semantics_verdict_codes_and_insider_workshop_labels(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        samples = (
            "Claude Fable Semantics uses a Popperian edit-signature codomain held if it does not bear yet.",
            "Verdict block: provenance: fitted, provenance: built, status: held, status: loose, status: two routes.",
            "The departure gap and withholding gap shift perspective gap and knowledge position onto the terror rung and horror rung.",
            "Adjust iceberg ratio, value charge, pivot word, visible lever, fabula, syuzhet, diegetic, parasocial, anomalous suspense.",
        )
        with tempfile.TemporaryDirectory() as tmp:
            for idx, line in enumerate(samples):
                f_path = Path(tmp) / f"sem-{idx}.md"
                f_path.write_text(line + "\n", encoding="utf-8")
                proc = run_python(workflow_tool, ["check-jargon", str(f_path), "--json"], cwd=self.repo_root)
                assert_clean_failure(self, proc, f"jargon group #{idx}")
                payload = parse_json_stdout(self, proc, required_keys=("ok", "violations"))
                self.assertFalse(payload["ok"])
                self.assertGreaterEqual(len(payload["violations"]), 3, f"Too few terms caught in group #{idx}: {payload}")
                for v in payload["violations"]:
                    self.assertTrue(bool(str(v.get("suggestion", "")).strip()), f"Empty suggestion: {v}")

    @e2e_test("T2-F9-03", tier=2, feature="F9")
    def test_neg_f9_03_validate_deliverable_rejects_single_proposal_and_unjustified_two_proposal_deliverables(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="prop-count", mode="new-story")
            prop_path = proj / "PROPOSALS.md"
            full_prop = prop_path.read_text(encoding="utf-8")

            # (a) Only Proposal 1
            only_one = delete_h2_section(delete_h2_section(full_prop, r"^##\s+Proposal\s+2\b"), r"^##\s+Proposal\s+3\b")
            prop_path.write_text(only_one, encoding="utf-8")
            p_one = run_python(
                workflow_tool,
                ["validate-deliverable", "prop-count", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_one, "single proposal")
            self.assertFalse(parse_json_stdout(self, p_one, required_keys=("ok",))["ok"])

            # (b) Two proposals without binary_axis_justification + Hybrid
            only_two = delete_h2_section(full_prop, r"^##\s+Proposal\s+3\b")
            prop_path.write_text(only_two, encoding="utf-8")
            p_two = run_python(
                workflow_tool,
                ["validate-deliverable", "prop-count", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_two, "unjustified 2-proposal package")
            self.assertFalse(parse_json_stdout(self, p_two, required_keys=("ok",))["ok"])

    @e2e_test("T2-F9-04", tier=2, feature="F9")
    def test_neg_f9_04_validate_deliverable_rejects_homogenized_proposals_with_jaccard_at_or_above_0_72_or_duplicate_axes(
        self,
    ):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="homog-check", mode="new-story")
            prop_path = proj / "PROPOSALS.md"
            good_prop = prop_path.read_text(encoding="utf-8")
            extracted = extract_proposals(good_prop)
            p1_body = extracted[0][1]

            # (a) Homogenized Proposal 2 (Jaccard > 0.90)
            clone_body = p1_body.replace("Proposal 1", "Proposal 2").replace(
                "Axis 1 = Audience Ahead Early", "Axis 1 = Shared Discovery With Lead"
            )
            homog = replace_h2_section(good_prop, r"^##\s+Proposal\s+2\b", "## Proposal 2: Near Duplicate Route", clone_body)
            prop_path.write_text(homog, encoding="utf-8")
            p_homog = run_python(
                workflow_tool,
                ["validate-deliverable", "homog-check", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_homog, "homogenized proposals Jaccard >= 0.72")
            self.assertFalse(parse_json_stdout(self, p_homog, required_keys=("ok",))["ok"])

            # (b) Distinct prose, but Proposal 2 duplicates Proposal 1's exact declared Design-Space Coordinates
            dup_axes_prop = good_prop.replace(
                "Axis 1 = Shared Discovery With Lead; Axis 2 = Family Debt Cover-Up; Axis 3 = Quiet Private Reckoning",
                "Axis 1 = Audience Ahead Early; Axis 2 = Mechanical Flood Hazard; Axis 3 = Public Accountability",
            )
            prop_path.write_text(dup_axes_prop, encoding="utf-8")
            notes_path = proj / "NOTES.md"
            notes_path.write_text(
                notes_path.read_text(encoding="utf-8").replace(
                    "(Shared Discovery With Lead, Family Debt Cover-Up, Quiet Private Reckoning)",
                    "(Audience Ahead Early, Mechanical Flood Hazard, Public Accountability)",
                ),
                encoding="utf-8",
            )
            p_axes = run_python(
                workflow_tool,
                ["validate-deliverable", "homog-check", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_axes, "duplicate proposal axis coordinates")
            self.assertFalse(parse_json_stdout(self, p_axes, required_keys=("ok",))["ok"])

    @e2e_test("T2-F9-05", tier=2, feature="F9")
    def test_neg_f9_05_validate_deliverable_rejects_missing_comparison_table_or_missing_per_proposal_tradeoff(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="table-trade", mode="new-story")
            prop_path = proj / "PROPOSALS.md"
            good_prop = prop_path.read_text(encoding="utf-8")

            # (a) Strip markdown table under Side-by-Side Comparison
            no_table = replace_h2_section(
                good_prop,
                r"^##\s+Side-by-Side Comparison",
                "## Side-by-Side Comparison",
                "All three proposals have different strengths.",
            )
            prop_path.write_text(no_table, encoding="utf-8")
            p_notable = run_python(
                workflow_tool,
                ["validate-deliverable", "table-trade", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_notable, "missing comparison table")
            self.assertFalse(parse_json_stdout(self, p_notable, required_keys=("ok",))["ok"])

            # (b) Restore table, but strip trade-off line from Proposal 3
            p3_heading, p3_body = extract_proposals(good_prop)[2]
            p3_no_trade = re.sub(
                r"(?im)^-\s*\*\*Why Choose This Over the Alternatives.*$",
                "",
                p3_body,
            )
            prop_path.write_text(
                replace_h2_section(good_prop, r"^##\s+Proposal\s+3\b", p3_heading, p3_no_trade),
                encoding="utf-8",
            )
            p_notrade = run_python(
                workflow_tool,
                ["validate-deliverable", "table-trade", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_notrade, "missing trade-off in Proposal 3")
            self.assertFalse(parse_json_stdout(self, p_notrade, required_keys=("ok",))["ok"])

    @e2e_test("T2-F9-06", tier=2, feature="F9")
    def test_neg_f9_06_validate_deliverable_rejects_missing_why_not_recommendation_or_missing_assumptions_knobs(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            proj = init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="rec-knobs", mode="new-story")
            prop_path = proj / "PROPOSALS.md"
            good_prop = prop_path.read_text(encoding="utf-8")

            # (a) Non-comparative one-liner recommendation
            shallow_rec = replace_h2_section(
                good_prop,
                r"^##\s+Recommended Choice",
                "## Recommended Choice — Why This and Why Not the Others",
                "Pick Proposal 1 because it is exciting.",
            )
            prop_path.write_text(shallow_rec, encoding="utf-8")
            p_rec = run_python(
                workflow_tool,
                ["validate-deliverable", "rec-knobs", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_rec, "non-comparative recommendation omitting rejected alternatives")
            self.assertFalse(parse_json_stdout(self, p_rec, required_keys=("ok",))["ok"])

            # (b) Delete What We Assumed & Easy Knobs to Turn
            no_knobs = delete_h2_section(good_prop, r"^##\s+.*(?:Assumed|Assumptions).*Knobs")
            prop_path.write_text(no_knobs, encoding="utf-8")
            p_knobs = run_python(
                workflow_tool,
                ["validate-deliverable", "rec-knobs", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, p_knobs, "missing Assumptions & Easy Knobs section")
            self.assertFalse(parse_json_stdout(self, p_knobs, required_keys=("ok",))["ok"])

    # =========================================================================
    # Feature F10 — Worked Reference Runs (projects/) Negatives (6 Tests)
    # =========================================================================

    @e2e_test("T2-F10-01", tier=2, feature="F10")
    def test_neg_f10_01_copied_example_new_story_fails_validation_when_proposal_3_deleted(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, dst_proj = self._copy_and_verify_deliverable_baseline("example-new-story", Path(tmp))
            prop_path = self.require_file(dst_proj / "PROPOSALS.md")
            original = prop_path.read_text(encoding="utf-8")
            mutated = delete_h2_section(original, r"^##\s+Proposal\s+3\b")
            self.assertNotEqual(
                mutated,
                original,
                "Expected ## Proposal 3 section to exist in example-new-story/PROPOSALS.md before deletion",
            )
            prop_path.write_text(mutated, encoding="utf-8")
            proc = run_python(
                workflow_tool,
                ["validate-deliverable", "example-new-story", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, proc, "example-new-story with Proposal 3 deleted")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "checks", "errors"))
            self.assertFalse(payload["ok"])
            if "proposals_structure" in payload["checks"]:
                self.assertFalse(
                    payload["checks"]["proposals_structure"],
                    f"Expected proposals_structure=False when Proposal 3 deleted: {payload}",
                )
            self.assertTrue(
                any("proposal" in err.lower() for err in payload["errors"]),
                f"Expected proposal-count/structure failure when Proposal 3 deleted: {payload['errors']}",
            )

    @e2e_test("T2-F10-02", tier=2, feature="F10")
    def test_neg_f10_02_copied_example_new_story_fails_validation_when_proposals_homogenized(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, dst_proj = self._copy_and_verify_deliverable_baseline("example-new-story", Path(tmp))
            prop_path = self.require_file(dst_proj / "PROPOSALS.md")
            raw = prop_path.read_text(encoding="utf-8")
            proposals = extract_proposals(raw)
            self.assertGreaterEqual(len(proposals), 2)
            coord_pat = re.compile(
                r"(?im)^[ \t]*(?:[-*+]\s*)?[*_]{0,2}(?:Design[- ]Space\s+|Structural\s+|Axis\s+|Axes\s+)?(?:Coordinates?|Axes):?[*_]{0,2}[ \t]*:?[ \t]*[^\r\n]+$"
            )
            m_p1_coord = coord_pat.search(proposals[0][1])
            m_p2_coord = coord_pat.search(proposals[1][1])
            self.assertIsNotNone(m_p1_coord, "Proposal 1 must declare Design-Space Coordinates")
            self.assertIsNotNone(m_p2_coord, "Proposal 2 must declare Design-Space Coordinates")
            self.assertNotEqual(
                m_p1_coord.group(0).strip().lower(),
                m_p2_coord.group(0).strip().lower(),
                "Proposal 1 and Proposal 2 must declare distinct Design-Space Coordinates before homogenization probe",
            )
            # Clone Proposal 1 prose into Proposal 2 while preserving Proposal 2's distinct Design-Space Coordinates
            # so this test exercises the Jaccard >= 0.72 homogenization detector independently of duplicate coordinates.
            cloned_body = coord_pat.sub(lambda _m: m_p2_coord.group(0), proposals[0][1], count=1)
            homogenized = replace_h2_section(raw, r"^##\s+Proposal\s+2\b", proposals[1][0], cloned_body)
            prop_path.write_text(homogenized, encoding="utf-8")

            proc = run_python(
                workflow_tool,
                ["validate-deliverable", "example-new-story", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, proc, "example-new-story with Proposal 2 cloned from Proposal 1")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "checks", "errors"))
            self.assertFalse(payload["ok"])
            if "proposals_distinctness" in payload["checks"]:
                self.assertFalse(
                    payload["checks"]["proposals_distinctness"],
                    f"Expected proposals_distinctness=False on Jaccard homogenization: {payload}",
                )
            self.assertTrue(
                any("jaccard" in err.lower() for err in payload["errors"]),
                f"Expected Jaccard >= 0.72 homogenization error in validator output: {payload['errors']}",
            )

    @e2e_test("T2-F10-03", tier=2, feature="F10")
    def test_neg_f10_03_copied_example_draft_revision_fails_validation_when_jargon_injected_into_deliverable(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, dst_proj = self._copy_and_verify_deliverable_baseline("example-draft-revision", Path(tmp))
            summary = self.require_file(dst_proj / "SUMMARY.md")
            jargon_line = "\nThis scene closes the departure gap on the terror rung [from: 06 step 4].\n"
            summary.write_text(summary.read_text(encoding="utf-8") + jargon_line, encoding="utf-8")
            for d_md in (dst_proj / "deliverables").glob("*.md"):
                d_md.write_text(d_md.read_text(encoding="utf-8") + jargon_line, encoding="utf-8")

            proc = run_python(
                workflow_tool,
                ["validate-deliverable", "example-draft-revision", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, proc, "example-draft-revision with injected jargon")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "checks", "errors"))
            self.assertFalse(payload["ok"])
            for jkey in ("jargon_clean", "jargon_free"):
                if jkey in payload["checks"]:
                    self.assertFalse(payload["checks"][jkey], f"Expected {jkey}=False on injected jargon: {payload}")

    @e2e_test("T2-F10-04", tier=2, feature="F10")
    def test_neg_f10_04_copied_example_draft_revision_fails_validation_when_round_dropped_to_1_or_lens_deleted(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow_tool, dst_proj = self._copy_and_verify_deliverable_baseline("example-draft-revision", Path(tmp))
            state_path = self.require_file(dst_proj / "STATE.md")
            state_path.write_text(
                update_state_field(state_path.read_text(encoding="utf-8"), "Iteration Round", "1 / 3"),
                encoding="utf-8",
            )
            proc = run_python(
                workflow_tool,
                ["validate-deliverable", "example-draft-revision", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            assert_clean_failure(self, proc, "example-draft-revision dropped to Round 1 / 3")
            payload = parse_json_stdout(self, proc, required_keys=("ok", "checks", "errors"))
            self.assertFalse(payload["ok"])
            if "iteration_rounds_and_lenses" in payload["checks"]:
                self.assertFalse(
                    payload["checks"]["iteration_rounds_and_lenses"],
                    f"Expected iteration_rounds_and_lenses=False when dropped to Round 1: {payload}",
                )
            self.assertTrue(
                any("round" in err.lower() for err in payload["errors"]),
                f"Expected round >= 2 error when dropped to Round 1: {payload['errors']}",
            )

    @e2e_test("T2-F10-05", tier=2, feature="F10")
    def test_neg_f10_05_copied_example_draft_revision_exact_edit_order_rejects_sacred_line_corruption(self):
        src_proj = self.require_dir("projects/example-draft-revision")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            dst_proj = Path(tmp) / "example-draft-revision"
            copy_dir_for_mutation(src_proj, dst_proj)
            v1_candidates, _ = select_versioned_artifacts(dst_proj / "artifacts")
            self.assertGreaterEqual(len(v1_candidates), 1, "example-draft-revision missing baseline v1 artifact")
            v1_path = v1_candidates[0]
            first_prose_line = extract_first_story_prose_line(v1_path.read_text(encoding="utf-8"))
            self.assertTrue(bool(first_prose_line), f"Baseline v1 draft {v1_path.name} has no prose lines")

            corrupt_target = dst_proj / "artifacts" / "corrupted-v99.md"
            bad_order = dst_proj / "revisions" / "corrupt-sacred.json"
            bad_order.parent.mkdir(parents=True, exist_ok=True)
            bad_order.write_text(
                json.dumps(
                    {
                        "source": str(v1_path),
                        "target": str(corrupt_target),
                        "edits": [
                            {
                                "id": "BAD1",
                                "find": first_prose_line,
                                "replace": "CORRUPTED OPENING LINE.",
                                "match": "one",
                            }
                        ],
                        "checks": {
                            "sacred_lines": [{"file": str(v1_path), "position": "first_story_line"}],
                        },
                    }
                ),
                encoding="utf-8",
            )
            proc = run_python(exact_script, ["--edits", str(bad_order)], cwd=dst_proj)
            assert_clean_failure(self, proc, "sacred opening line corruption on example-draft-revision")
            self.assertFalse(corrupt_target.exists())

    @e2e_test("T2-F10-06", tier=2, feature="F10")
    def test_neg_f10_06_unseen_orchard_copy_fails_if_intermediate_v2_to_v7_clutter_or_spoiler_leak_added(self):
        unseen_src = self.require_dir("projects/unseen-orchard")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_unseen = Path(tmp) / "unseen-orchard"
            copy_dir_for_mutation(unseen_src, tmp_unseen)
            self.assertEqual(verify_unseen_orchard_tree(tmp_unseen), [], "Baseline unseen-orchard copy must be clean")

            # (a) Plant intermediate draft-v4-part1.md clutter
            clutter = tmp_unseen / "draft-v4-part1.md"
            clutter.write_text("intermediate pruned draft\n", encoding="utf-8")
            clutter_errs = verify_unseen_orchard_tree(tmp_unseen)
            self.assertTrue(any("draft-v4-part1.md" in e for e in clutter_errs))
            clutter.unlink()

            # (b) Plant 10 consecutive words dynamically extracted from draft-v8-part1.md into README.md (never printed!)
            v8_files = list(tmp_unseen.rglob("draft-v8-part1.md"))
            self.assertEqual(len(v8_files), 1)
            v8_words = re.findall(r"[A-Za-z0-9']+", v8_files[0].read_text(encoding="utf-8"))
            self.assertGreater(len(v8_words), 40)
            ten_word_leak = " ".join(v8_words[20:30])

            readme_path = tmp_unseen / "README.md"
            orig_readme = readme_path.read_text(encoding="utf-8") if readme_path.is_file() else "# Unseen Orchard\nSpoiler-free.\n"
            readme_path.write_text(orig_readme + "\n" + ten_word_leak + "\n", encoding="utf-8")
            leak_errs = verify_unseen_orchard_tree(tmp_unseen)
            self.assertTrue(
                any("Spoiler leak" in e for e in leak_errs),
                f"Expected spoiler leak detection without printing prose, got: {leak_errs}",
            )
