"""Tier 5 White-Box Adversarial Hardening Suite (Milestone M5 Phase 2).

Sixteen targeted white-box regression and security tests (`T5-ADV-01`..`T5-ADV-16`)
covering edge cases, boundary invariants, security guards, doc-vs-code parity,
and end-to-end portfolio reproducibility across StoryTest.

Every test uses `feature="T5"` (preserving `--wave 1` at 82/82), stages all writes
strictly inside `tempfile.TemporaryDirectory()`, invokes Python subprocesses via
`tests.e2e.helpers.run_python`, and conforms to the S2 pure-allowlist AST policy.
"""

import json
import os
from pathlib import Path
import re
import sys
import tempfile

sys.dont_write_bytecode = True

from tests.e2e import E2ETestCase, e2e_test
from tests.e2e.helpers import (
    EXPECTED_STAGES,
    assert_no_traceback,
    copy_dir_for_mutation,
    copy_repo_for_mutation,
    extract_first_story_prose_line,
    parse_json_stdout,
    run_python,
    sha256_file,
    word_tokens,
)

CRAFT_SKILLS = ("character", "dialogue", "emotion-and-circumstance", "genre", "plot", "screenplay", "story-world")
CANONICAL_TEMPLATES = (
    "templates/STATE.md",
    "templates/NOTES.md",
    "templates/DECISIONS.md",
    "templates/OPEN_QUESTIONS.md",
    "templates/PROPOSALS.md",
    "templates/SUMMARY.md",
)

# One canonical probe per JARGON_RULES entry (40 total) and its matching guide key(s).
JARGON_RULE_PROBES = (
    ("[from: scene 1 beat 2]", ("[from: ...]", "[from:")),
    ("provenance: fitted", ("provenance: fitted", "provenance: built", "provenance: asserted")),
    ("status: two routes", ("status: held", "status: loose", "status: idle", "status: two routes")),
    ("standing: bears", ("standing: bears", "standing: held if", "standing: does not bear")),
    ("An LLM drafted this note.", ("llm",)),
    ("A subagent read the scene.", ("subagent", "sub-agent")),
    ("Keep the context window small.", ("context window",)),
    ("See Layer 2 for routing.", ("layer 0", "layer 1", "layer 2", "layer 3", "layer 4")),
    ("Follow ICM rules closely.", ("icm",)),
    ("Verify the SHA-256 digest.", ("sha256", "sha-256")),
    ("Pass the commit gate first.", ("commit gate",)),
    ("Install the githook script.", ("githook", "git hook")),
    ("Attach a review receipt here.", ("review receipt",)),
    ("Match with a regex pattern.", ("regex",)),
    ("Apply a quick heuristic check.", ("heuristic",)),
    ("Avoid any proxy metric here.", ("proxy metric",)),
    ("Use Claude Fable Semantics now.", ("claude fable semantics", "fable semantics")),
    ("Apply a Popperian test today.", ("popperian",)),
    ("Inspect the edit-signature carefully.", ("edit-signature",)),
    ("Try one admitted edit next.", ("admitted edit",)),
    ("Map the codomain of endings.", ("codomain",)),
    ("The beat is held if true.", ("held if",)),
    ("This point does not bear yet.", ("does not bear yet",)),
    ("Name the departure gap clearly.", ("departure gap",)),
    ("Track the withholding gap here.", ("withholding gap",)),
    ("Build a perspective gap early.", ("perspective gap",)),
    ("Shift the knowledge position now.", ("knowledge position",)),
    ("Hold on the terror rung.", ("terror rung",)),
    ("Step to the horror rung.", ("horror rung",)),
    ("Start at the dread rung.", ("dread rung",)),
    ("Raise the suspense rung slowly.", ("suspense rung",)),
    ("Keep a strong iceberg ratio.", ("iceberg ratio",)),
    ("Flip the value charge cleanly.", ("value charge",)),
    ("Land on the pivot word.", ("pivot word",)),
    ("Cut that visible lever out.", ("visible lever",)),
    ("Trace the fabula from start.", ("fabula",)),
    ("Rearrange the syuzhet for tension.", ("syuzhet",)),
    ("Use non-diegetic sound sparingly.", ("diegetic", "non-diegetic")),
    ("Deepen the parasocial bond naturally.", ("parasocial",)),
    ("Sustain anomalous suspense until dusk.", ("anomalous suspense",)),
)


def _shingle_set(text: str, run_length: int = 8) -> set:
    toks = word_tokens(text)
    if len(toks) < run_length:
        return set()
    return {tuple(toks[i : i + run_length]) for i in range(len(toks) - run_length + 1)}


def _parse_guide_table(guide_text: str) -> dict:
    """Parse markdown glossary tables from stages/plain-language-guide.md."""
    mapping = {}
    for line in guide_text.splitlines():
        stripped = line.strip()
        if not stripped.startswith("|"):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) < 2 or all(re.fullmatch(r"[-: ]*", c) for c in cells):
            continue
        key = re.sub(r"\s+", " ", re.sub(r"[`*_\"']", "", cells[0]).strip().lower())
        if key and key not in ("term", "jargon", "internal term"):
            mapping[key] = cells[1].strip()
    return mapping


def _extract_cli_flags(help_text: str) -> set:
    return set(re.findall(r"(?<![A-Za-z0-9-])(--[a-z][a-z0-9-]*)", help_text))


def _extract_doc_command_invocations(md_text: str, script_name: str) -> list:
    """Extract command tails after script_name from fenced code blocks and inline code spans."""
    invocations = []
    # 1. Fenced code blocks (skip mermaid diagrams)
    for m in re.finditer(r"```([^\n]*)\n(.*?)```", md_text, flags=re.S):
        lang = m.group(1).strip().lower()
        body = m.group(2)
        if lang == "mermaid":
            continue
        for raw_ln in body.splitlines():
            ln = raw_ln.strip()
            if not ln or ln.startswith("#"):
                continue
            if script_name in ln:
                idx = ln.find(script_name) + len(script_name)
                tail = ln[idx:].split("#", 1)[0].strip()
                invocations.append(tail)
    # 2. Inline backtick spans outside fenced blocks
    stripped = re.sub(r"```.*?```", "", md_text, flags=re.S)
    for m in re.finditer(r"`([^`\n]+)`", stripped):
        span = m.group(1).strip()
        if script_name in span:
            idx = span.find(script_name) + len(script_name)
            tail = span[idx:].strip()
            invocations.append(tail)
    return invocations


