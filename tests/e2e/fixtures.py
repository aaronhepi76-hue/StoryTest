"""Synthetic contract-compliant repository builder and 12-point planted-fault matrix for --self-test."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import re
import shutil
import sys

sys.dont_write_bytecode = True

from tests.e2e.helpers import (
    EXPECTED_GENRE_PROFILES,
    EXPECTED_STAGES,
    FROZEN_THEORY_DIGESTS,
    KEPT_CASE_DIGESTS,
    UNSEEN_ORCHARD_EXPECTED_FILES,
    build_compliant_proposals_md,
    delete_h2_section,
    extract_proposals,
    init_and_populate_workspace,
    make_tree_writable,
    replace_h2_section,
    run_python,
)

PLAIN_LANGUAGE_TERMS = (
    ("departure gap", "standing difference between the story world and everyday reality"),
    ("withholding gap", "fact kept back from the reader on purpose to build curiosity"),
    ("perspective gap", "difference between what two characters or the reader and character know"),
    ("knowledge position", "who knows a key fact first — the audience, the character, or both together"),
    ("terror rung", "dread of an approaching danger before it strikes"),
    ("horror rung", "visceral shock after the danger reveals itself"),
    ("worry rung", "active concern for a vulnerable person facing real stakes"),
    ("miss rung", "deep attachment where the reader would genuinely grieve losing the character"),
    ("rooting rung", "cheering for a character's effort and competence toward a goal"),
    ("curiosity rung", "initial interest in watching what someone unusual will do next"),
    ("iceberg ratio", "how much lived world detail stays implied beneath the surface prose"),
    ("value charge", "emotional shift of a scene from hope to setback or setback to relief"),
    ("pivot word", "exact phrase or gesture where a conversation turns in a new direction"),
    ("visible lever", "concrete trait on the page — competence, humour, desire, specificity — earning care"),
    ("fabula", "chronological sequence of events as they happened in the story world"),
    ("syuzhet", "order and manner in which the story chooses to reveal events to the reader"),
    ("diegetic", "existing inside the characters' physical world on the page"),
    ("parasocial", "felt human attachment to a fictional person"),
    ("anomalous suspense", "tension readers still feel even when they already know how the ending turns out"),
    ("Claude Fable Semantics", "counterfactual choice stress-testing in everyday cause-and-effect language"),
    ("Popperian", "tested by asking what concrete page change would prove an explanation wrong"),
    ("edit-signature", "the exact before-and-after change an edit makes on the page"),
    ("codomain", "range of reader reactions a scene choice can produce"),
    ("held if", "works on condition that an earlier setup stays in place"),
    ("does not bear yet", "not yet tested by the scenes written so far"),
    ("provenance: fitted", "tailored directly to a specific constraint in the writer's brief"),
    ("provenance: built", "constructed during planning to connect two story beats cleanly"),
    ("provenance: asserted", "assumed as a reversible starting default"),
    ("status: held", "verified to carry its weight on the page"),
    ("status: loose", "optional detail that could change without breaking the plot"),
    ("status: idle", "detail currently doing no work for world, character, or suspense"),
    ("status: two routes", "genuine creative fork offering two valid story directions"),
    ("breach", "event that breaks the story world's own established normal"),
    ("mystery promise", "repeatedly pressed question the story owes the reader a fair answer to"),
    ("genre guarantee", "baseline safety assumption that an early shock can break once to make peril real"),
    ("world surplus", "small lived-in detail that gives the setting business of its own beyond plot mechanics"),
    ("attention budget", "how many unfamiliar world details a first-time reader can absorb in one chapter"),
    ("interiority", "direct access to a character's unspoken thoughts, which strongly pulls reader sympathy"),
    ("subtext", "what a speaker actually wants beneath the polite surface topic of dialogue"),
    ("turn", "moment in a scene where new action or information shifts power between characters"),
    ("setup and payoff", "early concrete plant that makes a later resolution feel earned rather than lucky"),
    ("clean-room read", "reading stripped story prose cold without planning tags or self-justifying notes"),
)

REFERENCE_WORKFLOW_TOOL = '''#!/usr/bin/env python3
"""Reference stdlib workflow_tool.py implementing the StoryTest CLI workflow contract."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys

VALID_MODES = ("new-story", "revise-draft", "craft-diagnosis", "compare-drafts", "story-to-screenplay")
VALID_RUN_MODES = ("unaided", "interactive")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
VERIFY_RE = re.compile(r"^##\\s+Verify(?:\\s*\\[from:[^\\]]*\\])?\\s*$", re.IGNORECASE)
FROM_TAG_RE = re.compile(r"\\s*\\[from:\\s*[^\\]]+\\]")
BANNED_EBOOKS = (".epub", ".mobi", ".azw3", ".pdf")

JARGON_RULES = [
    (re.compile(r"\\[from:\\s*[^\\]]+\\]"), "Strip internal [from: ...] provenance tag via clean-view."),
    (
        re.compile(
            r"\\b(LLM|LLMs|subagent|subagents|context window|Layer [0-4]|ICM|sha256|commit gate|githook|githooks|regex|heuristic|proxy metric)\\b"
        ),
        "Replace software/AI process terminology with plain reader-focused workflow language.",
    ),
    (
        re.compile(r"\\b(Claude Fable Semantics|Popperian|edit-signature|codomain|held if|does not bear yet)\\b"),
        "Translate formal-semantics phrasing into plain cause-and-effect story terms.",
    ),
    (
        re.compile(r"provenance:\\s*(fitted|built|asserted)|status:\\s*(held|loose|idle|two routes)"),
        "State plainly whether a choice comes from the writer's request, story logic, or a reversible assumption.",
    ),
    (
        re.compile(
            r"\\b(departure gap|withholding gap|perspective gap|knowledge position|terror rung|horror rung|"
            r"iceberg ratio|value charge|pivot word|visible lever|fabula|syuzhet|diegetic|parasocial|anomalous suspense)\\b",
            re.IGNORECASE,
        ),
        "Translate workshop shorthand using stages/plain-language-guide.md (what is on the page -> reader effect -> payoff).",
    ),
]

SUBAGENT_BANS = (
    re.compile(r"Nobody grades their own work", re.IGNORECASE),
    re.compile(r"run by an agent that did not write it", re.IGNORECASE),
    re.compile(r"one agent each,\\s*none of whom wrote the target", re.IGNORECASE),
)


def repo_root_default() -> Path:
    return Path(__file__).resolve().parent.parent


def strip_fenced(md_text: str) -> str:
    out, in_fence, marker = [], False, ""
    for line in md_text.splitlines():
        m = re.match(r"^(`{3,}|~{3,})", line.lstrip())
        if m:
            ch = m.group(1)[0]
            if not in_fence:
                in_fence, marker = True, ch
                out.append("")
                continue
            if ch == marker:
                in_fence, marker = False, ""
                out.append("")
                continue
        out.append("" if in_fence else line)
    return "\\n".join(out)


def slugify_heading(text: str) -> str:
    cleaned = re.sub(r"`([^`]*)`", r"\\1", text)
    cleaned = re.sub(r"\\[([^\\]]+)\\]\\([^)]+\\)", r"\\1", cleaned).strip().lower()
    cleaned = re.sub(r"[^\\w\\s-]", "", cleaned)
    return re.sub(r"\\s+", "-", cleaned)


def heading_anchors(md_path: Path) -> set:
    anchors, counts = set(), {}
    for line in strip_fenced(md_path.read_text(encoding="utf-8", errors="replace")).splitlines():
        m = re.match(r"^#{1,6}\\s+(.+?)\\s*$", line)
        if m:
            base = slugify_heading(m.group(1))
            if base:
                idx = counts.get(base, 0)
                counts[base] = idx + 1
                anchors.add(base if idx == 0 else f"{base}-{idx}")
    return anchors


def word_tokens(text: str) -> list:
    norm = (
        text.replace("\\u2019", "'")
        .replace("\\u2018", "'")
        .replace("\\u2014", " ")
        .replace("\\u2013", " ")
        .lower()
    )
    return re.findall(r"[a-z0-9']+", norm)


def clean_view_text(raw: str) -> str:
    no_comments = re.sub(r"<!--.*?-->", "", raw, flags=re.DOTALL)
    kept_lines = []
    for line in no_comments.splitlines():
        if VERIFY_RE.match(line):
            break
        had_tag = bool(FROM_TAG_RE.search(line))
        cleaned = FROM_TAG_RE.sub("", line).rstrip()
        if had_tag and not cleaned.strip():
            continue
        if had_tag and cleaned.strip().startswith("*") and cleaned.strip().endswith("*") and not cleaned.strip().startswith("**"):
            continue
        kept_lines.append(cleaned)
    return "\\n".join(kept_lines).strip() + "\\n"


def parse_state_kv(state_text: str) -> dict:
    kv = {}
    for line in state_text.splitlines():
        m = re.match(r"^\\s*-\\s*\\*\\*([^*]+)\\*\\*\\s*:\\s*(.*?)\\s*$", line)
        if m:
            key = m.group(1).strip().lower().replace(" ", "_").replace("-", "_")
            kv[key] = m.group(2).strip()
    return kv


def get_h2_body(md_text: str, pattern: str):
    lines = md_text.splitlines()
    start = None
    pat = re.compile(pattern, re.IGNORECASE)
    for idx, ln in enumerate(lines):
        if ln.startswith("## ") and not ln.startswith("### "):
            if start is None and pat.search(ln):
                start = idx + 1
            elif start is not None:
                return "\\n".join(lines[start:idx]).strip()
    return "\\n".join(lines[start:]).strip() if start is not None else None


def cmd_init(args) -> int:
    slug = args.slug or ""
    if not SLUG_RE.match(slug):
        print(f"ERROR: invalid kebab-case slug {slug!r}", file=sys.stderr)
        return 1
    if args.mode not in VALID_MODES:
        print(f"ERROR: invalid mode {args.mode!r}", file=sys.stderr)
        return 1
    if args.run_mode not in VALID_RUN_MODES:
        print(f"ERROR: invalid run-mode {args.run_mode!r}", file=sys.stderr)
        return 1
    if args.max_rounds < 1:
        print("ERROR: --max-rounds must be >= 1", file=sys.stderr)
        return 1

    from_slug = getattr(args, "from_project", None)
    if from_slug is not None and args.mode != "story-to-screenplay":
        print("ERROR: --from-project requires story-to-screenplay", file=sys.stderr)
        return 1

    root = repo_root_default()
    projects_dir = Path(args.projects_dir).resolve() if args.projects_dir else (root / "projects")
    proj_dir = (projects_dir / slug).resolve()
    if proj_dir.parent != projects_dir.resolve():
        print("ERROR: path traversal refused", file=sys.stderr)
        return 1
    if proj_dir.exists() and not args.force:
        print(f"ERROR: workspace already exists: {proj_dir} (pass --force to overwrite)", file=sys.stderr)
        return 1

    src_story = None
    if from_slug:
        src_p = (projects_dir / from_slug).resolve()
        if not src_p.is_dir():
            print(f"ERROR: missing source project: {from_slug}", file=sys.stderr)
            return 1
        cands = [p for p in sorted((src_p / "deliverables").glob("*.md")) if p.name.lower() != "readme.md"]
        if not cands:
            cands = sorted((src_p / "artifacts").glob("draft-v*.md"))
        if not cands:
            print(f"ERROR: no prose draft in {from_slug}", file=sys.stderr)
            return 1
        src_story = clean_view_text(cands[-1].read_text(encoding="utf-8"))

    req_text = args.request or ""
    if args.request_file:
        rf = Path(args.request_file)
        if not rf.is_file():
            print(f"ERROR: --request-file not found: {rf}", file=sys.stderr)
            return 1
        req_text = rf.read_text(encoding="utf-8")

    proj_dir.mkdir(parents=True, exist_ok=True)
    for sub in ("artifacts", "critiques", "revisions", "deliverables"):
        (proj_dir / sub).mkdir(parents=True, exist_ok=True)
    if src_story is not None:
        (proj_dir / "artifacts" / "source-story-v1.md").write_text(src_story, encoding="utf-8")

    (proj_dir / "request.md").write_text((req_text.strip() or f"Story request for {slug}.") + "\\n", encoding="utf-8")
    tmpl_dir = root / "templates"
    subs = {
        "{{slug}}": slug,
        "{{mode}}": args.mode,
        "{{run_mode}}": args.run_mode,
        "{{max_rounds}}": str(args.max_rounds),
        "{{spoiler_free}}": "true" if args.spoiler_free else "false",
    }
    for name in ("STATE.md", "NOTES.md", "DECISIONS.md", "OPEN_QUESTIONS.md", "PROPOSALS.md", "SUMMARY.md"):
        src = tmpl_dir / name
        content = src.read_text(encoding="utf-8") if src.is_file() else f"# {name}\\n"
        for k, v in subs.items():
            content = content.replace(k, v)
        (proj_dir / name).write_text(content, encoding="utf-8")
    return 0


