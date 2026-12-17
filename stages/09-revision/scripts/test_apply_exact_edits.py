#!/usr/bin/env python3
"""Tests for stages/09-revision/scripts/apply_exact_edits.py.

Verifies normal exact-edit application and refusal guards, including planted
faults for every review finding:
- unique match succeeds and writes a new file without touching the source;
- zero matches, ambiguous (>1) matches, and no-op edits (find == replace) fail
  without writing target;
- match='all' replaces every occurrence, enforces expected_count, prints
  explicit zero-repeat status (including NOT RUN when disabled), and catches
  reintroduced occurrences;
- existing target file, target == source, and dangling symlink targets are
  refused (never overwrites);
- literal sacred_lines match story text only (refusing Verify-section echo and
  appended-text bypasses), plus explicit substring mode and first/last line vs
  reference file;
- untouched_sections preserves duplicate headings (never overwrites via dict),
  matches exact headings before prefixes (## Chapter 1 vs ## Chapter 10), and
  supports reference files;
- --count --section reports matched headings and exits non-zero on 0 matches;
- story-text extraction handles drafts without ## headings (keeping full-italic
  story paragraphs and bold lines), header notes with external [from: ...]
  markers, and chapters titled '## Verify the Alibi';
- relative paths prefer order.json's directory over CWD; bad JSON/regex/types
  exit 1 cleanly without tracebacks; --dry-run writes nothing; --help shows
  the edit-order schema.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(SCRIPT_DIR, "apply_exact_edits.py")
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)
_prev_dont_write_bytecode = sys.dont_write_bytecode
sys.dont_write_bytecode = True
try:
    import apply_exact_edits
finally:
    sys.dont_write_bytecode = _prev_dont_write_bytecode

SAMPLE_DRAFT = """# Sample Story: draft 1

*Brought in at stage 01. [from: 01 step 3; request]*

## 1. Opening

First story line stays exact.

She walked across the yard. The wind rattled the gate. [from: 06 step 3]

---

## 2. Middle

He said "wait" twice and he said "wait" again.

The watchman checked the lock. The watchman checked the lock again.

Last story line stays exact.

## Verify

