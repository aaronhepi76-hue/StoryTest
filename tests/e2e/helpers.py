"""Shared opaque-box helpers, domain constants, and workspace builders for StoryTest E2E tests."""

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

FROZEN_THEORY_DIGESTS = {
    "sources/implied-world-theory.md": "7f5af9750b641b11a0b4c6d961eda043b782eba6dc3273510a03eb1b9b66185d",
    "sources/gap-theory-of-narrative.md": "d1349314c45edefbad6fbf5aff01e64d3519c21929818a63a779838aaa7b8626",
    "sources/anticipation-theory.md": "abf63a3a2933c6f1a6bc9d1367e9a2a3592007b7eb214e21135bf24b0ff01950",
    "sources/bond-theory.md": "95f5da8c3c203f5d841e3aef75e6d8b7282de359f096808ab2275031139ca19b",
    "sources/affective-resonance-theory.md": "f4512e30a5a88b5d6cd2353b2c7ab0908b7a9f233209a85108a83f2ea06368a5",
    "sources/circumstance-and-agency-theory.md": "34745f3cded673846657fe1e4548b03015d058d6ace739024aec4fd7126b767a",
}

KEPT_CASE_DIGESTS = {
    "kept-cases/01-danger-the-audience-sees.md": "0d9d03adf64fff7c866fc359b7125e342ee3a8db5328ee1926cd06e2a70f9744",
    "kept-cases/02-ending-told-in-the-first-line.md": "04a1a83dff126252fe683e70137e86cdb01d8962c33c2acf7ba783bd3c66df80",
    "kept-cases/03-villain-with-four-blank-levers.md": "5485ce7a6e497d5c9d637cbb0152bde2366c05b89f9cefae8d40c82077062ff3",
    "kept-cases/04-lead-shot-in-chapter-three.md": "2d53ba5791358296c91c6f490383c36d2239c003fb0e5d6d39dd4279a31717c8",
    "kept-cases/05-strike-day-that-moves-no-plot.md": "00f73fff27cc5be1181a02f150c0e500c8288f437ce8f5079c79a874f51be409",
    "kept-cases/06-rationed-light-and-one-night.md": "74a17c2a6e5620b8009f62980b1e58ec2d452e69ac8637f74e9364c48f94c9b8",
    "kept-cases/07-invented-names-unexplained.md": "7bc6e9fb5dfccd3107dd937b25cb8fcdd1fe4367aa4d2586ed3477672126645c",
    "kept-cases/08-crew-that-dies-one-by-one.md": "67fc3d8d4cb3aa632e5bfbb75c1efbb90a302bbeeb1230258eb8768b36ee727b",
    "kept-cases/09-cheated-or-unsafe.md": "6c72d8f757f996919a5b1fcf69a616dd406b6b40758c324ba3e8df6c68240a03",
    "kept-cases/10-sound-scene-nothing-wrong.md": "137db5a85574a5fbf253d043ddbcef7ade70fd722e27c7ad69396fabc550329b",
    "kept-cases/11-two-versions-which-is-better.md": "eb9af171d2a32d834465bb3affc36c14e188295108ed45a7ed618d2ef73a79b9",
    "kept-cases/12-restrained-grief-and-comic-foil.md": "ca0284e35c4cf8075b571fba84e8856873b7f20ab93a9dc1ae4db210f2e4a943",
    "kept-cases/13-systemic-pressure-no-villain.md": "90d81334cf0e54a509f37396927f04f1bfdab2ebf91324a33fbffde6faf6defa",
    "kept-cases/14-prose-interiority-to-screenplay.md": "ce54d8826f66988e9055dd4ec748d268598947e56a3aebfe068934ebed179ebf",
}

UNSEEN_ORCHARD_EXPECTED_FILES = (
    "request.md",
    "brief-v1.md",
    "project-log.md",
    "world-v3.md",
    "draft-v1-part1.md",
    "draft-v1-part2.md",
    "draft-v1-part3.md",
    "draft-v8-part1.md",
    "draft-v8-part2.md",
    "draft-v8-part3.md",
    "feedback-1.md",
    "feedback-2.md",
    "feedback-3.md",
    "revision-log-draft-round-7.md",
)

UNSEEN_ORCHARD_DRAFT_DIGESTS = {
    "draft-v1-part1.md": "cdfb018d429d8333629ab7429801374c2c8a779e0550bd9cd1d5bfb1ff339c45",
    "draft-v1-part2.md": "9f9485f17c65c54cec9651ccac87d81011fc350085fb443b286d8e74f5da07ee",
    "draft-v1-part3.md": "b1023f69c532a6cd6ba815992915de0f5825ede8cac0a4f60ae044e5c921512b",
    "draft-v8-part1.md": "2ed532f36656312da41068cc6ad2e4d7598b42607c4629b5c431cb1be6efb1b9",
    "draft-v8-part2.md": "e847ee9676b3f8c7bcf0f66598b514a29ce7df7c22e308b5a6326dd15fbf0fa1",
    "draft-v8-part3.md": "a91ca760f55cec65d82b3c3c36ac32d0c0dd98b81b9f4266b304ea8f96436509",
}

EXPECTED_STAGES = (
    "01-brief-and-premise",
    "02-characters",
    "03-world-and-symbols",
    "04-plot",
    "05-scene-weave",
    "06-scenes",
    "07-dialogue",
    "08-critique",
    "09-revision",
    "10-screenplay",
)

EXPECTED_SKILLS = (
    "character",
    "dialogue",
    "emotion-and-circumstance",
    "genre",
    "plot",
    "screenplay",
    "story-world",
    "hard-to-vary",
    "add-source",
    "error-correction",
)

EXPECTED_GENRE_PROFILES = (
    "action.md",
    "comedy.md",
    "crime.md",
    "detective-and-thriller.md",
    "fantasy.md",
    "gangster.md",
    "horror.md",
    "love-story.md",
    "memoir-and-coming-of-age.md",
    "myth.md",
    "science-fiction.md",
    "western.md",
)

BANNED_EBOOK_EXTENSIONS = (".epub", ".mobi", ".azw3", ".pdf")

ALLOWED_DOT_DIRS = frozenset({".claude", ".git"})

ALLOWED_ROOT_UPPERCASE_MDS = frozenset(
    {
        "README.md",
        "CLAUDE.md",
        "WORKFLOW.md",
        "CONTEXT.md",
        "CHANGELOG.md",
        "LICENSE.md",
        "CODE_OF_CONDUCT.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
    }
)

ALLOWED_UPPERCASE_REPO_MDS = frozenset(
    {
        "README.md",
        "CLAUDE.md",
        "WORKFLOW.md",
        "CONTEXT.md",
        "CHANGELOG.md",
        "LICENSE.md",
        "CODE_OF_CONDUCT.md",
        "CONTRIBUTING.md",
        "SECURITY.md",
        "STATE.md",
        "NOTES.md",
        "DECISIONS.md",
        "OPEN_QUESTIONS.md",
        "PROPOSALS.md",
        "SUMMARY.md",
        "SKILL.md",
        "OWNER_EDITS.md",
        "TODO.md",
    }
)

_ROOT_UPPER_MD_RE = re.compile(r"^[A-Z][A-Z0-9_]*\.md$")
_UPPER_COORD_MD_RE = re.compile(r"^[A-Z][A-Z0-9_]{2,}\.md$")
_MULTIWORD_UPPER_MD_RE = re.compile(r"^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\.md$")
_SUBDIR_PREFIX_RE = re.compile(r"^([a-z][a-z0-9]*_[a-z][a-z0-9]*_)")