def evaluate_status(proj_dir: Path, slug: str) -> dict:
    errors, warnings = [], []
    if not proj_dir.is_dir():
        return {
            "ok": False,
            "slug": slug,
            "mode": "",
            "stage": "",
            "round": 0,
            "max_rounds": 0,
            "errors": [f"Workspace not found: {proj_dir}"],
            "warnings": [],
        }
    state_p = proj_dir / "STATE.md"
    notes_p = proj_dir / "NOTES.md"
    if not state_p.is_file():
        errors.append("Missing STATE.md")
    if not notes_p.is_file():
        errors.append("Missing NOTES.md")
    kv = parse_state_kv(state_p.read_text(encoding="utf-8")) if state_p.is_file() else {}

    mode = kv.get("workflow_mode", "")
    run_mode = kv.get("run_mode", "")
    stage = kv.get("current_stage", "")
    next_action = kv.get("next_action", "")
    round_raw = kv.get("iteration_round", "")

    if mode not in VALID_MODES:
        errors.append(f"Invalid or missing workflow_mode: {mode!r}")
    if run_mode not in VALID_RUN_MODES:
        errors.append(f"Invalid or missing run_mode: {run_mode!r}")
    if not stage or "<" in stage or stage.upper() in {"TODO", "TBD"}:
        errors.append(f"Invalid or placeholder current_stage: {stage!r}")
    if not next_action or "<" in next_action or next_action.strip().upper() in {"TODO", "TBD", "PLACEHOLDER"}:
        errors.append(f"Invalid or placeholder next_action: {next_action!r}")

    cur_round, max_rounds = 0, 0
    m_rnd = re.match(r"^(\\d+)\\s*/\\s*(\\d+)$", round_raw)
    if not m_rnd:
        errors.append(f"Invalid iteration_round format: {round_raw!r}")
    else:
        cur_round, max_rounds = int(m_rnd.group(1)), int(m_rnd.group(2))
        if not (1 <= cur_round <= max_rounds):
            errors.append(f"iteration_round out of bounds: {cur_round} / {max_rounds}")

    if notes_p.is_file():
        notes_txt = notes_p.read_text(encoding="utf-8")
        pinned = get_h2_body(notes_txt, r"^##\\s+Pinned Request")
        assump = get_h2_body(notes_txt, r"^##\\s+Working Assumptions")
        if not pinned or len(pinned.strip()) < 10 or "TODO" in pinned:
            errors.append("NOTES.md missing non-placeholder Pinned Request & Hard Constraints")
        if not assump or len(assump.strip()) < 10 or "TODO" in assump:
            errors.append("NOTES.md missing non-placeholder Working Assumptions")

    art_dir = proj_dir / "artifacts"
    by_stem = {}
    if art_dir.is_dir():
        for p in sorted(art_dir.glob("*.md")):
            vm = re.match(r"^(.+)-v(\\d+)\\.md$", p.name)
            if vm:
                by_stem.setdefault(vm.group(1), {})[int(vm.group(2))] = p
    for stem, ver_map in by_stem.items():
        max_v = max(ver_map)
        for expected_v in range(1, max_v + 1):
            if expected_v not in ver_map:
                errors.append(f"Artifact monotonicity violation for '{stem}': missing v{expected_v} before v{max_v}")

    if "brief" in by_stem and "draft" in by_stem:
        latest_brief = by_stem["brief"][max(by_stem["brief"])]
        latest_draft = by_stem["draft"][max(by_stem["draft"])]
        if latest_brief.stat().st_mtime > latest_draft.stat().st_mtime + 0.5:
            stale_sec = get_h2_body(state_p.read_text(encoding="utf-8"), r"^##\\s+Stale Artifacts") or ""
            if latest_draft.name not in stale_sec:
                errors.append(
                    f"Downstream artifact {latest_draft.name} is older than upstream {latest_brief.name} and unmarked in Stale Artifacts"
                )

    return {
        "ok": len(errors) == 0,
        "slug": slug,
        "mode": mode,
        "stage": stage,
        "round": cur_round,
        "max_rounds": max_rounds,
        "errors": errors,
        "warnings": warnings,
        "_kv": kv,
    }


def cmd_status(args) -> int:
    root = repo_root_default()
    projects_dir = Path(args.projects_dir).resolve() if args.projects_dir else (root / "projects")
    res = evaluate_status(projects_dir / args.slug, args.slug)
    res.pop("_kv", None)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"Status {args.slug}: {'OK' if res['ok'] else 'FAILED'}")
        for err in res["errors"]:
            print(f"  - {err}")
    return 0 if res["ok"] else 1


def cmd_clean_view(args) -> int:
    in_path = Path(args.input_file)
    if not in_path.is_file():
        print(f"ERROR: input file not found: {in_path}", file=sys.stderr)
        return 1
    cleaned = clean_view_text(in_path.read_text(encoding="utf-8"))
    if args.output:
        out_p = Path(args.output)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(cleaned, encoding="utf-8")
        if out_p.parent.name == "deliverables":
            snap = out_p.parent / ".baseline" / out_p.name
            snap.parent.mkdir(parents=True, exist_ok=True)
            snap.write_text(cleaned, encoding="utf-8")
    else:
        sys.stdout.write(cleaned)
    return 0