- Against the brief: agrees.
"""


def run_cli(*args, cwd=None):
    return subprocess.run(
        [sys.executable, SCRIPT, *args],
        capture_output=True,
        text=True,
        check=False,
        cwd=cwd,
    )


class TestApplyExactEdits(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.src = os.path.join(self.tmpdir.name, "draft-v1.md")
        with open(self.src, "w", encoding="utf-8") as handle:
            handle.write(SAMPLE_DRAFT)

    def tearDown(self):
        self.tmpdir.cleanup()

    def write_order(self, order, folder=None):
        directory = folder or self.tmpdir.name
        path = os.path.join(directory, "order.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(order, handle)
        return path

    def test_unique_and_all_edits_succeed_with_checks_and_zero_repeat_receipt(self):
        tgt = os.path.join(self.tmpdir.name, "draft-v2.md")
        order_path = self.write_order(
            {
                "source": self.src,
                "target": tgt,
                "edits": [
                    {
                        "id": "F1",
                        "find": "The watchman checked the lock.",
                        "replace": "The guard tried the latch.",
                    },
                    {
                        "id": "F2",
                        "find": '"wait"',
                        "replace": "\u201cwait\u201d",
                        "match": "all",
                        "expected_count": 2,
                    },
                ],
                "checks": {
                    "forbidden_patterns": [
                        {"pattern": '"', "label": "straight double quotes", "scope": "story"},
                        {"pattern": "TODO_LEAK", "label": "placeholder leak", "scope": "all"},
                    ],
                    "sacred_lines": [
                        "First story line stays exact.",
                        {"text": "wind rattled the gate", "match": "substring"},
                        {"file": self.src, "position": "first_story_line"},
                        {"file": self.src, "position": "last_story_line"},
                    ],
                    "untouched_sections": [
                        "## 1. Opening",
                        {"section": "## 1. Opening", "file": self.src},
                    ],
                },
            }
        )
        res = run_cli("--edits", order_path)
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertTrue(os.path.exists(tgt))
        self.assertIn("STATUS: WRITTEN", res.stdout)
        self.assertIn("- F1: mode=one, count=1", res.stdout)
        self.assertIn("zero-repeat=0 remaining", res.stdout)
        self.assertIn("Diff (source -> target):", res.stdout)
        with open(tgt, "r", encoding="utf-8") as handle:
            content = handle.read()
        self.assertIn("The guard tried the latch.", content)
        self.assertNotIn('"wait"', content)
        with open(self.src, "r", encoding="utf-8") as handle:
            self.assertEqual(handle.read(), SAMPLE_DRAFT)

    def test_dry_run_writes_nothing(self):
        tgt = os.path.join(self.tmpdir.name, "draft-v2.md")
        order_path = self.write_order(
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
            }
        )
        res = run_cli("--edits", order_path, "--dry-run")
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("STATUS: DRY RUN", res.stdout)
        self.assertFalse(os.path.exists(tgt))

    def test_refuses_zero_matches_and_ambiguous_and_noop(self):
        tgt = os.path.join(self.tmpdir.name, "draft-v2.md")
        for edit, expected_err in [
            ({"id": "F1", "find": "nonexistent sentence", "replace": "x"}, "matched 0 places"),
            ({"id": "F1", "find": "The watchman", "replace": "The guard"}, "matched 2 places"),
            ({"id": "F1", "find": "the yard", "replace": "the yard"}, "no-op edit refused"),
            ({"id": "F1", "find": "The watchman", "replace": "The guard", "match": "all", "expected_count": 3}, "expected 3"),
        ]:
            order_path = self.write_order({"source": self.src, "target": tgt, "edits": [edit]})
            res = run_cli("--edits", order_path)
            self.assertEqual(res.returncode, 1)
            self.assertFalse(os.path.exists(tgt))
            self.assertIn(expected_err, res.stderr)

    def test_verify_absent_disabled_prints_not_run(self):
        tgt = os.path.join(self.tmpdir.name, "draft-v2.md")
        order_path = self.write_order(
            {
                "source": self.src,
                "target": tgt,
                "edits": [
                    {"id": "F1", "find": "The watchman", "replace": "The guard", "match": "all", "verify_absent": False},
                    {"id": "F2", "find": "the yard", "replace": "the yard where The watchman waited"},
                ],
            }
        )
        res = run_cli("--edits", order_path)
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertIn("zero-repeat=NOT RUN (disabled by order)", res.stdout)

    def test_refuses_overwrite_existing_file_and_dangling_symlink(self):
        tgt = os.path.join(self.tmpdir.name, "draft-v2.md")
        with open(tgt, "w", encoding="utf-8") as handle:
            handle.write("existing")
        order_path = self.write_order(
            {"source": self.src, "target": tgt, "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}]}
        )
        res = run_cli("--edits", order_path)
        self.assertEqual(res.returncode, 1)
        self.assertIn("already exists", res.stderr)

        symlink_tgt = os.path.join(self.tmpdir.name, "dangling-v2.md")
        outside = os.path.join(self.tmpdir.name, "nonexistent-target.md")
        os.symlink(outside, symlink_tgt)
        order_path2 = self.write_order(
            {"source": self.src, "target": symlink_tgt, "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}]}
        )
        res2 = run_cli("--edits", order_path2)
        self.assertEqual(res2.returncode, 1)
        self.assertFalse(os.path.exists(outside))
        self.assertIn("already exists", res2.stderr)

    def test_literal_sacred_line_blocks_verify_bypass_and_appended_text_bypass(self):
        tgt = os.path.join(self.tmpdir.name, "draft-v2.md")
        # Bypass attempt 1: delete sacred line from story, quote it in ## Verify.
        order1 = self.write_order(
            {
                "source": self.src,
                "target": tgt,
                "edits": [
                    {"id": "F1", "find": "Last story line stays exact.", "replace": "Rewritten ending."},
                    {"id": "F2", "find": "- Against the brief: agrees.", "replace": "- Sacred: Last story line stays exact."},
                ],
                "checks": {"sacred_lines": ["Last story line stays exact."]},
            }
        )
        res1 = run_cli("--edits", order1)
        self.assertEqual(res1.returncode, 1)
        self.assertFalse(os.path.exists(tgt))

        # Bypass attempt 2: append text onto sacred line.
        order2 = self.write_order(
            {
                "source": self.src,
                "target": tgt,
                "edits": [
                    {"id": "F1", "find": "Last story line stays exact.", "replace": "Last story line stays exact. Then he explained why."}
                ],
                "checks": {"sacred_lines": ["Last story line stays exact."]},
            }
        )
        res2 = run_cli("--edits", order2)
        self.assertEqual(res2.returncode, 1)
        self.assertFalse(os.path.exists(tgt))

    def test_untouched_sections_handles_exact_chapter_prefix_and_duplicate_headings(self):
        # Chapter 1 vs Chapter 10 must not collide.
        ch_src = os.path.join(self.tmpdir.name, "chapters.md")
        ch_tgt = os.path.join(self.tmpdir.name, "chapters-v2.md")
        with open(ch_src, "w", encoding="utf-8") as handle:
            handle.write("# Book\n\n## Chapter 1\n\nOne.\n\n## Chapter 10\n\nTen.\n")
        order_ch = self.write_order(
            {
                "source": ch_src,
                "target": ch_tgt,
                "edits": [{"id": "F1", "find": "Ten.", "replace": "Ten revised."}],
                "checks": {"untouched_sections": ["## Chapter 1"]},
            }
        )
        res_ch = run_cli("--edits", order_ch)
        self.assertEqual(res_ch.returncode, 0, msg=res_ch.stderr + res_ch.stdout)
        self.assertIn("untouched section '## Chapter 1' (vs source): identical", res_ch.stdout)

        # Count --section "## Chapter 1" counts ONLY Chapter 1 (1 word), not Chapter 10.
        res_cnt = run_cli("--count", ch_src, "--section", "## Chapter 1")
        self.assertEqual(res_cnt.returncode, 0, msg=res_cnt.stderr)
        self.assertIn("[sections: ## Chapter 1]: 1 words, 1 paragraphs", res_cnt.stdout)

        # Unmatched --section must fail with exit 1.
        res_missing = run_cli("--count", ch_src, "--section", "## Chapter 99")
        self.assertEqual(res_missing.returncode, 1)
        self.assertIn("matched 0 sections", res_missing.stderr)

        # Duplicate headings must NOT silently pass when the first is mutated.
        dup_src = os.path.join(self.tmpdir.name, "dup.md")
        dup_tgt = os.path.join(self.tmpdir.name, "dup-v2.md")
        with open(dup_src, "w", encoding="utf-8") as handle:
            handle.write("# Book\n\n## Interlude\n\nFirst interlude.\n\n## Interlude\n\nSecond interlude.\n")
        order_dup = self.write_order(
            {
                "source": dup_src,
                "target": dup_tgt,
                "edits": [{"id": "F1", "find": "First interlude.", "replace": "Mutated interlude."}],
                "checks": {"untouched_sections": ["## Interlude"]},
            }
        )
        res_dup = run_cli("--edits", order_dup)
        self.assertEqual(res_dup.returncode, 1)
        self.assertFalse(os.path.exists(dup_tgt))
        self.assertIn("matched 2 section(s)", res_dup.stderr)

    def test_post_edit_absent_check_catches_reintroduced_phrase(self):
        tgt = os.path.join(self.tmpdir.name, "draft-v2.md")
        order_path = self.write_order(
            {
                "source": self.src,
                "target": tgt,
                "edits": [
                    {"id": "F1", "find": "The watchman", "replace": "The guard", "match": "all"},
                    {"id": "F2", "find": "the yard", "replace": "the yard where The watchman stood"},
                ],
            }
        )
        res = run_cli("--edits", order_path)
        self.assertEqual(res.returncode, 1)
        self.assertFalse(os.path.exists(tgt))
        self.assertIn("remaining occurrence(s)", res.stderr)

    def test_story_extraction_no_h2_external_marker_and_verify_chapter_title(self):
        # Draft with no ## headings, header note with external marker, italic story line, bold slugline.
        path = os.path.join(self.tmpdir.name, "no-h2.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(
                "# Short Piece\n\n"
                "*Revised at stage 09.* [from: 09 step 4]\n\n"
                "**EXT. HARBOUR - NIGHT**\n\n"
                "*Secret italic paragraph.*\n\n"
                "Plain closing line.\n"
            )
        res = run_cli("--count", path)
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        # 3 story paragraphs: bold slugline (4w) + italic para (3w) + closing (3w) = 10w
        self.assertIn("10 words, 3 paragraphs", res.stdout)
        self.assertIn("italic runs: 1", res.stdout)

        # Forbidden italics must catch *Secret italic paragraph.* even with no ## headings.
        tgt = os.path.join(self.tmpdir.name, "no-h2-v2.md")
        order = self.write_order(
            {
                "source": path,
                "target": tgt,
                "edits": [{"id": "F1", "find": "Plain closing line.", "replace": "Still plain closing line."}],
                "checks": {
                    "forbidden_patterns": [
                        {"pattern": r"(?<!\*)\*(?!\s)[^*\n]+(?<!\s)\*(?!\*)", "regex": True, "label": "italics", "scope": "story"}
                    ]
                },
            }
        )
        res_forb = run_cli("--edits", order)
        self.assertEqual(res_forb.returncode, 1)
        self.assertIn("Forbidden pattern 'italics'", res_forb.stderr)

        # Chapter titled '## Verify the Alibi' must NOT be truncated.
        alibi = os.path.join(self.tmpdir.name, "alibi.md")
        with open(alibi, "w", encoding="utf-8") as handle:
            handle.write("# Mystery\n\n## Verify the Alibi\n\nThree story words.\n\n## Verify\n\n- Agrees.\n")
        res_alibi = run_cli("--count", alibi)
        self.assertEqual(res_alibi.returncode, 0, msg=res_alibi.stderr)
        self.assertIn("3 words, 1 paragraphs", res_alibi.stdout)

    def test_relative_paths_prefer_order_dir_over_cwd_hijack(self):
        cwd_dir = os.path.join(self.tmpdir.name, "cwd_decoy")
        ord_dir = os.path.join(self.tmpdir.name, "order_dir")
        os.makedirs(cwd_dir)
        os.makedirs(ord_dir)
        with open(os.path.join(cwd_dir, "draft-v1.md"), "w", encoding="utf-8") as handle:
            handle.write("## 1. Decoy\n\nThe decoy yard.\n")
        with open(os.path.join(ord_dir, "draft-v1.md"), "w", encoding="utf-8") as handle:
            handle.write("## 1. Real\n\nThe real yard.\n")
        order_path = self.write_order(
            {"source": "draft-v1.md", "target": "draft-v2.md", "edits": [{"id": "F1", "find": "real yard", "replace": "real lane"}]},
            folder=ord_dir,
        )
        res = run_cli("--edits", order_path, cwd=cwd_dir)
        self.assertEqual(res.returncode, 0, msg=res.stderr + res.stdout)
        self.assertTrue(os.path.exists(os.path.join(ord_dir, "draft-v2.md")))
        self.assertFalse(os.path.exists(os.path.join(cwd_dir, "draft-v2.md")))

    def test_bad_inputs_return_clean_errors_without_traceback(self):
        tgt = os.path.join(self.tmpdir.name, "draft-v2.md")
        bad_orders = [
            {"source": self.src, "target": tgt, "edits": [{"id": "F1", "find": "the yard", "replace": "x", "expected_count": True}]},
            {"source": self.src, "target": tgt, "edits": ["not-a-dict"]},
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                "checks": {"forbidden_patterns": [{"pattern": "[bad", "regex": True, "label": "bad"}]},
            },
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                "checks": {"sacred_lines": [{"position": "last_story_line"}]},
            },
        ]
        for bad in bad_orders:
            order_path = self.write_order(bad)
            res = run_cli("--edits", order_path)
            self.assertEqual(res.returncode, 1)
            self.assertNotIn("Traceback", res.stderr)

    def test_help_includes_edit_order_schema(self):
        res = run_cli("--help")
        self.assertEqual(res.returncode, 0)
        self.assertIn("Edit-order JSON format:", res.stdout)
        self.assertIn("untouched_sections", res.stdout)

    def test_api_section_selector_validation_rejects_empty_whitespace_and_bare_hashes(self):
        invalid_selectors = [
            "",
            "   ",
            "\t\n",
            "#",
            "##",
            "##   ",
            "###",
            "###   ",
            "# H1 Heading",
            "### H3 Subheading",
            "##NoSpaceTitle",
            "#NoSpaceTitle",
            None,
            123,
        ]
        sample_sections = apply_exact_edits.split_sections_by_h2(SAMPLE_DRAFT)
        no_h2_sections = [(None, "Draft with no H2 headings.\n")]
        for bad in invalid_selectors:
            with self.subTest(selector=bad):
                with self.assertRaises(ValueError):
                    apply_exact_edits.normalize_section_selector(bad)
                with self.assertRaises(ValueError):
                    apply_exact_edits.heading_matches_selector("## 1. Opening", bad)
                with self.assertRaises(ValueError):
                    apply_exact_edits.match_h2_sections(sample_sections, bad)
                with self.assertRaises(ValueError):
                    apply_exact_edits.match_h2_sections(no_h2_sections, bad)
                with self.assertRaises(ValueError):
                    apply_exact_edits.extract_story_paragraphs(SAMPLE_DRAFT, section_prefixes=[bad])
                with self.assertRaises(ValueError):
                    apply_exact_edits.count_story_text(SAMPLE_DRAFT, section_prefixes=[bad])

        self.assertEqual(apply_exact_edits.normalize_section_selector("1. Opening"), "## 1. Opening")
        self.assertEqual(apply_exact_edits.normalize_section_selector("  ## 1. Opening  "), "## 1. Opening")
        self.assertEqual(apply_exact_edits.heading_matches_selector("## 1. Opening", "1. Opening"), "exact")
        self.assertEqual(apply_exact_edits.heading_matches_selector("## 1. Opening", "1."), "prefix")

    def test_cli_untouched_sections_rejects_empty_whitespace_bare_hash_and_invalid_types(self):
        single_src = os.path.join(self.tmpdir.name, "single-h2.md")
        single_tgt = os.path.join(self.tmpdir.name, "single-h2-v2.md")
        with open(single_src, "w", encoding="utf-8") as handle:
            handle.write("# Title\n\n## Only Section\n\n unchanged line.\n\n## Other\n\nEdit me.\n")

        bad_untouched_cases = [
            [""],
            ["   "],
            ["#"],
            ["##"],
            ["##   "],
            ["###   "],
            ["# Title"],
            [{"section": ""}],
            [{"section": "   "}],
            [{"section": "##   "}],
            [123],
            [None],
            [{"section": 99}],
        ]
        for bad_list in bad_untouched_cases:
            with self.subTest(untouched_sections=bad_list):
                order_path = self.write_order(
                    {
                        "source": single_src,
                        "target": single_tgt,
                        "edits": [{"id": "F1", "find": "Edit me.", "replace": "Edited line."}],
                        "checks": {"untouched_sections": bad_list},
                    }
                )
                res = run_cli("--edits", order_path)
                self.assertEqual(res.returncode, 1)
                self.assertFalse(os.path.exists(single_tgt))
                self.assertIn("Untouched section #1", res.stderr)
                self.assertNotIn("Traceback", res.stderr)

        # Bare title without '##' and '## Verify' remain valid in untouched_sections.
        valid_tgt = os.path.join(self.tmpdir.name, "valid-untouched-v2.md")
        valid_order = self.write_order(
            {
                "source": self.src,
                "target": valid_tgt,
                "edits": [{"id": "F1", "find": "The watchman checked the lock.", "replace": "The guard tried the latch."}],
                "checks": {"untouched_sections": ["1. Opening", "## Verify"]},
            }
        )
        res_valid = run_cli("--edits", valid_order)
        self.assertEqual(res_valid.returncode, 0, msg=res_valid.stderr + res_valid.stdout)
        self.assertTrue(os.path.exists(valid_tgt))

    def test_cli_count_section_rejects_empty_whitespace_and_bare_hashes(self):
        for sel in ["", "   ", "#", "##", "##   ", "###   ", "### Subheading"]:
            with self.subTest(selector=sel):
                res = run_cli("--count", self.src, "--section", sel)
                self.assertEqual(res.returncode, 1)
                self.assertEqual(res.stdout, "")
                self.assertIn("ERROR:", res.stderr)
                self.assertNotIn("Traceback", res.stderr)

    def test_count_section_rejects_verify_section_variants_cli_and_api(self):
        for sel in ["## Verify", "Verify", "verify", "## VERIFY", "## Verify [from: 09 step 7]"]:
            with self.subTest(selector=sel):
                res = run_cli("--count", self.src, "--section", sel)
                self.assertEqual(res.returncode, 1)
                self.assertEqual(res.stdout, "")
                self.assertIn("Verify", res.stderr)
                self.assertNotIn("Traceback", res.stderr)

        # Partial mid-word prefix '## Ver' does not boundary-match '## Verify' and exits 1 cleanly.
        res_partial = run_cli("--count", self.src, "--section", "## Ver")
        self.assertEqual(res_partial.returncode, 1)
        self.assertEqual(res_partial.stdout, "")
        self.assertIn("matched 0 sections", res_partial.stderr)
        self.assertNotIn("Traceback", res_partial.stderr)

        # Any H2 heading inside/after the trailing '## Verify' block is also excluded from story counts.
        post_verify = os.path.join(self.tmpdir.name, "post-verify.md")
        with open(post_verify, "w", encoding="utf-8") as handle:
            handle.write("# Draft\n\n## 1. Scene\n\nStory words.\n\n## Verify\n\n- Check.\n\n## Audit Appendix\n\nMeta note.\n")
        res_post = run_cli("--count", post_verify, "--section", "## Audit Appendix")
        self.assertEqual(res_post.returncode, 1)
        self.assertEqual(res_post.stdout, "")
        self.assertIn("matched 0 sections", res_post.stderr)
        self.assertIn("Verify", res_post.stderr)

        for api_sel in ["## Verify", "Verify", "## Verify [from: 09]"]:
            with self.assertRaises(ValueError):
                apply_exact_edits.count_story_text(SAMPLE_DRAFT, section_prefixes=[api_sel])

        # File containing BOTH '## Verify the Alibi' and '## Verify':
        alibi = os.path.join(self.tmpdir.name, "alibi-both.md")
        with open(alibi, "w", encoding="utf-8") as handle:
            handle.write("# Mystery\n\n## Verify the Alibi\n\nThree story words.\n\n## Verify\n\n- Agrees.\n")

        for verify_sel in ["## Verify", "Verify"]:
            res_v = run_cli("--count", alibi, "--section", verify_sel)
            self.assertEqual(res_v.returncode, 1)
            self.assertEqual(res_v.stdout, "")
            self.assertIn("Verify", res_v.stderr)

        for alibi_sel in ["## Verify the Alibi", "Verify the Alibi"]:
            res_a = run_cli("--count", alibi, "--section", alibi_sel)
            self.assertEqual(res_a.returncode, 0, msg=res_a.stderr)
            self.assertIn("[sections: ## Verify the Alibi]: 3 words, 1 paragraphs", res_a.stdout)

    def test_count_section_nonexistent_heading_exits_nonzero_with_clean_stderr(self):
        for sel in ["## Nonexistent Heading", "Nonexistent Heading"]:
            with self.subTest(selector=sel):
                res = run_cli("--count", self.src, "--section", sel)
                self.assertEqual(res.returncode, 1)
                self.assertEqual(res.stdout, "")
                self.assertIn("matched 0 sections", res.stderr)
                self.assertIn("no matching story section", res.stderr)
                self.assertNotIn("Traceback", res.stderr)

    def test_count_present_empty_story_section_succeeds_with_zero_words(self):
        silent_path = os.path.join(self.tmpdir.name, "silent-scene.md")
        with open(silent_path, "w", encoding="utf-8") as handle:
            handle.write(
                "# Quiet Draft\n\n"
                "## 1. Silent Scene\n\n"
                "---\n\n"
                "*Scene placeholder note. [from: 06]*\n\n"
                "## 2. Active Scene\n\n"
                "Four active story words.\n\n"
                "## Verify\n\n"
                "- Checked.\n"
            )
        for sel in ["## 1. Silent Scene", "1. Silent Scene"]:
            res_ok = run_cli("--count", silent_path, "--section", sel)
            self.assertEqual(res_ok.returncode, 0, msg=res_ok.stderr)
            self.assertIn("[sections: ## 1. Silent Scene]: 0 words, 0 paragraphs", res_ok.stdout)

        res_verify = run_cli("--count", silent_path, "--section", "## Verify")
        self.assertEqual(res_verify.returncode, 1)
        self.assertEqual(res_verify.stdout, "")

        res_missing = run_cli("--count", silent_path, "--section", "## 3. Missing")
        self.assertEqual(res_missing.returncode, 1)
        self.assertEqual(res_missing.stdout, "")

    def test_positional_edit_order_and_cross_mode_flag_guards(self):
        tgt = os.path.join(self.tmpdir.name, "positional-v2.md")
        order_path = self.write_order(
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the courtyard"}],
            }
        )
        res_pos = run_cli(order_path)
        self.assertEqual(res_pos.returncode, 0, msg=res_pos.stderr + res_pos.stdout)
        self.assertTrue(os.path.exists(tgt))
        self.assertIn("STATUS: WRITTEN", res_pos.stdout)

        for bad_args in [
            ("--edits", order_path, "--section", "## 1. Opening"),
            ("--count", self.src, "--dry-run"),
            ("--count", self.src, "--no-diff"),
            ("--count", self.src, "--long-para", "0"),
            ("--edits", order_path, order_path),
            (order_path, "--count", self.src),
        ]:
            with self.subTest(args=bad_args):
                res_bad = run_cli(*bad_args)
                self.assertNotEqual(res_bad.returncode, 0)
                self.assertNotIn("Traceback", res_bad.stderr)

    def test_count_missing_file_and_directory_path_fail_cleanly(self):
        missing = os.path.join(self.tmpdir.name, "does-not-exist.md")
        for bad_args in [
            ("--count", missing),
            ("--count", self.src, missing),
            ("--count", self.tmpdir.name),
        ]:
            with self.subTest(args=bad_args):
                res = run_cli(*bad_args)
                self.assertEqual(res.returncode, 1)
                self.assertEqual(res.stdout, "")
                self.assertIn("ERROR:", res.stderr)
                self.assertNotIn("Traceback", res.stderr)

    def test_additional_malformed_json_order_fields_rejected_cleanly(self):
        tgt = os.path.join(self.tmpdir.name, "malformed-v2.md")
        malformed_orders = [
            {"source": "   ", "target": tgt, "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}]},
            {"source": self.src, "target": "   ", "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}]},
            {"source": self.tmpdir.name, "target": tgt, "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}]},
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                "checks": {"untouched_section": ["## 1. Opening"]},
            },
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                "checks": {"forbidden_patterns": [{"pattern": "yard", "regex": "false"}]},
            },
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                "checks": {"sacred_lines": ["   "]},
            },
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                "checks": {"sacred_lines": [{"text": "   ", "match": "substring"}]},
            },
        ]
        for idx, bad_order in enumerate(malformed_orders):
            with self.subTest(case=idx):
                order_path = self.write_order(bad_order)
                res = run_cli("--edits", order_path)
                self.assertEqual(res.returncode, 1)
                self.assertFalse(os.path.exists(tgt))
                self.assertNotIn("Traceback", res.stderr)

    def test_multispace_h2_selector_normalization_and_multiline_rejection(self):
        self.assertEqual(apply_exact_edits.normalize_section_selector("##   1. Opening"), "## 1. Opening")
        self.assertEqual(apply_exact_edits.normalize_section_selector("##\t1. Opening"), "## 1. Opening")
        for sel in ["##   1. Opening", "##\t1. Opening"]:
            with self.subTest(selector=sel):
                res = run_cli("--count", self.src, "--section", sel)
                self.assertEqual(res.returncode, 0, msg=res.stderr)
                self.assertIn("[sections: ## 1. Opening]: 15 words, 2 paragraphs", res.stdout)

        tgt = os.path.join(self.tmpdir.name, "multispace-v2.md")
        order_path = self.write_order(
            {
                "source": self.src,
                "target": tgt,
                "edits": [{"id": "F1", "find": "The watchman checked the lock.", "replace": "The guard tried the latch."}],
                "checks": {"untouched_sections": ["##   1. Opening"]},
            }
        )
        res_edit = run_cli("--edits", order_path)
        self.assertEqual(res_edit.returncode, 0, msg=res_edit.stderr + res_edit.stdout)
        self.assertTrue(os.path.exists(tgt))

        for multiline_sel in ["## 1. Opening\n## 2. Middle", "1. Opening\n## 2. Middle", "1. Opening\r2. Middle"]:
            with self.subTest(multiline=multiline_sel):
                with self.assertRaises(ValueError):
                    apply_exact_edits.normalize_section_selector(multiline_sel)
                res_cnt = run_cli("--count", self.src, "--section", multiline_sel)
                self.assertEqual(res_cnt.returncode, 1)
                self.assertEqual(res_cnt.stdout, "")
                self.assertNotIn("Traceback", res_cnt.stderr)

    def test_binary_order_nul_paths_and_file_parent_target_fail_without_traceback(self):
        # 1. Binary non-UTF-8 order.json
        bin_order = os.path.join(self.tmpdir.name, "corrupt-order.json")
        with open(bin_order, "wb") as handle:
            handle.write(b"\xff\xfe\x00\x81corrupted binary bytes\n")
        res_bin = run_cli("--edits", bin_order)
        self.assertEqual(res_bin.returncode, 1)
        self.assertIn("ERROR:", res_bin.stderr)
        self.assertNotIn("Traceback", res_bin.stderr)

        # 2. Embedded NUL-byte paths in JSON fields and programmatic CLI args
        valid_tgt = os.path.join(self.tmpdir.name, "nul-v2.md")
        nul_orders = [
            {"source": "draft\x00.md", "target": valid_tgt, "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}]},
            {"source": self.src, "target": "out\x00.md", "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}]},
            {
                "source": self.src,
                "target": valid_tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                "checks": {"sacred_lines": [{"file": "ref\x00.md", "position": "first_story_line"}]},
            },
            {
                "source": self.src,
                "target": valid_tgt,
                "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                "checks": {"untouched_sections": [{"section": "## 1. Opening", "file": "ref\x00.md"}]},
            },
        ]
        for idx, nul_order in enumerate(nul_orders):
            with self.subTest(nul_case=idx):
                order_path = self.write_order(nul_order)
                res_nul = run_cli("--edits", order_path)
                self.assertEqual(res_nul.returncode, 1)
                self.assertFalse(os.path.exists(valid_tgt))
                self.assertNotIn("Traceback", res_nul.stderr)

        # Programmatic main() call with NUL byte in --count and --edits paths
        import io
        from contextlib import redirect_stderr
        for bad_argv in [["--count", "bad\x00.md"], ["--edits", "bad\x00.json"]]:
            err_buf = io.StringIO()
            with redirect_stderr(err_buf):
                rc = apply_exact_edits.main(bad_argv)
            self.assertEqual(rc, 1)
            self.assertIn("ERROR:", err_buf.getvalue())
            self.assertNotIn("Traceback", err_buf.getvalue())

        # 3. Target nested under an existing regular file
        for bad_tgt in [os.path.join(self.src, "out.md"), os.path.join(self.src, "child", "out.md")]:
            for extra_flags in [(), ("--dry-run",)]:
                with self.subTest(target=bad_tgt, flags=extra_flags):
                    order_path = self.write_order(
                        {
                            "source": self.src,
                            "target": bad_tgt,
                            "edits": [{"id": "F1", "find": "the yard", "replace": "the lane"}],
                        }
                    )
                    res_parent = run_cli("--edits", order_path, *extra_flags)
                    self.assertEqual(res_parent.returncode, 1)
                    self.assertIn("ERROR:", res_parent.stderr)
                    self.assertNotIn("Traceback", res_parent.stderr)
        with open(self.src, "r", encoding="utf-8") as handle:
            self.assertEqual(handle.read(), SAMPLE_DRAFT)

    def test_fountain_count_sections_and_untouched_scene_headings(self):
        ft_src = os.path.join(self.tmpdir.name, "screenplay-v1.fountain")
        ft_tgt = os.path.join(self.tmpdir.name, "screenplay-v2.fountain")
        sample_fountain = (
            "Title: Storm Lantern\n"
            "Author: Test Writer\n\n"
            "INT. ORCHARD SHED - NIGHT\n\n"
            "/* Boneyard beat that must not be counted.\n"
            "INT. FAKE BONEYARD SCENE - DAY\n"
            "*/\n"
            "[[Keep wet lantern light across the floorboards.]]\n\n"
            "Mara oils the brass hinge. [from: 10 step 2]\n\n"
            "EXT. RIVERBANK - DAWN\n\n"
            "Two rusted buckets sit by the skiff.\n\n"
            "MARA\n"
            "(quietly)\n"
            "Leave the net.\n\n"
            "## Verify\n\n"
            "- All visuals playable: yes.\n"
        )
        with open(ft_src, "w", encoding="utf-8") as handle:
            handle.write(sample_fountain)

        # Full count skips title page, boneyard, [[notes]], sluglines, [from: ...], and ## Verify.
        res_all = run_cli("--count", ft_src)
        self.assertEqual(res_all.returncode, 0, msg=res_all.stderr)
        # Paragraph 1: "Mara oils the brass hinge." (5w)
        # Paragraph 2: "Two rusted buckets sit by the skiff." (7w)
        # Paragraph 3: "MARA (quietly) Leave the net." (5w) -> 17 words total, 3 paragraphs
        self.assertIn("17 words, 3 paragraphs", res_all.stdout)

        # Section filter by Fountain slugline prefix
        res_sec = run_cli("--count", ft_src, "--section", "EXT. RIVERBANK")
        self.assertEqual(res_sec.returncode, 0, msg=res_sec.stderr)
        self.assertIn("[sections: EXT. RIVERBANK - DAWN]: 12 words, 2 paragraphs", res_sec.stdout)

        # Edit second scene while locking first scene via INT. ORCHARD SHED - NIGHT
        order_path = self.write_order(
            {
                "source": ft_src,
                "target": ft_tgt,
                "edits": [{"id": "S1", "find": "Two rusted buckets", "replace": "Three tarred buckets"}],
                "checks": {"untouched_sections": ["INT. ORCHARD SHED - NIGHT"]},
            }
        )
        res_ok = run_cli("--edits", order_path)
        self.assertEqual(res_ok.returncode, 0, msg=res_ok.stderr + res_ok.stdout)
        self.assertTrue(os.path.exists(ft_tgt))

        # Violating the locked INT. scene fails cleanly
        bad_tgt = os.path.join(self.tmpdir.name, "screenplay-bad.fountain")
        bad_order = self.write_order(
            {
                "source": ft_src,
                "target": bad_tgt,
                "edits": [{"id": "S2", "find": "brass hinge", "replace": "iron hinge"}],
                "checks": {"untouched_sections": ["INT. ORCHARD"]},
            }
        )
        res_bad = run_cli("--edits", bad_order)
        self.assertEqual(res_bad.returncode, 1)
        self.assertIn("differs from source", res_bad.stderr)
        self.assertFalse(os.path.exists(bad_tgt))


if __name__ == "__main__":
    unittest.main()
