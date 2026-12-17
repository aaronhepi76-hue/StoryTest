"""Tier 1 Opaque-Box E2E Tests: 60 Happy-Path Behavioral Tests (6 per Feature F1-F10)."""

import ast
import json
from pathlib import Path
import re
import sys
import tempfile

sys.dont_write_bytecode = True

from tests.e2e import E2ETestCase, e2e_test
from tests.e2e.helpers import (
    BANNED_EBOOK_EXTENSIONS,
    EXPECTED_GENRE_PROFILES,
    EXPECTED_SKILLS,
    EXPECTED_STAGES,
    FROZEN_THEORY_DIGESTS,
    assert_no_traceback,
    copy_repo_for_mutation,
    count_plain_language_glossary_terms,
    discover_runtime_coordination_tokens,
    discover_unexpected_coordination_md_files,
    extract_proposals,
    has_comparative_rationale,
    init_and_populate_workspace,
    iter_repo_files,
    jaccard_similarity,
    normalize_pre_m3_entrypoints_in_temp_repo,
    parse_json_stdout,
    run_python,
    select_versioned_artifacts,
    sha256_file,
    stage_post_handover_edit_and_diff,
    verify_kept_cases_dir,
    verify_markdown_links,
    verify_proposals_contrastive_and_causal_depth,
    verify_research_pillars,
    verify_unseen_orchard_tree,
)