def scan_jargon_paths(paths: list) -> tuple:
    violations = []
    for raw_p in paths:
        p = Path(raw_p)
        if not p.exists():
            return None, f"Path does not exist: {p}"
        targets = [p] if p.is_file() else sorted(x for x in p.rglob("*.md") if x.is_file())
        for tf in targets:
            for line_no, line in enumerate(tf.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
                for regex, suggestion in JARGON_RULES:
                    for m in regex.finditer(line):
                        violations.append(
                            {
                                "file": str(tf),
                                "line": line_no,
                                "term": m.group(0),
                                "suggestion": suggestion,
                            }
                        )
    return violations, None


def cmd_check_jargon(args) -> int:
    violations, err = scan_jargon_paths(args.paths)
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 1
    payload = {"ok": len(violations) == 0, "violations": violations}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        for v in violations:
            print(f"{v['file']}:{v['line']}: '{v['term']}' -> {v['suggestion']}")
    return 0 if payload["ok"] else 1


def extract_proposal_sections(prop_txt: str) -> list:
    sections, cur_h, cur_b = [], None, []
    for ln in prop_txt.splitlines():
        if ln.startswith("## ") and not ln.startswith("### "):
            if cur_h is not None:
                sections.append((cur_h, "\\n".join(cur_b).strip()))
                cur_h, cur_b = None, []
            if re.match(r"^##\\s+Proposal\\s+\\d+(?:\\s*:|\\b)", ln, re.I):
                cur_h, cur_b = ln.strip(), []
        elif cur_h is not None:
            cur_b.append(ln)
    if cur_h is not None:
        sections.append((cur_h, "\\n".join(cur_b).strip()))
    return sections


def cmd_validate_deliverable(args) -> int:
    root = repo_root_default()
    projects_dir = Path(args.projects_dir).resolve() if args.projects_dir else (root / "projects")
    proj_dir = projects_dir / args.slug
    st = evaluate_status(proj_dir, args.slug)
    kv = st.pop("_kv", {})
    errors = list(st["errors"])
    checks = {"status": st["ok"]}

    if not proj_dir.is_dir():
        if args.json:
            print(json.dumps({"ok": False, "checks": checks, "errors": errors}, indent=2))
        else:
            print("\\n".join(errors), file=sys.stderr)
        return 1

    if st["round"] < 2:
        errors.append(f"validate-deliverable requires >= 2 completed rounds, got {st['round']}")

    req_p = proj_dir / "request.md"
    if not req_p.is_file() or not req_p.read_text(encoding="utf-8").strip():
        errors.append("request.md is missing or empty")

    notes_txt = (proj_dir / "NOTES.md").read_text(encoding="utf-8") if (proj_dir / "NOTES.md").is_file() else ""
    axes_body = get_h2_body(notes_txt, r"^##\\s+Design[- ]Space Axes")
    if not axes_body or len(axes_body.strip()) < 15:
        errors.append("NOTES.md missing non-empty Design-Space Axes section")

    crit_txt = notes_txt + "\\n" + "\\n".join(
        p.read_text(encoding="utf-8") for p in sorted((proj_dir / "critiques").glob("*.md"))
    ) if (proj_dir / "critiques").is_dir() else notes_txt
    for lens_re, lens_name in (
        (r"goal\\s+check", "Goal Check"),
        (r"(?:cold|first[- ]time)(?:[\\s-]+first[- ]time)?\\s+reader", "Cold Reader"),
        (r"counterfactual", "Craft/Counterfactual"),
        (r"plain[- ]language.*(?:why[- ]not|contrastive)", "Plain-Language/Why-Not"),
    ):
        if not re.search(lens_re, notes_txt, re.I) or not re.search(lens_re, crit_txt, re.I):
            errors.append(f"Missing required clean-room critique lens: {lens_name}")

    prop_p = proj_dir / "PROPOSALS.md"
    prop_txt = prop_p.read_text(encoding="utf-8") if prop_p.is_file() else ""
    if not re.search(r"(?im)^##+\\s+.*(?:putting the pieces together|overview)", prop_txt):
        errors.append("PROPOSALS.md missing Overview / Putting the Pieces Together section")

    comp_body = get_h2_body(prop_txt, r"^##\\s+.*(?:side-by-side|comparison)") or ""
    table_rows = [
        ln for ln in comp_body.splitlines() if ln.strip().startswith("|") and not re.match(r"^\\|\\s*[-:]+", ln.strip())
    ]
    if len(table_rows) < 4:
        errors.append("PROPOSALS.md Side-by-Side Comparison must include a markdown table with >= 4 criteria/rows")

    proposals = extract_proposal_sections(prop_txt)
    has_binary = bool(
        re.search(r"binary[_ ]axis[_ ]justification", prop_txt + "\\n" + notes_txt, re.I)
        and re.search(r"(?im)^##+\\s+.*Hybrid", prop_txt)
    )
    min_props = 2 if has_binary else 3
    if len(proposals) < min_props:
        errors.append(f"PROPOSALS.md requires >= {min_props} proposals, found {len(proposals)}")

    coords = []
    for idx, (h, body) in enumerate(proposals, start=1):
        for req_pat, req_label in (
            (r"Core Idea", "Core Idea"),
            (r"Step-by-Step|Connecting the Pieces", "Step-by-Step"),
            (r"Sample|Demonstration|Scene", "Concrete Sample"),
            (r"Why This Choice Works", "Why This Choice Works"),
            (r"Why Choose This Over|What You Give Up|Trade-Off", "Why Choose Over Alternatives & Trade-Off"),
        ):
            if not re.search(req_pat, body, re.I):
                errors.append(f"Proposal {idx} missing '{req_label}'")
        cm = re.search(r"Design-Space Coordinates\\*\\*\\s*:\\s*(.+)$", body, re.M | re.I)
        if cm:
            coords.append(cm.group(1).strip().lower())
    if len(coords) >= 2 and len(set(coords)) < len(coords):
        errors.append("Proposals share duplicate Design-Space Coordinates")

    for i in range(len(proposals)):
        for j in range(i + 1, len(proposals)):
            wa, wb = set(word_tokens(proposals[i][1])), set(word_tokens(proposals[j][1]))
            sim = (len(wa & wb) / len(wa | wb)) if (wa | wb) else 1.0
            if sim >= 0.72:
                errors.append(f"Proposals {i+1} and {j+1} exceed Jaccard similarity limit ({sim:.3f} >= 0.72)")

    rec_body = get_h2_body(prop_txt, r"^##\\s+.*Recommend.*Why\\s+Not")
    missing_rec_props = [
        pn for pn in range(1, len(proposals) + 1) if not re.search(rf"\\b(?:Proposal|Option)\\s+{pn}\\b", rec_body or "", re.I)
    ]
    if not rec_body or missing_rec_props or not re.search(r"not|instead|alternativ|rejected", rec_body, re.I):
        errors.append("PROPOSALS.md Comparative Recommendation must address all proposals and explain why alternatives were rejected")

    knobs_body = get_h2_body(prop_txt, r"^##\\s+.*(?:Assumed|Assumptions).*Knobs")
    if not knobs_body or len(knobs_body.strip()) < 15:
        errors.append("PROPOSALS.md missing Assumptions & Easy Knobs section")

    dec_txt = (proj_dir / "DECISIONS.md").read_text(encoding="utf-8") if (proj_dir / "DECISIONS.md").is_file() else ""
    dec_blocks = re.split(r"(?im)^##\\s+Decision\\s+\\d+", dec_txt)[1:]
    if len(dec_blocks) < 2:
        errors.append("DECISIONS.md must contain >= 2 decision records")
    for d_idx, d_body in enumerate(dec_blocks, start=1):
        for pat, lbl in (
            (r"Chosen\\s+(?:Path|Option)", "Chosen Option/Path"),
            (r"Alternatives\\s+Rejected|Rejected\\s+Alternatives", "Rejected Alternatives & Why Not"),
            (r"Reader\\s+Effect", "Reader Effect"),
            (r"Trade[- ]Off\\s+Accepted", "Trade-Off Accepted"),
        ):
            if not re.search(pat, d_body, re.I):
                errors.append(f"Decision {d_idx} missing '{lbl}'")

    sum_txt = (proj_dir / "SUMMARY.md").read_text(encoding="utf-8") if (proj_dir / "SUMMARY.md").is_file() else ""
    chron_known = kv.get("chronology_known", "false").lower() == "true"
    if kv.get("workflow_mode") == "compare-drafts" and not chron_known:
        order_patterns = (
            ("was cut from", r"\\b(?:was|were|is|been)\\s+cut\\s+from\\b"),
            ("restored from", r"\\brestored?\\s+from\\b"),
            ("originally", r"\\boriginally\\b"),
            ("the newer draft", r"\\bthe\\s+(?:newer|older|earlier|later|original|revised)\\s+(?:draft|version)\\b"),
            ("the new ending", r"\\bthe\\s+(?:new|old|original)\\s+ending\\b"),
            ("you cut/added", r"\\byou\\s+(?:cut|added|removed|deleted|restored)\\b"),
            ("in the revision", r"\\bin\\s+the\\s+revision\\b"),
        )
        for doc_label, doc_body in (("PROPOSALS.md", prop_txt), ("SUMMARY.md", sum_txt)):
            for phrase_lbl, phrase_rx in order_patterns:
                if re.search(phrase_rx, doc_body, re.I):
                    errors.append(
                        f"{doc_label}: compare-drafts with chronology_known=false forbids order-assuming phrase '{phrase_lbl}'"
                    )

    if kv.get("spoiler_free", "false").lower() == "true":
        draft_Grams = set()
        draft_files = list((proj_dir / "deliverables").glob("*.md")) + list((proj_dir / "artifacts").glob("draft-*.md"))
        for df in draft_files:
            dw = word_tokens(df.read_text(encoding="utf-8"))
            for k in range(0, max(0, len(dw) - 7)):
                draft_Grams.add(tuple(dw[k : k + 8]))
        sw = word_tokens(sum_txt)
        for k in range(0, max(0, len(sw) - 7)):
            if tuple(sw[k : k + 8]) in draft_Grams:
                errors.append("Spoiler-free violation: SUMMARY.md quotes >= 8 consecutive words from story drafts")
                break

    jargon_targets = [
        p
        for p in (
            proj_dir / "PROPOSALS.md",
            proj_dir / "SUMMARY.md",
            proj_dir / "DECISIONS.md",
            *sorted((proj_dir / "deliverables").glob("*.md")),
        )
        if p.is_file()
    ]
    j_violations, _ = scan_jargon_paths(jargon_targets)
    if j_violations:
        errors.append(f"Human-facing deliverables contain {len(j_violations)} jargon violation(s)")
    checks["jargon_free"] = not bool(j_violations)

    ok = len(errors) == 0
    payload = {"ok": ok, "checks": checks, "errors": errors}
    if args.json:
        print(json.dumps(payload, indent=2))
    elif not ok:
        print("\\n".join(errors), file=sys.stderr)
    return 0 if ok else 1


def cmd_diff_edits(args) -> int:
    root = repo_root_default()
    projects_dir = Path(args.projects_dir).resolve() if args.projects_dir else (root / "projects")
    proj_dir = projects_dir / args.slug
    if not proj_dir.is_dir():
        print(f"ERROR: workspace not found: {proj_dir}", file=sys.stderr)
        return 1

    deliv_dir = proj_dir / "deliverables"
    diffs = []
    if deliv_dir.is_dir():
        for dfile in sorted(deliv_dir.glob("*.md")):
            candidates = [
                deliv_dir / ".baseline" / dfile.name,
                proj_dir / "handed-over" / dfile.name,
                deliv_dir / "handed-over" / dfile.name,
                proj_dir / "baseline" / dfile.name,
                proj_dir / "revisions" / "baseline" / dfile.name,
                deliv_dir / f"{dfile.name}.baseline",
            ]
            base_text = None
            for cand in candidates:
                if cand.is_file():
                    base_text = cand.read_text(encoding="utf-8")
                    break
            if base_text is None and (proj_dir / "artifacts" / dfile.name).is_file():
                base_text = clean_view_text((proj_dir / "artifacts" / dfile.name).read_text(encoding="utf-8"))
            if base_text is not None and base_text != dfile.read_text(encoding="utf-8"):
                diffs.append(dfile.name)

    if not diffs:
        print("No post-handover edits detected")
        return 0

    rows = [
        f"| 2026-12-11 | {args.slug} | 09-revision | deliverables/{fname} | post-handover edit | clean | recorded |"
        for fname in diffs
    ]
    if args.owner_edits:
        oe_p = Path(args.owner_edits)
        existing = oe_p.read_text(encoding="utf-8") if oe_p.is_file() else ""
        oe_p.write_text(existing.rstrip() + "\\n" + "\\n".join(rows) + "\\n", encoding="utf-8")
    for r in rows:
        print(r)
    return 0


def cmd_check_repo(args) -> int:
    root = Path(args.root).resolve() if args.root else repo_root_default()
    errors = []
    checks = {
        "frozen_theories": True,
        "file_size_ceiling": True,
        "no_ebook_binaries": True,
        "no_legacy_clutter": True,
        "no_stage_outputs": True,
        "markdown_links": True,
        "single_agent_entrypoints": True,
    }
    if not root.is_dir():
        for k in checks:
            checks[k] = False
        payload = {"ok": False, "checks": checks, "errors": [f"Repository root not found: {root}"]}
        if args.json:
            print(json.dumps(payload, indent=2))
        return 1

    # 1. Frozen owner theories
    frozen_list = root / ".claude" / "skills" / "error-correction" / "frozen-files.txt"
    expected_theories = {
        "sources/implied-world-theory.md",
        "sources/gap-theory-of-narrative.md",
        "sources/anticipation-theory.md",
        "sources/bond-theory.md",
        "sources/affective-resonance-theory.md",
        "sources/circumstance-and-agency-theory.md",
    }
    if not frozen_list.is_file():
        checks["frozen_theories"] = False
        errors.append("Missing .claude/skills/error-correction/frozen-files.txt")
    else:
        parsed = {}
        for ln in frozen_list.read_text(encoding="utf-8").splitlines():
            s = ln.strip()
            if not s or s.startswith("#"):
                continue
            m = re.match(r"^([0-9a-f]{64})\\s+(.+?)\\s+added\\s+\\S+", s)
            if m:
                parsed[m.group(2)] = m.group(1)
        for rel in sorted(expected_theories):
            fp = root / rel
            if not fp.is_file():
                checks["frozen_theories"] = False
                errors.append(f"Missing frozen theory: {rel}")
            elif rel not in parsed or hashlib.sha256(fp.read_bytes()).hexdigest() != parsed[rel]:
                checks["frozen_theories"] = False
                errors.append(f"Frozen theory SHA-256 mismatch: {rel}")

    # 2. Legacy clutter & stages/*/output/
    for pat in ("22 Questions*", "26 Test*", "27 Corrections.md", "37 Record*", "38 Findings*", "StoryTest - project story.md"):
        for hit in root.glob(pat):
            checks["no_legacy_clutter"] = False
            errors.append(f"Legacy root clutter present: {hit.name}")
    for rel_dir in ("foundations", "iteration-data", ".githooks", ".claude/reviews", ".claude/agents"):
        if (root / rel_dir).exists():
            checks["no_legacy_clutter"] = False
            errors.append(f"Legacy directory present: {rel_dir}")
    stages_dir = root / "stages"
    if stages_dir.is_dir():
        for sd in sorted(stages_dir.iterdir()):
            if sd.is_dir() and (sd / "output").exists():
                checks["no_stage_outputs"] = False
                errors.append(f"Legacy stage output directory present: stages/{sd.name}/output")

    # 3. Walk non-hidden files + .claude (<100,000B & zero ebook binaries)
    for cur_dir, dirnames, filenames in os.walk(root):
        rel_d = os.path.relpath(cur_dir, root)
        if rel_d == ".":
            dirnames[:] = sorted(d for d in dirnames if not (d.startswith(".") and d != ".claude"))
        for fn in sorted(filenames):
            fp = Path(cur_dir) / fn
            rel_f = fp.relative_to(root).as_posix()
            if fp.is_file():
                if fp.suffix.lower() in BANNED_EBOOKS:
                    checks["no_ebook_binaries"] = False
                    errors.append(f"Copyrighted ebook binary prohibited: {rel_f}")
                elif fp.stat().st_size >= 100_000:
                    checks["file_size_ceiling"] = False
                    errors.append(f"File exceeds <100,000 byte limit: {rel_f}")

    # 4. Internal links & anchors
    md_targets = []
    for rel_top in ("README.md", "CLAUDE.md", "WORKFLOW.md", "CONTEXT.md"):
        if (root / rel_top).is_file():
            md_targets.append(root / rel_top)
    for sub_glob in ("_config/*.md", "docs/*.md", "templates/*.md"):
        md_targets.extend(sorted(root.glob(sub_glob)))
    for tree_dir in ("stages", ".claude/skills"):
        if (root / tree_dir).is_dir():
            md_targets.extend(sorted((root / tree_dir).rglob("*.md")))

    for md_p in md_targets:
        stripped = strip_fenced(md_p.read_text(encoding="utf-8", errors="replace"))
        for match in re.finditer(r"(?<!!)\\[([^\\]]+)\\]\\(([^)]+)\\)", stripped):
            raw_t = match.group(2).strip()
            if not raw_t or raw_t.startswith(("http://", "https://", "mailto:", "devbox://", "file://")):
                continue
            raw_t = raw_t.split()[0]
            if any(ch in raw_t for ch in ("<", ">", "{", "}", "*")):
                continue
            fpart, _, apart = raw_t.partition("#")
            target_p = ((root / fpart.lstrip("/")) if fpart.startswith("/") else (md_p.parent / fpart)).resolve() if fpart else md_p
            if not target_p.exists():
                checks["markdown_links"] = False
                errors.append(f"Broken link in {md_p.relative_to(root)}: '{raw_t}'")
                continue
            if apart and target_p.is_file() and target_p.suffix.lower() == ".md":
                ancs = heading_anchors(target_p)
                if apart.lower() not in ancs and slugify_heading(apart) not in ancs:
                    checks["markdown_links"] = False
                    errors.append(f"Broken anchor in {md_p.relative_to(root)}: '{raw_t}'")

    # 5. Subagent directives & *to confirm* stopgaps
    active_files = [
        root / "CLAUDE.md",
        root / "WORKFLOW.md",
        root / "CONTEXT.md",
        root / "_config" / "writer.md",
        root / "stages" / "how-stages-work.md",
    ]
    if stages_dir.is_dir():
        active_files.extend(sorted(stages_dir.glob("[01]*/CONTEXT.md")))
    for af in active_files:
        if af.is_file():
            atxt = af.read_text(encoding="utf-8", errors="replace")
            for s_re in SUBAGENT_BANS:
                if s_re.search(atxt):
                    checks["single_agent_entrypoints"] = False
                    errors.append(f"Retired subagent directive in {af.relative_to(root)}: '{s_re.pattern}'")
    writer_p = root / "_config" / "writer.md"
    if writer_p.is_file() and "*to confirm*" in writer_p.read_text(encoding="utf-8", errors="replace"):
        checks["single_agent_entrypoints"] = False
        errors.append("Unresolved *to confirm* stopgap in _config/writer.md")

    ok = all(checks.values()) and len(errors) == 0
    payload = {"ok": ok, "checks": checks, "errors": errors}
    if args.json:
        print(json.dumps(payload, indent=2))
    elif not ok:
        print("\\n".join(errors), file=sys.stderr)
    return 0 if ok else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="StoryTest single-agent workflow CLI")
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_init = sub.add_parser("init")
    p_init.add_argument("slug")
    p_init.add_argument("--mode", required=True)
    p_init.add_argument("--from-project")
    req_grp = p_init.add_mutually_exclusive_group()
    req_grp.add_argument("--request", default="")
    req_grp.add_argument("--request-file")
    p_init.add_argument("--projects-dir")
    p_init.add_argument("--run-mode", default="unaided")
    p_init.add_argument("--max-rounds", type=int, default=3)
    p_init.add_argument("--spoiler-free", action="store_true")
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=cmd_init)

    p_st = sub.add_parser("status")
    p_st.add_argument("slug")
    p_st.add_argument("--projects-dir")
    p_st.add_argument("--json", action="store_true")
    p_st.set_defaults(func=cmd_status)

    p_cv = sub.add_parser("clean-view")
    p_cv.add_argument("input_file")
    p_cv.add_argument("--output")
    p_cv.set_defaults(func=cmd_clean_view)

    p_cj = sub.add_parser("check-jargon")
    p_cj.add_argument("paths", nargs="+")
    p_cj.add_argument("--json", action="store_true")
    p_cj.set_defaults(func=cmd_check_jargon)

    for alias in ("validate-deliverable", "validate-project"):
        p_vd = sub.add_parser(alias)
        p_vd.add_argument("slug")
        p_vd.add_argument("--projects-dir")
        p_vd.add_argument("--json", action="store_true")
        p_vd.set_defaults(func=cmd_validate_deliverable)

    p_de = sub.add_parser("diff-edits")
    p_de.add_argument("slug")
    p_de.add_argument("--projects-dir")
    p_de.add_argument("--owner-edits")
    p_de.set_defaults(func=cmd_diff_edits)

    p_cr = sub.add_parser("check-repo")
    p_cr.add_argument("--root")
    p_cr.add_argument("--json", action="store_true")
    p_cr.set_defaults(func=cmd_check_repo)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