class Tier5AdversarialTests(E2ETestCase):
    """White-box adversarial coverage hardening suite (T5-ADV-01..T5-ADV-16)."""

    @e2e_test("T5-ADV-01", tier=5, feature="T5", features=("F3",))
    def test_t5_01_apply_exact_edits_section_prefix_isolation_and_duplicate_heading_ambiguity(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            draft = root / "draft-v1.md"
            draft.write_text(
                "# Bridge Study\n\n"
                "*Leading italic workshop note excluded from story word counts.*\n\n"
                "## Chapter 1: Gate\n\n"
                "Cold iron gate.\n\n"
                "## Chapter 10: Bridge\n\n"
                "Ten extra winter words stand strictly inside chapter ten here.\n\n"
                "## Dup\n\n"
                "First duplicate section prose.\n\n"
                "## Dup\n\n"
                "Second duplicate section prose.\n",
                encoding="utf-8",
            )
            cnt = run_python(script, ["--count", str(draft), "--section", "## Chapter 1"], cwd=self.repo_root)
            assert_no_traceback(self, cnt, "apply_exact_edits --count --section Chapter 1")
            self.assertEqual(cnt.returncode, 0, cnt.stderr)
            self.assertIn("3 words", cnt.stdout, f"Chapter 1: Gate should count exactly 3 words, got:\n{cnt.stdout}")
            self.assertIn("Chapter 1: Gate", cnt.stdout, f"Expected prefix match on Chapter 1: Gate, got:\n{cnt.stdout}")
            self.assertNotIn("Chapter 10", cnt.stdout, "Boundary-aware prefix must not match Chapter 10: Bridge")

            draft_ch10_only = root / "draft-ch10-only.md"
            draft_ch10_only.write_text(
                "# Bridge Study\n\n"
                "## Chapter 10: Bridge\n\n"
                "Ten extra winter words stand strictly inside chapter ten here.\n",
                encoding="utf-8",
            )
            cnt_miss = run_python(
                script, ["--count", str(draft_ch10_only), "--section", "## Chapter 1"], cwd=self.repo_root
            )
            assert_no_traceback(self, cnt_miss, "apply_exact_edits --count --section Chapter 1 on Chapter 10 only")
            self.assertEqual(
                cnt_miss.returncode,
                1,
                f"Expected rc=1 when only Chapter 10: Bridge exists, got {cnt_miss.returncode}\n"
                f"stdout={cnt_miss.stdout}\nstderr={cnt_miss.stderr}",
            )
            self.assertRegex(cnt_miss.stdout + "\n" + cnt_miss.stderr, r"(?i)matched\s+0\s+section")

            target = root / "draft-v2.md"
            order = root / "dup-order.json"
            order.write_text(
                json.dumps(
                    {
                        "source": str(draft),
                        "target": str(target),
                        "edits": [
                            {
                                "id": "E1",
                                "find": "Cold iron gate.",
                                "replace": "Warm iron gate.",
                                "match": "one",
                                "expected_count": 1,
                            }
                        ],
                        "checks": {"untouched_sections": ["## Dup"]},
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
            res = run_python(script, ["--edits", str(order), "--no-diff"], cwd=self.repo_root)
            assert_no_traceback(self, res, "apply_exact_edits duplicate untouched_sections")
            self.assertEqual(res.returncode, 1, f"Expected rc=1 on duplicate ## Dup heading, got {res.returncode}")
            self.assertFalse(target.exists(), "Target must NOT be written when untouched_sections is ambiguous")
            combined = res.stdout + "\n" + res.stderr
            self.assertRegex(combined, r"(?i)matched\s+2\s+section")

    @e2e_test("T5-ADV-02", tier=5, feature="T5", features=("F3",))
    def test_t5_02_apply_exact_edits_scope_sacred_positions_invalid_regex_and_nondir_parent(self):
        script = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "draft-v1.md"
            src.write_text(
                "# Frost Line\n\n"
                "*Leading italic note excluded from sacred first_story_line.*\n\n"
                "Opening frost settled on the sill.\n\n"
                "Middle oak line stayed quiet.\n\n"
                "Final lantern went out at dusk.\n\n"
                "## Verify\n\n"
                '- Only verify has a "straight quote" here.\n',
                encoding="utf-8",
            )
            base_edit = {
                "id": "E1",
                "find": "Middle oak line stayed quiet.",
                "replace": "Middle pine line stayed quiet.",
                "match": "one",
                "expected_count": 1,
            }

            # (a) forbidden_patterns scope="story" PASS vs scope="all" FAIL
            t_story = root / "draft-story.md"
            o_story = root / "order-story.json"
            o_story.write_text(
                json.dumps(
                    {
                        "source": str(src),
                        "target": str(t_story),
                        "edits": [base_edit],
                        "checks": {
                            "forbidden_patterns": [{"pattern": '"', "scope": "story", "label": "straight-quote"}],
                            "sacred_lines": [
                                {"file": str(src), "position": "first_story_line"},
                                {"file": str(src), "position": "last_story_line"},
                            ],
                        },
                    }
                ),
                encoding="utf-8",
            )
            r_story = run_python(script, ["--edits", str(o_story), "--no-diff"], cwd=self.repo_root)
            assert_no_traceback(self, r_story, "scope=story")
            self.assertEqual(r_story.returncode, 0, r_story.stdout + "\n" + r_story.stderr)
            self.assertTrue(t_story.is_file())

            t_all = root / "draft-all.md"
            o_all = root / "order-all.json"
            o_all.write_text(
                json.dumps(
                    {
                        "source": str(src),
                        "target": str(t_all),
                        "edits": [base_edit],
                        "checks": {
                            "forbidden_patterns": [{"pattern": '"', "scope": "all", "label": "straight-quote"}],
                        },
                    }
                ),
                encoding="utf-8",
            )
            r_all = run_python(script, ["--edits", str(o_all), "--no-diff"], cwd=self.repo_root)
            assert_no_traceback(self, r_all, "scope=all")
            self.assertEqual(r_all.returncode, 1, "scope='all' must catch quote inside ## Verify")
            self.assertFalse(t_all.exists(), "Target must not be written on scope='all' failure")

            # (b) sacred_lines first_story_line and last_story_line tamper rejection
            for pos_name, find_s, rep_s in (
                ("first_story_line", "Opening frost settled on the sill.", "Changed opening line."),
                ("last_story_line", "Final lantern went out at dusk.", "Changed final line."),
            ):
                t_sac = root / f"draft-{pos_name}.md"
                o_sac = root / f"order-{pos_name}.json"
                o_sac.write_text(
                    json.dumps(
                        {
                            "source": str(src),
                            "target": str(t_sac),
                            "edits": [{"id": "E1", "find": find_s, "replace": rep_s, "match": "one", "expected_count": 1}],
                            "checks": {"sacred_lines": [{"file": str(src), "position": pos_name}]},
                        }
                    ),
                    encoding="utf-8",
                )
                r_sac = run_python(script, ["--edits", str(o_sac), "--no-diff"], cwd=self.repo_root)
                assert_no_traceback(self, r_sac, f"sacred {pos_name}")
                self.assertEqual(r_sac.returncode, 1, f"Mutating {pos_name} must fail")
                self.assertFalse(t_sac.exists(), f"Target must not be written when {pos_name} mutated")

            # (c) invalid regex "[unclosed" fails cleanly
            t_rx = root / "draft-rx.md"
            o_rx = root / "order-rx.json"
            o_rx.write_text(
                json.dumps(
                    {
                        "source": str(src),
                        "target": str(t_rx),
                        "edits": [base_edit],
                        "checks": {"forbidden_patterns": [{"pattern": "[unclosed", "regex": True, "scope": "story"}]},
                    }
                ),
                encoding="utf-8",
            )
            r_rx = run_python(script, ["--edits", str(o_rx), "--no-diff"], cwd=self.repo_root)
            assert_no_traceback(self, r_rx, "invalid regex")
            self.assertEqual(r_rx.returncode, 1, "Invalid regex must exit 1 cleanly")
            self.assertFalse(t_rx.exists())
            self.assertIn("invalid regex", (r_rx.stdout + "\n" + r_rx.stderr).lower())

            # (d) non-directory parent path clean refusal
            blocker = root / "not_a_dir"
            blocker.write_text("regular file", encoding="utf-8")
            o_nd = root / "order-nd.json"
            o_nd.write_text(
                json.dumps(
                    {
                        "source": str(src),
                        "target": str(blocker / "draft-v2.md"),
                        "edits": [base_edit],
                    }
                ),
                encoding="utf-8",
            )
            r_nd = run_python(script, ["--edits", str(o_nd), "--no-diff"], cwd=self.repo_root)
            assert_no_traceback(self, r_nd, "non-directory parent path")
            self.assertEqual(r_nd.returncode, 1, "Non-directory parent path must fail cleanly")
            self.assertIn("not a directory", (r_nd.stdout + "\n" + r_nd.stderr).lower())

    @e2e_test("T5-ADV-03", tier=5, feature="T5", features=("F9",))
    def test_t5_03_check_maps_description_limit_substring_collision_unclosed_shared_and_cross_skill_distance(self):
        script = self.require_file(".claude/skills/add-source/scripts/check_maps.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a_dir = root / ".claude" / "skills" / "alpha"
            b_dir = root / ".claude" / "skills" / "beta"
            (a_dir / "references").mkdir(parents=True)
            (b_dir / "references").mkdir(parents=True)
            (a_dir / "references" / "myth.md").write_text("# Myth\n\n## 1. Core\n", encoding="utf-8")
            (a_dir / "references" / "mythic.md").write_text("# Mythic\n\n## 1. Core\n", encoding="utf-8")
            (b_dir / "references" / "notes.md").write_text("# Notes\n\n## 1. Core\n", encoding="utf-8")

            long_desc = "a" * 1025
            (a_dir / "SKILL.md").write_text(
                f"---\nname: alpha\ndescription: {long_desc}\n---\n\n"
                "## Where to look, and when\n\n"
                "| Topic | File |\n|---|---|\n"
                "| Mythic notes | `mythic.md` |\n\n"
                "```mermaid\ngraph TD\n  A[mythic.md]\n```\n\n"
                "<!-- shared: shared-rule; carried by: alpha/SKILL.md -->\n"
                "Shared passage left unclosed.\n",
                encoding="utf-8",
            )
            padding = "x " * 45  # 90 chars > NEAR (80)
            (b_dir / "SKILL.md").write_text(
                "---\nname: beta\ndescription: Short valid description.\n---\n\n"
                "## Where to look, and when\n\n"
                "| Topic | File |\n|---|---|\n"
                "| Beta notes | `notes.md` |\n\n"
                "```mermaid\ngraph TD\n  B[notes.md]\n```\n\n"
                f"See alpha {padding}for `myth.md`.\n",
                encoding="utf-8",
            )

            bad = run_python(script, [str(root)], cwd=self.repo_root)
            assert_no_traceback(self, bad, "check_maps 4-problem run")
            self.assertEqual(bad.returncode, 1, f"Expected rc=1 with 4 injected problems, got:\n{bad.stdout}")
            out = bad.stdout
            self.assertIn("1025 characters (limit 1024)", out)
            self.assertIn("references/myth.md has no row", out)
            self.assertIn("references/myth.md has no node", out)
            self.assertIn("opening shared-passage marker", out)
            self.assertIn("mentions `myth.md`, which does not exist here", out)

            # Fix all 4 issues and assert TOTAL problems: 0
            (a_dir / "SKILL.md").write_text(
                "---\nname: alpha\ndescription: Short valid alpha description.\n---\n\n"
                "## Where to look, and when\n\n"
                "| Topic | File |\n|---|---|\n"
                "| Mythic notes | `mythic.md` |\n"
                "| Myth notes | `myth.md` |\n\n"
                "```mermaid\ngraph TD\n  A[mythic.md] --> M[myth.md]\n```\n\n"
                "<!-- shared: shared-rule; carried by: alpha/SKILL.md -->\n"
                "Shared passage properly closed.\n"
                "<!-- /shared -->\n",
                encoding="utf-8",
            )
            (b_dir / "SKILL.md").write_text(
                "---\nname: beta\ndescription: Short valid description.\n---\n\n"
                "## Where to look, and when\n\n"
                "| Topic | File |\n|---|---|\n"
                "| Beta notes | `notes.md` |\n\n"
                "```mermaid\ngraph TD\n  B[notes.md]\n```\n\n"
                "See the alpha skill's `myth.md`.\n",
                encoding="utf-8",
            )
            good = run_python(script, [str(root)], cwd=self.repo_root)
            assert_no_traceback(self, good, "check_maps fixed run")
            self.assertEqual(good.returncode, 0, good.stdout + "\n" + good.stderr)
            self.assertIn("TOTAL problems: 0", good.stdout)

    @e2e_test("T5-ADV-04", tier=5, feature="T5", features=("F2",))
    def test_t5_04_overlap_check_curly_evasion_title_boundary_and_sources_raw_exclusion(self):
        script = self.require_file(".claude/skills/add-source/scripts/overlap_check.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "source.txt"
            src.write_text(
                "The travellers can't cross the old stone bridge - before midnight when the fog rises.\n"
                "Critics study in Once Upon a Time in the West the quiet lantern burns bright.\n",
                encoding="utf-8",
            )

            # (a) Curly apostrophe + em-dash evasion must still be caught (rc=1)
            curly = root / "evasion.md"
            curly.write_text("They can\u2019t cross the old stone bridge \u2014 before midnight.\n", encoding="utf-8")
            r_curly = run_python(script, [str(src), str(curly)], cwd=self.repo_root)
            assert_no_traceback(self, r_curly, "overlap_check curly/em-dash")
            self.assertEqual(r_curly.returncode, 1, f"Curly/em-dash 8-word copy must be caught:\n{r_curly.stdout}")

            # (b) Exact MOST_WORDS_BESIDE_A_TITLE = 3 boundary (+2 words PASS, +3 words FAIL)
            ok_title = root / "title_plus_2.md"
            ok_title.write_text("in Once Upon a Time in the West the\n", encoding="utf-8")
            r_ok = run_python(script, [str(src), str(ok_title)], cwd=self.repo_root)
            assert_no_traceback(self, r_ok, "overlap_check title + 2 words")
            self.assertEqual(r_ok.returncode, 0, f"Registered title + 2 extra words must pass:\n{r_ok.stdout}")

            bad_title = root / "title_plus_3.md"
            bad_title.write_text("in Once Upon a Time in the West the quiet\n", encoding="utf-8")
            r_bad = run_python(script, [str(src), str(bad_title)], cwd=self.repo_root)
            assert_no_traceback(self, r_bad, "overlap_check title + 3 words")
            self.assertEqual(r_bad.returncode, 1, f"Registered title + 3 extra words must fail:\n{r_bad.stdout}")

            # (c) sources/raw/ exclusion when scanning a folder
            mini = root / "mini_repo"
            (mini / "sources" / "raw").mkdir(parents=True)
            (mini / "sources" / "raw" / "book.txt").write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
            (mini / "clean.md").write_text("Completely original winter mountain notes.\n", encoding="utf-8")
            r_raw = run_python(script, [str(src), str(mini)], cwd=self.repo_root)
            assert_no_traceback(self, r_raw, "overlap_check sources/raw exclusion")
            self.assertEqual(r_raw.returncode, 0, f"sources/raw/ should be excluded:\n{r_raw.stdout}")

    @e2e_test("T5-ADV-05", tier=5, feature="T5", features=("F2",))
    def test_t5_05_check_frozen_files_symlinks_traversal_duplicates_malformed_and_add_refusal(self):
        script = self.require_file(".claude/skills/error-correction/scripts/check_frozen_files.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "repo"
            ec_dir = repo / ".claude" / "skills" / "error-correction"
            src_dir = repo / "sources"
            ec_dir.mkdir(parents=True)
            src_dir.mkdir(parents=True)

            theory = src_dir / "t.md"
            theory.write_text("# Frozen Theory\n\nOriginal immutable text.\n", encoding="utf-8")
            digest = sha256_file(theory)
            manifest = ec_dir / "frozen-files.txt"
            valid_line = f"{digest}  sources/t.md  added abc1234\n"
            manifest.write_text(valid_line, encoding="utf-8")

            # Baseline valid repo passes
            base = run_python(script, [str(repo)], cwd=self.repo_root)
            assert_no_traceback(self, base, "check_frozen_files baseline")
            self.assertEqual(base.returncode, 0, base.stdout + "\n" + base.stderr)

            # (a) Symlinked frozen target refused
            ext_theory = root / "outside_theory.md"
            ext_theory.write_text(theory.read_text(encoding="utf-8"), encoding="utf-8")
            theory.unlink()
            os.symlink(ext_theory, theory)
            r_sym_t = run_python(script, [str(repo)], cwd=self.repo_root)
            assert_no_traceback(self, r_sym_t, "symlinked frozen target")
            self.assertEqual(r_sym_t.returncode, 1)
            self.assertIn("link", r_sym_t.stdout.lower())
            theory.unlink()
            theory.write_text(ext_theory.read_text(encoding="utf-8"), encoding="utf-8")

            # (b) Symlinked frozen-files.txt refused
            ext_manifest = root / "outside_manifest.txt"
            ext_manifest.write_text(valid_line, encoding="utf-8")
            manifest.unlink()
            os.symlink(ext_manifest, manifest)
            r_sym_m = run_python(script, [str(repo)], cwd=self.repo_root)
            assert_no_traceback(self, r_sym_m, "symlinked frozen-files.txt")
            self.assertEqual(r_sym_m.returncode, 1)
            self.assertIn("link", r_sym_m.stdout.lower())
            manifest.unlink()

            # (c) Path-traversal entry ../outside.md refused
            manifest.write_text(valid_line + f"{digest}  ../outside.md  added abc1234\n", encoding="utf-8")
            r_trav = run_python(script, [str(repo)], cwd=self.repo_root)
            assert_no_traceback(self, r_trav, "path traversal manifest entry")
            self.assertEqual(r_trav.returncode, 1)
            self.assertIn("not a valid relative path", r_trav.stdout.lower())

            # (d) Duplicate entry + malformed manifest line both caught
            manifest.write_text(valid_line + valid_line + "bad_digest  sources/t.md\n", encoding="utf-8")
            r_dup = run_python(script, [str(repo)], cwd=self.repo_root)
            assert_no_traceback(self, r_dup, "duplicate & malformed lines")
            self.assertEqual(r_dup.returncode, 1)
            self.assertIn("listed 2 times", r_dup.stdout.lower())
            self.assertIn("not 'fingerprint  path  added commit'", r_dup.stdout.lower())

            # (e) --add refuses to refingerprint an existing frozen file & leaves manifest unchanged
            manifest.write_text(valid_line, encoding="utf-8")
            before_bytes = manifest.read_bytes()
            r_add = run_python(script, ["--add", str(theory), str(repo)], cwd=self.repo_root)
            assert_no_traceback(self, r_add, "check_frozen_files --add existing")
            self.assertNotEqual(r_add.returncode, 0, "--add must refuse refingerprinting existing file")
            self.assertIn("never refingerprinted", (r_add.stdout + "\n" + r_add.stderr).lower())
            self.assertEqual(manifest.read_bytes(), before_bytes, "Manifest must remain unchanged on refused --add")

    @e2e_test("T5-ADV-06", tier=5, feature="T5", features=("F2",))
    def test_t5_06_check_owner_quotes_live_parity_and_six_negative_attacks(self):
        script = self.require_file(".claude/skills/error-correction/scripts/check_owner_quotes.py")
        live = run_python(script, [str(self.repo_root)], cwd=self.repo_root)
        assert_no_traceback(self, live, "check_owner_quotes live")
        self.assertEqual(live.returncode, 0, live.stdout + "\n" + live.stderr)
        self.assertIn("TOTAL problems: 0", live.stdout)
        m = re.search(r"(\d+)\s+quotations match their theory word for word", live.stdout)
        self.assertIsNotNone(m, f"Missing matched quotation count in stdout:\n{live.stdout}")
        self.assertGreaterEqual(int(m.group(1)), 100, "Expected >= 100 verified owner quotations")

        with tempfile.TemporaryDirectory() as tmp:
            sheet = Path(tmp) / "adversarial-terms.md"
            long_bond = (
                "Its central claim is that audiences don't care about characters "
                "because of their traits. They care because of the relationship"
            )
            sheet.write_text(
                "# Adversarial Quote Probes\n\n"
                "1. \u201cThe bond is never a promise.\u201d (Bond, Part 1)\n"
                "2. \u201cThe bond is a promise.\u201d (Gap, Part 1)\n"
                f"3. \u201c{long_bond}\u201d (Bond, Intro)\n"
                '4. "Not a real Bond quotation at all." (Bond, Part 1)\n'
                "> Not a real Gap blockquote at all. (Gap, Part 1)\n"
                "6. \u201cThe bond is a promise.\u201d\n",
                encoding="utf-8",
            )
            neg = run_python(script, [str(self.repo_root), str(sheet)], cwd=self.repo_root)
            assert_no_traceback(self, neg, "check_owner_quotes 6 negative attacks")
            self.assertEqual(neg.returncode, 1, f"Expected rc=1 on 6 bad quotes:\n{neg.stdout}")
            self.assertIn("TOTAL problems: 6", neg.stdout)
            self.assertIn("it is in the Bond theory", neg.stdout)
            self.assertIn("keep it to 15", neg.stdout)
            self.assertIn("has no theory named after it", neg.stdout)

    @e2e_test("T5-ADV-07", tier=5, feature="T5", features=("F5", "F10"))
    def test_t5_07_unseen_orchard_archived_status_mtime_resilience_jargon_and_spoiler_isolation(self):
        wf = self.require_file("scripts/workflow_tool.py")

        # (a) Live status unseen-orchard --json passes
        live = run_python(wf, ["status", "unseen-orchard", "--json"], cwd=self.repo_root)
        assert_no_traceback(self, live, "live status unseen-orchard")
        self.assertEqual(live.returncode, 0, live.stdout + "\n" + live.stderr)
        data = parse_json_stdout(self, live, ("ok", "errors", "mode"), "live status unseen-orchard")
        self.assertTrue(data["ok"], data)
        self.assertEqual(data["errors"], [], data)
        self.assertEqual(data["mode"], "revise-draft")

        with tempfile.TemporaryDirectory() as tmp:
            pdir = Path(tmp) / "projects"
            uo_copy = pdir / "unseen-orchard"
            copy_dir_for_mutation(self.require_dir("projects/unseen-orchard"), uo_copy)

            # (b) Reversed mtime on archived copy (draft-v1 +100ms newer than draft-v8) STILL passes
            v8 = uo_copy / "draft-v8-part1.md"
            v1 = uo_copy / "draft-v1-part1.md"
            v8_ns = v8.stat().st_mtime_ns
            os.utime(v1, ns=(v8_ns + 100_000_000, v8_ns + 100_000_000))
            rev = run_python(wf, ["status", "unseen-orchard", "--projects-dir", str(pdir), "--json"], cwd=self.repo_root)
            assert_no_traceback(self, rev, "archived reversed mtime status")
            self.assertEqual(rev.returncode, 0, rev.stdout + "\n" + rev.stderr)
            rev_j = parse_json_stdout(self, rev, ("ok", "errors"), "archived reversed mtime")
            self.assertTrue(rev_j["ok"], rev_j)

            # (c) Deleting active artifact draft-v8-part1.md STILL fails on archived copy
            v8.unlink()
            miss = run_python(wf, ["status", "unseen-orchard", "--projects-dir", str(pdir), "--json"], cwd=self.repo_root)
            assert_no_traceback(self, miss, "archived missing active artifact")
            self.assertEqual(miss.returncode, 1, "Deleted active artifact must still fail status")
            miss_j = parse_json_stdout(self, miss, ("ok", "errors"), "archived missing active artifact")
            self.assertFalse(miss_j["ok"])
            self.assertTrue(any("Active artifact invalid" in e for e in miss_j["errors"]), miss_j["errors"])

            # (d) Non-archived workspace missing NOTES.md STILL fails
            init_r = run_python(
                wf,
                ["init", "non-arch-test", "--mode", "new-story", "--request", "Short winter story", "--projects-dir", str(pdir)],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, init_r, "init non-arch-test")
            self.assertEqual(init_r.returncode, 0, init_r.stderr)
            notes_p = pdir / "non-arch-test" / "NOTES.md"
            self.assertTrue(notes_p.is_file(), f"init did not create {notes_p}")
            notes_p.unlink()
            na = run_python(wf, ["status", "non-arch-test", "--projects-dir", str(pdir), "--json"], cwd=self.repo_root)
            assert_no_traceback(self, na, "non-archived missing NOTES.md")
            self.assertEqual(na.returncode, 1)
            na_j = parse_json_stdout(self, na, ("ok", "errors"), "non-archived missing NOTES.md")
            self.assertFalse(na_j["ok"])
            self.assertIn("Missing NOTES.md.", na_j["errors"])

        # (e) check-jargon on projects/unseen-orchard/{STATE,README}.md -> 0 violations
        cj = run_python(
            wf,
            [
                "check-jargon",
                str(self.require_file("projects/unseen-orchard/STATE.md")),
                str(self.require_file("projects/unseen-orchard/README.md")),
                "--json",
            ],
            cwd=self.repo_root,
        )
        assert_no_traceback(self, cj, "check-jargon unseen-orchard docs")
        self.assertEqual(cj.returncode, 0, cj.stdout + "\n" + cj.stderr)
        cj_j = parse_json_stdout(self, cj, ("ok", "violations"), "check-jargon unseen-orchard")
        self.assertTrue(cj_j["ok"])
        self.assertEqual(cj_j["violations"], [])

        # (f) Cross-repo 8-word shingle spoiler isolation
        draft_shingles = set()
        for part in ("draft-v8-part1.md", "draft-v8-part2.md", "draft-v8-part3.md"):
            draft_shingles |= _shingle_set(self.require_file(f"projects/unseen-orchard/{part}").read_text(encoding="utf-8"), 8)
        self.assertGreater(len(draft_shingles), 100)
        for rel in (
            "README.md",
            "CLAUDE.md",
            "WORKFLOW.md",
            "CONTEXT.md",
            "docs/research-foundations.md",
            "projects/README.md",
            "projects/unseen-orchard/README.md",
            "projects/unseen-orchard/STATE.md",
        ):
            doc_shingles = _shingle_set(self.require_file(rel).read_text(encoding="utf-8"), 8)
            overlap = draft_shingles & doc_shingles
            self.assertEqual(overlap, set(), f"Spoiler 8-word leak in {rel}: {list(overlap)[:3]}")

    @e2e_test("T5-ADV-08", tier=5, feature="T5", features=("F1", "F5"))
    def test_t5_08_check_repo_magic_bytes_symlink_manifest_and_adversarial_links(self):
        wf = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mini = root / "mini_repo"
            copy_repo_for_mutation(self.repo_root, mini, include_projects=True)

            def _run_check(ctx: str):
                proc = run_python(wf, ["check-repo", "--root", str(mini), "--json"], cwd=self.repo_root)
                assert_no_traceback(self, proc, ctx)
                return proc, parse_json_stdout(self, proc, ("ok", "checks", "errors"), ctx)

            base_p, base_j = _run_check("check-repo mini baseline")
            self.assertEqual(base_p.returncode, 0, base_j)
            self.assertTrue(base_j["ok"], base_j)

            # 1. Disguised PDF in .dat
            pdf_dat = mini / "docs" / "disguised_pdf.dat"
            pdf_dat.write_bytes(b"%PDF-1.7\n% disguised binary\n")
            p1, j1 = _run_check("disguised PDF")
            self.assertEqual(p1.returncode, 1)
            self.assertFalse(j1["checks"]["no_ebook_binaries"], j1)
            self.assertTrue(bool(j1["errors"]))
            pdf_dat.unlink()

            # 2. Disguised EPUB zip in .dat
            epub_dat = mini / "docs" / "disguised_epub.dat"
            epub_dat.write_bytes(b"PK\x03\x04" + b"\x00" * 26 + b"mimetypeapplication/epub+zip")
            p2, j2 = _run_check("disguised EPUB")
            self.assertEqual(p2.returncode, 1)
            self.assertFalse(j2["checks"]["no_ebook_binaries"], j2)
            self.assertTrue(bool(j2["errors"]))
            epub_dat.unlink()

            # 3. Symlinked frozen-files.txt
            fm = mini / ".claude" / "skills" / "error-correction" / "frozen-files.txt"
            ext_fm = root / "ext-frozen.txt"
            ext_fm.write_bytes(fm.read_bytes())
            fm.unlink()
            os.symlink(ext_fm, fm)
            p3, j3 = _run_check("symlinked frozen-files.txt")
            self.assertEqual(p3.returncode, 1)
            self.assertFalse(j3["checks"]["frozen_theories"], j3)
            self.assertTrue(bool(j3["errors"]))
            fm.unlink()
            fm.write_bytes(ext_fm.read_bytes())

            # 4-6. Adversarial markdown links: protocol-relative, path traversal, hidden .git/HEAD
            (mini / ".git").mkdir(exist_ok=True)
            (mini / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
            bad_doc = mini / "docs" / "adv_link.md"
            for label, md_link in (
                ("protocol-relative", "[bad](//evil.com/payload)"),
                ("path-traversal", "[escape](../../../../etc/passwd)"),
                ("hidden-git", "[git](../.git/HEAD)"),
            ):
                bad_doc.write_text(f"# Link Test\n\nSee {md_link}.\n", encoding="utf-8")
                pl, jl = _run_check(f"bad link {label}")
                self.assertEqual(pl.returncode, 1, f"{label} must fail check-repo")
                self.assertFalse(jl["checks"]["markdown_links"], f"{label}: {jl}")
                self.assertTrue(bool(jl["errors"]))
            bad_doc.unlink()

    @e2e_test("T5-ADV-09", tier=5, feature="T5", features=("F5", "F9"))
    def test_t5_09_clean_view_edge_cases_idempotence_and_check_jargon_overlap_softwrap_binary(self):
        wf = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "raw.md"
            raw.write_text(
                "# Lantern Shift\n\n"
                "Maren tightened the pin [from: stage 06 [beat 2]] before dawn.\n\n"
                "*Maren watched the frost [from: 01]*\n\n"
                "<!-- internal\nmulti-line note\n-->\n\n"
                "```markdown\n"
                "## Verify\n"
                "- keep me inside fence\n"
                "```\n\n"
                "## <!-- x --> Verify\n\n"
                "- stripped verify note\n\n"
                "## Epilogue\n\n"
                "Final epilogue sentence.\n",
                encoding="utf-8",
            )
            c1 = root / "clean1.md"
            c2 = root / "clean2.md"
            r1 = run_python(wf, ["clean-view", str(raw), "--output", str(c1)], cwd=self.repo_root)
            assert_no_traceback(self, r1, "clean-view pass 1")
            self.assertEqual(r1.returncode, 0, r1.stderr)
            self.assertTrue(c1.is_file(), f"clean-view pass 1 did not create {c1}")
            r2 = run_python(wf, ["clean-view", str(c1), "--output", str(c2)], cwd=self.repo_root)
            assert_no_traceback(self, r2, "clean-view pass 2")
            self.assertEqual(r2.returncode, 0, r2.stderr)
            self.assertTrue(c2.is_file(), f"clean-view pass 2 did not create {c2}")

            c1_bytes = c1.read_bytes()
            self.assertEqual(c1_bytes, c2.read_bytes(), "clean-view must be strictly byte-for-byte idempotent")
            txt = c1.read_text(encoding="utf-8")
            self.assertIn("keep me inside fence", txt)
            self.assertIn("## Epilogue", txt)
            self.assertIn("Final epilogue sentence.", txt)
            self.assertIn("*Maren watched the frost*", txt)
            for forbidden in ("[from:", "<!--", "multi-line note", "stripped verify note"):
                self.assertNotIn(forbidden, txt)

            # check-jargon longest-match non-double-counting ("standing: does not bear yet" -> exact 1)
            ov = root / "overlap.md"
            ov.write_text("The draft has standing: does not bear yet in act one.\n", encoding="utf-8")
            r_ov = run_python(wf, ["check-jargon", str(ov), "--json"], cwd=self.repo_root)
            assert_no_traceback(self, r_ov, "check-jargon longest match")
            self.assertEqual(r_ov.returncode, 1)
            ov_j = parse_json_stdout(self, r_ov, ("ok", "violations"), "check-jargon longest match")
            self.assertEqual(len(ov_j["violations"]), 1, f"Expected exact 1 longest-match violation: {ov_j}")

            # check-jargon soft-wrapped departure\n> gap
            sw = root / "softwrap.md"
            sw.write_text("> Notice the departure\n> gap on page two.\n", encoding="utf-8")
            r_sw = run_python(wf, ["check-jargon", str(sw), "--json"], cwd=self.repo_root)
            assert_no_traceback(self, r_sw, "check-jargon soft-wrapped")
            self.assertEqual(r_sw.returncode, 1)
            sw_j = parse_json_stdout(self, r_sw, ("ok", "violations"), "check-jargon soft-wrapped")
            self.assertGreaterEqual(len(sw_j["violations"]), 1)

            # check-jargon invalid UTF-8 bytes -> clean JSON error, zero traceback
            bad_utf8 = root / "invalid_utf8.md"
            bad_utf8.write_bytes(b"\xff\xfe\x00invalid")
            r_bin = run_python(wf, ["check-jargon", str(bad_utf8), "--json"], cwd=self.repo_root)
            assert_no_traceback(self, r_bin, "check-jargon invalid utf8")
            self.assertEqual(r_bin.returncode, 1)
            bin_j = parse_json_stdout(self, r_bin, ("ok", "errors"), "check-jargon invalid utf8")
            self.assertFalse(bin_j["ok"])
            self.assertTrue(bool(bin_j["errors"]))

    @e2e_test("T5-ADV-10", tier=5, feature="T5", features=("F5", "F8"))
    def test_t5_10_diff_edits_symlink_escape_pipe_sanitization_noop_and_append_preservation(self):
        wf = self.require_file("scripts/workflow_tool.py")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pdir = root / "projects"
            r_init = run_python(
                wf,
                ["init", "pipe-safe", "--mode", "new-story", "--request", "Winter ferry story", "--projects-dir", str(pdir)],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, r_init, "init pipe-safe")
            self.assertEqual(r_init.returncode, 0, r_init.stderr)

            proj = pdir / "pipe-safe"
            st_p = proj / "STATE.md"
            self.assertTrue(st_p.is_file(), f"init did not create {st_p}")
            st_p.write_text(
                re.sub(r"(\*\*Current Stage\*\*:\s*).+", r"\g<1>09 | revision", st_p.read_text(encoding="utf-8")),
                encoding="utf-8",
            )
            ho = proj / "handed-over"
            ho.mkdir(exist_ok=True)
            deliv = proj / "deliverables"
            deliv.mkdir(exist_ok=True)

            base_text = "Cold water lapped the dock [from: 06 | step 2] while the bell rang.\n"
            (ho / "draft-v1.md").write_text(base_text, encoding="utf-8")
            (deliv / "draft-v1.md").write_text(base_text, encoding="utf-8")

            owner_edits = root / "owner-edits.md"
            existing_row = "| 2026-01-01 | prior | 06-scenes | `deliverables/old.md` | reworded | none | *watching* |"
            owner_edits.write_text(
                "# Your edits to stage outputs\n\n"
                "| Date | Project | Stage | File | Kind | Marker | Status |\n"
                "|---|---|---|---|---|---|---|\n"
                + existing_row
                + "\n",
                encoding="utf-8",
            )
            before_noop = owner_edits.read_text(encoding="utf-8")

            # (a) No-op safety when baseline == deliverable
            r_noop = run_python(
                wf,
                ["diff-edits", "pipe-safe", "--projects-dir", str(pdir), "--owner-edits", str(owner_edits)],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, r_noop, "diff-edits noop")
            self.assertEqual(r_noop.returncode, 0, r_noop.stderr)
            self.assertTrue(owner_edits.is_file(), f"diff-edits noop missing {owner_edits}")
            self.assertEqual(owner_edits.read_text(encoding="utf-8"), before_noop, "No-op must not append rows")

            # (b) External symlink ignored + pipe characters sanitized + pre-existing row preserved
            ext_secret = root / "external_secret.md"
            ext_secret.write_text("SECRET EXTERNAL CONTENT\n", encoding="utf-8")
            os.symlink(ext_secret, ho / "escape.md")
            (deliv / "escape.md").write_text("DIFFERENT DELIVERABLE TEXT\n", encoding="utf-8")
            (deliv / "draft-v1.md").write_text(
                "Cold water lapped the timber pier while the iron bell rang twice.\n",
                encoding="utf-8",
            )

            r_diff = run_python(
                wf,
                ["diff-edits", "pipe-safe", "--projects-dir", str(pdir), "--owner-edits", str(owner_edits)],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, r_diff, "diff-edits symlink + pipes")
            self.assertEqual(r_diff.returncode, 0, r_diff.stderr)
            self.assertTrue(owner_edits.is_file(), f"diff-edits missing {owner_edits}")
            after_lines = owner_edits.read_text(encoding="utf-8").splitlines()
            self.assertIn(existing_row, after_lines, "Pre-existing row must be preserved append-only")
            data_rows = [ln for ln in after_lines if ln.startswith("| 20")]
            self.assertEqual(len(data_rows), 2, f"Expected existing row + 1 new row, got:\n{data_rows}")
            new_row = data_rows[1]
            self.assertNotIn("escape.md", "\n".join(after_lines), "Symlink pointing outside workspace must be ignored")
            self.assertEqual(new_row.count("|"), 8, f"Sanitized 7-column row must have exact 8 pipes: {new_row}")
            self.assertIn("09 / revision", new_row)
            self.assertIn("[from: 06 / step 2]", new_row)

    @e2e_test("T5-ADV-11", tier=5, feature="T5", features=("F8",))
    def test_t5_11_stage_08_per_file_four_lens_clean_view_and_case_10_11_parity(self):
        lenses = (
            (r"goal\s+check", "Goal Check"),
            (r"(?:cold|first[- ]time)(?:[\s-]+first[- ]time)?\s+reader", "Cold Reader"),
            (r"craft.*counterfactual|counterfactual", "Craft & Counterfactual"),
            (r"plain[- ]language.*(?:why[- ]not|contrastive)", "Plain-Language & Contrastive-Why"),
        )
        for rel in ("stages/08-critique/CONTEXT.md", "stages/08-critique/references/critique-rounds.md"):
            txt = self.require_file(rel).read_text(encoding="utf-8")
            self.assertIn("clean-view", txt, f"{rel} missing clean-view")
            for pat, label in lenses:
                self.assertRegex(txt, rf"(?i){pat}", f"{rel} missing lens '{label}'")
            self.assertRegex(
                txt,
                r"(?i)nothing\s+important\s+wrong|no\s+important\s+fault|sound[- ]scene|case\s+10",
                f"{rel} missing Case 10 sound-scene protection",
            )
            self.assertRegex(
                txt,
                r"(?i)order[- ]neutral|chronolog|case\s+11",
                f"{rel} missing Case 11 order-neutral comparison",
            )

    @e2e_test("T5-ADV-12", tier=5, feature="T5", features=("F7", "F8"))
    def test_t5_12_dynamic_cli_subcommand_flag_parity_and_stage_handoff_chain(self):
        wf = self.require_file("scripts/workflow_tool.py")
        ae = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")
        st = self.require_file("scripts/screenplay_tool.py")

        # Discover valid subcommands and flags dynamically from --help
        h_wf = run_python(wf, ["--help"], cwd=self.repo_root)
        assert_no_traceback(self, h_wf, "workflow_tool --help")
        self.assertEqual(h_wf.returncode, 0, h_wf.stderr)
        m_sub = re.search(r"\{([a-z0-9,-]+)\}", h_wf.stdout)
        self.assertIsNotNone(m_sub, f"Could not parse workflow_tool subcommands from:\n{h_wf.stdout}")
        subcmds = set(m_sub.group(1).split(","))
        self.assertGreaterEqual(len(subcmds), 8)

        sub_flags = {}
        for cmd in sorted(subcmds):
            hc = run_python(wf, [cmd, "--help"], cwd=self.repo_root)
            assert_no_traceback(self, hc, f"workflow_tool {cmd} --help")
            self.assertEqual(hc.returncode, 0, hc.stderr)
            sub_flags[cmd] = _extract_cli_flags(hc.stdout) | {"--help"}

        h_st = run_python(st, ["--help"], cwd=self.repo_root)
        assert_no_traceback(self, h_st, "screenplay_tool --help")
        self.assertEqual(h_st.returncode, 0, h_st.stderr)
        m_st_sub = re.search(r"\{([a-z0-9,-]+)\}", h_st.stdout)
        self.assertIsNotNone(m_st_sub, f"Could not parse screenplay_tool subcommands from:\n{h_st.stdout}")
        st_subcmds = set(m_st_sub.group(1).split(","))
        st_sub_flags = {}
        for cmd in sorted(st_subcmds):
            hsc = run_python(st, [cmd, "--help"], cwd=self.repo_root)
            assert_no_traceback(self, hsc, f"screenplay_tool {cmd} --help")
            self.assertEqual(hsc.returncode, 0, hsc.stderr)
            st_sub_flags[cmd] = _extract_cli_flags(hsc.stdout) | {"--help"}

        h_ae = run_python(ae, ["--help"], cwd=self.repo_root)
        assert_no_traceback(self, h_ae, "apply_exact_edits --help")
        self.assertEqual(h_ae.returncode, 0, h_ae.stderr)
        ae_flags = _extract_cli_flags(h_ae.stdout) | {"--help"}

        doc_paths = [
            self.require_file("README.md"),
            self.require_file("CLAUDE.md"),
            self.require_file("WORKFLOW.md"),
            self.require_file("CONTEXT.md"),
            self.require_file("docs/research-foundations.md"),
            self.require_file("projects/README.md"),
        ] + sorted(self.require_dir("stages").rglob("*.md"))

        bad_citations = []
        wf_seen = 0
        ae_seen = 0
        st_seen = 0
        for dp in doc_paths:
            rel = dp.relative_to(self.repo_root).as_posix()
            txt = dp.read_text(encoding="utf-8")
            for tail in _extract_doc_command_invocations(txt, "workflow_tool.py"):
                if not tail or tail.startswith((")", ".", ",", ";", ":")):
                    continue
                toks = tail.split()
                cmd = toks[0].strip("`'\".,;:")
                if cmd in ("--help", "-h"):
                    continue
                if cmd.startswith("<"):
                    continue
                wf_seen += 1
                if cmd not in subcmds:
                    bad_citations.append(f"{rel}: unknown workflow_tool subcommand {cmd!r} in {tail!r}")
                    continue
                for fl in re.findall(r"(?<![A-Za-z0-9-])(--[a-z][a-z0-9-]*)", tail):
                    if fl not in sub_flags[cmd]:
                        bad_citations.append(f"{rel}: unknown workflow_tool {cmd} flag {fl!r} in {tail!r}")
            for tail in _extract_doc_command_invocations(txt, "screenplay_tool.py"):
                if not tail or tail.startswith((")", ".", ",", ";", ":")):
                    continue
                toks = tail.split()
                cmd = toks[0].strip("`'\".,;:")
                if cmd in ("--help", "-h") or cmd.startswith("<"):
                    continue
                st_seen += 1
                if cmd not in st_subcmds:
                    bad_citations.append(f"{rel}: unknown screenplay_tool subcommand {cmd!r} in {tail!r}")
                    continue
                for fl in re.findall(r"(?<![A-Za-z0-9-])(--[a-z][a-z0-9-]*)", tail):
                    if fl not in st_sub_flags[cmd]:
                        bad_citations.append(f"{rel}: unknown screenplay_tool {cmd} flag {fl!r} in {tail!r}")
            for tail in _extract_doc_command_invocations(txt, "apply_exact_edits.py"):
                if not tail or tail.startswith((")", ".", ",", ";", ":")):
                    continue
                ae_seen += 1
                for fl in re.findall(r"(?<![A-Za-z0-9-])(--[a-z][a-z0-9-]*)", tail):
                    if fl not in ae_flags:
                        bad_citations.append(f"{rel}: unknown apply_exact_edits flag {fl!r} in {tail!r}")

        self.assertGreater(wf_seen, 10, "Expected >= 10 workflow_tool.py doc invocations")
        self.assertGreater(ae_seen, 2, "Expected >= 2 apply_exact_edits.py doc invocations")
        self.assertGreater(st_seen, 2, "Expected >= 2 screenplay_tool.py doc invocations")
        self.assertEqual(bad_citations, [], "CLI doc-vs-code mismatches:\n" + "\n".join(bad_citations))

        # Verify all 10/10 stage CONTEXT.md worksheet links and 01->02->...->09->10->08 handoff chain
        for idx, stg in enumerate(EXPECTED_STAGES):
            s_dir = self.require_dir(f"stages/{stg}")
            ctx_txt = self.require_file(f"stages/{stg}/CONTEXT.md").read_text(encoding="utf-8")
            refs = sorted(p.name for p in (s_dir / "references").glob("*.md"))
            self.assertTrue(bool(refs), f"Stage {stg} has no references/*.md worksheet")
            for ref_name in refs:
                self.assertIn(ref_name, ctx_txt, f"stages/{stg}/CONTEXT.md does not link {ref_name}")
            expected_next = EXPECTED_STAGES[idx + 1] if idx + 1 < len(EXPECTED_STAGES) else "08-critique"
            self.assertIn(expected_next, ctx_txt, f"stages/{stg}/CONTEXT.md missing handoff to {expected_next}")

    @e2e_test("T5-ADV-13", tier=5, feature="T5", features=("F6", "F9"))
    def test_t5_13_zero_jargon_templates_and_research_plus_shared_reply_check_parity(self):
        wf = self.require_file("scripts/workflow_tool.py")
        targets = [str(self.require_file(p)) for p in CANONICAL_TEMPLATES]
        targets.append(str(self.require_file("docs/research-foundations.md")))

        res = run_python(wf, ["check-jargon", *targets, "--json"], cwd=self.repo_root)
        assert_no_traceback(self, res, "check-jargon templates + research-foundations")
        self.assertEqual(res.returncode, 0, res.stdout + "\n" + res.stderr)
        data = parse_json_stdout(self, res, ("ok", "violations"), "check-jargon templates + research")
        self.assertTrue(data["ok"], data)
        self.assertEqual(data["violations"], [], data["violations"])

        # Shared reply-check block must be non-empty and byte-for-byte identical across all 5 craft SKILL.md files
        shared_re = re.compile(r"(<!-- shared: reply-check;[^>]*-->.*?<!-- /shared -->)", flags=re.S)
        blocks = {}
        for sk in CRAFT_SKILLS:
            txt = self.require_file(f".claude/skills/{sk}/SKILL.md").read_text(encoding="utf-8")
            m = shared_re.search(txt)
            self.assertIsNotNone(m, f".claude/skills/{sk}/SKILL.md missing shared reply-check block")
            body = m.group(1)
            self.assertGreater(len(body), 100, f"Shared reply-check block in {sk} unexpectedly short")
            blocks[sk] = body
        unique_blocks = set(blocks.values())
        self.assertEqual(len(unique_blocks), 1, f"Shared reply-check blocks diverged across craft skills: {list(blocks)}")

    @e2e_test("T5-ADV-14", tier=5, feature="T5", features=("F9",))
    def test_t5_14_plain_language_guide_and_jargon_rules_bidirectional_runtime_parity(self):
        wf = self.require_file("scripts/workflow_tool.py")
        guide_txt = self.require_file("stages/plain-language-guide.md").read_text(encoding="utf-8")
        gmap = _parse_guide_table(guide_txt)
        self.assertEqual(len(JARGON_RULE_PROBES), 40)

        missing_from_guide = []
        for probe, keys in JARGON_RULE_PROBES:
            matched = [k for k in keys if k in gmap and len(gmap[k]) >= 15]
            if not matched:
                missing_from_guide.append(f"{probe!r} (expected one of {keys})")
        self.assertEqual(
            missing_from_guide,
            [],
            "JARGON_RULES entries missing substantive (>=15 char) rows in stages/plain-language-guide.md:\n"
            + "\n".join(missing_from_guide),
        )

        with tempfile.TemporaryDirectory() as tmp:
            probe_file = Path(tmp) / "all_40_jargon.md"
            probe_file.write_text("\n".join(p for p, _ in JARGON_RULE_PROBES) + "\n", encoding="utf-8")
            res = run_python(wf, ["check-jargon", str(probe_file), "--json"], cwd=self.repo_root)
            assert_no_traceback(self, res, "check-jargon 40 probes")
            self.assertEqual(res.returncode, 1)
            data = parse_json_stdout(self, res, ("ok", "violations"), "check-jargon 40 probes")
            self.assertFalse(data["ok"])
            flagged_lines = {v["line"] for v in data["violations"]}
            expected_lines = set(range(1, 41))
            self.assertEqual(
                flagged_lines,
                expected_lines,
                f"Missed jargon lines: {sorted(expected_lines - flagged_lines)}",
            )
            for v in data["violations"]:
                self.assertTrue(bool(v.get("suggestion", "").strip()), f"Empty suggestion on line {v['line']}")
                self.assertIn("(Guide:", v["suggestion"], f"Missing guide enrichment on line {v['line']}: {v}")

    @e2e_test("T5-ADV-15", tier=5, feature="T5", features=("F4", "F5"))
    def test_t5_15_templates_init_to_status_zero_placeholder_parity_all_four_modes(self):
        wf = self.require_file("scripts/workflow_tool.py")
        placeholder_re = re.compile(r"<(?!br\s*/?>|/br>|https?://|mailto:)[A-Za-z_.][A-Za-z0-9_./|,;:()?'\" -]*>|<\.\.\.>")
        core_files = ("STATE.md", "NOTES.md", "DECISIONS.md", "OPEN_QUESTIONS.md", "PROPOSALS.md", "SUMMARY.md", "request.md")
        core_dirs = ("artifacts", "critiques", "revisions", "deliverables")

        with tempfile.TemporaryDirectory() as tmp:
            pdir = Path(tmp) / "projects"
            for mode in ("new-story", "revise-draft", "craft-diagnosis", "compare-drafts", "story-to-screenplay"):
                slug = f"mode-{mode}"
                r_init = run_python(
                    wf,
                    [
                        "init",
                        slug,
                        "--mode",
                        mode,
                        "--request",
                        f"Test request for {mode} mode.",
                        "--projects-dir",
                        str(pdir),
                        "--run-mode",
                        "interactive",
                        "--spoiler-free",
                        "--chronology-known",
                        "--max-rounds",
                        "2",
                    ],
                    cwd=self.repo_root,
                )
                assert_no_traceback(self, r_init, f"init {mode}")
                self.assertEqual(r_init.returncode, 0, f"{mode}: {r_init.stdout}\n{r_init.stderr}")

                proj = pdir / slug
                for fn in core_files:
                    self.assertTrue((proj / fn).is_file(), f"{mode} missing {fn}")
                for dn in core_dirs:
                    self.assertTrue((proj / dn).is_dir(), f"{mode} missing {dn}/")

                st_txt = (proj / "STATE.md").read_text(encoding="utf-8")
                leftovers = placeholder_re.findall(st_txt)
                self.assertEqual(leftovers, [], f"{mode} STATE.md has leftover placeholders: {leftovers}")

                r_st = run_python(wf, ["status", slug, "--projects-dir", str(pdir), "--json"], cwd=self.repo_root)
                assert_no_traceback(self, r_st, f"status {mode}")
                self.assertEqual(r_st.returncode, 0, f"{mode}: {r_st.stdout}\n{r_st.stderr}")
                st_j = parse_json_stdout(self, r_st, ("ok", "errors", "mode", "max_rounds"), f"status {mode}")
                self.assertTrue(st_j["ok"], st_j)
                self.assertEqual(st_j["errors"], [], st_j)
                self.assertEqual(st_j["mode"], mode)
                self.assertEqual(st_j["max_rounds"], 2)

    @e2e_test("T5-ADV-16", tier=5, feature="T5", features=("F10",))
    def test_t5_16_worked_portfolio_exact_edit_replay_sacred_lines_clean_view_refs_and_critiques(self):
        wf = self.require_file("scripts/workflow_tool.py")
        ae = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")

        for slug in ("example-new-story", "example-draft-revision"):
            live_proj = self.require_dir(f"projects/{slug}")
            edits_path = live_proj / "revisions" / "round-1-edits.json"
            self.assertTrue(edits_path.is_file(), f"{slug} missing revisions/round-1-edits.json")
            committed_v2 = live_proj / "artifacts" / "draft-v2.md"
            committed_v2_sha = sha256_file(committed_v2)

            with tempfile.TemporaryDirectory() as tmp:
                stage_proj = Path(tmp) / slug
                copy_dir_for_mutation(live_proj, stage_proj)
                staged_v2 = stage_proj / "artifacts" / "draft-v2.md"
                staged_v2.unlink()

                # (a) Exact-edit replay produces byte-for-byte SHA-256 parity with draft-v2.md
                rep = run_python(
                    ae,
                    ["--edits", str(stage_proj / "revisions" / "round-1-edits.json"), "--no-diff"],
                    cwd=self.repo_root,
                )
                assert_no_traceback(self, rep, f"{slug} exact-edit replay")
                self.assertEqual(rep.returncode, 0, f"{slug}: {rep.stdout}\n{rep.stderr}")
                self.assertTrue(staged_v2.is_file())
                self.assertEqual(
                    sha256_file(staged_v2),
                    committed_v2_sha,
                    f"{slug} replayed draft-v2.md diverges from committed artifacts/draft-v2.md",
                )

                # (b) Every checks.sacred_lines entry appears verbatim in draft-v1, draft-v2, and deliverables/draft-v2
                order_data = json.loads(edits_path.read_text(encoding="utf-8"))
                sacred_specs = order_data.get("checks", {}).get("sacred_lines", [])
                self.assertGreaterEqual(len(sacred_specs), 2, f"{slug} must define sacred_lines")
                v1_txt = (live_proj / "artifacts" / "draft-v1.md").read_text(encoding="utf-8")
                v2_txt = committed_v2.read_text(encoding="utf-8")
                deliv_txt = (live_proj / "deliverables" / "draft-v2.md").read_text(encoding="utf-8")
                for spec in sacred_specs:
                    if isinstance(spec, str):
                        expected_line = spec
                    elif isinstance(spec, dict) and spec.get("position") == "first_story_line":
                        expected_line = extract_first_story_prose_line(v1_txt)
                    else:
                        self.fail(f"{slug}: unexpected sacred_lines spec {spec!r}")
                    self.assertTrue(bool(expected_line), f"{slug}: empty sacred line resolved")
                    for label, doc in (("draft-v1", v1_txt), ("draft-v2", v2_txt), ("deliverables/draft-v2", deliv_txt)):
                        self.assertIn(expected_line, doc, f"{slug} {label} missing sacred line: {expected_line!r}")

                # (c) clean-view byte-for-byte parity with clean-round-1, clean-round-2, deliverables/draft-v2 + idempotence
                for src_rel, expected_rels in (
                    ("artifacts/draft-v1.md", ("critiques/clean-round-1.md",)),
                    ("artifacts/draft-v2.md", ("critiques/clean-round-2.md", "deliverables/draft-v2.md")),
                ):
                    cv1 = Path(tmp) / f"{slug}_{Path(src_rel).stem}_c1.md"
                    cv2 = Path(tmp) / f"{slug}_{Path(src_rel).stem}_c2.md"
                    r1 = run_python(wf, ["clean-view", str(live_proj / src_rel), "--output", str(cv1)], cwd=self.repo_root)
                    assert_no_traceback(self, r1, f"{slug} clean-view {src_rel}")
                    self.assertEqual(r1.returncode, 0, r1.stderr)
                    self.assertTrue(cv1.is_file(), f"{slug} clean-view {src_rel} did not create {cv1}")
                    r2 = run_python(wf, ["clean-view", str(cv1), "--output", str(cv2)], cwd=self.repo_root)
                    assert_no_traceback(self, r2, f"{slug} clean-view idempotent {src_rel}")
                    self.assertEqual(r2.returncode, 0, r2.stderr)
                    self.assertTrue(cv2.is_file(), f"{slug} clean-view idempotent {src_rel} did not create {cv2}")
                    c1_sha = sha256_file(cv1)
                    self.assertEqual(c1_sha, sha256_file(cv2), f"{slug} {src_rel} clean-view not idempotent")
                    for erel in expected_rels:
                        self.assertEqual(
                            c1_sha,
                            sha256_file(live_proj / erel),
                            f"{slug} clean-view({src_rel}) differs from {erel}",
                        )

            # (d) Every backticked relative path in STATE.md exists on disk inside projects/<slug>/
            st_txt = (live_proj / "STATE.md").read_text(encoding="utf-8")
            cited = re.findall(r"`([A-Za-z0-9_./-]+\.(?:md|json|txt|fountain))`", st_txt)
            self.assertGreater(len(cited), 3, f"{slug} STATE.md cited too few paths")
            for rel_p in cited:
                exists = (live_proj / rel_p).is_file() or (live_proj / "artifacts" / rel_p).is_file()
                self.assertTrue(exists, f"{slug}/STATE.md cites missing path: {rel_p}")

            # (e) Direct check-jargon on all critiques/round-*.md -> rc=0, 0 violations
            rounds = sorted((live_proj / "critiques").glob("round-*.md"))
            self.assertGreaterEqual(len(rounds), 2, f"{slug} expected >= 2 critique round files")
            cj = run_python(wf, ["check-jargon", *[str(p) for p in rounds], "--json"], cwd=self.repo_root)
            assert_no_traceback(self, cj, f"{slug} check-jargon critiques")
            self.assertEqual(cj.returncode, 0, f"{slug}: {cj.stdout}\n{cj.stderr}")
            cj_j = parse_json_stdout(self, cj, ("ok", "violations"), f"{slug} check-jargon critiques")
            self.assertTrue(cj_j["ok"], cj_j)
            self.assertEqual(cj_j["violations"], [], cj_j["violations"])

    @e2e_test("T5-ADV-17", tier=5, feature="T5", features=("F3", "F5", "F10"))
    def test_t5_17_story_to_screenplay_portfolio_seeding_mtime_and_unit_suites(self):
        wf = self.require_file("scripts/workflow_tool.py")
        st = self.require_file("scripts/screenplay_tool.py")
        ae = self.require_file("stages/09-revision/scripts/apply_exact_edits.py")

        live_proj = self.require_dir("projects/example-story-to-screenplay")
        for subcmd in ("status", "validate-deliverable", "check-jargon"):
            target_arg = str(live_proj) if subcmd == "check-jargon" else "example-story-to-screenplay"
            proc = run_python(wf, [subcmd, target_arg, "--json"], cwd=self.repo_root)
            assert_no_traceback(self, proc, f"example-story-to-screenplay {subcmd}")
            self.assertEqual(proc.returncode, 0, proc.stdout + "\n" + proc.stderr)
            self.assertTrue(json.loads(proc.stdout)["ok"])

        deliv_fountain = live_proj / "deliverables" / "screenplay-v2.fountain"
        sc_res = run_python(st, ["check", str(deliv_fountain), "--strict", "--json"], cwd=self.repo_root)
        assert_no_traceback(self, sc_res, "screenplay_tool check --strict on deliverable")
        self.assertEqual(sc_res.returncode, 0, sc_res.stdout + "\n" + sc_res.stderr)
        sc_data = parse_json_stdout(self, sc_res, ("ok", "errors", "warnings"), "screenplay_tool check")
        self.assertTrue(sc_data["ok"])
        self.assertEqual(sc_data["errors"], [])
        self.assertEqual(sc_data["warnings"], [])

        # Replay Fountain exact edits and verify clean-view idempotence + STATE.md citations
        committed_v2 = live_proj / "artifacts" / "screenplay-v2.fountain"
        committed_v2_sha = sha256_file(committed_v2)
        with tempfile.TemporaryDirectory() as tmp:
            stage_proj = Path(tmp) / "example-story-to-screenplay"
            copy_dir_for_mutation(live_proj, stage_proj)
            (stage_proj / "artifacts" / "screenplay-v2.fountain").unlink()
            rep = run_python(
                ae,
                ["--edits", str(stage_proj / "revisions" / "round-1-edits.json"), "--no-diff"],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, rep, "example-story-to-screenplay exact-edit replay")
            self.assertEqual(rep.returncode, 0, rep.stdout + "\n" + rep.stderr)
            self.assertEqual(sha256_file(stage_proj / "artifacts" / "screenplay-v2.fountain"), committed_v2_sha)

            cv1 = Path(tmp) / "cv1.fountain"
            cv2 = Path(tmp) / "cv2.fountain"
            self.assertEqual(run_python(wf, ["clean-view", str(committed_v2), "--output", str(cv1)], cwd=self.repo_root).returncode, 0)
            self.assertEqual(run_python(wf, ["clean-view", str(cv1), "--output", str(cv2)], cwd=self.repo_root).returncode, 0)
            self.assertEqual(sha256_file(cv1), sha256_file(cv2))
            self.assertEqual(sha256_file(cv1), sha256_file(deliv_fountain))

            # Seeding from existing prose project never mutates source workspace
            pdir = Path(tmp) / "seed_projects"
            pdir.mkdir(parents=True, exist_ok=True)
            src_live = self.require_dir("projects/example-new-story")
            copy_dir_for_mutation(src_live, pdir / "example-new-story")
            before_hashes = {
                p.relative_to(pdir / "example-new-story").as_posix(): sha256_file(p)
                for p in sorted((pdir / "example-new-story").rglob("*"))
                if p.is_file()
            }
            seed_proc = run_python(
                wf,
                [
                    "init",
                    "adapted-test",
                    "--mode",
                    "story-to-screenplay",
                    "--from-project",
                    "example-new-story",
                    "--projects-dir",
                    str(pdir),
                ],
                cwd=self.repo_root,
            )
            assert_no_traceback(self, seed_proc, "init --from-project story-to-screenplay")
            self.assertEqual(seed_proc.returncode, 0, seed_proc.stdout + "\n" + seed_proc.stderr)
            after_hashes = {
                p.relative_to(pdir / "example-new-story").as_posix(): sha256_file(p)
                for p in sorted((pdir / "example-new-story").rglob("*"))
                if p.is_file()
            }
            self.assertEqual(before_hashes, after_hashes)

            # Reject unfilmable leak inside story-to-screenplay deliverable
            copy_dir_for_mutation(live_proj, pdir / "example-story-to-screenplay")
            bad_deliv = pdir / "example-story-to-screenplay" / "deliverables" / "screenplay-v2.fountain"
            bad_deliv.write_text(
                bad_deliv.read_text(encoding="utf-8") + "\nMaren realizes that the rope will snap tomorrow.\n",
                encoding="utf-8",
            )
            bad_val = run_python(
                wf,
                ["validate-deliverable", "example-story-to-screenplay", "--projects-dir", str(pdir), "--json"],
                cwd=self.repo_root,
            )
            self.assertEqual(bad_val.returncode, 1)
            self.assertFalse(json.loads(bad_val.stdout)["checks"]["mode_specific"])

        for unit_rel in ("scripts/test_screenplay_tool.py", "stages/09-revision/scripts/test_apply_exact_edits.py"):
            up = self.require_file(unit_rel)
            u_res = run_python(up, [], cwd=self.repo_root)
            assert_no_traceback(self, u_res, unit_rel)
            self.assertEqual(u_res.returncode, 0, f"{unit_rel} failed:\n{u_res.stdout}\n{u_res.stderr}")