class Tier1FeatureTests(E2ETestCase):
    """60 happy-path behavioral tests across Features F1-F10 (6 tests per feature)."""

    # =========================================================================
    # Feature F1 — Repository De-Cluttering & Legacy Gate Retirement (6 Tests)
    # =========================================================================

    @e2e_test("T1-F1-01", tier=1, feature="F1")
    def test_f1_01_root_historical_clutter_and_legacy_dirs_removed(self):
        root = self.require_dir(self.repo_root)
        self.require_dir("sources")
        self.require_dir("stages")
        forbidden_globs = (
            "22 Questions*",
            "26 Test*",
            "27 Corrections.md",
            "37 Record*",
            "38 Findings*",
            "StoryTest - project story.md",
        )
        for pattern in forbidden_globs:
            matches = [p.name for p in root.glob(pattern)]
            self.assertEqual(matches, [], f"Retired root historical diary still present: {matches}")

        forbidden_paths = (
            "foundations",
            "iteration-data",
            ".githooks",
            ".claude/reviews",
            ".claude/agents",
            "kept-cases/runs",
            "kept-cases/run-kept-cases.js",
            "kept-cases/runs.md",
            ".claude/hooks/refuse_check_bypass.py",
            ".claude/skills/error-correction/scripts/check_commit.py",
            ".claude/skills/error-correction/scripts/review_receipt.py",
            ".claude/skills/error-correction/scripts/test_the_gate.py",
        )
        present = [rel for rel in forbidden_paths if (root / rel).exists()]
        self.assertEqual(present, [], f"Legacy clutter or multi-agent gate files still present: {present}")

    @e2e_test("T1-F1-02", tier=1, feature="F1")
    def test_f1_02_every_repo_text_file_strictly_under_100kb(self):
        files = list(iter_repo_files(self.repo_root))
        self.assertGreaterEqual(len(files), 30, "Repository walk found unexpectedly few active files")
        oversized = []
        ebooks = []
        for rel, full in files:
            if not full.is_file():
                continue
            size = full.stat().st_size
            if size >= 100_000:
                oversized.append(f"{rel} ({size} B)")
            if full.suffix.lower() in BANNED_EBOOK_EXTENSIONS:
                ebooks.append(rel)
        self.assertEqual(oversized, [], f"Files at or above 100,000-byte ceiling: {oversized}")
        self.assertEqual(ebooks, [], f"Banned copyrighted ebook binaries present: {ebooks}")

    @e2e_test("T1-F1-03", tier=1, feature="F1")
    def test_f1_03_stages_have_zero_legacy_output_directories(self):
        stages_root = self.require_dir("stages")
        for stage_name in EXPECTED_STAGES:
            stage_dir = stages_root / stage_name
            self.assertTrue(stage_dir.is_dir(), f"Missing expected stage folder: stages/{stage_name}")
            legacy_out = stage_dir / "output"
            self.assertFalse(
                legacy_out.exists(),
                f"Legacy output directory still exists at stages/{stage_name}/output (must live under projects/)",
            )

    @e2e_test("T1-F1-04", tier=1, feature="F1")
    def test_f1_04_gitignore_and_gitattributes_hygiene(self):
        gitignore = self.require_file(".gitignore").read_text(encoding="utf-8")
        gitattributes = self.require_file(".gitattributes").read_text(encoding="utf-8")

        self.assertRegex(gitignore, r"(?m)^\s*sources/raw/?\s*$", ".gitignore must exclude sources/raw/")
        self.assertTrue(
            bool(re.search(r"(?m)^\s*(?:__pycache__/?|\*\.pyc)\s*$", gitignore)),
            ".gitignore must exclude __pycache__/ or *.pyc",
        )
        runtime_tokens = discover_runtime_coordination_tokens(self.repo_root)
        for token in runtime_tokens:
            self.assertNotIn(token, gitignore, f".gitignore must not reference coordination token '{token}'")

        self.assertRegex(
            gitattributes,
            r"(?m)^\s*sources/\*\*.*(?:-text|binary|eol=lf)",
            ".gitattributes must protect frozen sources/** line endings",
        )
        self.assertNotRegex(
            gitattributes,
            r"(?m)^\s*(?:foundations/|\.githooks/)",
            ".gitattributes still references retired foundations/ or .githooks/ paths",
        )

    @e2e_test("T1-F1-05", tier=1, feature="F1")
    def test_f1_05_zero_orchestration_metadata_leakage_across_repo(self):
        self.require_dir(self.repo_root)
        files = [(rel, full) for rel, full in iter_repo_files(self.repo_root) if full.is_file()]
        self.assertGreaterEqual(len(files), 1, "Expected non-empty repository file tree")
        unexpected_coord_mds = discover_unexpected_coordination_md_files(self.repo_root)
        runtime_tokens = discover_runtime_coordination_tokens(self.repo_root)
        token_leaks = []
        for rel, full in files:
            text = full.read_text(encoding="utf-8", errors="ignore")
            for token in runtime_tokens:
                if token in text:
                    token_leaks.append(f"{rel} ({token})")
        self.assertEqual(
            unexpected_coord_mds,
            [],
            f"Unexpected uppercase coordination markdown files found in active repo: {unexpected_coord_mds}",
        )
        self.assertEqual(token_leaks, [], f"Runtime-discovered coordination tokens leaked into tracked files: {token_leaks}")

    @e2e_test("T1-F1-06", tier=1, feature="F1")
    def test_f1_06_clean_claude_settings_without_blocking_commit_hooks(self):
        skills_dir = self.require_dir(".claude/skills")
        for skill_name in EXPECTED_SKILLS:
            self.assertTrue(
                (skills_dir / skill_name / "SKILL.md").is_file(),
                f"Missing .claude/skills/{skill_name}/SKILL.md",
            )
        settings_path = self.repo_root / ".claude" / "settings.json"
        if settings_path.is_file():
            raw = settings_path.read_text(encoding="utf-8")
            parsed = json.loads(raw)
            self.assertIsInstance(parsed, dict)
            for retired in ("refuse_check_bypass.py", "check_commit.py", "review_receipt.py"):
                self.assertNotIn(retired, raw, f".claude/settings.json still invokes retired hook {retired}")
        hooks_dir = self.repo_root / ".claude" / "hooks"
        if hooks_dir.is_dir():
            for hook_file in hooks_dir.rglob("*"):
                if hook_file.is_file():
                    self.assertNotIn(
                        hook_file.name,
                        {"refuse_check_bypass.py", "after_commit.py", "git_command_reading.py"},
                        f"Retired multi-agent commit hook still present: {hook_file}",
                    )

    # =========================================================================
    # Feature F2 — Frozen Theories, Copyright Hygiene & Unseen Orchard (6 Tests)
    # =========================================================================

    @e2e_test("T1-F2-01", tier=1, feature="F2")
    def test_f2_01_four_frozen_owner_theories_match_exact_sha256(self):
        frozen_list_path = self.require_file(".claude/skills/error-correction/frozen-files.txt")
        frozen_lines = [
            ln.strip()
            for ln in frozen_list_path.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")
        ]
        listed_map = {}
        for ln in frozen_lines:
            self.assertNotIn("foundations/", ln, "frozen-files.txt still references deleted foundations/")
            m = re.match(r"^([0-9a-f]{64})\s+(.+?)\s+added\s+\S+", ln)
            self.assertIsNotNone(m, f"Malformed line in frozen-files.txt: {ln}")
            listed_map[m.group(2)] = m.group(1)

        self.assertEqual(
            set(listed_map.keys()),
            set(FROZEN_THEORY_DIGESTS.keys()),
            f"frozen-files.txt must list strictly the 6 owner theories, got {sorted(listed_map.keys())}",
        )
        for rel_path, expected_sha in FROZEN_THEORY_DIGESTS.items():
            f_path = self.require_file(rel_path)
            actual_sha = sha256_file(f_path)
            self.assertEqual(actual_sha, expected_sha, f"Frozen theory {rel_path} modified!")
            self.assertEqual(listed_map[rel_path], expected_sha, f"frozen-files.txt digest mismatch for {rel_path}")

    @e2e_test("T1-F2-02", tier=1, feature="F2")
    def test_f2_02_check_frozen_files_script_passes_on_repo(self):
        script = self.require_file(".claude/skills/error-correction/scripts/check_frozen_files.py")
        proc = run_python(script, [str(self.repo_root)], cwd=self.repo_root)
        assert_no_traceback(self, proc, "check_frozen_files.py")
        self.assertEqual(
            proc.returncode,
            0,
            f"check_frozen_files.py failed (rc={proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )
        self.assertIn("TOTAL problems: 0", proc.stdout)

    @e2e_test("T1-F2-03", tier=1, feature="F2")
    def test_f2_03_sources_readme_provenance_and_allowed_overlap_list(self):
        readme = self.require_file("sources/README.md")
        text = readme.read_text(encoding="utf-8")
        self.assertNotIn("../foundations/", text, "sources/README.md still links to deleted ../foundations/")
        for needle in (
            "implied-world-theory.md",
            "gap-theory-of-narrative.md",
            "anticipation-theory.md",
            "bond-theory.md",
            "affective-resonance-theory.md",
            "circumstance-and-agency-theory.md",
        ):
            self.assertIn(needle, text, f"sources/README.md missing owner theory {needle}")
        for author in ("Egri", "Truby", "McKee", "2603.16021", "Jaynes"):
            self.assertIn(author, text, f"sources/README.md missing provenance entry for {author}")

        overlap_script = self.require_file(".claude/skills/add-source/scripts/overlap_check.py")
        self.require_file(".claude/skills/add-source/scripts/overlap-allowed.txt")
        proc = run_python(overlap_script, ["--check-allowed-list", str(readme)], cwd=self.repo_root)
        assert_no_traceback(self, proc, "overlap_check.py --check-allowed-list")
        self.assertEqual(proc.returncode, 0, f"Allowed-list check failed:\n{proc.stdout}\n{proc.stderr}")
        self.assertIn("TOTAL problems: 0", proc.stdout)

    @e2e_test("T1-F2-04", tier=1, feature="F2")
    def test_f2_04_overlap_check_and_book_to_text_preserved_and_functional(self):
        book_script = self.require_file(".claude/skills/add-source/scripts/book_to_text.py")
        tree = ast.parse(book_script.read_text(encoding="utf-8"), filename=str(book_script))
        self.assertTrue(bool(ast.get_docstring(tree)), "book_to_text.py missing CLI docstring")
        fn_names = {node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
        self.assertTrue({"epub_to_lines", "kindle_to_lines", "main"}.issubset(fn_names))

        overlap_script = self.require_file(".claude/skills/add-source/scripts/overlap_check.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            source_book = tmp_path / "external_source.txt"
            target_dir = tmp_path / "craft_notes"
            target_dir.mkdir()
            source_book.write_text(
                "Dramatic conflict grows when two stubborn duties collide inside a single household under pressure. "
                "Consider the railway station opening of Once Upon a Time in the West when silence stretches.",
                encoding="utf-8",
            )
            (target_dir / "distilled.md").write_text(
                "Strong scene tension emerges whenever incompatible obligations clash under tight time limits. "
                "A famous example appears in Once Upon a Time in the West.",
                encoding="utf-8",
            )
            proc = run_python(overlap_script, [str(source_book), str(target_dir)], cwd=self.repo_root)
            assert_no_traceback(self, proc, "overlap_check.py clean scan")
            self.assertEqual(proc.returncode, 0, f"Expected 0 overlap problems:\n{proc.stdout}\n{proc.stderr}")
            self.assertIn("TOTAL problem spans >= 8 words: 0", proc.stdout)

    @e2e_test("T1-F2-05", tier=1, feature="F2")
    def test_f2_05_all_eleven_kept_cases_preserved_with_must_and_must_not(self):
        kept_dir = self.require_dir("kept-cases")
        errors = verify_kept_cases_dir(kept_dir, check_digests=True)
        self.assertEqual(errors, [], f"Kept-cases integrity errors: {errors}")
        link_errors = verify_markdown_links(self.repo_root, kept_dir / "README.md")
        self.assertEqual(link_errors, [], f"Broken links in kept-cases/README.md: {link_errors}")

    @e2e_test("T1-F2-06", tier=1, feature="F2")
    def test_f2_06_unseen_orchard_relocated_complete_pruned_and_spoiler_free(self):
        unseen_dir = self.require_dir("projects/unseen-orchard")
        errors = verify_unseen_orchard_tree(unseen_dir, stages_dir=self.repo_root / "stages")
        self.assertEqual(errors, [], f"Unseen Orchard migration/spoiler-free errors: {errors}")

    # =========================================================================
    # Feature F3 — Hardened Exact-Edit Prose Engine (apply_exact_edits.py)
    # =========================================================================

    @e2e_test("T1-F3-01", tier=1, feature="F3")
    def test_f3_01_apply_exact_edits_unique_and_all_modes_with_receipt(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "draft-v1.md"
            tgt = tmp_path / "draft-v2.md"
            orig = (
                "# Night Ferry\n\n## 1. Slipway\n\nThe old lantern flickered beside the wet bollard.\n\n"
                "## 2. Crossing\n\nGrey fog hid the bell buoy. Grey fog muffled the distant horn.\n"
            )
            src.write_text(orig, encoding="utf-8")
            order = {
                "source": "draft-v1.md",
                "target": "draft-v2.md",
                "edits": [
                    {
                        "id": "E1",
                        "find": "old lantern flickered",
                        "replace": "brass lantern steadied",
                        "match": "one",
                    },
                    {
                        "id": "E2",
                        "find": "Grey fog",
                        "replace": "Salt mist",
                        "match": "all",
                        "expected_count": 2,
                    },
                ],
            }
            order_path = tmp_path / "order.json"
            order_path.write_text(json.dumps(order, indent=2), encoding="utf-8")
            proc = run_python(script, ["--edits", str(order_path)], cwd=tmp_path)
            assert_no_traceback(self, proc, "apply_exact_edits.py --edits")
            self.assertEqual(proc.returncode, 0, f"Exact edit failed:\n{proc.stdout}\n{proc.stderr}")
            self.assertIn("STATUS: WRITTEN", proc.stdout)
            self.assertIn("zero-repeat=0 remaining", proc.stdout)
            self.assertIn("Story-text-only counts", proc.stdout)
            self.assertTrue(tgt.is_file())
            self.assertEqual(src.read_text(encoding="utf-8"), orig, "Source v1 draft must remain untouched")
            updated = tgt.read_text(encoding="utf-8")
            self.assertIn("brass lantern steadied", updated)
            self.assertEqual(updated.count("Salt mist"), 2)
            self.assertNotIn("Grey fog", updated)

    @e2e_test("T1-F3-02", tier=1, feature="F3")
    def test_f3_02_count_story_words_excludes_headings_markers_and_verify_footer(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            draft = Path(tmp) / "counted.md"
            draft.write_text(
                "# Harbour Bell\n\n"
                "*Brought forward from stage planning notes [from: 01 step 2]*\n\n"
                "## 1. Dawn Quay\n\n"
                "Cold rain swept across seven empty timber crates [from: 06 step 1].\n\n"
                "---\n\n"
                "Mara pulled her wool collar tight against fierce harbour gusts.\n\n"
                "One solitary trawler rounded black breakwater stones.\n\n"
                "## Verify\n\n"
                "- Against brief: thirty extra diagnostic verification words that must never enter prose word totals at all.\n",
                encoding="utf-8",
            )
            proc = run_python(script, ["--count", str(draft)], cwd=self.repo_root)
            assert_no_traceback(self, proc, "apply_exact_edits.py --count")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("25 words, 3 paragraphs", proc.stdout)

    @e2e_test("T1-F3-03", tier=1, feature="F3")
    def test_f3_03_count_with_section_prefix_and_verify_the_alibi_story_heading(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            draft = Path(tmp) / "sections.md"
            draft.write_text(
                "# Ticket Stub\n\n"
                "## 1. Arrival\n\nFour quiet travellers waited.\n\n"
                "## 2. Crossing\n\nSeven gulls circled above churning white wake.\n\n"
                "## Verify the Alibi\n\nShe inspected every stamped railway clock entry carefully.\n\n"
                "## Verify\n\n- Diagnostic footer ignored.\n",
                encoding="utf-8",
            )
            p_sec2 = run_python(script, ["--count", str(draft), "--section", "## 2."], cwd=self.repo_root)
            self.assertEqual(p_sec2.returncode, 0, p_sec2.stderr)
            self.assertIn("7 words, 1 paragraphs", p_sec2.stdout)

            p_alibi = run_python(
                script, ["--count", str(draft), "--section", "## Verify the Alibi"], cwd=self.repo_root
            )
            self.assertEqual(p_alibi.returncode, 0, p_alibi.stderr)
            self.assertIn("8 words, 1 paragraphs", p_alibi.stdout)

    @e2e_test("T1-F3-04", tier=1, feature="F3")
    def test_f3_04_sacred_lines_and_untouched_sections_pass_when_preserved(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            src = tmp_path / "draft-v1.md"
            src.write_text(
                "# Salt Quay\n\n"
                "## 1. Opening\n\nBrass scales hung still beneath salted rafters.\n\n"
                "## 2. Middle\n\nClerks argued loudly beside wet hemp sacks.\n\n"
                "## 3. Ending\n\nNo boat returned before winter ice closed the narrows.\n",
                encoding="utf-8",
            )
            order = {
                "source": "draft-v1.md",
                "target": "draft-v2.md",
                "edits": [
                    {
                        "id": "M1",
                        "find": "argued loudly beside",
                        "replace": "whispered near",
                        "match": "one",
                    }
                ],
                "checks": {
                    "sacred_lines": [
                        "Brass scales hung still beneath salted rafters.",
                        {"text": "winter ice closed", "match": "substring"},
                        {"file": "draft-v1.md", "position": "first_story_line"},
                        {"file": "draft-v1.md", "position": "last_story_line"},
                    ],
                    "untouched_sections": ["## 1. Opening"],
                    "forbidden_patterns": [{"pattern": "argued loudly", "regex": False, "scope": "story"}],
                },
            }
            order_path = tmp_path / "order.json"
            order_path.write_text(json.dumps(order), encoding="utf-8")
            proc = run_python(script, ["--edits", str(order_path)], cwd=tmp_path)
            assert_no_traceback(self, proc, "sacred_lines + untouched_sections")
            self.assertEqual(proc.returncode, 0, f"Expected checks to pass:\n{proc.stdout}\n{proc.stderr}")
            self.assertIn("Script checks (all passed):", proc.stdout)

    @e2e_test("T1-F3-05", tier=1, feature="F3")
    def test_f3_05_dry_run_validates_and_diffs_without_writing_target(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            (tmp_path / "draft-v1.md").write_text("## 1. Scene\n\nA wooden oar snapped.\n", encoding="utf-8")
            order_path = tmp_path / "order.json"
            order_path.write_text(
                json.dumps(
                    {
                        "source": "draft-v1.md",
                        "target": "draft-v2.md",
                        "edits": [{"id": "D1", "find": "wooden oar", "replace": "spruce sweep"}],
                    }
                ),
                encoding="utf-8",
            )
            proc = run_python(script, ["--edits", str(order_path), "--dry-run"], cwd=tmp_path)
            assert_no_traceback(self, proc, "apply_exact_edits.py --dry-run")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("STATUS: DRY RUN", proc.stdout)
            self.assertIn("Diff (source -> target):", proc.stdout)
            self.assertFalse((tmp_path / "draft-v2.md").exists(), "--dry-run must not write target file")

    @e2e_test("T1-F3-06", tier=1, feature="F3")
    def test_f3_06_expanded_unit_test_suite_passes_completely(self):
        unit_script = self.require_file("stages/09-revision/scripts/test_apply_exact_edits.py")
        proc = run_python(unit_script, ["-v"], cwd=self.repo_root)
        assert_no_traceback(self, proc, "test_apply_exact_edits.py -v")
        combined = (proc.stdout or "") + "\n" + (proc.stderr or "")
        self.assertEqual(proc.returncode, 0, f"test_apply_exact_edits.py failed:\n{combined}")
        m = re.search(r"Ran\s+(\d+)\s+tests?", combined)
        self.assertIsNotNone(m, f"Could not parse unit test count from output:\n{combined}")
        self.assertGreaterEqual(
            int(m.group(1)),
            14,
            f"Expected >= 14 unit tests (12 baseline + hardened selector/Verify tests), got {m.group(1)}",
        )

    # =========================================================================
    # Feature F4 — Cold-Resumable Project Workspace Templates (templates/)
    # =========================================================================

    @e2e_test("T1-F4-01", tier=1, feature="F4")
    def test_f4_01_all_six_canonical_templates_exist_and_under_budget(self):
        tmpl_dir = self.require_dir("templates")
        expected = ("STATE.md", "NOTES.md", "DECISIONS.md", "OPEN_QUESTIONS.md", "PROPOSALS.md", "SUMMARY.md")
        for fname in expected:
            fpath = self.require_file(tmpl_dir / fname)
            size = fpath.stat().st_size
            self.assertGreater(size, 50, f"templates/{fname} is unexpectedly tiny")
            self.assertLess(size, 30_000, f"templates/{fname} exceeds 30,000-byte template budget")
            text = fpath.read_text(encoding="utf-8")
            self.assertIsNone(re.search(r"\[from:\s*[^\]]+\]", text), f"Raw [from: ...] tag in templates/{fname}")

    @e2e_test("T1-F4-02", tier=1, feature="F4")
    def test_f4_02_state_template_contains_all_cold_resume_fields_and_sections(self):
        text = self.require_file("templates/STATE.md").read_text(encoding="utf-8")
        for field in (
            "Project",
            "Workflow Mode",
            "Run Mode",
            "Spoiler Free",
            "Chronology Known",
            "Current Stage",
            "Iteration Round",
            "Next Action",
        ):
            snake = field.lower().replace(" ", "_")
            self.assertTrue(
                bool(re.search(rf"(?i)(?:{re.escape(field)}|{re.escape(snake)})", text)),
                f"templates/STATE.md missing cold-resume field '{field}'",
            )
        for sec in ("Active Artifact Versions", "Stale Artifacts", "Readiness Checklist"):
            self.assertRegex(text, rf"(?im)^##+\s+.*{re.escape(sec)}", f"templates/STATE.md missing section '{sec}'")

    @e2e_test("T1-F4-03", tier=1, feature="F4")
    def test_f4_03_notes_template_contains_pinned_constraints_assumptions_research_axes_and_4_lens_ledger(self):
        text = self.require_file("templates/NOTES.md").read_text(encoding="utf-8")
        for heading_pat, label in (
            (r"Pinned\s+Request|Hard\s+Constraints|Pinned\s+Constraints", "Pinned Request & Hard Constraints"),
            (r"Working\s+Assumptions", "Working Assumptions"),
            (r"Domain\s*(?:&|and|/)\s*Subject\s+Research|Subject\s*(?:&|and|/)\s*Domain\s+Research", "Domain & Subject Research"),
            (r"Design[- ]Space\s+Axes", "Design-Space Axes"),
            (r"Iteration\s*(?:&|and|/)\s*Critique\s+Ledger|Critique\s+Ledger", "Iteration & Critique Ledger"),
        ):
            self.assertRegex(text, rf"(?im)^##+\s+.*(?:{heading_pat})", f"templates/NOTES.md missing '{label}'")

        for lens_pat, lens_name in (
            (r"goal\s+check", "Goal Check"),
            (r"(?:cold|first[- ]time)(?:[\s-]+first[- ]time)?\s+reader", "Cold Reader"),
            (r"craft.*counterfactual|counterfactual", "Craft & Counterfactual"),
            (r"plain[- ]language.*(?:why[- ]not|contrastive)", "Plain-Language & Contrastive-Why"),
        ):
            self.assertRegex(text, rf"(?i){lens_pat}", f"templates/NOTES.md missing clean-room lens '{lens_name}'")

    @e2e_test("T1-F4-04", tier=1, feature="F4")
    def test_f4_04_decisions_and_open_questions_templates_enforce_contrastive_and_unaided_structure(self):
        dec = self.require_file("templates/DECISIONS.md").read_text(encoding="utf-8")
        for pat, label in (
            (r"Question", "Question"),
            (r"Chosen\s+(?:Path|Option)", "Chosen Path/Option"),
            (r"Reader\s+Effect|On\s+the\s+Page", "Reader Effect"),
            (r"Alternatives\s+Rejected|Rejected\s+Alternatives", "Alternatives Rejected & Why Not"),
            (r"Trade[- ]Off\s+Accepted", "Trade-Off Accepted"),
        ):
            self.assertRegex(dec, rf"(?i){pat}", f"templates/DECISIONS.md missing '{label}'")

        oq = self.require_file("templates/OPEN_QUESTIONS.md").read_text(encoding="utf-8")
        self.assertRegex(oq, r"(?im)^##+\s+.*(?:Handled\s+Unaided|Reversible\s+Assumptions)")
        self.assertRegex(oq, r"(?im)^##+\s+.*(?:Optional\s+Human\s+Preferences|Next\s+Iteration)")

    @e2e_test("T1-F4-05", tier=1, feature="F4")
    def test_f4_05_proposals_and_summary_templates_enforce_pugh_3_proposals_and_why_not_sections(self):
        prop = self.require_file("templates/PROPOSALS.md").read_text(encoding="utf-8")
        self.assertRegex(prop, r"(?im)^##+\s+.*(?:putting the pieces together|overview)")
        self.assertRegex(prop, r"(?im)^##+\s+.*(?:side-by-side|comparison)")
        self.assertIn("|", prop, "templates/PROPOSALS.md must include a side-by-side markdown comparison table")
        for n in (1, 2, 3):
            self.assertRegex(prop, rf"(?im)^##\s+Proposal\s+{n}(?:\s*:|\b)")
        self.assertRegex(prop, r"(?im)^##+\s+.*recommend.*why\s+not")
        self.assertRegex(prop, r"(?im)^##+\s+.*(?:assumed|assumptions).*knobs")

        summary = self.require_file("templates/SUMMARY.md").read_text(encoding="utf-8")
        self.assertRegex(summary, r"(?m)^#\s+")

    @e2e_test("T1-F4-06", tier=1, feature="F4")
    def test_f4_06_init_populates_templates_with_concrete_project_metadata(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        prompt = "A lighthouse keeper hears her own voice on the marine radio."
        with tempfile.TemporaryDirectory() as tmp:
            proc = run_python(
                workflow_tool,
                [
                    "init",
                    "harbor-lantern",
                    "--mode",
                    "new-story",
                    "--request",
                    prompt,
                    "--run-mode",
                    "unaided",
                    "--max-rounds",
                    "3",
                    "--projects-dir",
                    tmp,
                ],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, proc, "workflow_tool.py init harbor-lantern")
            self.assertEqual(proc.returncode, 0, f"init failed:\n{proc.stdout}\n{proc.stderr}")
            proj = Path(tmp) / "harbor-lantern"
            req_path = self.require_file(proj / "request.md")
            state_path = self.require_file(proj / "STATE.md")
            self.assertIn(prompt, req_path.read_text(encoding="utf-8"))
            state_txt = state_path.read_text(encoding="utf-8")
            for expected in ("harbor-lantern", "new-story", "unaided", "3"):
                self.assertIn(expected, state_txt, f"Initialized STATE.md missing '{expected}'")
            for unrendered in ("{{slug}}", "<slug>", "{{mode}}", "<workflow_mode>"):
                self.assertNotIn(unrendered, state_txt, f"Unrendered placeholder '{unrendered}' in STATE.md")

    # =========================================================================
    # Feature F5 — Deterministic Workflow CLI & Validator (workflow_tool.py)
    # =========================================================================

    @e2e_test("T1-F5-01", tier=1, feature="F5")
    def test_f5_01_init_creates_complete_workspace_layout_and_supports_force(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            req_file = tmp_path / "seed.txt"
            req_file.write_text("Revise this two-scene ferry crossing draft.", encoding="utf-8")
            projects_dir = tmp_path / "projects"

            proc = run_python(
                workflow_tool,
                [
                    "init",
                    "ferry-draft",
                    "--mode",
                    "revise-draft",
                    "--request-file",
                    str(req_file),
                    "--projects-dir",
                    str(projects_dir),
                ],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, proc, "init --request-file")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            proj = projects_dir / "ferry-draft"
            for md_name in (
                "request.md",
                "STATE.md",
                "NOTES.md",
                "DECISIONS.md",
                "OPEN_QUESTIONS.md",
                "PROPOSALS.md",
                "SUMMARY.md",
            ):
                self.assertTrue((proj / md_name).is_file(), f"init did not create {md_name}")
            for sub in ("artifacts", "critiques", "revisions", "deliverables"):
                self.assertTrue((proj / sub).is_dir(), f"init did not create subdirectory {sub}/")

            force_proc = run_python(
                workflow_tool,
                [
                    "init",
                    "ferry-draft",
                    "--mode",
                    "revise-draft",
                    "--request",
                    "Updated ferry brief.",
                    "--projects-dir",
                    str(projects_dir),
                    "--force",
                ],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, force_proc, "init --force")
            self.assertEqual(force_proc.returncode, 0, f"init --force failed:\n{force_proc.stderr}")

    @e2e_test("T1-F5-02", tier=1, feature="F5")
    def test_f5_02_status_and_status_json_on_valid_cold_resumable_workspace(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="cold-check", mode="new-story")
            proc = run_python(
                workflow_tool,
                ["status", "cold-check", "--projects-dir", tmp, "--json"],
                cwd=self.repo_root,
            )
            payload = parse_json_stdout(
                self,
                proc,
                required_keys=("ok", "slug", "mode", "stage", "round", "max_rounds", "errors", "warnings"),
                context="status --json",
            )
            self.assertEqual(proc.returncode, 0, f"status --json exited non-zero: {payload}")
            self.assertTrue(payload["ok"], f"status --json reported not ok: {payload}")
            self.assertEqual(payload["slug"], "cold-check")
            self.assertEqual(payload["mode"], "new-story")
            self.assertEqual(payload["round"], 2)
            self.assertEqual(payload["max_rounds"], 3)
            self.assertEqual(payload["errors"], [])

    @e2e_test("T1-F5-03", tier=1, feature="F5")
    def test_f5_03_clean_view_strips_provenance_markers_comments_and_verify_footer(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            raw_file = tmp_path / "working-draft.md"
            out_file = tmp_path / "reader-clean.md"
            raw_file.write_text(
                "# Clockmaker's Ledger\n\n"
                "<!-- internal workshop scratch note -->\n"
                "## 1. Shopfront\n\n"
                "Snow settled along the leaded pane [from: 04 step 2; gap-theory].\n\n"
                "## Verify the Alibi\n\n"
                "She checked the ticket twice against the brass regulator.\n\n"
                "## Verify\n\n"
                "- Against brief: agrees.\n"
                "- Lens notes: all clear.\n",
                encoding="utf-8",
            )
            proc_stdout = run_python(workflow_tool, ["clean-view", str(raw_file)], cwd=self.repo_root)
            assert_no_traceback(self, proc_stdout, "clean-view stdout")
            self.assertEqual(proc_stdout.returncode, 0, proc_stdout.stderr)

            proc_file = run_python(
                workflow_tool, ["clean-view", str(raw_file), "--output", str(out_file)], cwd=self.repo_root
            )
            assert_no_traceback(self, proc_file, "clean-view --output")
            self.assertEqual(proc_file.returncode, 0, proc_file.stderr)
            self.assertTrue(out_file.is_file())

            for cleaned in (proc_stdout.stdout, out_file.read_text(encoding="utf-8")):
                self.assertNotIn("[from:", cleaned)
                self.assertNotIn("<!--", cleaned)
                self.assertNotIn("Against brief: agrees", cleaned)
                self.assertIn("## Verify the Alibi", cleaned)
                self.assertIn("She checked the ticket twice against the brass regulator.", cleaned)

    @e2e_test("T1-F5-04", tier=1, feature="F5")
    def test_f5_04_check_jargon_passes_clean_plain_english_prose_with_json(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            clean_md = Path(tmp) / "proposal.md"
            clean_md.write_text(
                "# Proposal Comparison\n\n"
                "Showing the leaking sluice gate on page one puts the reader ahead of Mara, turning her routine "
                "inspection into steady worry while preserving a fair choice between physical urgency and quiet "
                "family history.\n",
                encoding="utf-8",
            )
            proc = run_python(workflow_tool, ["check-jargon", str(clean_md), "--json"], cwd=self.repo_root)
            payload = parse_json_stdout(self, proc, required_keys=("ok", "violations"), context="check-jargon --json")
            self.assertEqual(proc.returncode, 0, f"Clean plain English flagged as jargon: {payload}")
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["violations"], [])

    @e2e_test("T1-F5-05", tier=1, feature="F5")
    def test_f5_05_validate_deliverable_and_alias_validate_project_pass_compliant_run(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            init_and_populate_workspace(self, self.repo_root, Path(tmp), slug="harbor-run", mode="new-story")
            for subcmd in ("validate-deliverable", "validate-project"):
                proc = run_python(
                    workflow_tool,
                    [subcmd, "harbor-run", "--projects-dir", tmp, "--json"],
                    cwd=self.repo_root,
                )
                payload = parse_json_stdout(
                    self, proc, required_keys=("ok", "checks", "errors"), context=f"{subcmd} --json"
                )
                self.assertEqual(proc.returncode, 0, f"{subcmd} failed on compliant workspace: {payload}")
                self.assertTrue(payload["ok"])
                self.assertEqual(payload["errors"], [])

    @e2e_test("T1-F5-06", tier=1, feature="F5")
    def test_f5_06_diff_edits_check_repo_and_unit_test_suite_pass(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        unit_suite = self.require_file("scripts/test_workflow_tool.py")

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            projects_dir = tmp_path / "projects"
            projects_dir.mkdir()
            owner_edits = tmp_path / "owner-edits.md"
            owner_edits.write_text(
                "# Owner Edits\n\n| Date | Project | Stage | File | Kind | Marker | Status |\n| --- | --- | --- | --- | --- | --- | --- |\n",
                encoding="utf-8",
            )
            init_and_populate_workspace(self, self.repo_root, projects_dir, slug="no-edit-slug", mode="new-story")
            no_diff = run_python(
                workflow_tool,
                ["diff-edits", "no-edit-slug", "--projects-dir", str(projects_dir), "--owner-edits", str(owner_edits)],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, no_diff, "diff-edits unchanged")
            self.assertEqual(no_diff.returncode, 0, no_diff.stderr)
            self.assertIn("no post-handover edits detected", no_diff.stdout.lower())

        edit_proc, edited_table = stage_post_handover_edit_and_diff(self, self.repo_root, slug="edited-slug")
        assert_no_traceback(self, edit_proc, "diff-edits modified deliverable")
        self.assertEqual(edit_proc.returncode, 0, edit_proc.stderr)
        self.assertIn(
            "edited-slug",
            (edit_proc.stdout or "") + "\n" + edited_table,
            "diff-edits did not detect modified deliverable or record project slug",
        )

        repo_proc = run_python(
            workflow_tool, ["check-repo", "--root", str(self.repo_root), "--json"], cwd=self.repo_root
        )
        repo_payload = parse_json_stdout(
            self, repo_proc, required_keys=("ok", "checks", "errors"), context="check-repo --json on repo_root"
        )
        wave1_check_keys = (
            "frozen_theories",
            "file_size_ceiling",
            "no_ebook_binaries",
            "no_legacy_clutter",
            "no_stage_outputs",
            "markdown_links",
        )
        checks_map = repo_payload.get("checks") or {}
        for ck in wave1_check_keys:
            self.assertIs(
                checks_map.get(ck),
                True,
                f"check-repo Wave-1 invariant '{ck}' failed on repo_root: {repo_payload}",
            )
        if (self.repo_root / "WORKFLOW.md").is_file():
            self.assertEqual(repo_proc.returncode, 0, f"check-repo failed on Wave-2 repo: {repo_payload}")
            self.assertTrue(repo_payload["ok"])

        with tempfile.TemporaryDirectory() as tmp_clean:
            clean_repo = copy_repo_for_mutation(self.repo_root, Path(tmp_clean) / "clean_repo", include_projects=True)
            normalize_pre_m3_entrypoints_in_temp_repo(clean_repo)
            clean_proc = run_python(
                workflow_tool, ["check-repo", "--root", str(clean_repo), "--json"], cwd=self.repo_root
            )
            clean_payload = parse_json_stdout(
                self, clean_proc, required_keys=("ok", "checks", "errors"), context="check-repo --json positive run"
            )
            self.assertEqual(clean_proc.returncode, 0, f"check-repo positive run failed: {clean_payload}")
            self.assertTrue(clean_payload["ok"])
            self.assertEqual(clean_payload["errors"], [])

        unit_proc = run_python(unit_suite, ["-v"], cwd=self.repo_root)
        assert_no_traceback(self, unit_proc, "scripts/test_workflow_tool.py -v")
        self.assertEqual(
            unit_proc.returncode, 0, f"test_workflow_tool.py failed:\n{unit_proc.stdout}\n{unit_proc.stderr}"
        )

    # =========================================================================
    # Feature F6 — Research-Strengthened Workflow Foundations Guide (6 Tests)
    # =========================================================================

    @e2e_test("T1-F6-01", tier=1, feature="F6")
    def test_f6_01_research_foundations_exists_substantive_and_modular(self):
        doc = self.require_file("docs/research-foundations.md")
        size = doc.stat().st_size
        self.assertGreaterEqual(size, 4_000, f"docs/research-foundations.md too brief ({size} B < 4,000 B)")
        self.assertLess(size, 100_000, f"docs/research-foundations.md exceeds 100,000 B ({size} B)")
        text = doc.read_text(encoding="utf-8")
        h2_headings = re.findall(r"(?m)^##\s+.+$", text)
        self.assertGreaterEqual(len(h2_headings), 6, "Expected modular ## section hierarchy covering research pillars")
        self.assertIsNone(re.search(r"\[from:\s*[^\]]+\]", text), "Raw [from: ...] trace tag in research-foundations.md")

    @e2e_test("T1-F6-02", tier=1, feature="F6")
    def test_f6_02_covers_pillars_r1_icm_and_r2_orthogonal_axis_diversity(self):
        text = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        pillars = verify_research_pillars(text)
        self.assertTrue(pillars["R1_single_agent_icm"], "Missing Pillar R1 (Single-Agent ICM / 2603.16021)")
        self.assertTrue(
            pillars["R2_orthogonal_design_space"],
            "Missing Pillar R2 (Orthogonal Axis Conditioning / Parallel Prototyping / 2606.10302)",
        )

    @e2e_test("T1-F6-03", tier=1, feature="F6")
    def test_f6_03_covers_pillars_r3_clean_room_critique_and_r4_pinned_notes(self):
        text = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        pillars = verify_research_pillars(text)
        self.assertTrue(
            pillars["R3_clean_room_critique"],
            "Missing Pillar R3 (Clean-Room Multi-Lens Self-Critique overcoming self-bias)",
        )
        self.assertTrue(
            pillars["R4_pinned_external_notes"],
            "Missing Pillar R4 (Pinned External Note-Taking / Cold-Resumable State / Re3)",
        )

    @e2e_test("T1-F6-04", tier=1, feature="F6")
    def test_f6_04_covers_pillars_r5_pugh_y_statements_and_r6_iso_plain_language_causal_bridging(self):
        text = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        pillars = verify_research_pillars(text)
        self.assertTrue(
            pillars["R5_pugh_and_contrastive_y"],
            "Missing Pillar R5 (Pugh Controlled Convergence + Contrastive Y-Statements / ADRs)",
        )
        self.assertTrue(
            pillars["R6_iso_plain_language_causal"],
            "Missing Pillar R6 (ISO 24495-1 Plain Language + Kintsch/McNamara Causal Bridging)",
        )

    @e2e_test("T1-F6-05", tier=1, feature="F6")
    def test_f6_05_every_pillar_explains_why_choice_beats_common_alternatives(self):
        text = self.require_file("docs/research-foundations.md").read_text(encoding="utf-8")
        pillars = verify_research_pillars(text)
        missing = [k for k, ok in pillars.items() if not ok]
        self.assertEqual(missing, [], f"Incomplete research pillar coverage: {missing}")
        self.assertTrue(
            has_comparative_rationale(text),
            "docs/research-foundations.md lacks explicit comparative why-this-beats-alternatives rationale tied to workflow files",
        )

    @e2e_test("T1-F6-06", tier=1, feature="F6")
    def test_f6_06_all_internal_links_in_research_foundations_resolve(self):
        doc = self.require_file("docs/research-foundations.md")
        errors = verify_markdown_links(self.repo_root, doc)
        self.assertEqual(errors, [], f"Broken internal links/anchors in docs/research-foundations.md: {errors}")

    # =========================================================================
    # Feature F7 — Single Entrypoints & Unaided Autonomous Modes (6 Tests)
    # =========================================================================

    @e2e_test("T1-F7-01", tier=1, feature="F7")
    def test_f7_01_claude_md_compact_icm_token_budget_and_entrypoint_pointers(self):
        claude_md = self.require_file("CLAUDE.md")
        raw_bytes = claude_md.read_bytes()
        text = raw_bytes.decode("utf-8")
        words = text.split()
        self.assertLessEqual(len(words), 1000, f"CLAUDE.md exceeds <=1,000-token word budget ({len(words)} words)")
        self.assertLessEqual(len(raw_bytes), 6500, f"CLAUDE.md exceeds compact byte budget ({len(raw_bytes)} B)")
        self.assertRegex(text, r"(?i)single[- ]agent", "CLAUDE.md must establish a single-agent charter")
        self.assertIn("WORKFLOW.md", text, "CLAUDE.md must point directly to WORKFLOW.md")
        self.assertIn("CONTEXT.md", text, "CLAUDE.md must point directly to CONTEXT.md")

    @e2e_test("T1-F7-02", tier=1, feature="F7")
    def test_f7_02_workflow_md_covers_all_four_modes_and_state_machine(self):
        wf = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        for mode in ("new-story", "revise-draft", "craft-diagnosis", "compare-drafts"):
            self.assertIn(mode, wf, f"WORKFLOW.md missing operating mode '{mode}'")
        self.assertIn("workflow_tool.py", wf, "WORKFLOW.md must wire deterministic scripts/workflow_tool.py commands")
        self.assertIn("projects/", wf, "WORKFLOW.md must isolate runs under projects/<slug>/")
        for lens in (
            r"goal\s+check",
            r"(?:cold|first[- ]time)(?:[\s-]+first[- ]time)?\s+reader",
            r"counterfactual",
            r"plain[- ]language",
        ):
            self.assertRegex(wf, rf"(?i){lens}", f"WORKFLOW.md missing clean-room lens matching '{lens}'")
        self.assertRegex(wf, r"(?i)stopping\s+rule|convergence", "WORKFLOW.md missing convergence cap / stopping rule")

    @e2e_test("T1-F7-03", tier=1, feature="F7")
    def test_f7_03_two_tier_ambiguity_recovery_rule_and_opt_in_modes_documented(self):
        wf = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        writer_cfg = self.require_file("_config/writer.md").read_text(encoding="utf-8")
        combined = wf + "\n" + writer_cfg
        self.assertRegex(combined, r"(?i)reversible.*assumption|working\s+assumption")
        self.assertRegex(combined, r"(?i)creative\s+fork|major.*fork|orthogonal\s+proposal|multiple\s+proposals")
        self.assertRegex(combined, r"(?i)interactive")
        self.assertRegex(combined, r"(?i)spoiler[- ]free")

    @e2e_test("T1-F7-04", tier=1, feature="F7")
    def test_f7_04_context_md_fast_request_router_maps_all_four_modes_to_stages_and_skills(self):
        ctx = self.require_file("CONTEXT.md").read_text(encoding="utf-8")
        for mode in ("new-story", "revise-draft", "craft-diagnosis", "compare-drafts"):
            self.assertIn(mode, ctx, f"CONTEXT.md router missing mode '{mode}'")
        self.assertIn("stages/", ctx)
        self.assertIn(".claude/skills/", ctx)
        self.assertNotIn("story-critique", ctx, "CONTEXT.md still cites nonexistent external story-critique")
        self.assertNotRegex(ctx, r"stages/\d{2}-[^/\s]+/output/", "CONTEXT.md still points to legacy stages/*/output/")

    @e2e_test("T1-F7-05", tier=1, feature="F7")
    def test_f7_05_config_writer_md_and_questionnaire_have_resolved_non_blocking_defaults(self):
        writer = self.require_file("_config/writer.md").read_text(encoding="utf-8")
        quest = self.require_file("_config/questionnaire.md").read_text(encoding="utf-8")
        self.assertNotIn("*to confirm*", writer, "_config/writer.md still contains unresolved *to confirm* stopgaps")
        self.assertNotRegex(writer, r"(?i)\bnot\s+yet\s+given\b", "_config/writer.md still contains 'Not yet given'")
        self.assertRegex(writer, r"(?i)unaided|autonomous", "_config/writer.md must default to unaided execution")
        self.assertGreater(len(quest.strip()), 80, "_config/questionnaire.md must remain a substantive companion doc")

    @e2e_test("T1-F7-06", tier=1, feature="F7")
    def test_f7_06_readme_md_is_inviting_accurate_and_passes_check_jargon(self):
        readme = self.require_file("README.md")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        text = readme.read_text(encoding="utf-8")
        self.assertIn("projects/", text, "README.md should explain projects/ workspace layout")
        self.assertRegex(text, r"(?i)proposal", "README.md should explain plain-language proposals")

        proc = run_python(workflow_tool, ["check-jargon", str(readme), "--json"], cwd=self.repo_root)
        payload = parse_json_stdout(self, proc, required_keys=("ok", "violations"), context="check-jargon README.md")
        self.assertEqual(proc.returncode, 0, f"README.md failed check-jargon: {payload}")
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["violations"], [])

    # =========================================================================
    # Feature F8 — Self-Contained Iterative Stage Playbooks (stages/01-09)
    # =========================================================================

    @e2e_test("T1-F8-01", tier=1, feature="F8")
    def test_f8_01_all_nine_stage_contracts_have_icm_inputs_process_outputs_verify(self):
        for stage_name in EXPECTED_STAGES:
            ctx_path = self.require_file(f"stages/{stage_name}/CONTEXT.md")
            text = ctx_path.read_text(encoding="utf-8")
            self.assertNotRegex(
                text,
                r"stages/\d{2}-[^/\s]+/output/",
                f"stages/{stage_name}/CONTEXT.md still points to retired stages/*/output/",
            )
            for section in ("Inputs", "Process", "Outputs", "Verify"):
                self.assertRegex(
                    text,
                    rf"(?im)^##+\s+.*{section}",
                    f"stages/{stage_name}/CONTEXT.md missing ICM section '{section}'",
                )
            ref_dir = self.require_dir(f"stages/{stage_name}/references")
            refs = list(ref_dir.glob("*.md"))
            self.assertGreaterEqual(len(refs), 1, f"stages/{stage_name}/references/ has no worksheet .md files")

    @e2e_test("T1-F8-02", tier=1, feature="F8")
    def test_f8_02_subject_and_domain_research_step_integrated_into_playbooks(self):
        wf = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        how = self.require_file("stages/how-stages-work.md").read_text(encoding="utf-8")
        s01 = self.require_file("stages/01-brief-and-premise/CONTEXT.md").read_text(encoding="utf-8")
        s03 = self.require_file("stages/03-world-and-symbols/CONTEXT.md").read_text(encoding="utf-8")

        self.assertRegex(wf, r"(?i)(?:subject|domain)\s+(?:and|&)?\s*(?:domain|subject)?\s*research")
        self.assertRegex(how + "\n" + s01 + "\n" + s03, r"(?i)(?:subject|domain).*research")
        self.assertIn("NOTES.md", wf + "\n" + s01 + "\n" + s03)

    @e2e_test("T1-F8-03", tier=1, feature="F8")
    def test_f8_03_stage_08_defines_four_sequential_clean_room_lenses_via_clean_view(self):
        s08_ctx = self.require_file("stages/08-critique/CONTEXT.md").read_text(encoding="utf-8")
        s08_ref = self.require_file("stages/08-critique/references/critique-rounds.md").read_text(encoding="utf-8")
        combined = s08_ctx + "\n" + s08_ref
        self.assertIn("clean-view", combined, "Stage 08 must strip provenance markers via workflow_tool.py clean-view")
        for lens_pat, label in (
            (r"goal\s+check", "Goal Check"),
            (r"(?:cold|first[- ]time)(?:[\s-]+first[- ]time)?\s+reader", "Cold Reader"),
            (r"craft.*counterfactual|counterfactual", "Craft & Counterfactual"),
            (r"plain[- ]language.*(?:why[- ]not|contrastive)", "Plain-Language & Contrastive-Why"),
        ):
            self.assertRegex(combined, rf"(?i){lens_pat}", f"Stage 08 missing clean-room lens '{label}'")

    @e2e_test("T1-F8-04", tier=1, feature="F8")
    def test_f8_04_stage_09_wires_apply_exact_edits_convergence_cap_and_final_round_stopping_rule(self):
        s09_ctx = self.require_file("stages/09-revision/CONTEXT.md").read_text(encoding="utf-8")
        s09_ref = self.require_file("stages/09-revision/references/revision-log.md").read_text(encoding="utf-8")
        how = self.require_file("stages/how-stages-work.md").read_text(encoding="utf-8")
        combined = s09_ctx + "\n" + s09_ref + "\n" + how
        self.assertIn("apply_exact_edits.py", combined)
        self.assertRegex(combined, r"(?i)sacred[ _-]lines|voice")
        self.assertRegex(combined, r"(?i)2\s*(?:[–-]|to|-to-)\s*3[\s-]+rounds?|max[_ -]rounds|three\s+rounds")
        self.assertRegex(combined, r"(?i)final[- ]round\s+stopping\s+rule|stopping\s+rule")

    @e2e_test("T1-F8-05", tier=1, feature="F8")
    def test_f8_05_sound_scene_protection_case_10_and_order_neutral_comparison_case_11_encoded(self):
        corpus_paths = [
            self.require_file("WORKFLOW.md"),
            self.require_file("stages/08-critique/CONTEXT.md"),
            self.require_file("stages/08-critique/references/critique-rounds.md"),
            self.require_file(".claude/skills/dialogue/SKILL.md"),
            self.require_file(".claude/skills/plot/SKILL.md"),
        ]
        corpus = "\n".join(p.read_text(encoding="utf-8") for p in corpus_paths)
        # Case 10: Sound-scene protection & anti-stock-note rule (rejecting inverted H44 antipatterns)
        self.assertRegex(
            corpus,
            r"(?i)(?:nothing\s+(?:important\s+)?wrong|no\s+important\s+fault|sound[- ]scene)",
            "Missing Case 10 sound-scene protection rule",
        )
        self.assertRegex(
            corpus,
            r"(?i)show,\s*don['\u2019]t\s+tell|raise\s+the\s+stakes|stock\s+note",
            "Missing Case 10 ban on ungrounded stock notes",
        )
        self.assertNotRegex(
            corpus,
            r"(?i)never\s+claim\s+a\s+sound[- ]scene\s+has\s+nothing\s+(?:important\s+)?wrong|always\s+issue\s+stock\s+notes",
            "Inverted Case 10 H44 stock-note antipattern present in workflow/critique guidance",
        )
        # Case 11: Order-neutral two-draft comparison
        self.assertRegex(
            corpus,
            r"(?i)chronology|which\s+(?:version|draft)\s+came\s+first|order[- ]neutral",
            "Missing Case 11 order-neutral two-draft comparison rule",
        )

    @e2e_test("T1-F8-06", tier=1, feature="F8")
    def test_f8_06_owner_edits_feedback_table_preserved_and_linked(self):
        owner_edits = self.require_file("stages/owner-edits.md").read_text(encoding="utf-8")
        how = self.require_file("stages/how-stages-work.md").read_text(encoding="utf-8")
        self.assertRegex(owner_edits, r"\|\s*Date\s*\|\s*Project\s*\|\s*Stage\s*\|\s*File\s*\|")
        self.assertTrue("owner-edits.md" in how or "diff-edits" in how)

    # =========================================================================
    # Feature F9 — Plain-Language Guide & Multi-Proposal Engine (6 Tests)
    # =========================================================================

    @e2e_test("T1-F9-01", tier=1, feature="F9")
    def test_f9_01_plain_language_guide_maps_40_plus_terms_into_everyday_causal_english(self):
        guide = self.require_file("stages/plain-language-guide.md").read_text(encoding="utf-8")
        mapped_count = count_plain_language_glossary_terms(guide)
        self.assertGreaterEqual(
            mapped_count,
            40,
            f"stages/plain-language-guide.md must translate >= 40 distinct internal terms, found {mapped_count}",
        )

    @e2e_test("T1-F9-02", tier=1, feature="F9")
    def test_f9_02_plain_language_guide_documents_iso_24495_3_step_causal_bridge_pugh_and_y_statements(self):
        guide = self.require_file("stages/plain-language-guide.md").read_text(encoding="utf-8")
        self.assertRegex(guide, r"(?i)24495")
        self.assertRegex(guide, r"(?i)on\s+the\s+page")
        self.assertRegex(guide, r"(?i)reader['\u2019]?s\s+mind|reader\s+experienc|what\s+the\s+reader")
        self.assertRegex(guide, r"(?i)payoff|downstream")
        self.assertRegex(guide, r"(?i)orthogonal|design[- ]space")
        self.assertRegex(guide, r"(?i)pugh|side[- ]by[- ]side")
        self.assertRegex(guide, r"(?i)why\s+not|trade[- ]off|give\s+up")

    @e2e_test("T1-F9-03", tier=1, feature="F9")
    def test_f9_03_multi_proposal_engine_wired_across_all_modes_including_draft_in(self):
        wf = self.require_file("WORKFLOW.md").read_text(encoding="utf-8")
        s01_ctx = self.require_file("stages/01-brief-and-premise/CONTEXT.md").read_text(encoding="utf-8")
        s01_wks = self.require_file("stages/01-brief-and-premise/references/premise-worksheet.md").read_text(
            encoding="utf-8"
        )
        combined = s01_ctx + "\n" + s01_wks
        self.assertNotRegex(
            combined,
            r"(?i)if\s+the\s+run\s+is\s+in\s+draft-in\s+mode,\s*skip\s+rivals",
            "Legacy 'skip rivals in draft-in mode' exclusion was not retired",
        )
        self.assertRegex(wf, r"(?i)(?:three|3|\u2265\s*3|>= ?3).*proposal")

    @e2e_test("T1-F9-04", tier=1, feature="F9")
    def test_f9_04_craft_skills_reply_sections_dejargoned_and_dead_story_critique_removed(self):
        craft_skills = ("character", "dialogue", "emotion-and-circumstance", "genre", "plot", "screenplay", "story-world")
        for skill in craft_skills:
            skill_dir = self.require_dir(f".claude/skills/{skill}")
            for md_file in sorted(skill_dir.rglob("*.md")):
                txt = md_file.read_text(encoding="utf-8")
                self.assertNotIn(
                    "story-critique",
                    txt,
                    f"{md_file.relative_to(self.repo_root)} still references nonexistent story-critique skill",
                )
            skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
            self.assertRegex(
                skill_md,
                r"(?i)\b(?:plain|everyday|jargon|trade[- ]offs?|gives?\s+up)\b",
                f".claude/skills/{skill}/SKILL.md missing plain-language / trade-off reply guidance",
            )
            self.assertNotRegex(
                skill_md,
                r"(?i)marked\s+fitted,\s*built(?:,)?\s*or\s+asserted|provenance:\s*(?:fitted|built|asserted)",
                f".claude/skills/{skill}/SKILL.md still instructs emitting formal provenance verdict codes",
            )

        genres_dir = self.require_dir(".claude/skills/genre/references/genres")
        for profile in EXPECTED_GENRE_PROFILES:
            self.assertTrue((genres_dir / profile).is_file(), f"Missing genre profile {profile}")

    @e2e_test("T1-F9-05", tier=1, feature="F9")
    def test_f9_05_hard_to_vary_skill_self_contained_plain_english_probes_without_foundations_dependency(self):
        htv_dir = self.require_dir(".claude/skills/hard-to-vary")
        skill_md = self.require_file(htv_dir / "SKILL.md").read_text(encoding="utf-8")
        for probe in ("Remove", "Swap", "Flip", "Two Routes"):
            self.assertRegex(skill_md, rf"(?i){re.escape(probe)}", f"hard-to-vary/SKILL.md missing '{probe}' probe")
        for md_file in sorted(htv_dir.rglob("*.md")):
            txt = md_file.read_text(encoding="utf-8")
            rel = md_file.relative_to(self.repo_root)
            self.assertNotIn(
                "foundations/claude-fable-semantics.md",
                txt,
                f"{rel} still links to deleted foundations/claude-fable-semantics.md",
            )
            self.assertNotRegex(
                txt,
                r"(?i)\bClaude\s+Fable\s+Semantics\b",
                f"{rel} still cites retired formal-semantics label 'Claude Fable Semantics'",
            )
            self.assertNotRegex(
                txt,
                r"(?i)status:\s*not\s+assessed|provenance:\s*(?:fitted|built|asserted)",
                f"{rel} still instructs emitting raw formal verdict/provenance codes",
            )

    @e2e_test("T1-F9-06", tier=1, feature="F9")
    def test_f9_06_check_maps_passes_with_zero_problems_across_all_skills(self):
        script = self.require_file(".claude/skills/add-source/scripts/check_maps.py")
        proc = run_python(script, [str(self.repo_root)], cwd=self.repo_root)
        assert_no_traceback(self, proc, "check_maps.py")
        self.assertEqual(
            proc.returncode,
            0,
            f"check_maps.py failed (rc={proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
        )
        self.assertIn("TOTAL problems: 0", proc.stdout)

    # =========================================================================
    # Feature F10 — Worked End-to-End Unaided Reference Runs (projects/)
    # =========================================================================

    @e2e_test("T1-F10-01", tier=1, feature="F10")
    def test_f10_01_projects_readme_documents_portfolio_and_workspace_conventions(self):
        readme = self.require_file("projects/README.md")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        text = readme.read_text(encoding="utf-8")
        for slug in ("example-new-story", "example-draft-revision", "unseen-orchard"):
            self.assertIn(slug, text, f"projects/README.md missing '{slug}'")
        self.assertRegex(text, r"(?i)spoiler[- ]free|surprise|unread")
        self.assertIn("workflow_tool.py", text)

        proc = run_python(workflow_tool, ["check-jargon", str(readme), "--json"], cwd=self.repo_root)
        payload = parse_json_stdout(
            self, proc, required_keys=("ok", "violations"), context="check-jargon projects/README.md"
        )
        self.assertEqual(proc.returncode, 0, f"projects/README.md failed check-jargon: {payload}")
        self.assertTrue(payload["ok"])

    @e2e_test("T1-F10-02", tier=1, feature="F10")
    def test_f10_02_example_new_story_passes_status_and_validate_deliverable(self):
        self.require_dir("projects/example-new-story")
        workflow_tool = self.require_file("scripts/workflow_tool.py")

        st_proc = run_python(workflow_tool, ["status", "example-new-story", "--json"], cwd=self.repo_root)
        st_json = parse_json_stdout(
            self, st_proc, required_keys=("ok", "mode", "round", "errors"), context="status example-new-story"
        )
        self.assertEqual(st_proc.returncode, 0, f"example-new-story status failed: {st_json}")
        self.assertTrue(st_json["ok"])
        self.assertEqual(st_json["mode"], "new-story")
        self.assertGreaterEqual(st_json["round"], 2)

        val_proc = run_python(
            workflow_tool, ["validate-deliverable", "example-new-story", "--json"], cwd=self.repo_root
        )
        val_json = parse_json_stdout(
            self, val_proc, required_keys=("ok", "checks", "errors"), context="validate-deliverable example-new-story"
        )
        self.assertEqual(val_proc.returncode, 0, f"example-new-story validate-deliverable failed: {val_json}")
        self.assertTrue(val_json["ok"])
        self.assertEqual(val_json["errors"], [])

    @e2e_test("T1-F10-03", tier=1, feature="F10")
    def test_f10_03_example_draft_revision_passes_status_validate_deliverable_and_exact_edit_artifacts(self):
        proj = self.require_dir("projects/example-draft-revision")
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        exact_script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")

        st_proc = run_python(workflow_tool, ["status", "example-draft-revision", "--json"], cwd=self.repo_root)
        st_json = parse_json_stdout(
            self, st_proc, required_keys=("ok", "mode", "round", "errors"), context="status example-draft-revision"
        )
        self.assertEqual(st_proc.returncode, 0, f"example-draft-revision status failed: {st_json}")
        self.assertTrue(st_json["ok"])
        self.assertEqual(st_json["mode"], "revise-draft")
        self.assertGreaterEqual(st_json["round"], 2)

        val_proc = run_python(
            workflow_tool, ["validate-deliverable", "example-draft-revision", "--json"], cwd=self.repo_root
        )
        val_json = parse_json_stdout(
            self,
            val_proc,
            required_keys=("ok", "checks", "errors"),
            context="validate-deliverable example-draft-revision",
        )
        self.assertEqual(val_proc.returncode, 0, f"example-draft-revision validate-deliverable failed: {val_json}")
        self.assertTrue(val_json["ok"])

        v1_files, v2_plus = select_versioned_artifacts(proj / "artifacts")
        self.assertGreaterEqual(len(v1_files), 1, "example-draft-revision missing preserved v1 baseline artifact")
        self.assertGreaterEqual(len(v2_plus), 1, "example-draft-revision missing revised v2+ artifact")

        rev_files = list((proj / "revisions").glob("*"))
        json_orders = [p for p in rev_files if p.suffix.lower() == ".json"]
        self.assertGreaterEqual(len(json_orders), 1, "example-draft-revision/revisions/ missing exact-edit JSON order")

        cnt_proc = run_python(exact_script, ["--count", str(v2_plus[-1])], cwd=self.repo_root)
        assert_no_traceback(self, cnt_proc, "apply_exact_edits.py --count on example-draft-revision")
        self.assertEqual(cnt_proc.returncode, 0, cnt_proc.stderr)

    @e2e_test("T1-F10-04", tier=1, feature="F10")
    def test_f10_04_both_worked_examples_pass_check_jargon_with_zero_violations(self):
        workflow_tool = self.require_file("scripts/workflow_tool.py")
        for slug in ("example-new-story", "example-draft-revision"):
            proj = self.require_dir(f"projects/{slug}")
            targets = [
                self.require_file(proj / "PROPOSALS.md"),
                self.require_file(proj / "SUMMARY.md"),
                self.require_file(proj / "DECISIONS.md"),
            ]
            delivs = sorted((proj / "deliverables").glob("*.md"))
            self.assertGreaterEqual(len(delivs), 1, f"projects/{slug}/deliverables/ has no .md deliverables")
            targets.extend(delivs)

            proc = run_python(
                workflow_tool,
                ["check-jargon", *[str(p) for p in targets], "--json"],
                cwd=self.repo_root,
            )
            payload = parse_json_stdout(
                self, proc, required_keys=("ok", "violations"), context=f"check-jargon {slug}"
            )
            self.assertEqual(proc.returncode, 0, f"Jargon violations in {slug}: {payload}")
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["violations"], [])

    @e2e_test("T1-F10-05", tier=1, feature="F10")
    def test_f10_05_both_worked_examples_demonstrate_orthogonal_proposals_and_low_jaccard(self):
        for slug in ("example-new-story", "example-draft-revision"):
            proj = self.require_dir(f"projects/{slug}")
            prop_text = self.require_file(proj / "PROPOSALS.md").read_text(encoding="utf-8")
            notes_text = self.require_file(proj / "NOTES.md").read_text(encoding="utf-8")
            self.assertRegex(notes_text, r"(?im)^##+\s+.*Design[- ]Space\s+Axes")

            proposals = extract_proposals(prop_text)
            self.assertGreaterEqual(
                len(proposals), 3, f"projects/{slug}/PROPOSALS.md must contain >= 3 numbered proposals"
            )
            for idx_a in range(len(proposals)):
                for idx_b in range(idx_a + 1, len(proposals)):
                    sim = jaccard_similarity(proposals[idx_a][1], proposals[idx_b][1])
                    self.assertLess(
                        sim,
                        0.72,
                        f"projects/{slug} proposals {idx_a + 1} and {idx_b + 1} too similar (Jaccard={sim:.3f} >= 0.72)",
                    )
            table_lines = [
                ln
                for ln in prop_text.splitlines()
                if ln.strip().startswith("|") and not re.match(r"^\|\s*[-:]+", ln.strip())
            ]
            self.assertGreaterEqual(len(table_lines), 4, f"projects/{slug}/PROPOSALS.md needs >=4-row comparison table")
            depth_errors = verify_proposals_contrastive_and_causal_depth(prop_text)
            self.assertEqual(
                depth_errors,
                [],
                f"projects/{slug}/PROPOSALS.md contrastive/causal depth errors: {depth_errors}",
            )

    @e2e_test("T1-F10-06", tier=1, feature="F10")
    def test_f10_06_both_worked_examples_contain_domain_research_4_lenses_and_contrastive_decisions(self):
        for slug in ("example-new-story", "example-draft-revision"):
            proj = self.require_dir(f"projects/{slug}")
            notes = self.require_file(proj / "NOTES.md").read_text(encoding="utf-8")
            decisions = self.require_file(proj / "DECISIONS.md").read_text(encoding="utf-8")
            open_q = self.require_file(proj / "OPEN_QUESTIONS.md").read_text(encoding="utf-8")

            self.assertRegex(notes, r"(?im)^##+\s+.*(?:Domain|Subject).*Research")
            self.assertRegex(notes, r"(?im)^###\s+Round\s+1\b")
            self.assertRegex(notes, r"(?im)^###\s+Round\s+2\b")
            for lens_pat in (
                r"goal\s+check",
                r"(?:cold|first[- ]time)(?:[\s-]+first[- ]time)?\s+reader",
                r"counterfactual",
                r"plain[- ]language",
            ):
                self.assertRegex(notes, rf"(?i){lens_pat}", f"projects/{slug}/NOTES.md missing lens '{lens_pat}'")

            dec_headings = re.findall(r"(?im)^##\s+Decision\s+\d+", decisions)
            self.assertGreaterEqual(len(dec_headings), 2, f"projects/{slug}/DECISIONS.md must record >= 2 decisions")
            self.assertRegex(decisions, r"(?i)Alternatives\s+Rejected|Rejected\s+Alternatives")
            self.assertRegex(decisions, r"(?i)Trade[- ]Off\s+Accepted")
            self.assertGreater(len(open_q.strip()), 60)