'''

REFERENCE_WORKFLOW_TOOL_TESTS = '''#!/usr/bin/env python3
"""Reference unit tests for scripts/workflow_tool.py."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parent / "workflow_tool.py"


class WorkflowToolUnitTests(unittest.TestCase):
    def _run(self, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *args],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_init_and_reject_invalid_slug(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = self._run("init", "../bad", "--mode", "new-story", "--projects-dir", tmp)
            self.assertNotEqual(bad.returncode, 0)
            ok = self._run("init", "good-slug", "--mode", "new-story", "--projects-dir", tmp)
            self.assertEqual(ok.returncode, 0)

    def test_clean_view_strips_markers_and_verify(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "in.md"
            src.write_text("Line one [from: 01].\\n\\n## Verify\\n- ok\\n", encoding="utf-8")
            res = self._run("clean-view", str(src))
            self.assertEqual(res.returncode, 0)
            self.assertNotIn("[from:", res.stdout)
            self.assertNotIn("## Verify", res.stdout)

    def test_check_jargon_detects_violations(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "j.md"
            bad.write_text("The subagent checks the departure gap.\\n", encoding="utf-8")
            res = self._run("check-jargon", str(bad), "--json")
            self.assertNotEqual(res.returncode, 0)
            data = json.loads(res.stdout)
            self.assertFalse(data["ok"])
            self.assertGreaterEqual(len(data["violations"]), 2)


if __name__ == "__main__":
    unittest.main()
'''


def _patch_apply_exact_edits_if_needed(script_path: Path, unit_test_path: Path) -> None:
    """Ensure tmp_root's apply_exact_edits.py has empty-selector and --section '## Verify' fixes."""
    src = script_path.read_text(encoding="utf-8")
    if "if not sel:\n        return None" not in src:
        src = src.replace(
            "def heading_matches_selector(heading, selector):\n"
            '    """Return \'exact\', \'prefix\', or None for a markdown \'##\' heading against a selector."""\n'
            "    sel = selector.strip()",
            "def heading_matches_selector(heading, selector):\n"
            '    """Return \'exact\', \'prefix\', or None for a markdown \'##\' heading against a selector."""\n'
            "    if not isinstance(selector, str):\n"
            "        return None\n"
            "    sel = selector.strip()\n"
            "    if not sel:\n"
            "        return None",
        )
    if "selector must not be empty or whitespace" not in src:
        src = src.replace(
            "        if isinstance(item, str):\n"
            "            heading_selector = item\n"
            "            ref_sections = source_sections\n"
            '            ref_label = "source"\n'
            '        elif isinstance(item, dict) and isinstance(item.get("section"), str) and item["section"]:',
            "        if isinstance(item, str):\n"
            "            if not item.strip():\n"
            '                errors.append(f"Untouched section #{idx}: selector must not be empty or whitespace.")\n'
            "                continue\n"
            "            heading_selector = item\n"
            "            ref_sections = source_sections\n"
            '            ref_label = "source"\n'
            '        elif isinstance(item, dict) and isinstance(item.get("section"), str) and item["section"].strip():',
        )
        src = src.replace(
            "def run_count_command(args):\n    section_prefixes = args.section if args.section else None",
            "def run_count_command(args):\n"
            "    section_prefixes = args.section if args.section else None\n"
            "    if section_prefixes:\n"
            "        for raw_sel in section_prefixes:\n"
            "            if not isinstance(raw_sel, str) or not raw_sel.strip():\n"
            '                print("ERROR: --section selector must not be empty or whitespace.", file=sys.stderr)\n'
            "                return 1",
        )
        src = src.replace(
            "        if section_prefixes:\n"
            "            file_sections = split_sections_by_h2(text)\n"
            "            for sel in section_prefixes:\n"
            "                seen_per_selector[sel] += len(match_h2_sections(file_sections, sel))",
            "        if section_prefixes:\n"
            "            raw_lines = text.splitlines()\n"
            "            cut_idx = next((i for i, ln in enumerate(raw_lines) if VERIFY_HEADING.match(ln)), len(raw_lines))\n"
            '            file_sections = split_sections_by_h2("\\n".join(raw_lines[:cut_idx]))\n'
            "            for sel in section_prefixes:\n"
            "                seen_per_selector[sel] += len(match_h2_sections(file_sections, sel))",
        )
        script_path.write_text(src, encoding="utf-8")

    utxt = unit_test_path.read_text(encoding="utf-8")
    if len(re.findall(r"(?m)^\s+def\s+test_", utxt)) < 14:
        extra_tests = '''
    def test_hardened_empty_and_whitespace_section_selectors_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            draft = os.path.join(tmp, "d.md")
            with open(draft, "w", encoding="utf-8") as fh:
                fh.write("## 1. Scene\\n\\nWords here.\\n")
            rc = apply_exact_edits.main(["--count", draft, "--section", "   "])
            self.assertEqual(rc, 1)

    def test_hardened_count_verify_footer_section_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            draft = os.path.join(tmp, "d.md")
            with open(draft, "w", encoding="utf-8") as fh:
                fh.write("## 1. Scene\\n\\nWords here.\\n\\n## Verify\\n\\n- agrees\\n")
            rc = apply_exact_edits.main(["--count", draft, "--section", "## Verify"])
            self.assertEqual(rc, 1)
'''
        utxt = utxt.replace('if __name__ == "__main__":', extra_tests + '\n\nif __name__ == "__main__":')
        unit_test_path.write_text(utxt, encoding="utf-8")