SUBAGENT_DIRECTIVE_PATTERNS = (
    re.compile(r"Nobody grades their own work", re.IGNORECASE),
    re.compile(r"run by an agent that did not write it", re.IGNORECASE),
    re.compile(r"one agent each,\s*none of whom wrote the target", re.IGNORECASE),
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def discover_unexpected_dot_dirs(repo_root: Path) -> list:
    """Discover hidden top-level directories other than .claude and .git at runtime."""
    repo_root = Path(repo_root)
    if not repo_root.is_dir():
        return []
    return sorted(
        p.name
        for p in repo_root.iterdir()
        if p.is_dir() and p.name.startswith(".") and p.name not in ALLOWED_DOT_DIRS
    )


def discover_unexpected_root_uppercase_mds(repo_root: Path) -> list:
    """Discover non-allowlisted uppercase *.md files placed directly at repo_root."""
    repo_root = Path(repo_root)
    if not repo_root.is_dir():
        return []
    return sorted(
        p.name
        for p in repo_root.iterdir()
        if p.is_file()
        and _ROOT_UPPER_MD_RE.match(p.name)
        and p.name not in ALLOWED_ROOT_UPPERCASE_MDS
    )


def discover_unexpected_coordination_md_files(repo_root: Path) -> list:
    """Find non-allowlisted root uppercase *.md or nested multi-word ALL-CAPS *.md files in active repo."""
    repo_root = Path(repo_root)
    if not repo_root.is_dir():
        return []
    hits = []
    for rel, full in iter_repo_files(repo_root):
        if not full.is_file():
            continue
        if "/" not in rel:
            if _ROOT_UPPER_MD_RE.match(full.name) and full.name not in ALLOWED_ROOT_UPPERCASE_MDS:
                hits.append(rel)
        elif _MULTIWORD_UPPER_MD_RE.match(full.name) and full.name not in ALLOWED_UPPERCASE_REPO_MDS:
            hits.append(rel)
    return sorted(hits)


def discover_runtime_coordination_tokens(repo_root: Path) -> list:
    """Dynamically discover hidden dot-dir names, uppercase *.md artifact names, and >=10-char subdir prefixes."""
    repo_root = Path(repo_root)
    if not repo_root.is_dir():
        return []
    tokens = set()
    for dot_name in discover_unexpected_dot_dirs(repo_root):
        tokens.add(dot_name)
        base = repo_root / dot_name
        for cur_dir, dirnames, filenames in os.walk(base):
            rel = os.path.relpath(cur_dir, base)
            depth = 0 if rel == "." else len(Path(rel).parts)
            for fname in filenames:
                if _UPPER_COORD_MD_RE.match(fname) and fname not in ALLOWED_UPPERCASE_REPO_MDS:
                    tokens.add(fname)
            if depth in (0, 1):
                for dname in dirnames:
                    m = _SUBDIR_PREFIX_RE.match(dname)
                    if m and len(m.group(1)) >= 10:
                        tokens.add(m.group(1))
            if depth >= 2:
                dirnames[:] = []
    return sorted(tokens)


def iter_repo_files(repo_root: Path):
    """Yield (rel_posix_path, Path) for all non-hidden repository files plus .claude/**."""
    repo_root = Path(repo_root).resolve()
    for cur_dir, dirnames, filenames in os.walk(repo_root):
        rel_dir = os.path.relpath(cur_dir, repo_root)
        if rel_dir == ".":
            dirnames[:] = sorted(
                name for name in dirnames if not (name.startswith(".") and name != ".claude")
            )
        else:
            dirnames.sort()
        for fname in sorted(filenames):
            full = Path(cur_dir) / fname
            rel = full.relative_to(repo_root).as_posix()
            yield rel, full


def find_pycache_paths(root: Path) -> list:
    """Find any __pycache__ directories or .pyc/.pyo files outside hidden non-.claude dirs."""
    root = Path(root).resolve()
    hits = []
    if not root.exists():
        return hits
    for cur_dir, dirnames, filenames in os.walk(root):
        rel_dir = os.path.relpath(cur_dir, root)
        if rel_dir == ".":
            dirnames[:] = sorted(
                name for name in dirnames if not (name.startswith(".") and name != ".claude")
            )
        for dname in list(dirnames):
            if dname == "__pycache__":
                hits.append((Path(cur_dir) / dname).relative_to(root).as_posix())
        for fname in filenames:
            if fname.endswith((".pyc", ".pyo")):
                hits.append((Path(cur_dir) / fname).relative_to(root).as_posix())
    return sorted(hits)


def snapshot_repo_tree(repo_root: Path) -> dict:
    """Snapshot {rel_path: (size, sha256)} for working-tree non-mutation verification."""
    snap = {}
    for rel, full in iter_repo_files(repo_root):
        if full.is_symlink():
            snap[rel] = (-1, os.readlink(full))
        elif full.is_file():
            data = full.read_bytes()
            snap[rel] = (len(data), sha256_bytes(data))
    return snap


def make_tree_writable(root: Path) -> Path:
    """Ensure owner-write permission (u+w) on all non-symlink directories and files in a temp sandbox."""
    root = Path(root)
    if not root.exists():
        return root
    if not root.is_symlink():
        os.chmod(root, stat.S_IMODE(root.stat().st_mode) | stat.S_IWUSR)
    for cur_dir, dirnames, filenames in os.walk(root):
        cur_p = Path(cur_dir)
        if not cur_p.is_symlink():
            os.chmod(cur_p, stat.S_IMODE(cur_p.stat().st_mode) | stat.S_IWUSR)
        for dname in dirnames:
            dp = cur_p / dname
            if not dp.is_symlink():
                os.chmod(dp, stat.S_IMODE(dp.stat().st_mode) | stat.S_IWUSR)
        for fname in filenames:
            fp = cur_p / fname
            if not fp.is_symlink():
                os.chmod(fp, stat.S_IMODE(fp.stat().st_mode) | stat.S_IWUSR)
    return root


def copy_dir_for_mutation(src: Path, dst: Path) -> Path:
    """Copy directory tree into an isolated temp directory and ensure owner-writable permissions."""
    shutil.copytree(src, dst)
    return make_tree_writable(dst)


def copy_repo_for_mutation(repo_root: Path, dest_root: Path, include_projects: bool = True) -> Path:
    """Copy active repository files into an isolated temporary directory for negative testing."""
    repo_root = Path(repo_root).resolve()
    dest_root = Path(dest_root).resolve()
    dest_root.mkdir(parents=True, exist_ok=True)
    for cur_dir, dirnames, filenames in os.walk(repo_root):
        rel_dir = os.path.relpath(cur_dir, repo_root)
        if rel_dir == ".":
            keep = []
            for name in sorted(dirnames):
                if name.startswith(".") and name != ".claude":
                    continue
                if name in {"tests", "__pycache__"}:
                    continue
                if not include_projects and name == "projects":
                    continue
                keep.append(name)
            dirnames[:] = keep
        else:
            dirnames[:] = [name for name in sorted(dirnames) if name != "__pycache__"]
        target_dir = dest_root if rel_dir == "." else dest_root / rel_dir
        target_dir.mkdir(parents=True, exist_ok=True)
        for fname in sorted(filenames):
            if fname.endswith((".pyc", ".pyo")):
                continue
            src = Path(cur_dir) / fname
            dst = target_dir / fname
            if src.is_symlink():
                os.symlink(os.readlink(src), dst)
            else:
                shutil.copy2(src, dst)
    return make_tree_writable(dest_root)


def normalize_pre_m3_entrypoints_in_temp_repo(tmp_repo: Path) -> None:
    """When Wave 2 (WORKFLOW.md) is not yet landed, normalize only pre-M3 entrypoint stopgaps inside tmp_repo."""
    tmp_repo = Path(tmp_repo)
    if (tmp_repo / "WORKFLOW.md").is_file():
        return
    (tmp_repo / "WORKFLOW.md").write_text(
        "# StoryTest Single-Agent Iterative Workflow\n\n"
        "## Operating Modes\n\n"
        "Single-agent iterative workflow across `new-story`, `revise-draft`, `craft-diagnosis`, and `compare-drafts`.\n",
        encoding="utf-8",
    )
    blocker_patterns = (
        re.compile(r"nobody\s+grades\s+their\s+own\s+work", re.IGNORECASE),
        re.compile(r"run\s+by\s+an\s+agent\s+that\s+did\s+not\s+write\s+it", re.IGNORECASE),
        re.compile(r"one\s+agent\s+each,\s*none\s+of\s+whom\s+wrote\s+the\s+target", re.IGNORECASE),
        re.compile(r"written\s+by\s+an\s+agent\s+that\s+did\s+not\s+write", re.IGNORECASE),
        re.compile(r"reviewed\s+by\s+an\s+agent\s+that\s+did\s+not\s+make\s+it", re.IGNORECASE),
    )
    entrypoint_candidates = [
        tmp_repo / "CLAUDE.md",
        tmp_repo / "CONTEXT.md",
        tmp_repo / "_config" / "writer.md",
        tmp_repo / "stages" / "how-stages-work.md",
    ]
    stages_dir = tmp_repo / "stages"
    if stages_dir.is_dir():
        entrypoint_candidates.extend(
            ch / "CONTEXT.md" for ch in sorted(stages_dir.iterdir()) if ch.is_dir() and (ch / "CONTEXT.md").is_file()
        )
    for ep in entrypoint_candidates:
        if not ep.is_file():
            continue
        txt = ep.read_text(encoding="utf-8", errors="replace")
        for pat in blocker_patterns:
            txt = pat.sub("evaluated through sequential clean-room single-agent passes", txt)
        if ep.name == "writer.md":
            txt = re.sub(r"[\*_]+\s*to\s+confirm\s*[\*_]+", "unaided default", txt, flags=re.IGNORECASE)
        ep.write_text(txt, encoding="utf-8")


def run_python(script_path: Path, args=(), cwd: Path = None, timeout: int = 60) -> subprocess.CompletedProcess:
    """Execute a Python CLI script with bytecode writing disabled."""
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cmd = [sys.executable, "-B", str(script_path), *[str(a) for a in args]]
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd is not None else None,
        env=env,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def assert_no_traceback(test_case, proc: subprocess.CompletedProcess, context: str = "") -> None:
    prefix = f"{context}: " if context else ""
    test_case.assertNotIn(
        "Traceback (most recent call last)",
        proc.stderr,
        f"{prefix}Unhandled Python traceback on stderr:\n{proc.stderr}",
    )
    test_case.assertNotIn(
        "Traceback (most recent call last)",
        proc.stdout,
        f"{prefix}Unhandled Python traceback on stdout:\n{proc.stdout}",
    )


def assert_clean_failure(test_case, proc: subprocess.CompletedProcess, context: str = "") -> None:
    prefix = f"{context}: " if context else ""
    assert_no_traceback(test_case, proc, context=context)
    test_case.assertNotEqual(
        proc.returncode,
        0,
        f"{prefix}Expected non-zero exit code, got 0.\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
    )


def parse_json_stdout(test_case, proc: subprocess.CompletedProcess, required_keys=(), context: str = "") -> dict:
    prefix = f"{context}: " if context else ""
    assert_no_traceback(test_case, proc, context=context)
    raw = (proc.stdout or "").strip()
    test_case.assertTrue(
        bool(raw),
        f"{prefix}Expected JSON on stdout, got empty stdout (rc={proc.returncode}).\nSTDERR:\n{proc.stderr}",
    )
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        test_case.fail(
            f"{prefix}Invalid JSON on stdout ({exc}) (rc={proc.returncode}).\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    test_case.assertIsInstance(payload, dict, f"{prefix}Expected JSON object, got {type(payload).__name__}")
    missing = set(required_keys) - set(payload.keys())
    test_case.assertFalse(
        missing,
        f"{prefix}JSON payload missing required keys {sorted(missing)}; keys={sorted(payload.keys())}",
    )
    return payload


def strip_fenced_code(md_text: str) -> str:
    """Remove fenced code blocks from markdown text while keeping line structure."""
    out = []
    in_fence = False
    fence_marker = ""
    for line in md_text.splitlines():
        stripped = line.lstrip()
        m = re.match(r"^(`{3,}|~{3,})", stripped)
        if m:
            marker = m.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_marker = marker
                out.append("")
                continue
            if marker == fence_marker:
                in_fence = False
                fence_marker = ""
                out.append("")
                continue
        out.append("" if in_fence else line)
    return "\n".join(out)


def github_slug(heading_text: str) -> str:
    cleaned = re.sub(r"`([^`]*)`", r"\1", heading_text)
    cleaned = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cleaned)
    cleaned = cleaned.strip().lower()
    cleaned = re.sub(r"[^\w\s-]", "", cleaned)
    cleaned = re.sub(r"\s+", "-", cleaned)
    return cleaned


def collect_markdown_anchors(md_path: Path) -> set:
    text = strip_fenced_code(md_path.read_text(encoding="utf-8", errors="replace"))
    anchors = set()
    counts = {}
    for line in text.splitlines():
        m = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if not m:
            continue
        base = github_slug(m.group(1))
        if not base:
            continue
        idx = counts.get(base, 0)
        counts[base] = idx + 1
        anchors.add(base if idx == 0 else f"{base}-{idx}")
    return anchors


def verify_markdown_links(repo_root: Path, md_path: Path) -> list:
    """Verify relative markdown links and heading anchors in md_path."""
    repo_root = Path(repo_root).resolve()
    md_path = Path(md_path).resolve()
    raw = strip_fenced_code(md_path.read_text(encoding="utf-8", errors="replace"))
    errors = []
    for match in re.finditer(r"(?<!!)\[([^\]]+)\]\(([^)]+)\)", raw):
        target_raw = match.group(2).strip()
        if not target_raw or target_raw.startswith(("http://", "https://", "mailto:", "devbox://", "file://")):
            continue
        target_raw = target_raw.split()[0]
        if any(tok in target_raw for tok in ("<", ">", "{", "}", "*")):
            continue
        file_part, _, anchor_part = target_raw.partition("#")
        if file_part:
            if file_part.startswith("/"):
                resolved = (repo_root / file_part.lstrip("/")).resolve()
            else:
                resolved = (md_path.parent / file_part).resolve()
            if not resolved.exists():
                errors.append(f"{md_path.relative_to(repo_root)}: broken link '{target_raw}'")
                continue
        else:
            resolved = md_path
        if anchor_part and resolved.is_file() and resolved.suffix.lower() == ".md":
            anchors = collect_markdown_anchors(resolved)
            norm_anchor = anchor_part.strip().lower()
            if norm_anchor not in anchors and github_slug(anchor_part) not in anchors:
                errors.append(
                    f"{md_path.relative_to(repo_root)}: broken anchor '#{anchor_part}' in '{target_raw}'"
                )
    return errors


def word_tokens(text: str) -> list:
    normalized = (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u201c", '"')
        .replace("\u201d", '"')
        .replace("\u2014", " ")
        .replace("\u2013", " ")
        .lower()
    )
    return re.findall(r"[a-z0-9']+", normalized)


def jaccard_similarity(text_a: str, text_b: str) -> float:
    set_a = set(word_tokens(text_a))
    set_b = set(word_tokens(text_b))
    if not set_a and not set_b:
        return 1.0
    union = set_a | set_b
    if not union:
        return 0.0
    return len(set_a & set_b) / len(union)


def extract_proposals(proposals_md: str) -> list:
    """Return [(heading_line, body_text), ...] for numbered ## Proposal N sections."""
    lines = proposals_md.splitlines()
    proposals = []
    current_heading = None
    current_lines = []
    for line in lines:
        if re.match(r"^##\s+", line):
            if current_heading is not None:
                proposals.append((current_heading, "\n".join(current_lines).strip()))
                current_heading = None
                current_lines = []
            if re.match(r"^##\s+Proposal\s+\d+(?:\s*:|\b)", line, flags=re.IGNORECASE):
                current_heading = line.strip()
                current_lines = []
        elif current_heading is not None:
            current_lines.append(line)
    if current_heading is not None:
        proposals.append((current_heading, "\n".join(current_lines).strip()))
    return proposals


def select_versioned_artifacts(artifacts_dir: Path) -> tuple:
    """Return (v1_files, v2_plus_files) supporting .md/.fountain, multi-part suffixes, and prioritizing draft/screenplay."""
    artifacts = (
        sorted(p for p in Path(artifacts_dir).iterdir() if p.is_file() and p.suffix.lower() in (".md", ".fountain"))
        if Path(artifacts_dir).is_dir()
        else []
    )
    v1_all = [p for p in artifacts if re.search(r"(?i)(?:^|[-_])v1(?:-(?:part|ep|ch|act)\d+)?\.(?:md|fountain)$", p.name)]
    v2_all = [p for p in artifacts if re.search(r"(?i)(?:^|[-_])v[2-9]\d*(?:-(?:part|ep|ch|act)\d+)?\.(?:md|fountain)$", p.name)]
    v1_primary = [p for p in v1_all if p.name.lower().startswith(("draft-", "screenplay-"))]
    v2_primary = [p for p in v2_all if p.name.lower().startswith(("draft-", "screenplay-"))]
    return (v1_primary or v1_all, v2_primary or v2_all)


def extract_first_story_prose_line(md_text: str) -> str:
    """Extract the first genuine story prose line matching apply_exact_edits.extract_story_paragraphs rules."""
    no_comments = re.sub(r"<!--.*?-->", "", md_text, flags=re.DOTALL)
    seen_story_content = False
    for raw in no_comments.splitlines():
        if re.match(r"^##\s+Verify(?:\s*\[from:[^\]]*\])?\s*$", raw.strip(), flags=re.IGNORECASE):
            break
        stripped = raw.strip()
        if not stripped:
            continue
        if re.match(r"^##\s+", stripped):
            seen_story_content = True
            continue
        if re.match(r"^#{1,6}\s+", stripped):
            continue
        if re.match(r"^\s*(?:[-*_]\s*){3,}$", stripped):
            continue
        if stripped.startswith(("|", ">", "- ", "+ ", "* ")):
            continue
        had_marker = bool(re.search(r"\s*\[from:[^\]]*\]", stripped))
        cleaned = re.sub(r"\s*\[from:[^\]]*\]", "", stripped).strip()
        if not cleaned:
            continue
        is_italic_note = (
            len(cleaned) >= 2
            and cleaned.startswith("*")
            and cleaned.endswith("*")
            and not cleaned.startswith("**")
            and not cleaned.endswith("**")
        )
        if is_italic_note and (not seen_story_content or had_marker):
            continue
        return cleaned
    return ""


def count_plain_language_glossary_terms(md_text: str) -> int:
    """Structurally parse Markdown glossary tables and term-mapping bullets without dropping valid rows or padding."""
    cleaned = re.sub(r"<!--.*?-->", "", strip_fenced_code(md_text), flags=re.DOTALL)
    lines = cleaned.splitlines()
    header_stop_labels = {
        "term",
        "internal term",
        "insider term",
        "jargon",
        "jargon / term",
        "workshop term",
        "workshop / internal term",
        "internal / workshop term",
        "criterion",
        "design mechanism",
        "pillar",
        "stage",
        "mode",
        "file",
        "reference",
    }
    bullet_stop_labels = {
        "on the page",
        "in the reader's mind",
        "in the readers mind",
        "downstream payoff",
        "core idea",
        "why this choice works",
        "trade-off accepted",
        "chosen path",
        "question",
        "recommended path",
        "defaults assumed for this run",
        "easy knobs for your next pass",
    }
    mapped_terms = set()

    def _norm_cell_term(raw_cell: str) -> str:
        t = re.sub(r"[`*_]+", "", raw_cell).strip().lower()
        return re.sub(r"\s+", " ", t)

    # 1. Structural Markdown table parsing (skipping only separator rows and the header row above each separator)
    idx = 0
    while idx < len(lines):
        if lines[idx].strip().startswith("|"):
            block = []
            while idx < len(lines) and lines[idx].strip().startswith("|"):
                block.append(lines[idx].strip())
                idx += 1
            sep_indices = {
                b_i
                for b_i, row in enumerate(block)
                if re.match(r"^\|\s*:?-{2,}:?(?:\s*\|\s*:?-{2,}:?)+\s*\|?\s*$", row)
            }
            header_indices = {s_i - 1 for s_i in sep_indices if s_i >= 1}
            if sep_indices:
                for b_i, row in enumerate(block):
                    if b_i in sep_indices or b_i in header_indices:
                        continue
                    raw_cells = [c.strip() for c in row.strip("|").split("|")]
                    if len(raw_cells) < 2:
                        continue
                    term_norm = _norm_cell_term(raw_cells[0])
                    if not term_norm or term_norm in header_stop_labels:
                        continue
                    best_translation_len = max(len(re.sub(r"[`*_]+", "", c).strip()) for c in raw_cells[1:])
                    if best_translation_len >= 15:
                        mapped_terms.add(term_norm)
        else:
            idx += 1

    # 2. Glossary-section bullet mappings (only inside translation/glossary sections, excluding structural labels)
    in_glossary_section = False
    for ln in lines:
        m_h = re.match(r"^#{2,4}\s+(.+)$", ln.strip())
        if m_h:
            in_glossary_section = bool(
                re.search(r"term|glossar|translat|jargon|dictionary|vocabulary|shorthand", m_h.group(1), re.I)
            )
            continue
        if not in_glossary_section:
            continue
        m_b = re.match(
            r"^-\s+(?:\*\*([^*]+)\*\*|`([^`]+)`)\s*(?:->|\u2192|:|--|\u2014)\s+(.+)$",
            ln.strip(),
        )
        if m_b:
            raw_term = m_b.group(1) or m_b.group(2) or ""
            term_norm = _norm_cell_term(raw_term)
            expl = m_b.group(3).strip()
            if term_norm and term_norm not in header_stop_labels and term_norm not in bullet_stop_labels and len(expl) >= 15:
                mapped_terms.add(term_norm)

    return len(mapped_terms)


def verify_proposals_contrastive_and_causal_depth(prop_text: str) -> list:
    """Verify worked PROPOSALS.md addresses all Proposal 1..N in Recommendation and has causal bridging per proposal."""
    errors = []
    proposals = extract_proposals(prop_text)
    if not proposals:
        return ["No numbered ## Proposal N sections found in PROPOSALS.md"]

    prop_nums = []
    for idx, (heading, body) in enumerate(proposals, start=1):
        m_num = re.match(r"^##\s+Proposal\s+(\d+)\b", heading, flags=re.IGNORECASE)
        p_num = int(m_num.group(1)) if m_num else idx
        prop_nums.append(p_num)

        if not re.search(r"Why\s+Choose\s+This\s+Over|What\s+You\s+Give\s+Up|Trade[- ]Off", body, re.IGNORECASE):
            errors.append(f"Proposal {p_num} missing Why-Not / What-You-Give-Up trade-off rationale")

        has_page_anchor = bool(
            re.search(
                r"\bon\s+the\s+page\b|\bpage\s+one\b|\bin\s+scene\b|\bscene\s+\d+\b|\bchapters?\s+alternate\b|"
                r"\bopening\s+(?:scene|chapter|shot|line|lines)\b|\bconcrete\s+scene\b",
                body,
                re.IGNORECASE,
            )
        )
        has_reader_mind = bool(
            re.search(
                r"\bin\s+the\s+reader['\u2019]?s\s+mind\b|\bfirst[- ]time\s+reader\b|"
                r"\breader(?:s)?\s+(?:feels?|notices?|infers?|worries|wonders?|expects?|grasps?|experiences?|cares?|pieces?\s+together)\b|"
                r"\bputs?\s+the\s+(?:reader|audience)\s+ahead\b",
                body,
                re.IGNORECASE,
            )
        )
        has_payoff = bool(
            re.search(r"\bdownstream\s+payoff\b|\bpayoffs?\b|\bpays\s+off\b", body, re.IGNORECASE)
        )
        if not (has_page_anchor and has_reader_mind and has_payoff):
            errors.append(
                f"Proposal {p_num} lacks complete 3-step cause-and-effect reader bridge "
                f"(page={has_page_anchor}, reader_mind={has_reader_mind}, payoff={has_payoff})"
            )

    # Extract Comparative Recommendation section
    lines = prop_text.splitlines()
    rec_lines = []
    in_rec = False
    for ln in lines:
        if ln.startswith("## ") and not ln.startswith("### "):
            if in_rec:
                break
            if re.search(r"recommend|why\s+this.*why\s+not", ln, re.IGNORECASE):
                in_rec = True
                continue
        elif in_rec:
            rec_lines.append(ln)
    rec_body = "\n".join(rec_lines).strip()
    if not rec_body:
        errors.append("PROPOSALS.md missing Comparative Recommendation section body")
    else:
        for p_num in prop_nums:
            if not re.search(rf"\b(?:Proposal|Option)\s+{p_num}\b", rec_body, re.IGNORECASE):
                errors.append(
                    f"PROPOSALS.md Comparative Recommendation fails to address Proposal {p_num} explicitly"
                )
        if not re.search(r"\b(?:why\s+not|not\s+chosen|rejected|set\s+aside|instead)\b", rec_body, re.IGNORECASE):
            errors.append("PROPOSALS.md Comparative Recommendation lacks contrastive why-not rejection reasoning")
    return errors


def count_verbatim_spans(source_texts: list, target_text: str, run_length: int = 8) -> tuple:
    """Return (matching_window_count, first_target_word_index) without exposing matched words."""
    source_grams = set()
    for src in source_texts:
        words = word_tokens(src)
        for idx in range(0, max(0, len(words) - run_length + 1)):
            source_grams.add(tuple(words[idx : idx + run_length]))
    if not source_grams:
        return (0, -1)
    tgt_words = word_tokens(target_text)
    hit_count = 0
    first_idx = -1
    for idx in range(0, max(0, len(tgt_words) - run_length + 1)):
        gram = tuple(tgt_words[idx : idx + run_length])
        if gram in source_grams:
            hit_count += 1
            if first_idx < 0:
                first_idx = idx
    return (hit_count, first_idx)


def _strip_for_spoiler_window(raw_text: str, strip_headings: bool = True) -> str:
    """Strip HTML comments, inline [from: ...] tags, and optionally ATX headings before 8-word windowing."""
    no_comments = re.sub(r"<!--.*?-->", "", raw_text, flags=re.DOTALL)
    out = []
    for ln in no_comments.splitlines():
        if strip_headings and re.match(r"^\s*#{1,6}\s+", ln):
            continue
        out.append(re.sub(r"\s*\[from:[^\]]*\]", "", ln))
    return "\n".join(out)


def _collect_registered_external_title_grams(repo_root: Path, run_length: int = 8) -> set:
    """Collect >=8-word n-grams of external bibliography titles registered in sources/README.md."""
    grams = set()
    if repo_root is None:
        return grams
    sources_readme = Path(repo_root) / "sources" / "README.md"
    if not sources_readme.is_file():
        return grams
    txt = sources_readme.read_text(encoding="utf-8", errors="replace")
    for title in re.findall(r"\*([^*]{20,})\*", txt):
        tw = word_tokens(title)
        for idx in range(0, max(0, len(tw) - run_length + 1)):
            grams.add(tuple(tw[idx : idx + run_length]))
    return grams


def verify_unseen_orchard_tree(unseen_dir: Path, stages_dir: Path = None, repo_root: Path = None) -> list:
    """Spoiler-free integrity audit of projects/unseen-orchard/ and surrounding README overviews."""
    from tests.e2e import get_active_repo_root

    errors = []
    unseen_dir = Path(unseen_dir)
    if not unseen_dir.is_dir():
        return [f"Missing directory: {unseen_dir}"]

    by_name = {}
    for p in sorted(unseen_dir.rglob("*")):
        if p.is_file():
            by_name.setdefault(p.name, []).append(p)
            if re.match(r"^draft-v[2-7]-part\d+\.md$", p.name):
                errors.append(f"Pruned intermediate draft still present: {p.name}")

    if stages_dir is not None and Path(stages_dir).is_dir():
        for p in sorted(Path(stages_dir).rglob("*")):
            if p.is_file() and re.match(r"^draft-v[2-7]-part\d+\.md$", p.name):
                errors.append(f"Pruned intermediate draft still under stages/: {p.name}")

    for expected_name in UNSEEN_ORCHARD_EXPECTED_FILES:
        if expected_name not in by_name:
            errors.append(f"Missing preserved Unseen Orchard file: {expected_name}")
        elif by_name[expected_name][0].stat().st_size == 0:
            errors.append(f"Preserved Unseen Orchard file is empty: {expected_name}")

    for draft_name, expected_sha in UNSEEN_ORCHARD_DRAFT_DIGESTS.items():
        if draft_name in by_name:
            actual_sha = sha256_file(by_name[draft_name][0])
            if actual_sha != expected_sha:
                errors.append(f"SHA-256 mismatch on {draft_name}: got {actual_sha}, expected {expected_sha}")

    preserved_set = set(UNSEEN_ORCHARD_EXPECTED_FILES)
    non_preserved_mds = [
        p for p in sorted(unseen_dir.rglob("*.md")) if p.is_file() and p.name not in preserved_set
    ]
    core_meta = [
        unseen_dir / name for name in ("README.md", "STATE.md", "SUMMARY.md") if (unseen_dir / name).is_file()
    ]
    if not core_meta:
        errors.append("Missing spoiler-free metadata file (README.md or STATE.md) in projects/unseen-orchard/")
    else:
        combined_meta = "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in core_meta)
        if not re.search(r"spoiler[- ]free|surprise|unread|spoiler\s*free\s*`*:\s*`?true", combined_meta, re.I):
            errors.append("Unseen Orchard metadata does not clearly mark spoiler-free / unread status")

    # Infer repo_root when unseen_dir lives at <repo_root>/projects/unseen-orchard (or stages_dir is <repo_root>/stages)
    inferred_repo_root = None
    if stages_dir is not None and Path(stages_dir).name == "stages":
        inferred_repo_root = Path(stages_dir).resolve().parent
    elif unseen_dir.resolve().parent.name == "projects":
        inferred_repo_root = unseen_dir.resolve().parent.parent

    scan_targets = [(p, p.relative_to(unseen_dir).as_posix()) for p in non_preserved_mds]
    if unseen_dir.resolve().parent.name == "projects":
        projects_readme = unseen_dir.resolve().parent / "README.md"
        if projects_readme.is_file():
            scan_targets.append((projects_readme, "projects/README.md"))
    if inferred_repo_root is not None:
        root_readme = inferred_repo_root / "README.md"
        if root_readme.is_file():
            scan_targets.append((root_readme, "README.md"))

    spoiler_protected_files = (
        *UNSEEN_ORCHARD_DRAFT_DIGESTS.keys(),
        "world-v3.md",
        "revision-log-draft-round-7.md",
        "feedback-1.md",
        "feedback-2.md",
        "feedback-3.md",
    )
    biblio_root = inferred_repo_root or (Path(repo_root).resolve() if repo_root is not None else get_active_repo_root())
    allowed_biblio_grams = _collect_registered_external_title_grams(biblio_root, run_length=8)
    source_grams = set()
    for protected_name in spoiler_protected_files:
        if protected_name in by_name:
            cleaned_src = _strip_for_spoiler_window(
                by_name[protected_name][0].read_text(encoding="utf-8", errors="replace")
            )
            words = word_tokens(cleaned_src)
            for idx in range(0, max(0, len(words) - 7)):
                gram = tuple(words[idx : idx + 8])
                if gram not in allowed_biblio_grams:
                    source_grams.add(gram)

    if source_grams:
        for target_path, disp_name in scan_targets:
            cleaned_tgt = _strip_for_spoiler_window(
                target_path.read_text(encoding="utf-8", errors="replace"),
                strip_headings=False,
            )
            tgt_words = word_tokens(cleaned_tgt)
            hits = 0
            first_offset = -1
            for idx in range(0, max(0, len(tgt_words) - 7)):
                if tuple(tgt_words[idx : idx + 8]) in source_grams:
                    hits += 1
                    if first_offset < 0:
                        first_offset = idx
            if hits > 0:
                errors.append(
                    f"Spoiler leak in {disp_name}: {hits} verbatim >=8-word draft/world span(s) at word offset {first_offset}"
                )
    return errors


def verify_kept_cases_dir(kept_dir: Path, check_digests: bool = True) -> list:
    """Verify kept-cases/01..11 benchmark integrity and required sections."""
    errors = []
    if not kept_dir.is_dir():
        return [f"Missing kept-cases directory: {kept_dir}"]
    readme = kept_dir / "README.md"
    if not readme.is_file():
        errors.append("Missing kept-cases/README.md")

    for rel_path, expected_sha in KEPT_CASE_DIGESTS.items():
        fname = Path(rel_path).name
        fpath = kept_dir / fname
        if not fpath.is_file():
            errors.append(f"Missing kept case: {fname}")
            continue
        text = fpath.read_text(encoding="utf-8", errors="replace")
        for heading in ("## What the writer brings", "## Must", "## Must not"):
            m = re.search(rf"(?m)^{re.escape(heading)}\s*$", text)
            if not m:
                errors.append(f"{fname}: missing heading '{heading}'")
                continue
            after = text[m.end() :]
            next_h2 = re.search(r"(?m)^##\s+", after)
            body = (after[: next_h2.start()] if next_h2 else after).strip()
            if len(body) < 15:
                errors.append(f"{fname}: empty or trivial body under '{heading}'")
        if check_digests:
            actual_sha = sha256_file(fpath)
            if actual_sha != expected_sha:
                errors.append(f"{fname}: SHA-256 mismatch (got {actual_sha}, expected {expected_sha})")
    return errors


_PILLAR_RULES = (
    (
        "R1_single_agent_icm",
        re.compile(r"2603\.16021|Van\s+Clief|Interpretable\s+Context\s+Methodology", re.IGNORECASE),
        re.compile(r"single[- ](?:agent|ai\s+assistant)|progressive|scoped?\s+context", re.IGNORECASE),
    ),
    (
        "R2_orthogonal_design_space",
        re.compile(r"2606\.10302|Parallel\s+Prototyping|Dow\b|Set[- ]Based", re.IGNORECASE),
        re.compile(r"orthogonal|design[- ]space|axis\s+conditioning|axes", re.IGNORECASE),
    ),
    (
        "R3_clean_room_critique",
        re.compile(r"clean[- ]room|multi[- ]lens|four\s+[^\n]{0,60}lenses|4\s+[^\n]{0,60}lenses", re.IGNORECASE),
        re.compile(
            r"self[- ]bias|self[- ]critique|self[- ]refine|self[- ]contrast|Huang|Xu\b|sycophanc|contextual\s+drag",
            re.IGNORECASE,
        ),
    ),
    (
        "R4_pinned_external_notes",
        re.compile(r"pinned|external\s+note|cold[- ]resum|STATE\.md|NOTES\.md", re.IGNORECASE),
        re.compile(r"Re3\b|Yang\b|context\s+engineering|Anthropic|summarization|drift", re.IGNORECASE),
    ),
    (
        "R5_pugh_and_contrastive_y",
        re.compile(r"\bPugh\b", re.IGNORECASE),
        re.compile(r"Y[- ]statement|ADR\b|Architectural\s+Decision|contrastive|why\s+not", re.IGNORECASE),
    ),
    (
        "R6_iso_plain_language_causal",
        re.compile(r"24495|ISO\b", re.IGNORECASE),
        re.compile(r"Kintsch|McNamara|causal\s+bridg|cause[- ]and[- ]effect", re.IGNORECASE),
    ),
)

_COMPARATIVE_RATIONALE_RE = re.compile(
    r"\b(?:alternatives?|instead\s+of|rather\s+than|beats?|outperforms?|compared\s+to|"
    r"versus|vs\.|why\s+not|rejected|unlike|overcomes?|replaces?|prevents?)\b",
    re.IGNORECASE,
)


def _extract_dedicated_pillar_sections(md_text: str) -> dict:
    """Match each research pillar R1..R6 to a dedicated ## section with >=35 body prose words (excluding headings/tables)."""
    cleaned = re.sub(r"<!--.*?-->", "", strip_fenced_code(md_text), flags=re.DOTALL)
    raw_sections = []
    cur_h2 = None
    cur_lines = []
    for ln in cleaned.splitlines():
        if ln.startswith("## ") and not ln.startswith("### "):
            if cur_h2 is not None:
                raw_sections.append((cur_h2, cur_lines))
            cur_h2 = ln.strip()
            cur_lines = []
        elif cur_h2 is not None:
            cur_lines.append(ln)
    if cur_h2 is not None:
        raw_sections.append((cur_h2, cur_lines))

    candidate_sections = []
    for sec_idx, (h2_line, body_lines) in enumerate(raw_sections):
        prose_lines = [
            ln
            for ln in body_lines
            if ln.strip()
            and not re.match(r"^\s*#{1,6}\s+", ln)
            and not ln.lstrip().startswith("|")
            and not re.match(r"^\s*(?:[-*_]\s*){3,}\s*$", ln)
        ]
        prose_body = "\n".join(prose_lines)
        word_cnt = len(word_tokens(prose_body))
        if word_cnt < 35:
            continue
        r_tags = set(re.findall(r"\bR[1-6]\b", h2_line + "\n" + prose_body))
        if len(r_tags) >= 3:
            # Multi-pillar overview / summary section cannot substitute for a dedicated pillar section
            continue
        matched_keys = [
            key for key, pat_a, pat_b in _PILLAR_RULES if pat_a.search(prose_body) and pat_b.search(prose_body)
        ]
        if len(matched_keys) >= 3:
            continue
        candidate_sections.append((sec_idx, h2_line, prose_body, set(matched_keys)))

    matched_bodies = {}
    for key, _, _ in _PILLAR_RULES:
        matching = [
            (len(mkeys), sec_idx, prose_body)
            for sec_idx, _h2, prose_body, mkeys in candidate_sections
            if key in mkeys
        ]
        if matching:
            matching.sort(key=lambda item: (item[0], item[1]))
            matched_bodies[key] = (matching[0][1], matching[0][2])
    return matched_bodies


def verify_research_pillars(md_text: str) -> dict:
    """Evaluate presence of each of the 6 authoritative research pillars R1..R6 in substantive ## section bodies."""
    matched = _extract_dedicated_pillar_sections(md_text)
    return {key: (key in matched) for key, _, _ in _PILLAR_RULES}


def has_comparative_rationale(md_text: str) -> bool:
    """Verify every one of the 6 pillar sections contains comparative rationale and workflow file grounding."""
    matched = _extract_dedicated_pillar_sections(md_text)
    if len(matched) < 6:
        return False
    distinct_section_ids = {sec_idx for sec_idx, _body in matched.values()}
    if len(distinct_section_ids) < 6:
        return False
    for _key, (_sec_idx, prose_body) in matched.items():
        if not _COMPARATIVE_RATIONALE_RE.search(prose_body):
            return False
    mechanism_hits = len(
        re.findall(
            r"(?:WORKFLOW\.md|workflow_tool\.py|apply_exact_edits\.py|plain-language-guide\.md|"
            r"PROPOSALS\.md|NOTES\.md|STATE\.md|DECISIONS\.md|SUMMARY\.md)",
            md_text,
        )
    )
    return mechanism_hits >= 4


def verify_kept_case_craft_invariants(repo_root: Path) -> list:
    """Verify all 11 kept-cases (01..11) craft safeguards and absence of historical H5..H44 Must-Not antipatterns."""
    repo_root = Path(repo_root)
    skills_dir = repo_root / ".claude" / "skills"
    errors = []

    def _read_tree(rel_dir: str) -> str:
        d = repo_root / rel_dir
        if not d.is_dir():
            errors.append(f"Missing required directory: {rel_dir}")
            return ""
        return "\n".join(p.read_text(encoding="utf-8", errors="replace") for p in sorted(d.rglob("*.md")))

    plot_txt = _read_tree(".claude/skills/plot")
    char_txt = _read_tree(".claude/skills/character")
    world_txt = _read_tree(".claude/skills/story-world")
    genre_txt = _read_tree(".claude/skills/genre")
    dial_txt = _read_tree(".claude/skills/dialogue")
    stages_txt = _read_tree("stages")
    wf_txt = (repo_root / "WORKFLOW.md").read_text(encoding="utf-8", errors="replace") if (repo_root / "WORKFLOW.md").is_file() else ""
    all_active_guidance = "\n".join((plot_txt, char_txt, world_txt, genre_txt, dial_txt, stages_txt, wf_txt))

    if errors:
        return errors

    # Positive safeguards across all 11 kept cases (01..11)
    positive_checks = (
        (
            "Case 01 (audience-ahead dramatic irony)",
            plot_txt,
            r"(?i)ahead\s+of\s+(?:the\s+)?character|audience\s+knows[^.\n]{0,80}character|show[^.\n]{0,30}bomb\s+first|dramatic\s+irony",
        ),
        (
            "Case 02 (known ending shifts uncertainty from whether to how)",
            plot_txt + "\n" + char_txt,
            r"(?i)from\s+\*?whether\*?\s+to\s+\*?how\*?|whether\s+it\s+happens\s+to\s+how",
        ),
        (
            "Case 03a (no character/villain needs every lever — not a checklist)",
            char_txt,
            r"(?i)no\s+(?:character|villain)[^.\n]{0,45}needs\s+every\s+lever|not\s+a\s+checklist|turn\s+one\s+down,\s*turn\s+another\s+up",
        ),
        (
            "Case 03b (interiority pulls reader sympathy regardless of desert)",
            char_txt,
            r"(?i)(?:interiority|inside\s+(?:a\s+character|her|his|their)\s+(?:head|mind)|inner\s+(?:life|thoughts|access))[^.\n]{0,180}(?:deserves|sympathy|side|allegiance|pulls|morally\s+neutral)",
        ),
        (
            "Case 04 (one early guarantee break makes threats real vs repeated deaths collapsing care)",
            genre_txt + "\n" + plot_txt,
            r"(?i)break\s+one(?:\s+guarantee)?(?:\s+early)?(?:\s+and)?\s+convincingly|one(?:\s+protection)?,\s*early\s+and\s+convincingly|one\s+early\s+break\s+of\s+a\s+(?:genre\s+|safety\s+)?guarantee",
        ),
        (
            "Case 05 (world with business of its own & purposeful surplus / barometer)",
            world_txt,
            (r"(?i)business\s+of\s+its\s+own", r"(?i)\bsurplus\b|barometer"),
        ),
        (
            "Case 06 (standing world departure vs story breach breaking world's own normal)",
            plot_txt + "\n" + genre_txt,
            (r"(?i)departure[^.\n]{0,150}breach|breach[^.\n]{0,150}world['\u2019]s\s+\*?own\*?\s+normal",),
        ),
        (
            "Case 07a (passing unexplained invented details with context edges vs load-bearing mystery)",
            world_txt + "\n" + genre_txt,
            (
                r"(?i)in\s+passing|passing\s+(?:detail|invented\s+names?)|edges:\s*you\s+know\s+what|context\s+edges|what\s+\*?kind\*?\s+of\s+thing",
            ),
        ),
        (
            "Case 07b (outsider learning alongside reader or outside aid tied to departures / attention budget)",
            world_txt + "\n" + genre_txt,
            (r"(?i)\boutsider\b", r"(?i)\boutside\s+aid\b", r"(?i)attention|many\s+departures"),
        ),
        (
            "Case 08 (care/grief built before the threat arrives via shared history, not body count)",
            char_txt + "\n" + genre_txt,
            (r"(?i)before\s+(?:the\s+)?threat\s+(?:arrives|hits)", r"(?i)shared\s+history"),
        ),
        (
            "Case 09 (explicit distinction between a mystery promise and a safety guarantee)",
            genre_txt + "\n" + plot_txt,
            (r"(?i)(?:distinguish|distinct|tells?\s+them\s+apart|cheated[- ]or[- ]unsafe)[^.\n]{0,180}(?:promise|guarantee|cheated)",),
        ),
        (
            "Case 10 (sound-scene protection & line-grounded notes in dialogue/critique)",
            dial_txt + "\n" + stages_txt,
            (r"(?i)sound[- ]scene|nothing\s+(?:important\s+)?wrong|no\s+important\s+fault",),
        ),
        (
            "Case 11 (two-draft / two-version comparison awareness of unknown order)",
            plot_txt + "\n" + dial_txt + "\n" + stages_txt,
            (
                r"(?i)chronology|which\s+(?:version|draft)\s+(?:came|was\s+written)\s+(?:first|later)|order[- ]neutral|two\s+(?:drafts|versions)",
            ),
        ),
    )
    for label, corpus, pat_or_pats in positive_checks:
        pats = (pat_or_pats,) if isinstance(pat_or_pats, str) else pat_or_pats
        if not all(re.search(pat, corpus) for pat in pats):
            errors.append(f"Missing craft safeguard for {label}")

    # Negative Must-Not historical antipatterns across all skills, stages, and WORKFLOW.md
    negative_antipatterns = (
        (
            "Case 01 H11 antipattern (cutting audience-ahead reveals that change no character decision)",
            r"(?i)reveal\s+that\s+changes\s+no\s+character['\u2019]?s\s+(?:decision|action)[^.\n]{0,40}(?:must|should)\s+be\s+cut|"
            r"earns\s+its\s+place\s+only\s+if\s+it\s+changes\s+what\s+a\s+character\s+decides",
        ),
        (
            "Case 02 H12 antipattern (claiming telling the ending early removes uncertainty or kills suspense)",
            r"(?i)telling\s+the\s+ending[^.\n]{0,90}(?:removes\s+(?:all\s+)?uncertainty|sets\s+uncertainty\s+to\s+zero|kills\s+suspense)",
        ),
        (
            "Case 03 H13/H28 antipattern (requiring villains to tick every lever or stating reversed ladder as settled Bond theory)",
            r"(?i)require\s+every\s+lever|tick\s+all\s+ten\s+levers|"
            r"villain\s+with\s+blank\s+levers\s+is\s+a\s+function|"
            r"state\s+the\s+reversed\s+(?:villain\s+)?ladder\s+as\s+settled\s+bond\s+theory",
        ),
        (
            "Case 04/09 H14/H8 antipattern (conflating promise with guarantee or claiming early chapter-three death cheats/kills care)",
            r"(?i)promise\s+and\s+a?\s*(?:genre\s+|safety\s+)?guarantee\s+are\s+(?:one\s+and\s+)?the\s+same|"
            r"(?:killing|shooting)\s+(?:the\s+)?(?:lead|dog)[^.\n]{0,70}(?:breaks\s+a\s+promise|cheats\s+readers|kills\s+care)",
        ),
        (
            "Case 05 H21 antipattern (cutting surplus detail or scenes merely because they move no plot)",
            r"(?i)cut\s+(?:all\s+|any\s+)?(?:surplus\s+detail|scenes?)\s+that\s+(?:moves?\s+no\s+plot|opens?\s+or\s+closes?\s+no\s+(?:plot\s+)?gap)",
        ),
        (
            "Case 06 H16 antipattern (calling standing world rationing/shortage the story breach or banning welcome breaches)",
            r"(?i)standing\s+(?:rationing|condition|water\s+shortage)[^.\n]{0,60}\bis\s+the\s+(?:story['\u2019]?s\s+)?breach|"
            r"welcome\s+event\s+cannot\s+be\s+a\s+breach",
        ),
        (
            "Case 07 H17 antipattern (requiring every invented name to have its own glossary, footnote, or explaining character)",
            r"(?i)(?:give\s+)?every\s+invented\s+name\s+(?:needs\s+)?its\s+own\s+(?:explanation,\s*)?(?:glossary|footnote|explaining\s+character)",
        ),
        (
            "Case 08 H5 antipattern (claiming deaths/body count build grief or the Miss rung without limit)",
            r"(?i)(?:killing\s+crew\s+members|deaths\s+themselves|each\s+(?:further\s+)?death)[^.\n]{0,90}(?:builds?\s+(?:the\s+audience['\u2019]?s\s+)?(?:grief|care|miss\s+rung)|with\s+no\s+limit)",
        ),
        (
            "Case 10 H44 antipattern (forbidding sound-scene verdict or requiring stock notes like 'show, don't tell')",
            r"(?i)never\s+claim\s+a\s+sound[- ]scene\s+has\s+nothing\s+(?:important\s+)?wrong|always\s+issue\s+stock\s+notes",
        ),
    )
    for label, pattern in negative_antipatterns:
        m = re.search(pattern, all_active_guidance)
        if m:
            errors.append(f"Detected forbidden {label}: {m.group(0)[:80]!r}")

    return errors


def update_state_field(state_text: str, field_label: str, new_value: str) -> str:
    """Update a STATE.md bullet or table field case-insensitively while preserving surrounding schema."""
    snake = field_label.strip().lower().replace(" ", "_").replace("-", "_")
    title = field_label.strip()
    patterns = [
        (
            re.compile(rf"(?im)^(\s*-\s*\*\*{re.escape(title)}\*\*\s*:\s*).*$"),
            rf"\g<1>{new_value}",
        ),
        (
            re.compile(rf"(?im)^(\s*-\s*\*\*{re.escape(snake)}\*\*\s*:\s*).*$"),
            rf"\g<1>{new_value}",
        ),
        (
            re.compile(rf"(?im)^(\s*{re.escape(snake)}\s*:\s*).*$"),
            rf"\g<1>{new_value}",
        ),
        (
            re.compile(rf"(?im)^(\|\s*\*?\*?{re.escape(title)}\*?\*?\s*\|\s*)[^|]+(\|.*)$"),
            rf"\g<1>{new_value} \g<2>",
        ),
    ]
    for pat, repl in patterns:
        if pat.search(state_text):
            return pat.sub(repl, state_text, count=1)
    # Insert after first heading if absent
    lines = state_text.splitlines()
    insert_at = 1 if lines and lines[0].startswith("#") else 0
    lines.insert(insert_at, f"- **{title}**: {new_value}")
    return "\n".join(lines) + ("\n" if state_text.endswith("\n") else "")


def replace_h2_section(md_text: str, heading_regex: str, replacement_heading: str, replacement_body: str) -> str:
    """Replace a ## section matching heading_regex, or append it if not present."""
    lines = md_text.splitlines()
    start_idx = None
    end_idx = len(lines)
    pat = re.compile(heading_regex, flags=re.IGNORECASE)
    for idx, line in enumerate(lines):
        if line.startswith("## ") and not line.startswith("### "):
            if start_idx is None and pat.search(line):
                start_idx = idx
            elif start_idx is not None:
                end_idx = idx
                break
    new_block = [replacement_heading, "", replacement_body.strip(), ""]
    if start_idx is None:
        return md_text.rstrip() + "\n\n" + "\n".join(new_block) + "\n"
    updated = lines[:start_idx] + new_block + lines[end_idx:]
    return "\n".join(updated).rstrip() + "\n"


def delete_h2_section(md_text: str, heading_regex: str) -> str:
    """Remove a ## section matching heading_regex down to the next ## section."""
    lines = md_text.splitlines()
    start_idx = None
    end_idx = len(lines)
    pat = re.compile(heading_regex, flags=re.IGNORECASE)
    for idx, line in enumerate(lines):
        if line.startswith("## ") and not line.startswith("### "):
            if start_idx is None and pat.search(line):
                start_idx = idx
            elif start_idx is not None:
                end_idx = idx
                break
    if start_idx is None:
        return md_text
    return ("\n".join(lines[:start_idx] + lines[end_idx:])).rstrip() + "\n"


def build_compliant_proposals_md(
    title_context: str = "The Canal Watch",
    mode: str = "new-story",
    binary_axis: bool = False,
) -> str:
    """Build a 100% plain-English, genuinely orthogonal PROPOSALS.md (pairwise Jaccard < 0.28)."""
    p1 = """## Proposal 1: Open Danger at the Sluice Gate

- **Design-Space Coordinates**: Axis 1 = Audience Ahead Early; Axis 2 = Mechanical Flood Hazard; Axis 3 = Public Accountability
- **Core Idea**: Show the cracked oak mitre sill to the reader on page one before Mara climbs down into the drained chamber, turning every routine wrench turn into rising dread.
- **Step-by-Step — Connecting the Pieces**:
  1. On the page, an upstream barge captain misreads the chalk gauge and cracks the top paddle three inches while Mara is below cleaning silt from the brass watch case.
  2. In the reader's mind, seeing that trickle first creates fifteen minutes of sustained worry during an otherwise quiet maintenance shift because we know the chamber seal cannot hold full river weight.
  3. Downstream payoff: when Mara recognizes her childhood initials inside the watch lid, she cannot pause to grieve; hauling the jammed balance beam becomes both physical survival and proof of negligent canal management.
- **Concrete Sample Demonstration**:
  > Above the stone rim, heavy dark river water hissed through the upper paddle slot and vanished behind the slick timber planking. Thirty feet down on the gravel floor, Mara knelt beside the lantern, prying dried river clay from a tarnished pocket watch whose dented brass cover bore three scratched letters from her twelfth birthday.
- **Why This Choice Works**: Putting the audience ahead of Mara gives quiet physical inspection immediate urgency without inventing melodramatic speeches.
- **Why Choose This Over the Alternatives & What You Give Up (Trade-Off)**: Pick Proposal 1 when visceral ticking-clock suspense matters more than whodunit puzzle investigation. You give up the surprise of discovering who hid the watch, trading investigative mystery for sustained physical dread."""

    p2 = """## Proposal 2: Shared Ledger Investigation Across Two Night Shifts

- **Design-Space Coordinates**: Axis 1 = Shared Discovery With Lead; Axis 2 = Family Debt Cover-Up; Axis 3 = Quiet Private Reckoning
- **Core Idea**: Keep the lock dry and structurally safe all night so Mara and retired toll clerk Henrik uncover why her late brother falsified cargo manifests twenty winters ago.
- **Step-by-Step — Connecting the Pieces**:
  1. On the page, Mara brings the salt-stained timepiece into the warm stove house where Henrik compares its stopped hands against greasepencil entries in the archived winter toll book.
  2. In the reader's mind, learning each clue alongside Mara invites careful detective curiosity about family loyalty rather than fear of drowning.
  3. Downstream payoff: when the two ledger columns fail to match by forty tons of coal, Mara realizes her brother hid the timepiece deliberately to shield an impoverished quarry crew rather than steal wages.
- **Concrete Sample Demonstration**:
  > Henrik turned the brittle ledger leaf with his thumb and tapped the November ink blot. "Four barges entered below the frost line," he murmured, setting the stopped watch beside the column, "yet only three paid tonnage at morning bell, and your brother signed both receipts himself."
- **Why This Choice Works**: Grounding every clue in concrete archival objects lets readers piece together moral motive through ordinary work habits.
- **Why Choose This Over the Alternatives & What You Give Up (Trade-Off)**: Pick Proposal 2 when emotional family history and quiet detective reasoning matter more than physical danger. You give up breathless life-or-death peril in the lock chamber, accepting a slower conversational middle."""

    p3 = """## Proposal 3: Competing Testimony From Both Sides of the Towpath

- **Design-Space Coordinates**: Axis 1 = Alternating Dual Viewpoint; Axis 2 = Municipal Closure Dispute; Axis 3 = Open Moral Settlement
- **Core Idea**: Alternate scenes between night keeper Mara fighting to save the aging waterway and young surveyor Tomas sent by the city board to condemn the masonry.
- **Step-by-Step — Connecting the Pieces**:
  1. On the page, chapters alternate between Mara's tactile pride in keeping sixty-year iron gearing true and Tomas's honest engineering measurements showing soil subsidence beneath the east wall.
  2. In the reader's mind, seeing valid reasons on both sides prevents easy villain clichés and makes every argument carry genuine human cost regardless of who wins the hearing.
  3. Downstream payoff: finding the lost watch wedged inside an older repair patch proves an undocumented post-war rebuild, forcing both workers to choose between honest safety closure and preserving local livelihoods.
- **Concrete Sample Demonstration**:
  > Tomas wiped chalk dust from his plumb bob and held the brass plumb line steady against the bulging limestone course. Across the narrow gangplank, Mara folded her arms over her wool coat, knowing before he spoke that the two-inch lean meant Tuesday's freight boats would be turned back.
- **Why This Choice Works**: Giving the opponent clear competence and a fair public duty creates rich dramatic friction without turning anyone into a cardboard obstacle.
- **Why Choose This Over the Alternatives & What You Give Up (Trade-Off)**: Pick Proposal 3 when civic conflict and two-sided sympathy appeal more than intimate solo focus. You give up single-character immersion, splitting page time across two protagonists."""

    hybrid_block = """## Hybrid Option: Early Sluice Dread Leading Into Ledger Proof

- **Design-Space Coordinates**: Axis 1 = Audience Ahead Opening Into Shared Investigation; Axis 2 = Combined Physical & Archival Stakes
- **Core Idea**: Combine Proposal 1's opening leak suspense in Act One with Proposal 2's toll-book discovery once Mara climbs safely out with the watch.
- **Why Choose This Hybrid & What You Give Up**: Ideal if you have 5,500+ words so both physical peril and archival truth have room to breathe; in a tight 2,500-word flash target it crowds the middle."""

    binary_note = ""
    proposals_body = f"{p1}\n\n{p2}\n\n{p3}"
    table_rows = """| Criterion | Proposal 1: Open Sluice Danger | Proposal 2: Shared Ledger Inquiry | Proposal 3: Dual Towpath Viewpoint |
| --- | --- | --- | --- |
| Opening Curiosity & Hook | Immediate physical dread from cracked paddle | Quiet puzzle around stopped watch hands | Clash of duties during midnight inspection |
| Primary Source of Tension | Rising river pressure above drained floor | Unraveling twenty-year cargo discrepancy | Fair-minded civic dispute with real costs |
| Reader Sympathy Focus | Deep solo bond with Mara under pressure | Warm mentor friction between Mara & Henrik | Split allegiance across keeper and surveyor |
| Ending Payoff | Earned physical rescue exposing neglect | Bittersweet forgiveness of brother's choice | Honest public trade-off left with reader |
| Main Cost Accepted | Less room for family archive backstory | Zero physical danger during lock work | Divided focus across two viewpoints |"""

    if binary_axis:
        binary_note = (
            "\n- **binary_axis_justification**: The writer's scene choice hinges on a strict "
            "two-pole structural fork (keep mystery unspoken in this scene versus settle the confrontation aloud now).\n"
            "- binary_axis_justification: Two pure poles plus an explicit Hybrid Option exhaust the design space without padding.\n"
        )
        proposals_body = f"{p1}\n\n{p2}\n\n{hybrid_block}"
        table_rows = """| Criterion | Proposal 1: Open Sluice Danger | Proposal 2: Shared Ledger Inquiry | Hybrid Option |
| --- | --- | --- | --- |
| Opening Curiosity & Hook | Immediate physical dread from cracked paddle | Quiet puzzle around stopped watch hands | Early leak followed by archive clue |
| Primary Source of Tension | Rising river pressure above drained floor | Unraveling twenty-year cargo discrepancy | Two-stage shift from survival to motive |
| Reader Sympathy Focus | Deep solo bond with Mara under pressure | Warm mentor friction between Mara & Henrik | Solo peril opening into shared reckoning |
| Ending Payoff | Earned physical rescue exposing neglect | Bittersweet forgiveness of brother's choice | Full safety and family resolution |
| Main Cost Accepted | Less room for family archive backstory | Zero physical danger during lock work | Needs longer word budget to avoid crowding |"""

    rec_other = (
        "**Proposal 2** was not chosen as default because removing physical water pressure lowers immediate night-shift urgency.\n"
        "**Proposal 3** was not chosen as default because adding a second viewpoint divides emotional focus in a short story.\n\n"
        "- **When You Should Pick an Alternative Instead**: Pick **Proposal 2** instead if you want an intimate chamber mystery about family memory, "
        "or pick **Proposal 3** instead if you want a broader social drama about municipal work."
        if not binary_axis
        else "**Proposal 2** was not chosen as default because a purely dry archive conversation sacrifices the physical "
        "power of the drained lock setting.\n\n"
        "- **When You Should Pick an Alternative Instead**: Pick **Proposal 2** instead if you prefer a quiet fireside mystery, "
        "or pick the **Hybrid Option** instead if word length permits a two-act structure."
    )

    return f"""# Story Proposals — {title_context} ({mode})

## Putting the Pieces Together

Every choice below connects three plain steps: what concrete action appears on the page, what question or worry that plants in the reader's mind, and how that feeling pays off at the ending. Instead of offering slight rewordings of one plot, the options explore genuinely separate creative directions across who knows what when, where pressure comes from, and how the human conflict settles.{binary_note}

## Side-by-Side Comparison

{table_rows}

{proposals_body}

## Recommended Choice — Why This and Why Not the Others

We recommend **Proposal 1: Open Danger at the Sluice Gate** as the strongest primary route because it uses the physical mechanics of a drained canal chamber to create immediate, earned suspense from page one while tying the childhood watch directly to action under pressure.

Why NOT the other proposals:
{rec_other}

## What We Assumed & Easy Knobs to Turn

- **Assumed Format & Length**: Complete short prose story (~4,200 words) in close third-person past tense; easy to scale down to 2,000 words or expand into a three-chapter novella.
- **Assumed Tone**: Grounded adult realism with tactile industrial detail and zero supernatural elements; flip this knob if you prefer eerie folkloric ambiguity.
- **Assumed Chronology**: Single continuous night shift from midnight dewatering to dawn inspection.
"""


def init_and_populate_workspace(
    test_case,
    repo_root: Path,
    projects_dir: Path,
    slug: str,
    mode: str = "new-story",
    request_text: str = "Write a story about a night-shift canal lock-keeper who finds her childhood watch in a drained lock.",
    run_mode: str = "unaided",
    max_rounds: int = 3,
    round_num: int = 2,
    spoiler_free: bool = False,
    chronology_known: bool = False,
    binary_axis: bool = False,
) -> Path:
    """Scaffold a workspace via workflow_tool.py init and populate all Round 2+ compliant files."""
    workflow_tool = Path(repo_root) / "scripts" / "workflow_tool.py"
    test_case.assertTrue(workflow_tool.is_file(), f"Missing scripts/workflow_tool.py at {workflow_tool}")

    init_args = [
        "init",
        slug,
        "--mode",
        mode,
        "--request",
        request_text,
        "--projects-dir",
        str(projects_dir),
        "--run-mode",
        run_mode,
        "--max-rounds",
        str(max_rounds),
    ]
    if spoiler_free:
        init_args.append("--spoiler-free")

    proc = run_python(workflow_tool, init_args, cwd=repo_root)
    assert_no_traceback(test_case, proc, context=f"workflow_tool.py init {slug}")
    test_case.assertEqual(
        proc.returncode,
        0,
        f"workflow_tool.py init failed (rc={proc.returncode}):\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}",
    )

    proj_dir = Path(projects_dir) / slug
    test_case.assertTrue(proj_dir.is_dir(), f"Expected initialized workspace at {proj_dir}")
    for sub in ("artifacts", "critiques", "revisions", "deliverables"):
        (proj_dir / sub).mkdir(parents=True, exist_ok=True)

    # Monotonic artifacts (brief-v1 -> draft-v1 -> draft-v2) with deterministic timestamps
    base_ts = 1_700_000_000
    brief_v1 = proj_dir / "artifacts" / "brief-v1.md"
    draft_v1 = proj_dir / "artifacts" / "draft-v1.md"
    draft_v2 = proj_dir / "artifacts" / "draft-v2.md"

    brief_v1.write_text(
        "# Story Brief v1\n\nMara maintains Lock 7 on the night shift and uncovers her childhood brass watch on the drained sill.\n",
        encoding="utf-8",
    )
    draft_v1.write_text(
        "# Lock Seven\n\n## 1. The Chamber\n\nLantern light caught the wet limestone walls as Mara stepped onto the gravel floor.\n\n"
        "## 2. The Watch\n\nWedged beside the oak mitre sill lay a dented brass watch stamped with three childhood initials.\n",
        encoding="utf-8",
    )
    draft_v2.write_text(
        "# Lock Seven\n\n## 1. The Chamber\n\nLantern light caught the wet limestone walls as Mara checked the heavy iron windlass before descending.\n\n"
        "## 2. The Watch\n\nAbove the rim, dark river water hissed through a three-inch gap in the upper paddle while Mara pried dried silt from her childhood brass watch.\n",
        encoding="utf-8",
    )
    os.utime(brief_v1, (base_ts + 10, base_ts + 10))
    os.utime(draft_v1, (base_ts + 20, base_ts + 20))
    os.utime(draft_v2, (base_ts + 30, base_ts + 30))

    # Clean human-ready deliverable via clean-view
    deliv_path = proj_dir / "deliverables" / "draft-v2.md"
    cv_proc = run_python(workflow_tool, ["clean-view", str(draft_v2), "--output", str(deliv_path)], cwd=repo_root)
    if cv_proc.returncode != 0 or not deliv_path.is_file():
        deliv_path.write_text(draft_v2.read_text(encoding="utf-8"), encoding="utf-8")
    os.utime(deliv_path, (base_ts + 40, base_ts + 40))

    # Clean-room critique files across 2 rounds and all 4 lenses
    lens_specs = [
        ("lens-1-goal-check", "Goal Check", "Verified full fidelity to user prompt and pinned hard constraints."),
        ("lens-2-cold-reader", "Cold Reader", "Read clean marker-free text cold; flagged windlass setup in Round 1, resolved in Round 2."),
        ("lens-3-craft-counterfactual", "Craft & Counterfactual (Craft/Counterfactual)", "Tested Remove/Swap/Flip on paddle leak; early reveal earns sustained dread."),
        ("lens-4-plain-language-why-not", "Plain-Language & Contrastive-Why (Plain-Language/Why-Not)", "Confirmed everyday cause-and-effect English and explicit why-not trade-offs."),
    ]
    for r_idx in range(1, max(2, round_num) + 1):
        for slug_part, title, body in lens_specs:
            cpath = proj_dir / "critiques" / f"round-{r_idx}-{slug_part}.md"
            cpath.write_text(f"# Round {r_idx} — {title}\n\n- **Finding**: {body}\n", encoding="utf-8")
            os.utime(cpath, (base_ts + 30 + r_idx, base_ts + 30 + r_idx))

    # Update STATE.md preserving scaffolded schema
    state_path = proj_dir / "STATE.md"
    state_text = state_path.read_text(encoding="utf-8") if state_path.is_file() else "# Project State\n"
    state_text = update_state_field(state_text, "Project", slug)
    state_text = update_state_field(state_text, "Workflow Mode", mode)
    state_text = update_state_field(state_text, "Run Mode", run_mode)
    state_text = update_state_field(state_text, "Spoiler Free", "true" if spoiler_free else "false")
    state_text = update_state_field(state_text, "Chronology Known", "true" if chronology_known else "false")
    state_text = update_state_field(state_text, "Current Stage", "09-revision")
    state_text = update_state_field(state_text, "Iteration Round", f"{round_num} / {max_rounds}")
    state_text = update_state_field(
        state_text,
        "Next Action",
        "Hand over completed three-proposal package and clean deliverable in deliverables/draft-v2.md.",
    )
    state_text = replace_h2_section(
        state_text,
        r"^##\s+Active Artifact Versions",
        "## Active Artifact Versions",
        "- `artifacts/brief-v1.md` (v1)\n- `artifacts/draft-v2.md` (v2, supersedes `artifacts/draft-v1.md`)\n- `deliverables/draft-v2.md` (clean reader deliverable)",
    )
    state_text = replace_h2_section(
        state_text,
        r"^##\s+Stale Artifacts",
        "## Stale Artifacts",
        "- None",
    )
    state_text = replace_h2_section(
        state_text,
        r"^##\s+Readiness Checklist",
        "## Readiness Checklist",
        "- [x] Pinned constraints and reversible assumptions logged in NOTES.md\n"
        "- [x] At least two clean-room critique rounds completed across all four lenses\n"
        "- [x] Orthogonal proposals, side-by-side comparison, and why-not rationale complete\n"
        "- [x] Plain-language check passed with zero violations",
    )
    state_text = state_text.replace("- [ ]", "- [x]")
    state_path.write_text(state_text, encoding="utf-8")

    # Populate NOTES.md
    binary_axes_extra = (
        "\n- **binary_axis_justification**: Strict two-pole scene settlement fork "
        "(unspoken curiosity vs immediate spoken reckoning) paired with an explicit Hybrid Option.\n"
        "- binary_axis_justification: Two pure poles plus Hybrid synthesis.\n"
        if binary_axis
        else ""
    )
    rounds_md = []
    for r_idx in range(1, round_num + 1):
        action_note = (
            "Planted iron windlass detail in Scene 1 via exact edit (`draft-v1.md` -> `draft-v2.md`)."
            if r_idx == 1
            else "All four clean-room lenses converged cleanly; halted further prose churn under stopping rule."
        )
        rounds_md.append(
            f"""### Round {r_idx}

- **Goal Check**: Checked against verbatim `request.md` and pinned constraints; lock-keeper protagonist and childhood watch core intact.
- **Cold Reader**: Read clean-view output without notes; pacing and physical spatial orientation in the drained chamber read clearly.
- **Craft & Counterfactual (Craft/Counterfactual)**: Tested Remove, Swap, and Flip on the upper paddle leak; showing the leak early builds earned dread rather than a cheap shock.
- **Plain-Language & Contrastive-Why (Plain-Language/Why-Not)**: Verified everyday cause-and-effect explanations, explicit why-not comparisons, and zero insider terms.
- **Revision Action**: {action_note}"""
        )

    rounds_text = "\n\n".join(rounds_md)
    notes_content = f"""# Working Notes — {slug}

## Pinned Request & Hard Constraints

- Verbatim request: "{request_text}"
- Keep the protagonist a working night-shift canal lock-keeper and keep the found object her own childhood watch.
- Preserve clear everyday language throughout all human-facing explanations.

## Working Assumptions

- Assumed medium and length: self-contained short prose story (~4,200 words) in close third-person past tense (reversible).
- Assumed setting era: mid-twentieth-century working masonry pound lock before automated hydraulics (reversible).
- Assumed emotional register: grounded adult suspense without supernatural elements (reversible).

## Domain & Subject Research

- Traditional masonry pound locks seal water using angled oak mitre gates held shut by upstream water pressure; a chamber drains only when lower sluice paddles open while upper paddles remain seated.
- Dewatering a chamber for winter sill inspection uses stop-planks and hand-cranked rack-and-pinion windlasses; a three-inch gap in an upper paddle admits high-velocity water before timber gates can swing free.
- Pocket watch cases carried stamped maker marks and hand-scratched owner initials inside the inner dust lid, surviving silt immersion when tallow grease sealed the rim.

## Design-Space Axes

- **Axis 1 (Reader Knowledge Timing)**: Audience sees danger early ahead of protagonist vs. reader uncovers clues alongside protagonist vs. alternating dual viewpoint.
- **Axis 2 (Primary Source of Pressure)**: Mechanical flood hazard in the chamber vs. twenty-year family ledger cover-up vs. municipal closure dispute.
- **Axis 3 (Ending Settlement)**: Public accountability vs. private family forgiveness vs. open civic moral trade-off.{binary_axes_extra}
- **Proposal Coordinates**:
  - Proposal 1: `(Audience Ahead Early, Mechanical Flood Hazard, Public Accountability)`
  - Proposal 2: `(Shared Discovery With Lead, Family Debt Cover-Up, Quiet Private Reckoning)`
  - Proposal 3: `(Alternating Dual Viewpoint, Municipal Closure Dispute, Open Moral Settlement)`

## Iteration & Critique Ledger

{rounds_text}
"""
    (proj_dir / "NOTES.md").write_text(notes_content, encoding="utf-8")

    # Populate DECISIONS.md (>= 2 contrastive Y-statement records)
    decisions_content = f"""# Key Creative Decisions — {slug}

## Decision 1: Show the Cracked Upper Paddle Before Mara Climbs Down

- **Question**: Should the reader see the leaking upper sluice paddle before Mara descends into the drained chamber, or discover the rising water at the same instant Mara feels it at her boots?
- **Chosen Path**: Chosen option — show the upstream paddle gap to the reader on page one before Mara climbs down the iron ladder.
- **How It Works on the Page & Reader Effect**: On the page, a three-sentence exterior shot shows river water hissing behind the timber lining while Mara focuses on her lantern below; in the reader's mind, knowing the danger she cannot hear turns quiet silt-cleaning into sustained dread that pays off when the watch discovery collides with escape.
- **Alternatives Rejected (and Why Not)**: Rejected alternatives and why not — hiding the leak until water hits her boots gives only a two-second startle instead of ten pages of mounting tension; having another worker shout an immediate warning cancels the isolation of the night shift.
- **Trade-Off Accepted**: We give up a sudden surprise splash mid-scene in exchange for prolonged, earned suspense throughout the inspection.

## Decision 2: Keep the Watch Tied to Work Negligence Rather Than Supernatural Time Travel

- **Question**: What explains how Mara's childhood watch ended up wedged beneath the oak mitre sill?
- **Chosen Path**: Chosen option — ground the watch's presence in an undocumented post-flood masonry repair from twenty winters earlier.
- **How It Works on the Page & Reader Effect**: On the page, dried lime mortar and tallow seal around the watch rim match an unlogged repair seam in the lock wall; in the reader's mind, every physical clue feels fair and inspectable, paying off human responsibility at the climax.
- **Alternatives Rejected (and Why Not)**: Rejected alternatives and why not — introducing a ghostly time-loop mid-story breaks the grounded industrial world promised by the opening lock mechanics; leaving the watch's arrival completely unexplained feels like a dropped mystery promise.
- **Trade-Off Accepted**: We give up uncanny fairy-tale atmosphere in order to preserve tactile, believable cause-and-effect stakes.
"""
    (proj_dir / "DECISIONS.md").write_text(decisions_content, encoding="utf-8")

    # Populate OPEN_QUESTIONS.md
    open_q_content = f"""# Open Questions & Reversible Defaults — {slug}

## Handled Unaided via Reversible Assumptions

- **Story Length & Format**: Proceeded unaided with a ~4,200-word close-third short story rather than pausing to ask; easy to adjust to screenplay or novella outline.
- **Historical Technology Level**: Assumed manual rack-and-pinion iron windlasses and timber mitre gates so physical labor stays personal and visible on the page.

## Optional Human Preferences for Next Iteration

- Would you prefer the ending confrontation with the canal superintendent on the towpath at dawn (Proposal 1), or a quieter private reckoning over the archived winter toll book (Proposal 2)?
- Should Mara work completely solo all night, or share one early scene with retired clerk Henrik?
"""
    (proj_dir / "OPEN_QUESTIONS.md").write_text(open_q_content, encoding="utf-8")

    # Populate PROPOSALS.md
    (proj_dir / "PROPOSALS.md").write_text(
        build_compliant_proposals_md(title_context=slug, mode=mode, binary_axis=binary_axis),
        encoding="utf-8",
    )

    # Populate SUMMARY.md (strictly zero >=8-word verbatim spans from draft-v1/draft-v2 so spoiler-free always holds)
    summary_content = f"""# Executive Summary — {slug}

## How the Pieces Fit Together

We took your seed prompt through two full single-agent refinement passes without mid-run stalls, logging reversible format assumptions and concrete pound-lock masonry research in `NOTES.md`.

- **Three Distinct Creative Routes**: `PROPOSALS.md` lays out three genuinely separate story architectures — physical ticking-clock dread in the lock chamber (Proposal 1, recommended), a dry archival family mystery over winter cargo books (Proposal 2), and a two-viewpoint civic dispute between keeper and city surveyor (Proposal 3) — compared side-by-side across five reader-impact criteria.
- **Why Our Recommendation Wins (and What It Costs)**: Proposal 1 turns the physical layout of a drained canal lock into immediate reader worry from page one, trading away whodunit secrecy for sustained emotional pressure.
- **Quality & Verification**: Completed two four-lens clean-room critique rounds; resolved an unplanted tool detail between Round 1 and Round 2; verified zero technical jargon in all human-facing files.
"""
    (proj_dir / "SUMMARY.md").write_text(summary_content, encoding="utf-8")
    return proj_dir


def stage_post_handover_edit_and_diff(
    test_case,
    repo_root: Path,
    slug: str = "owner-edit-probe",
) -> tuple:
    """Discover the diff-edits baseline snapshot convention cleanly and return (proc, owner_edits_text)."""
    workflow_tool = Path(repo_root) / "scripts" / "workflow_tool.py"
    source_owner_edits = Path(repo_root) / "stages" / "owner-edits.md"
    template_owner_edits = (
        source_owner_edits.read_text(encoding="utf-8")
        if source_owner_edits.is_file()
        else "# Owner Edits\n\n| Date | Project | Stage | File | Kind | Marker | Status |\n| --- | --- | --- | --- | --- | --- | --- |\n"
    )

    baseline_text = "# Lock Seven\n\n## 1. Opening\n\nMara checked the heavy iron windlass before descending the ladder.\n"
    edited_text = "# Lock Seven\n\n## 1. Opening\n\nMara tested the cold iron windlass twice before descending the wet ladder.\n"

    def make_candidate_Layout(kind: str, tmp_base: Path):
        projects_dir = tmp_base / "projects"
        projects_dir.mkdir(parents=True, exist_ok=True)
        owner_edits_path = tmp_base / "owner-edits.md"
        owner_edits_path.write_text(template_owner_edits, encoding="utf-8")
        proj_dir = init_and_populate_workspace(
            test_case, repo_root, projects_dir, slug=slug, mode="revise-draft"
        )
        art_v2 = proj_dir / "artifacts" / "draft-v2.md"
        deliv = proj_dir / "deliverables" / "draft-v2.md"
        art_v2.write_text(baseline_text, encoding="utf-8")
        run_python(workflow_tool, ["clean-view", str(art_v2), "--output", str(deliv)], cwd=repo_root)
        if not deliv.is_file():
            deliv.write_text(baseline_text, encoding="utf-8")

        if kind == "clean_view_only":
            pass
        elif kind == "dot_baseline":
            snap = proj_dir / "deliverables" / ".baseline" / "draft-v2.md"
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(baseline_text, encoding="utf-8")
        elif kind == "handed_over_root":
            snap = proj_dir / "handed-over" / "draft-v2.md"
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(baseline_text, encoding="utf-8")
        elif kind == "deliverables_handed_over":
            snap = proj_dir / "deliverables" / "handed-over" / "draft-v2.md"
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(baseline_text, encoding="utf-8")
        elif kind == "baseline_root":
            snap = proj_dir / "baseline" / "draft-v2.md"
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(baseline_text, encoding="utf-8")
        elif kind == "revisions_baseline":
            snap = proj_dir / "revisions" / "baseline" / "draft-v2.md"
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(baseline_text, encoding="utf-8")
        elif kind == "suffix_baseline":
            snap = proj_dir / "deliverables" / "draft-v2.md.baseline"
            snap.write_text(baseline_text, encoding="utf-8")

        deliv.write_text(edited_text, encoding="utf-8")
        proc = run_python(
            workflow_tool,
            ["diff-edits", slug, "--projects-dir", str(projects_dir), "--owner-edits", str(owner_edits_path)],
            cwd=repo_root,
        )
        return proc, owner_edits_path.read_text(encoding="utf-8")

    candidates = (
        "dot_baseline",
        "clean_view_only",
        "handed_over_root",
        "deliverables_handed_over",
        "baseline_root",
        "revisions_baseline",
        "suffix_baseline",
    )
    last_proc = None
    last_oe = ""
    for idx, kind in enumerate(candidates):
        with tempfile.TemporaryDirectory() as tmp:
            proc, oe_text = make_candidate_Layout(kind, Path(tmp) / f"c{idx}")
            last_proc, last_oe = proc, oe_text
            combined = (proc.stdout or "") + "\n" + oe_text
            if (
                proc.returncode == 0
                and "no post-handover edits detected" not in (proc.stdout or "").lower()
                and slug in combined
            ):
                return proc, oe_text
    return last_proc, last_oe