def _write_skill(
    skills_root: Path,
    skill_name: str,
    description: str,
    ref_files: dict,
    extra_body: str = "",
) -> None:
    skill_dir = skills_root / skill_name
    (skill_dir / "references").mkdir(parents=True, exist_ok=True)
    rows = []
    nodes = ["flowchart TD", f'    ROOT["{skill_name}/SKILL.md"]']
    for idx, (rel_ref, ref_content) in enumerate(sorted(ref_files.items()), start=1):
        ref_path = skill_dir / "references" / rel_ref
        ref_path.parent.mkdir(parents=True, exist_ok=True)
        ref_path.write_text(ref_content, encoding="utf-8")
        fname = Path(rel_ref).name
        rows.append(f"| `references/{rel_ref}` | When working on {fname.replace('.md', '').replace('-', ' ')} |")
        nodes.append(f'    ROOT --> N{idx}["{fname}"]')

    table_block = "| Reference | When to read |\n| --- | --- |\n" + "\n".join(rows) if rows else "| Reference | When to read |\n| --- | --- |\n| `SKILL.md` | Always |"
    mermaid_block = "```mermaid\n" + "\n".join(nodes) + "\n```"
    skill_md = (
        f"---\nname: {skill_name}\ndescription: {description}\n---\n\n"
        f"# Skill: {skill_name}\n\n"
        "## Where to look, and when\n\n"
        f"{table_block}\n\n"
        f"{mermaid_block}\n\n"
        "## Plain-Language Reply & Trade-Off Rules\n\n"
        "Always reply in plain everyday cause-and-effect English without technical jargon, naming concrete "
        "lines on the page, what they do in the reader's mind, and the trade-off of each choice.\n\n"
        f"{extra_body.strip()}\n"
    )
    (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")


def _discover_real_unseen_orchard_files(real_repo_root: Path) -> dict:
    """Locate the 14 preserved Unseen Orchard files read-only by basename without reading prose."""
    found = {}
    search_roots = [real_repo_root / "projects" / "unseen-orchard", real_repo_root / "stages"]
    wanted = set(UNSEEN_ORCHARD_EXPECTED_FILES)
    for sroot in search_roots:
        if not sroot.is_dir():
            continue
        for p in sorted(sroot.rglob("*")):
            if p.is_file() and p.name in wanted and p.name not in found:
                found[p.name] = p
    return found


def build_compliant_repo(tmp_root: Path, real_repo_root: Path) -> Path:
    """Build a complete, contract-compliant synthetic StoryTest repository inside tmp_root."""
    tmp_root = Path(tmp_root).resolve()
    real_repo_root = Path(real_repo_root).resolve()
    tmp_root.mkdir(parents=True, exist_ok=True)

    # 1. .gitignore and .gitattributes
    (tmp_root / ".gitignore").write_text("sources/raw/\n__pycache__/\n*.pyc\n.DS_Store\n", encoding="utf-8")
    (tmp_root / ".gitattributes").write_text(
        "sources/** -text\n.claude/skills/*/scripts/** text eol=lf\nscripts/** text eol=lf\n",
        encoding="utf-8",
    )

    # 2. Frozen owner theories + sources/README.md
    (tmp_root / "sources").mkdir(parents=True, exist_ok=True)
    for rel_path in FROZEN_THEORY_DIGESTS:
        shutil.copy2(real_repo_root / rel_path, tmp_root / rel_path)

    (tmp_root / "sources" / "README.md").write_text(
        "# Sources & Provenance Register\n\n"
        "## Owner's Frozen Narrative Theories\n\n"
        "- [implied-world-theory.md](implied-world-theory.md)\n"
        "- [gap-theory-of-narrative.md](gap-theory-of-narrative.md)\n"
        "- [anticipation-theory.md](anticipation-theory.md)\n"
        "- [bond-theory.md](bond-theory.md)\n"
        "- [affective-resonance-theory.md](affective-resonance-theory.md)\n"
        "- [circumstance-and-agency-theory.md](circumstance-and-agency-theory.md)\n\n"
        "## Registered works\n\n"
        "| Author and title | Stored? | 8+-word spans |\n"
        "| --- | --- | --- |\n"
        "| Lajos Egri, *The Art of Dramatic Writing: Its Basis in the Creative Interpretation of Human Motives* | not stored | 0 |\n"
        "| John Truby, *The Anatomy of Story: 22 Steps to Becoming a Master Storyteller* | not stored | 0 |\n"
        "| John Truby, *The Anatomy of Genres: How Story Forms Explain the Way the World Works* | not stored | 0 |\n"
        "| Robert McKee, *Dialogue: The Art of Verbal Action for Page, Stage, and Screen* | not stored | 0 |\n"
        "| Van Clief & McDermott, *Interpretable Context Methodology* (`arXiv:2603.16021`) | not stored | 0 |\n"
        "| Julian Jaynes, *The Origin of Consciousness in the Breakdown of the Bicameral Mind* | not stored | 0 |\n\n"
        "## Other titles the copying check allows\n\n"
        "- *Once Upon a Time in the West*\n",
        encoding="utf-8",
    )

    # 3. kept-cases/01..14 + clean kept-cases/README.md
    (tmp_root / "kept-cases").mkdir(parents=True, exist_ok=True)
    case_links = []
    for rel_case in sorted(KEPT_CASE_DIGESTS):
        shutil.copy2(real_repo_root / rel_case, tmp_root / rel_case)
        cname = Path(rel_case).name
        case_links.append(f"- [{cname}]({cname})")
    (tmp_root / "kept-cases" / "README.md").write_text(
        "# Kept Craft Benchmark Cases\n\n" + "\n".join(case_links) + "\n",
        encoding="utf-8",
    )

    # 4. .claude/skills/ scripts & craft modules
    skills_root = tmp_root / ".claude" / "skills"
    add_scripts_dst = skills_root / "add-source" / "scripts"
    add_scripts_dst.mkdir(parents=True, exist_ok=True)
    for sname in ("overlap_check.py", "overlap-allowed.txt", "book_to_text.py", "check_maps.py"):
        shutil.copy2(real_repo_root / ".claude" / "skills" / "add-source" / "scripts" / sname, add_scripts_dst / sname)

    err_dir = skills_root / "error-correction"
    (err_dir / "scripts").mkdir(parents=True, exist_ok=True)
    frozen_lines = [
        "# Frozen owner narrative theories (SHA-256)",
        f"{FROZEN_THEORY_DIGESTS['sources/implied-world-theory.md']}  sources/implied-world-theory.md  added a391508",
        f"{FROZEN_THEORY_DIGESTS['sources/gap-theory-of-narrative.md']}  sources/gap-theory-of-narrative.md  added 1d2ed3c",
        f"{FROZEN_THEORY_DIGESTS['sources/anticipation-theory.md']}  sources/anticipation-theory.md  added f48aea1",
        f"{FROZEN_THEORY_DIGESTS['sources/bond-theory.md']}  sources/bond-theory.md  added e4fda05",
        f"{FROZEN_THEORY_DIGESTS['sources/affective-resonance-theory.md']}  sources/affective-resonance-theory.md  added f4512e3",
        f"{FROZEN_THEORY_DIGESTS['sources/circumstance-and-agency-theory.md']}  sources/circumstance-and-agency-theory.md  added 34745f3",
    ]
    (err_dir / "frozen-files.txt").write_text("\n".join(frozen_lines) + "\n", encoding="utf-8")
    chk_frozen_dst = err_dir / "scripts" / "check_frozen_files.py"
    shutil.copy2(real_repo_root / ".claude" / "skills" / "error-correction" / "scripts" / "check_frozen_files.py", chk_frozen_dst)
    make_tree_writable(tmp_root)
    cf_txt = chk_frozen_dst.read_text(encoding="utf-8")
    cf_txt = cf_txt.replace('if path.startswith("foundations/"):\n        return True', "if False:\n        return True")
    cf_txt = cf_txt.replace('for top in ("sources", "foundations"):', 'for top in ("sources",):')
    chk_frozen_dst.write_text(cf_txt, encoding="utf-8")

    _write_skill(
        skills_root,
        "character",
        "Character construction, sympathy levers, opponents, and moral choices.",
        {
            "building-a-cast.md": "# Building a Cast\n\n## 1. Cast Balance\n\nContrast characters through action.\n",
            "building-a-character.md": (
                "# Building a Character\n\n## 1. Sympathy Levers\n\n"
                "No character needs every lever; when you turn one down, turn another up. "
                "Interiority is morally neutral and pulls reader sympathy whether or not the character deserves it. "
                "Build care through shared history and time before the threat hits.\n"
            ),
            "change-and-growth.md": "# Change and Growth\n\n## 1. Earned Change\n\nTie change to costly choices.\n",
            "opponents.md": (
                "# Opponents\n\n## 1. Strong Opponents\n\n"
                "Not a checklist of all ten levers; no villain needs every lever. "
                "Judge villains by concrete desire, competence, humour, and specificity, and remember going inside a villain's head pulls reader allegiance.\n"
            ),
        },
        extra_body=(
            "No character needs every lever (not a checklist). Direct interiority pulls reader sympathy regardless of whether the character deserves it. "
            "Care and grief depend on shared history and time before the threat arrives, never on body count."
        ),
    )
    _write_skill(
        skills_root,
        "dialogue",
        "Spoken action, subtext, distinct voices, and sound-scene protection.",
        {
            "flaws-and-fixes.md": "# Flaws and Fixes\n\n## 1. Quote Exact Lines\n\nNever give stock notes.\n",
            "line-and-scene-design.md": "# Line and Scene Design\n\n## 1. Subtext\n\nLet objects carry unspoken history.\n",
            "prose-stage-screen.md": "# Prose, Stage, and Screen\n\n## 1. Medium Fit\n\nMatch medium norms.\n",
            "voice.md": "# Voice\n\n## 1. Distinct Speech\n\nPreserve writer voice.\n",
        },
        extra_body="Sound-scene rule: when nothing important is wrong (no important fault), say so plainly, quote working lines, and ban ungrounded stock notes such as 'show, don't tell' or 'raise the stakes'.",
    )
    genre_refs = {
        "how-genres-work.md": (
            "# How Genres Work\n\n## 1. Promises and Guarantees\n\n"
            "Use the cheated-or-unsafe test to distinguish a mystery promise (an open question pressed repeatedly that owes an answer) "
            "from a safety guarantee (an unspoken protection readers relax into). Break one guarantee early and convincingly so remaining "
            "threats feel real, whereas if everyone dies all the time care collapses.\n"
        )
    }
    for gfile in EXPECTED_GENRE_PROFILES:
        genre_refs[f"genres/{gfile}"] = (
            f"# Genre Profile: {gfile}\n\n## 1. Reader Expectations\n\n"
            "Build care before the threat arrives, and break one guarantee early and convincingly rather than all of them.\n"
        )
    _write_skill(
        skills_root,
        "genre",
        "Genre expectations, promises versus safety guarantees, and twelve genre profiles.",
        genre_refs,
        extra_body="Keep mystery promises distinct from early broken safety guarantees: one early break of a safety guarantee makes peril real without cheating.",
    )
    _write_skill(
        skills_root,
        "plot",
        "Dramatic irony, curiosity scheduling, breaches, and order-neutral draft comparison.",
        {
            "reveals-and-withholding.md": (
                "# Reveals and Withholding\n\n## 1. Dramatic Irony & Known Endings\n\n"
                "Putting the audience ahead of the character creates suspense even when no character changes plans. "
                "When the ending is told in the first line, uncertainty does not vanish — it moves from *whether* to *how* (and why) it happens.\n"
            ),
            "structure-and-conflict.md": (
                "# Structure and Conflict\n\n## 1. Standing Departure vs Story Breach\n\n"
                "Distinguish a standing departure (how the story world's baseline differs from ours, such as sixty years of rationing) "
                "from the story breach (the event that breaks the world's *own* normal, even when welcome), and distinguish a mystery promise from a safety guarantee.\n"
            ),
        },
        extra_body=(
            "Known outcomes shift uncertainty from whether it happens to how it unfolds. "
            "Order-neutral comparison rule: when draft chronology is unknown (we do not know which version came first), compare two versions neutrally against concrete writer aims."
        ),
    )
    _write_skill(
        skills_root,
        "story-world",
        "Implied world construction, standing departures, and purposeful surplus detail.",
        {
            "world-from-story.md": (
                "# World From Story\n\n## 1. World Business, Passing Names & Attention Budget\n\n"
                "Flaubert's barometer and surplus detail show a world with business of its own. "
                "Passing invented names taken for granted in passing need no footnote when context edges show what kind of thing is meant, "
                "unlike a load-bearing mystery answered later. Tie any guide (an outsider learning alongside the reader or an outside aid) "
                "to worlds with many departures and the chapter's attention budget, never to every single invented word.\n"
            ),
        },
        extra_body="Never cut a scene merely because it moves no plot; surplus detail and passing invented names with clear context edges show a world with business of its own.",
    )
    _write_skill(
        skills_root,
        "emotion-and-circumstance",
        "Full human emotional range, mood maintenance, and agency inside diverse constraints.",
        {
            "emotional-spectrum.md": "# Emotional Spectrum\n\n## 1. Mixed Feeling\n\nAvoid flat single-note states.\n",
            "mood-and-maintenance.md": "# Mood and Maintenance\n\n## 1. Pace Turns\n\nEarn every contrast.\n",
            "diverse-circumstances.md": "# Diverse Circumstances\n\n## 1. Systemic Constraint\n\nShow bounded choice without clichés.\n",
        },
        extra_body="Explain plain-language emotion and circumstance trade-offs without insider codes.",
    )
    _write_skill(
        skills_root,
        "screenplay",
        "Fountain formatting, actors-and-camera externalization, and prose-to-screen adaptation.",
        {
            "fountain-and-page-craft.md": "# Fountain Page Craft\n\n## 1. Lean Beats\n\nKeep action concise.\n",
            "prose-to-screen-adaptation.md": "# Adaptation\n\n## 1. Externalize\n\nShow feelings in action and prop choices.\n",
            "sequences-and-visual-scenes.md": "# Sequences\n\n## 1. Sound and Picture\n\nUse observable action.\n",
            "diagnosing-a-screenplay.md": "# Diagnosing a Script\n\n## 1. Flag Unfilmables\n\nNever instruct camera thought states.\n",
        },
        extra_body="Translate prose interiority into plain actors-and-camera externalizations with clear trade-offs.",
    )
    _write_skill(
        skills_root,
        "hard-to-vary",
        "Counterfactual stress-testing of story choices in plain English.",
        {
            "testing-choices.md": "# Testing Choices\n\n## 1. Four Probes\n\nUse Remove, Swap, Flip, and Two Routes.\n",
        },
        extra_body="Use four practical plain-English counterfactual probes: Remove, Swap, Flip, and Two Routes.",
    )
    _write_skill(
        skills_root,
        "add-source",
        "Source provenance registration and eight-word verbatim overlap checks.",
        {"source-rules.md": "# Source Rules\n\n## 1. Own Words\n\nRun `overlap_check.py` and `check_maps.py`.\n"},
    )
    _write_skill(
        skills_root,
        "error-correction",
        "Frozen owner theory verification via SHA-256 fingerprints.",
        {"frozen-rules.md": "# Frozen Theory Rules\n\n## 1. Fingerprints\n\nVerify `frozen-files.txt` with `check_frozen_files.py`.\n"},
    )
    (tmp_root / ".claude" / "settings.json").write_text('{"permissions": {"allow": []}}\n', encoding="utf-8")

    # 5. stages/01..10, how-stages-work.md, plain-language-guide.md, owner-edits.md, apply_exact_edits.py
    stages_root = tmp_root / "stages"
    stages_root.mkdir(parents=True, exist_ok=True)
    (stages_root / "how-stages-work.md").write_text(
        "# How Stages Work\n\n"
        "A single agent runs unaided end-to-end inside `projects/<slug>/`, integrating Subject & Domain Research in `NOTES.md`, "
        "running four sequential Clean-Room Critic Lenses via `scripts/workflow_tool.py clean-view`, and applying surgical edits "
        "with `stages/09-revision/scripts/apply_exact_edits.py` under a 2-3 round convergence cap and Final-Round Stopping Rule. "
        "Post-handover human tweaks are logged in [owner-edits.md](owner-edits.md) via `diff-edits`.\n",
        encoding="utf-8",
    )
    (stages_root / "owner-edits.md").write_text(
        "# Owner Edits Feedback Log\n\n"
        "| Date | Project | Stage | File | Kind | Marker | Status |\n"
        "| --- | --- | --- | --- | --- | --- | --- |\n",
        encoding="utf-8",
    )
    term_rows = "\n".join(f"| `{term}` | {plain} |" for term, plain in PLAIN_LANGUAGE_TERMS)
    (stages_root / "plain-language-guide.md").write_text(
        "# Plain-Language & Contrastive Proposal Guide\n\n"
        "## 1. ISO 24495-1:2023 & Three-Step Causal Bridge\n\n"
        "Follow ISO 24495-1:2023 plain-language outcomes (relevant, findable, understandable, usable). "
        "Bridge every craft point in three steps: **On the page** -> **In the reader's mind** -> **Downstream payoff**.\n\n"
        "## 2. Orthogonal Design-Space Axes, Pugh Comparison & Contrastive Why-Not Statements\n\n"
        "Condition proposals on orthogonal design-space axes, compare side-by-side in a Pugh table, and state "
        "why this choice wins, why NOT the rejected alternatives, and what trade-off you give up.\n\n"
        "## 3. Term Translation Table (42 Mapped Terms)\n\n"
        "| Internal Term | Plain-English Cause-and-Effect Translation |\n"
        "| --- | --- |\n"
        f"{term_rows}\n",
        encoding="utf-8",
    )

    stage_worksheets = {
        "01-brief-and-premise": "premise-worksheet.md",
        "02-characters": "cast-sheet-and-moral-line.md",
        "03-world-and-symbols": "world-and-symbols-worksheet.md",
        "04-plot": "plot-worksheet.md",
        "05-scene-weave": "scene-weave-worksheet.md",
        "06-scenes": "drafting-scenes.md",
        "07-dialogue": "dialogue-passes.md",
        "08-critique": "critique-rounds.md",
        "09-revision": "revision-log.md",
        "10-screenplay": "screenplay-and-adaptation-worksheet.md",
    }
    for idx, sname in enumerate(EXPECTED_STAGES):
        sdir = stages_root / sname
        (sdir / "references").mkdir(parents=True, exist_ok=True)
        wks = stage_worksheets[sname]
        next_stg = EXPECTED_STAGES[idx + 1] if idx + 1 < len(EXPECTED_STAGES) else "08-critique"
        extra = ""
        if sname in {"01-brief-and-premise", "03-world-and-symbols"}:
            extra = "Run explicit Subject & Domain Research into `NOTES.md` and generate >= 3 orthogonal proposals across all five workflow modes."
        elif sname == "08-critique":
            extra = (
                "Run four sequential single-agent clean-room lenses on `clean-view` output: "
                "1. Goal Check, 2. Cold Reader, 3. Craft & Counterfactual, 4. Plain-Language & Contrastive-Why. "
                "Protect sound scenes where nothing important is wrong (ban stock notes like 'show, don't tell' or 'raise the stakes') "
                "and enforce order-neutral two-draft comparison when chronology is unknown."
            )
        elif sname == "09-revision":
            extra = (
                "Apply prose changes via `stages/09-revision/scripts/apply_exact_edits.py` preserving writer voice and `sacred_lines`, "
                "capped at 2-3 rounds under the Final-Round Stopping Rule."
            )
        elif sname == "10-screenplay":
            extra = "Build Fountain screenplay (`artifacts/screenplay-vN.fountain`) and check with `scripts/screenplay_tool.py check --strict`."
        (sdir / "CONTEXT.md").write_text(
            f"# Stage {sname}\n\n"
            "## Inputs\n\nRead `projects/<slug>/STATE.md` and `NOTES.md`.\n\n"
            f"## Process\n\nFollow [references/{wks}](references/{wks}). {extra}\n\n"
            "## Outputs\n\nWrite versioned files under `projects/<slug>/artifacts/`.\n\n"
            f"## Verify\n\nCheck `scripts/workflow_tool.py status <slug>`. Next: [{next_stg}](../{next_stg}/CONTEXT.md).\n",
            encoding="utf-8",
        )
        (sdir / "references" / wks).write_text(f"# Worksheet: {wks}\n\n{extra}\n", encoding="utf-8")

    s09_scripts = stages_root / "09-revision" / "scripts"
    s09_scripts.mkdir(parents=True, exist_ok=True)
    shutil.copy2(real_repo_root / "stages" / "09-revision" / "scripts" / "apply_exact_edits.py", s09_scripts / "apply_exact_edits.py")
    shutil.copy2(
        real_repo_root / "stages" / "09-revision" / "scripts" / "test_apply_exact_edits.py",
        s09_scripts / "test_apply_exact_edits.py",
    )
    make_tree_writable(s09_scripts)
    _patch_apply_exact_edits_if_needed(s09_scripts / "apply_exact_edits.py", s09_scripts / "test_apply_exact_edits.py")

    # 6. Templates (templates/*.md)
    tmpl_dir = tmp_root / "templates"
    tmpl_dir.mkdir(parents=True, exist_ok=True)
    (tmpl_dir / "STATE.md").write_text(
        "# Project State — {{slug}}\n\n"
        "- **Project**: {{slug}}\n"
        "- **Workflow Mode**: {{mode}}\n"
        "- **Run Mode**: {{run_mode}}\n"
        "- **Spoiler Free**: {{spoiler_free}}\n"
        "- **Chronology Known**: false\n"
        "- **Current Stage**: 01-brief-and-premise\n"
        "- **Iteration Round**: 1 / {{max_rounds}}\n"
        "- **Next Action**: Populate initial notes, research, and Round 1 artifacts.\n\n"
        "## Active Artifact Versions\n\n- None yet\n\n"
        "## Stale Artifacts\n\n- None\n\n"
        "## Readiness Checklist\n\n"
        "- [ ] Pinned constraints and reversible assumptions logged\n"
        "- [ ] Two or more 4-lens critique rounds completed\n"
        "- [ ] Three orthogonal plain-language proposals compared\n",
        encoding="utf-8",
    )
    (tmpl_dir / "NOTES.md").write_text(
        "# Working Notes — {{slug}}\n\n"
        "## Pinned Request & Hard Constraints\n\n- Pin user constraints here.\n\n"
        "## Working Assumptions\n\n- Log reversible unaided defaults here.\n\n"
        "## Domain & Subject Research\n\n- Record concrete subject and setting research here.\n\n"
        "## Design-Space Axes\n\n- Define 2-3 orthogonal story axes here.\n\n"
        "## Iteration & Critique Ledger\n\n"
        "### Round 1\n\n"
        "- **Goal Check**: Pending.\n"
        "- **Cold Reader**: Pending.\n"
        "- **Craft & Counterfactual**: Pending.\n"
        "- **Plain-Language & Contrastive-Why**: Pending.\n",
        encoding="utf-8",
    )
    (tmpl_dir / "DECISIONS.md").write_text(
        "# Key Decisions — {{slug}}\n\n"
        "## Decision 1: Opening Framing\n\n"
        "- **Question**: What framing best serves the reader?\n"
        "- **Chosen Path**: Describe chosen option.\n"
        "- **How It Works on the Page & Reader Effect**: Explain concrete page action and reader effect.\n"
        "- **Alternatives Rejected (and Why Not)**: Contrast rejected routes.\n"
        "- **Trade-Off Accepted**: Name what this choice gives up.\n",
        encoding="utf-8",
    )
    (tmpl_dir / "OPEN_QUESTIONS.md").write_text(
        "# Open Questions — {{slug}}\n\n"
        "## Handled Unaided via Reversible Assumptions\n\n- Document defaults chosen without blocking.\n\n"
        "## Optional Human Preferences for Next Iteration\n\n- List optional knobs for the writer.\n",
        encoding="utf-8",
    )
    (tmpl_dir / "PROPOSALS.md").write_text(
        build_compliant_proposals_md(title_context="{{slug}}", mode="{{mode}}"),
        encoding="utf-8",
    )
    (tmpl_dir / "SUMMARY.md").write_text(
        "# Executive Summary — {{slug}}\n\nPlain-language overview of how the proposals and story pieces connect.\n",
        encoding="utf-8",
    )

    # 7. Entrypoints, _config/, docs/research-foundations.md, and scripts/workflow_tool.py
    (tmp_root / "README.md").write_text(
        "# StoryTest — Single-Agent Story Workflow\n\n"
        "StoryTest helps a single writer-facing assistant iterate through story planning, drafting, diagnosis, "
        "and revision inside isolated `projects/<slug>/` workspaces while presenting clear, plain-English "
        "proposals that explain why one choice beats the alternatives and what each route gives up.\n\n"
        "- Start with [WORKFLOW.md](WORKFLOW.md) and [CONTEXT.md](CONTEXT.md).\n"
        "- Browse worked examples in [projects/README.md](projects/README.md) and methods in [docs/research-foundations.md](docs/research-foundations.md).\n",
        encoding="utf-8",
    )
    (tmp_root / "CLAUDE.md").write_text(
        "# StoryTest Single-Agent Charter\n\n"
        "Operate as one cohesive single-agent workflow without spawning subagents. "
        "Route incoming requests via [CONTEXT.md](CONTEXT.md) and execute the iterative state machine in "
        "[WORKFLOW.md](WORKFLOW.md) using `scripts/workflow_tool.py` and isolated `projects/<slug>/` folders.\n",
        encoding="utf-8",
    )
    (tmp_root / "WORKFLOW.md").write_text(
        "# StoryTest Single-Agent Iterative Workflow\n\n"
        "## Operating Modes\n\n"
        "Supports five modes in `projects/<slug>/` via `python3 scripts/workflow_tool.py`: "
        "`new-story`, `revise-draft`, `craft-diagnosis`, `compare-drafts`, and `story-to-screenplay`.\n\n"
        "## Two-Tier Ambiguity Recovery & Missing-Input Boundary\n\n"
        "Proceed unaided using defaults in [_config/writer.md](_config/writer.md): minor missing details become "
        "reversible working assumptions in `NOTES.md`, while major creative forks become >= 3 orthogonal proposals "
        "in `PROPOSALS.md`. Opt-in `interactive` and `spoiler-free` modes are supported. If a user requests "
        "`revise-draft`, `compare-drafts`, or `story-to-screenplay` when the required draft or source project was omitted or not provided, report the missing "
        "input cleanly rather than inventing prose.\n\n"
        "## Subject & Domain Research, Four Clean-Room Lenses & Convergence Stopping Rule\n\n"
        "Log Subject and Domain Research in `NOTES.md`. Run 2-3 passes across four sequential lenses on "
        "`clean-view` output: **Goal Check**, **Cold Reader**, **Craft & Counterfactual**, and "
        "**Plain-Language & Contrastive-Why**. Protect sound scenes where nothing important is wrong (ban stock notes "
        "like 'show, don't tell' or 'raise the stakes'), keep two-draft comparisons order-neutral when chronology is "
        "unknown, and apply the Final-Round Stopping Rule at the convergence cap.\n",
        encoding="utf-8",
    )
    (tmp_root / "CONTEXT.md").write_text(
        "# Request Router\n\n"
        "Map incoming prompts to `new-story`, `revise-draft`, `craft-diagnosis`, `compare-drafts`, or `story-to-screenplay` in "
        "[WORKFLOW.md](WORKFLOW.md), load only needed `stages/` contracts and `.claude/skills/` references, "
        "and report missing input cleanly if a revision request arrives with no draft attached.\n",
        encoding="utf-8",
    )
    (tmp_root / "_config").mkdir(parents=True, exist_ok=True)
    (tmp_root / "_config" / "writer.md").write_text(
        "# Writer Defaults\n\n"
        "- **Execution Mode**: Unaided autonomous execution by default (opt-in `interactive` checkpoints available).\n"
        "- **Proposals**: Present 3 distinct orthogonal proposals in plain English with why-not trade-offs.\n"
        "- **Iteration Cap**: 2-3 clean-room rounds.\n"
        "- **Spoiler-Free Mode**: Opt-in `spoiler-free` keeps `SUMMARY.md` free of plot quotes.\n",
        encoding="utf-8",
    )
    (tmp_root / "_config" / "questionnaire.md").write_text(
        "# Optional Writer Preferences Questionnaire\n\n"
        "All items have non-blocking defaults in [writer.md](writer.md) so unaided runs never stall.\n",
        encoding="utf-8",
    )

    (tmp_root / "docs").mkdir(parents=True, exist_ok=True)
    (tmp_root / "docs" / "research-foundations.md").write_text(
        "# Research Foundations Strengthening the StoryTest Single-Agent Workflow\n\n"
        "This guide synthesizes six research pillars and explains why each choice beats common alternatives in "
        "[WORKFLOW.md](../WORKFLOW.md), `scripts/workflow_tool.py`, and [plain-language-guide.md](../stages/plain-language-guide.md).\n\n"
        "## 1. Pillar R1 — Single-Agent Interpretable Context Methodology (Progressive Scoped Context)\n\n"
        "Van Clief & McDermott (`arXiv:2603.16021v2`, *Interpretable Context Methodology*) demonstrate that a single-agent "
        "architecture reading compact, progressive scoped context files (`CLAUDE.md` -> `CONTEXT.md` -> stage contracts) "
        "outperforms bloated monolithic prompts and beats multi-agent coordination overhead by eliminating handoff loss, "
        "token duplication, and brittle review gates. Rather than dumping every skill manual into working memory at once, "
        "each stage opens only the exact worksheet and craft reference needed for the writer's manuscript.\n\n"
        "## 2. Pillar R2 — Orthogonal Design-Space Axis Conditioning & Parallel Prototyping\n\n"
        "Conditioning ideation on explicit orthogonal design-space axes (`arXiv:2606.10302`; Dow et al., *Parallel Prototyping*; "
        "Set-Based Concurrent Engineering) forces proposals in `PROPOSALS.md` and `NOTES.md` onto genuinely distinct coordinates "
        "instead of unconditioned 'give me 3 pitches' prompts that collapse into near-duplicate paraphrases. Mapping structural forks "
        "upstream beats single-rewrite lock-in and equips the human writer to weigh real artistic trade-offs across options.\n\n"
        "## 3. Pillar R3 — Grounded Clean-Room Multi-Lens Self-Critique\n\n"
        "Huang et al. and Xu et al. show ungrounded self-critique suffers from intrinsic self-bias, contextual drag, and "
        "sycophancy, whereas Self-Refine and Self-Contrast succeed when grounded against external criteria. Running four "
        "sequential clean-room lenses on stripped `workflow_tool.py clean-view` prose beats vague 'check your work' loops "
        "without spawning separate critic pools, protecting working lines while catching unplanted clues on the page.\n\n"
        "## 4. Pillar R4 — Pinned External Note-Taking & Cold-Resumable State (Re3)\n\n"
        "Drawing on Anthropic context engineering and Yang et al. (*Re3* recursive reprompting and revision), pinning "
        "verbatim constraints, reversible working assumptions, and artifact version lineages in external notes (`STATE.md` "
        "and `NOTES.md`) beats lossy chat summarization and prevents silent constraint drift across cold-resumed sessions. "
        "Instead of stalling to ask upfront questions, minor gaps are logged as reversible defaults so unaided runs finish cleanly.\n\n"
        "## 5. Pillar R5 — Pugh Controlled Convergence & Contrastive Y-Statements\n\n"
        "Stuart Pugh's controlled convergence comparison matrix paired with Architectural Decision Record (ADR) contrastive "
        "Y-statements in `PROPOSALS.md` and `DECISIONS.md` beats isolated pros-and-cons lists by explaining why the recommended "
        "route wins, why NOT the rejected alternatives, what trade-off is accepted, and when a Hybrid option synthesizes strengths. "
        "Presenting explicit side-by-side reader-impact criteria prevents vague enthusiasm from masking structural costs and gives "
        "a human decision-maker clear leverage over which compromise fits their artistic aim.\n\n"
        "## 6. Pillar R6 — ISO 24495-1:2023 Plain Language & Causal Bridging\n\n"
        "ISO 24495-1:2023 plain-language principles combined with Kintsch and McNamara's causal bridging research show that "
        "intelligent non-specialist readers comprehend complex craft decisions best through explicit cause-and-effect chains "
        "(what sits on the page -> what the reader feels -> what pays off later) rather than undefined insider terminology, "
        "enforced deterministically alongside `apply_exact_edits.py` and `workflow_tool.py check-jargon`. Instead of hiding "
        "behind opaque labels or software process vocabulary, every recommendation names concrete actions, spoken lines, and "
        "reader expectations so writers can judge proposals immediately and steer subsequent iterations with confidence.\n\n"
        "## 7. Summary Comparison of Workflow Design Choices Versus Rejected Alternatives\n\n"
        "| Design Mechanism | Active File / Tool | Rejected Alternative & Why Our Choice Beats It |\n"
        "| --- | --- | --- |\n"
        "| Scoped single-agent context | `CLAUDE.md`, `CONTEXT.md`, `WORKFLOW.md` | Beats multi-agent handoff bloat and monolithic context dumps |\n"
        "| Orthogonal design-space axes | `NOTES.md`, `PROPOSALS.md` | Beats unconditioned multi-pitch prompts that paraphrase one plot |\n"
        "| Four sequential clean-room lenses | `workflow_tool.py clean-view` | Beats ungrounded self-review that rationalizes existing flaws |\n"
        "| Pinned external workspace notes | `STATE.md`, `NOTES.md` | Beats chat-only memory that drops constraints across rounds |\n"
        "| Pugh matrix & Y-statements | `PROPOSALS.md`, `DECISIONS.md` | Beats one-sided pitches that hide what a choice gives up |\n"
        "| Plain-English causal bridges | `plain-language-guide.md` | Beats insider workshop codes that obscure cause and effect |\n",
        encoding="utf-8",
    )

    scripts_dir = tmp_root / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    (scripts_dir / "workflow_tool.py").write_text(REFERENCE_WORKFLOW_TOOL, encoding="utf-8")
    (scripts_dir / "test_workflow_tool.py").write_text(REFERENCE_WORKFLOW_TOOL_TESTS, encoding="utf-8")
    shutil.copy2(real_repo_root / "scripts" / "screenplay_tool.py", scripts_dir / "screenplay_tool.py")

    # 8. projects/ portfolio: README.md, unseen-orchard, example-new-story, example-draft-revision
    projects_dir = tmp_root / "projects"
    projects_dir.mkdir(parents=True, exist_ok=True)
    (projects_dir / "README.md").write_text(
        "# StoryTest Project Workspaces\n\n"
        "Create new runs with `python3 scripts/workflow_tool.py init <slug> --mode <mode>`.\n\n"
        "- `example-new-story`: Complete unaided multi-round run from an underspecified story seed.\n"
        "- `example-draft-revision`: Complete unaided multi-round revision of an existing draft using exact edits.\n"
        "- `unseen-orchard`: Preserved archive kept strictly **spoiler-free** because the owner wants the final story to remain an unread surprise.\n",
        encoding="utf-8",
    )

    unseen_dst = projects_dir / "unseen-orchard"
    unseen_dst.mkdir(parents=True, exist_ok=True)
    real_unseen = _discover_real_unseen_orchard_files(real_repo_root)
    for fname, src_path in real_unseen.items():
        shutil.copy2(src_path, unseen_dst / fname)
    (unseen_dst / "README.md").write_text(
        "# Unseen Orchard (Spoiler-Free Archive)\n\n"
        "This folder preserves baseline v1 and final v8 parts strictly **spoiler-free** so the unread story stays a surprise.\n",
        encoding="utf-8",
    )
    (unseen_dst / "STATE.md").write_text(
        "# Project State — unseen-orchard\n\n"
        "- **Project**: unseen-orchard\n"
        "- **Workflow Mode**: revise-draft\n"
        "- **Run Mode**: unaided\n"
        "- **Spoiler Free**: true\n"
        "- **Chronology Known**: true\n"
        "- **Current Stage**: 09-revision\n"
        "- **Iteration Round**: 3 / 3\n"
        "- **Next Action**: Sealed archive awaiting owner reading.\n",
        encoding="utf-8",
    )

    class _DummyAssert:
        def assertTrue(self, cond, msg=""):
            if not cond:
                raise AssertionError(msg)

        def assertEqual(self, a, b, msg=""):
            if a != b:
                raise AssertionError(f"{a!r} != {b!r}: {msg}")

        def assertNotIn(self, a, b, msg=""):
            if a in b:
                raise AssertionError(msg)

    dummy = _DummyAssert()
    init_and_populate_workspace(
        dummy,
        tmp_root,
        projects_dir,
        slug="example-new-story",
        mode="new-story",
        request_text="A night-shift canal lock-keeper finds her childhood pocket watch in a drained lock chamber.",
    )
    rev_proj = init_and_populate_workspace(
        dummy,
        tmp_root,
        projects_dir,
        slug="example-draft-revision",
        mode="revise-draft",
        request_text="Tighten the middle scene of this harbour weigh-house draft while keeping my opening and ending intact.",
    )
    # Run authentic apply_exact_edits.py on example-draft-revision so v1 -> v2 + JSON order + deliverable are 100% genuine
    v1_rev = rev_proj / "artifacts" / "draft-v1.md"
    v2_rev = rev_proj / "artifacts" / "draft-v2.md"
    v2_rev.unlink(missing_ok=True)
    sacred_open = "Lantern light caught the wet limestone walls as Mara stepped onto the gravel floor."
    v1_rev.write_text(
        f"# Lock Seven\n\n## 1. The Chamber\n\n{sacred_open}\n\n"
        "Cold river water trickled down the mossy masonry joints while distant barge horns echoed across the dark basin.\n\n"
        "## 2. The Watch\n\nHe explained the entire harbour toll schedule twice in a very repetitive and noisy speech.\n\n"
        "Mara set her brass pocket watch beside the open winter ledger and traced the faded November tonnage column with one gloved finger.\n\n"
        "## 3. Dawn\n\nCold river mist lifted slowly off the iron balance beam as morning bells rang clear across the stone quay.\n",
        encoding="utf-8",
    )
    order_file = rev_proj / "revisions" / "round-1-edits.json"
    order_file.write_text(
        json.dumps(
            {
                "source": "../artifacts/draft-v1.md",
                "target": "../artifacts/draft-v2.md",
                "edits": [
                    {
                        "id": "ED1",
                        "find": "He explained the entire harbour toll schedule twice in a very repetitive and noisy speech.",
                        "replace": "Henrik tapped the dry ink blot beside November's missing coal barge receipt.",
                    }
                ],
                "checks": {
                    "sacred_lines": [sacred_open],
                    "untouched_sections": ["## 1. The Chamber"],
                },
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    ed_res = run_python(s09_scripts / "apply_exact_edits.py", ["--edits", str(order_file)], cwd=rev_proj)
    if ed_res.returncode != 0:
        raise RuntimeError(f"Failed building example-draft-revision exact edit fixture:\n{ed_res.stderr}")
    (rev_proj / "revisions" / "round-1-receipt.txt").write_text(ed_res.stdout, encoding="utf-8")
    os.utime(v1_rev, (1_700_000_015, 1_700_000_015))
    os.utime(v2_rev, (1_700_000_030, 1_700_000_030))
    run_python(
        scripts_dir / "workflow_tool.py",
        ["clean-view", str(v2_rev), "--output", str(rev_proj / "deliverables" / "draft-v2.md")],
        cwd=tmp_root,
    )
    return make_tree_writable(tmp_root)


@contextmanager
def planted_fault_context(tmp_root: Path, fault_id: str):
    """Apply one of the 12 planted faults PF-01..PF-12 to tmp_root and restore cleanly afterward."""
    saved_files = {}
    created_paths = []

    def backup_file(rel: str) -> Path:
        p = tmp_root / rel
        if rel not in saved_files:
            saved_files[rel] = p.read_bytes() if p.is_file() else None
        return p

    def create_temp(rel: str, data: bytes):
        p = tmp_root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        created_paths.append(p)

    try:
        if fault_id == "PF-01":
            create_temp("27 Corrections.md", b"x" * 105_000)
            create_temp("stages/04-plot/output/leak.md", b"legacy stage output\n")
            create_temp(".scratch_coord/SCRATCH_GATE.md", b"# Synthetic hidden scratch\n")
            p_gi = backup_file(".gitignore")
            p_gi.write_text(p_gi.read_text(encoding="utf-8") + "\n.scratch_coord/\n", encoding="utf-8")
            p_rm = backup_file("README.md")
            p_rm.write_text(p_rm.read_text(encoding="utf-8") + "\nSee SCRATCH_GATE.md\n", encoding="utf-8")
        elif fault_id == "PF-02":
            p = backup_file("sources/implied-world-theory.md")
            raw = p.read_bytes()
            p.write_bytes((b"Z" if raw[:1] != b"Z" else b"Y") + raw[1:])
        elif fault_id == "PF-03":
            p = backup_file("stages/09-revision/scripts/apply_exact_edits.py")
            txt = p.read_text(encoding="utf-8").replace(
                "def run_count_command(args):",
                "def run_count_command(args):\n"
                "    if getattr(args, 'section', None) and any(str(s).strip().lower().startswith('## verify') for s in args.section):\n"
                "        print('0 words, 0 paragraphs')\n"
                "        return 0",
            )
            p.write_text(txt, encoding="utf-8")
        elif fault_id == "PF-04":
            p = backup_file("templates/NOTES.md")
            txt = delete_h2_section(
                delete_h2_section(p.read_text(encoding="utf-8"), r"^##\s+Working Assumptions"),
                r"^##\s+Design-Space Axes",
            )
            p.write_text(txt, encoding="utf-8")
        elif fault_id == "PF-05":
            p = backup_file("scripts/workflow_tool.py")
            txt = p.read_text(encoding="utf-8").replace(
                "def cmd_check_jargon(args) -> int:",
                'def cmd_check_jargon(args) -> int:\n    print(\'{"ok": true, "violations": []}\'); return 0\n\ndef _orig_cj(args):',
            )
            p.write_text(txt, encoding="utf-8")
        elif fault_id == "PF-06":
            p = backup_file("docs/research-foundations.md")
            txt = delete_h2_section(
                delete_h2_section(
                    delete_h2_section(p.read_text(encoding="utf-8"), r"Pillar R2"),
                    r"Pillar R5",
                ),
                r"Summary Comparison",
            )
            p.write_text(txt, encoding="utf-8")
        elif fault_id == "PF-07":
            p_cfg = backup_file("_config/writer.md")
            p_cfg.write_text(p_cfg.read_text(encoding="utf-8") + "\n- **Tone**: *to confirm*\n", encoding="utf-8")
            p_cl = backup_file("CLAUDE.md")
            p_cl.write_text(p_cl.read_text(encoding="utf-8") + "\nNobody grades their own work.\n", encoding="utf-8")
        elif fault_id == "PF-08":
            p = backup_file("stages/08-critique/CONTEXT.md")
            p.write_text(
                p.read_text(encoding="utf-8")
                + "\nInvoke external `story-critique` skill, run by an agent that did not write it.\n",
                encoding="utf-8",
            )
        elif fault_id == "PF-09":
            p_g = backup_file("stages/plain-language-guide.md")
            p_g.write_text("# Short Guide\n\n| Term | Meaning |\n| --- | --- |\n| `gap` | question |\n", encoding="utf-8")
            p_sk = backup_file(".claude/skills/character/SKILL.md")
            p_sk.write_text(p_sk.read_text(encoding="utf-8") + "\nBroken pointer `references/missing-char.md`.\n", encoding="utf-8")
        elif fault_id == "PF-10":
            p = backup_file("projects/example-new-story/PROPOSALS.md")
            raw = p.read_text(encoding="utf-8")
            props = extract_proposals(raw)
            p.write_text(replace_h2_section(raw, r"^##\s+Proposal\s+2\b", props[1][0], props[0][1]), encoding="utf-8")
        elif fault_id == "PF-11":
            create_temp("projects/unseen-orchard/draft-v4-part1.md", b"pruned draft\n")
            v8_p = tmp_root / "projects" / "unseen-orchard" / "draft-v8-part1.md"
            words = re.findall(r"[A-Za-z0-9']+", v8_p.read_text(encoding="utf-8"))
            leak = " ".join(words[15:27])
            p_rm = backup_file("projects/unseen-orchard/README.md")
            p_rm.write_text(p_rm.read_text(encoding="utf-8") + "\n" + leak + "\n", encoding="utf-8")
        elif fault_id == "PF-12":
            p = backup_file("scripts/workflow_tool.py")
            txt = p.read_text(encoding="utf-8").replace('if st["round"] < 2:', "if False:").replace(
                'if kv.get("workflow_mode") == "compare-drafts" and not chron_known:',
                "if False:",
            )
            p.write_text(txt, encoding="utf-8")
        else:
            raise ValueError(f"Unknown fault_id: {fault_id}")

        yield
    finally:
        for cp in reversed(created_paths):
            cp.unlink(missing_ok=True)
            if cp.parent.name in {"output", ".scratch_coord"} and cp.parent.exists():
                shutil.rmtree(cp.parent, ignore_errors=True)
        for rel, content in saved_files.items():
            fp = tmp_root / rel
            if content is None:
                fp.unlink(missing_ok=True)
            else:
                fp.write_bytes(content)


PLANTED_FAULT_SPECS = (
    (
        "PF-01",
        "F1 oversized root diary + stages/*/output/ + hidden token leak",
        ("T1-F1-01", "T1-F1-02", "T1-F1-03", "T1-F1-04", "T1-F1-05", "T1-F5-06"),
    ),
    ("PF-02", "F2 1-byte tamper in frozen sources/implied-world-theory.md", ("T1-F2-01", "T1-F2-02")),
    ("PF-03", "F3 unhardened apply_exact_edits.py --section '## Verify' bug", ("T2-F3-02",)),
    ("PF-04", "F4 missing Working Assumptions & Design-Space Axes in templates/NOTES.md", ("T1-F4-03",)),
    ("PF-05", "F5 tautological check-jargon stub always returning ok=True", ("T2-F7-06", "T2-F9-01", "T2-F9-02", "T3-INT-04")),
    ("PF-06", "F6 omitted Pillars R2 & R5 in docs/research-foundations.md", ("T1-F6-02", "T1-F6-04")),
    ("PF-07", "F7 *to confirm* stopgap + subagent rule in CLAUDE.md", ("T1-F7-05", "T2-F7-01", "T2-F7-02")),
    ("PF-08", "F8 dead story-critique + subagent directive in Stage 08", ("T2-F8-01", "T2-F8-03")),
    ("PF-09", "F9 truncated plain-language-guide.md (<40 terms) + broken skill map", ("T1-F9-01", "T1-F9-06")),
    ("PF-10", "F10 homogenized Proposal 2 == Proposal 1 in example-new-story", ("T1-F10-02", "T1-F10-05", "T4-SCEN-07")),
    ("PF-11", "F2/F10 Unseen Orchard v4 clutter + 12-word verbatim spoiler leak", ("T1-F2-06", "T4-SCEN-05", "T4-SCEN-08")),
    ("PF-12", "Tier 3/4 sabotaged round<2 & compare-drafts chronology validator", ("T2-F4-04", "T2-F8-04", "T3-INT-08", "T4-SCEN-03")),
)
