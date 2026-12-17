#!/usr/bin/env python3
"""Deterministic Fountain screenplay syntax, unfilmable-leak, and pacing CLI for StoryTest (stdlib only)."""
from __future__ import annotations
import argparse, collections, json, math, re, sys
from pathlib import Path
from typing import Any

RX, RI = re.compile, re.I

TITLE_KEYS = {"title", "credit", "author", "authors", "source", "notes", "draft date", "date", "contact", "copyright", "revision"}
SCENE_PREFIX_RE = RX(r"^(?:INT\.?/EXT\.?|EXT\.?/INT\.?|INT|EXT|I/E|EST)(?:\.|/|\s)", RI)
FORCED_SCENE_RE = RX(r"^\.(?!\.)\s*\S")
TIME_OF_DAY_RE = RX(
    r"(?:-|\u2013|\u2014|\s)(?:DAY|NIGHT|DAWN|DUSK|MORNING|AFTERNOON|EVENING|CONTINUOUS|LATER|MOMENTS\s+LATER|SAME(?:\s+TIME)?|SUNSET|SUNRISE|MAGIC\s+HOUR|FLASHBACK|PRESENT|MONTAGE|SERIES\s+OF\s+SHOTS)\b",
    RI,
)
TRANSITION_RE = RX(r"^(?:[A-Z0-9 .'\-]+\s+TO:|FADE\s+(?:IN|OUT|TO\s+BLACK)\.?|CUT\s+TO\s+BLACK\.?)$")
FORCED_TRANSITION_RE = RX(r"^>(?![^<]*<$)\s*\S")
CENTERED_RE = RX(r"^>\s*.*\s*<$")
PAGE_BREAK_RE = RX(r"^={3,}\s*$")
VERIFY_HEADING_RE = RX(r"^##\s+Verify(?:\s*\[from:[^\]]*\])?\s*$", RI)
FROM_TAG_RE = RX(r"\[from:(?:[^\][]|\[[^\][]*\])*\]", RI)

UNFILMABLE_PATTERNS = (
    (
        "internal thought/memory verb",
        RX(
            r"\b(?:he|she|they|[A-Z][a-z]{1,20})\s+(?:realizes?\s+that|thinks?\s+(?:about|of|that)|"
            r"remembers?\s+(?:how|when|that)|wonders?\s+(?:whether|if|why)|knows?\s+(?:deep\s+down|inside|well|that)|"
            r"decides?\s+(?:internally|silently|to\s+himself|to\s+herself|to\s+themselves))\b"
        ),
    ),
    (
        "named internal emotion state",
        RX(
            r"\b(?:he|she|they|[A-Z][a-z]{1,20})\s+feels?\s+(?:a\s+)?(?:deep|sudden|quiet|cold|sharp|heavy|growing)\s+"
            r"(?:wave\s+of|pang\s+of|sense\s+of|surge\s+of)?\s*(?:grief|guilt|shame|dread|sorrow|relief|regret|anger|love|fear)\b",
            RI,
        ),
    ),
    (
        "off-screen backstory summary in action",
        RX(r"\bfor\s+the\s+(?:past|last)\s+(?:ten|fifteen|twenty|thirty|many|several)\s+years,\s+(?:he|she|they)\s+(?:had|has|have)\s+been\b", RI),
    ),
)

def _nl(s: str) -> str:
    return (s or "").replace("\r\n", "\n").replace("\r", "\n")

def _strip_verify_tail(text: str) -> str:
    lines = _nl(text).splitlines()
    out = []
    in_verify = False
    for ln in lines:
        st = ln.strip()
        if VERIFY_HEADING_RE.match(st):
            in_verify = True
            continue
        if in_verify:
            if re.match(r"^#{1,2}\s+\S", st):
                in_verify = False
                out.append(ln)
            continue
        out.append(ln)
    return "\n".join(out)

def _strip_span_preserve_lines(text: str, pattern: str, flags: int = 0) -> str:
    def _repl(m: re.Match[str]) -> str:
        return "".join("\n" if ch == "\n" else "" for ch in m.group(0))
    return re.sub(pattern, _repl, text, flags=flags)

def clean_fountain_text(raw_text: str) -> str:
    """Strip Fountain boneyard, [[notes]], HTML comments, [from: ...] tags, and ## Verify while keeping spacing."""
    t = _strip_verify_tail(raw_text)
    t = _strip_span_preserve_lines(t, r"/\*[\s\S]*?\*/")
    t = _strip_span_preserve_lines(t, r"<!--[^-]*(?:-(?!->)[^-]*)*-->")
    t = _strip_span_preserve_lines(t, r"\[\[(?:[^\]]|\](?!\]))+\]\]")
    lines = []
    for ln in t.splitlines():
        had_tag = bool(FROM_TAG_RE.search(ln))
        cleaned = FROM_TAG_RE.sub("", ln)
        cleaned = re.sub(r"[ \t]{2,}", " ", cleaned) if had_tag and cleaned != "  " else cleaned
        if had_tag and not cleaned.strip():
            continue
        stripped = cleaned.rstrip(" \t")
        if had_tag and len(stripped.strip()) >= 2 and stripped.strip().startswith("*") and stripped.strip().endswith("*") and not stripped.strip().startswith("**"):
            continue
        lines.append("  " if cleaned == "  " else stripped)
    res = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip("\n")
    return (res + "\n") if res else ""

def _parse_title_page(lines: list[str]) -> tuple[dict[str, str], int]:
    """Parse optional Fountain Title Page at index 0; return (meta_dict, first_body_idx)."""
    meta: dict[str, str] = {}
    i, n = 0, len(lines)
    while i < n and not lines[i].strip():
        i += 1
    if i >= n:
        return meta, n
    cur_key = None
    j = i
    while j < n:
        ln = lines[j]
        if not ln.strip():
            return (meta, j + 1) if meta else ({}, i)
        if m := re.match(r"^([A-Za-z][A-Za-z0-9 _-]{0,28}):\s*(.*)$", ln):
            key = m.group(1).strip().lower()
            if key in TITLE_KEYS or meta:
                cur_key = key
                meta[cur_key] = m.group(2).strip()
                j += 1
                continue
            return {}, i
        if cur_key and (ln.startswith("   ") or ln.startswith("\t")):
            meta[cur_key] = (meta[cur_key] + " " + ln.strip()).strip()
            j += 1
            continue
        return ({}, i) if not meta else (meta, j)
    return (meta, j) if meta else ({}, i)

def _is_character_cue(line: str) -> bool:
    st = line.strip()
    if not st or st.startswith((".", "!", ">", "#", "=", "~")):
        return False
    if st.startswith("@"):
        return bool(st[1:].strip())
    if SCENE_PREFIX_RE.match(st) or TRANSITION_RE.match(st):
        return False
    core = st[:-1].strip() if st.endswith("^") else st
    core_no_ext = re.sub(r"\s*\([^)]*\)\s*$", "", core).strip()
    return bool(core_no_ext) and bool(re.search(r"[A-Z]", core_no_ext)) and core_no_ext == core_no_ext.upper()

def _clean_speaker_name(cue: str) -> str:
    st = cue.strip().lstrip("@")
    if st.endswith("^"):
        st = st[:-1].strip()
    return re.sub(r"\s*\([^)]*\)\s*$", "", st).strip()

def parse_fountain(raw_text: str) -> dict[str, Any]:
    """Parse cleaned Fountain text into structured elements with 1-based line numbers."""
    cleaned = clean_fountain_text(raw_text)
    lines = _nl(cleaned).splitlines()
    title_meta, start_idx = _parse_title_page(lines)

    elements: list[dict[str, Any]] = []
    n = len(lines)
    i = start_idx

    while i < n:
        ln = lines[i]
        st = ln.strip()
        if not st:
            i += 1
            continue
        prev_blank = (i == start_idx) or (not lines[i - 1].strip())
        next_blank = (i + 1 >= n) or (not lines[i + 1].strip())

        if PAGE_BREAK_RE.match(st):
            elements.append({"type": "page_break", "line": i + 1, "lines": [st]})
            i += 1
            continue
        if st.startswith("#"):
            elements.append({"type": "section", "line": i + 1, "lines": [st]})
            i += 1
            continue
        if st.startswith("="):
            elements.append({"type": "synopsis", "line": i + 1, "lines": [st[1:].strip()]})
            i += 1
            continue
        if CENTERED_RE.match(st):
            elements.append({"type": "centered", "line": i + 1, "lines": [st]})
            i += 1
            continue
        if FORCED_SCENE_RE.match(st) or (prev_blank and next_blank and SCENE_PREFIX_RE.match(st)):
            heading_txt = st[1:].strip() if FORCED_SCENE_RE.match(st) else st
            elements.append({"type": "scene_heading", "line": i + 1, "lines": [heading_txt], "forced": FORCED_SCENE_RE.match(st) is not None})
            i += 1
            continue
        if FORCED_TRANSITION_RE.match(st) or (prev_blank and next_blank and TRANSITION_RE.match(st)):
            trans_txt = st[1:].strip() if FORCED_TRANSITION_RE.match(st) else st
            elements.append({"type": "transition", "line": i + 1, "lines": [trans_txt]})
            i += 1
            continue
        if st.startswith("!"):
            act_lines = [st[1:].lstrip()]
            start_line = i + 1
            i += 1
            while i < n and lines[i].strip():
                act_lines.append(lines[i].rstrip())
                i += 1
            elements.append({"type": "action", "line": start_line, "lines": act_lines})
            continue
        if prev_blank and _is_character_cue(st):
            cue_line = i + 1
            speaker = _clean_speaker_name(st)
            dual = st.endswith("^")
            i += 1
            dlg_items: list[tuple[str, int, str]] = []
            while i < n:
                cur = lines[i]
                if cur == "  ":
                    dlg_items.append(("dialogue", i + 1, ""))
                    i += 1
                    continue
                cur_st = cur.strip()
                if not cur_st:
                    break
                if cur_st.startswith("(") and cur_st.endswith(")"):
                    dlg_items.append(("parenthetical", i + 1, cur_st))
                else:
                    dlg_items.append(("dialogue", i + 1, cur_st))
                i += 1
            elements.append({
                "type": "dialogue_block",
                "line": cue_line,
                "speaker": speaker,
                "cue": st,
                "dual": dual,
                "items": dlg_items,
            })
            continue

        # Action paragraph
        start_line = i + 1
        act_lines = [ln.rstrip()]
        i += 1
        while i < n and lines[i].strip():
            # Break action if next line looks like a forced element or standalone heading
            nxt_st = lines[i].strip()
            if nxt_st.startswith(("#", "=", ">")) or FORCED_SCENE_RE.match(nxt_st) or PAGE_BREAK_RE.match(nxt_st):
                break
            act_lines.append(lines[i].rstrip())
            i += 1
        elements.append({"type": "action", "line": start_line, "lines": act_lines})

    return {"title_page": title_meta, "elements": elements}

def evaluate_fountain_text(raw_text: str, *, strict: bool = False) -> dict[str, Any]:
    """Validate Fountain syntax, unfilmable prose leaks, action density, and estimate runtime."""
    errors: list[str] = []
    warnings: list[str] = []
    unfilmables: list[dict[str, Any]] = []
    long_action_blocks: list[dict[str, Any]] = []

    if not (raw_text or "").strip():
        return {
            "ok": False,
            "errors": ["Screenplay file is empty."],
            "warnings": [],
            "unfilmables": [],
            "long_action_blocks": [],
            "stats": {
                "scene_count": 0, "action_blocks": 0, "action_words": 0,
                "dialogue_blocks": 0, "dialogue_words": 0, "dialogue_ratio": 0.0,
                "estimated_pages": 0.0, "estimated_minutes": 0.0, "speakers": {},
            },
        }

    parsed = parse_fountain(raw_text)
    elements = parsed["elements"]

    scene_count = 0
    action_blocks = 0
    action_words = 0
    dialogue_blocks = 0
    dialogue_words = 0
    courier_lines = 8 if parsed["title_page"] else 0
    speakers: collections.Counter[str] = collections.Counter()

    for el in elements:
        et = el["type"]
        if et == "scene_heading":
            scene_count += 1
            htxt = el["lines"][0]
            courier_lines += 2
            if not el.get("forced") and not TIME_OF_DAY_RE.search(htxt) and not re.search(r"\b(?:FADE|MONTAGE|SERIES|INTERCUT)\b", htxt, RI):
                warnings.append(f"Line {el['line']}: Scene heading {htxt!r} omits time of day (e.g. - DAY / - NIGHT).")
        elif et == "transition":
            courier_lines += 2
        elif et == "page_break":
            courier_lines += 10
        elif et == "dialogue_block":
            dialogue_blocks += 1
            speakers[el["speaker"]] += 1
            courier_lines += 2  # cue + trailing blank
            speech_lines = [txt for kind, _, txt in el["items"] if kind == "dialogue" and txt.strip()]
            if not speech_lines:
                errors.append(f"Line {el['line']}: Character cue {el['cue']!r} has no spoken dialogue.")
            for kind, lno, txt in el["items"]:
                if kind == "parenthetical":
                    courier_lines += 1
                    pw = len(txt.strip("()").split())
                    if pw > 12:
                        warnings.append(f"Line {lno}: Parenthetical is {pw} words (keep brief and playable).")
                elif txt.strip():
                    dialogue_words += len(txt.split())
                    courier_lines += max(1, math.ceil(len(txt) / 35))
                else:
                    courier_lines += 1
        elif et == "action":
            action_blocks += 1
            blk_lines = el["lines"]
            wrapped_lines = sum(max(1, math.ceil(len(ln.strip()) / 60)) for ln in blk_lines if ln.strip())
            courier_lines += wrapped_lines + 1
            for offset, ln in enumerate(blk_lines):
                st = ln.strip()
                action_words += len(st.split())
                lno = el["line"] + offset
                if offset == 0 and re.fullmatch(r"\([^)]+\)", st) and not re.search(r"\b(?:beat|pause|silence)\b", st, RI):
                    errors.append(f"Line {lno}: Orphaned parenthetical {st!r} outside a character dialogue block.")
                for label, pat in UNFILMABLE_PATTERNS:
                    if m := pat.search(st):
                        msg = (
                            f"Line {lno}: Unfilmable {label} ({m.group(0)!r}) in action block — "
                            "translate into visible behaviour, physical object, sound, or subtext."
                        )
                        unfilmables.append({"line": lno, "kind": label, "match": m.group(0)})
                        errors.append(msg)
            if wrapped_lines > 6:
                info = {"line": el["line"], "wrapped_lines": wrapped_lines}
                long_action_blocks.append(info)
                msg = f"Line {el['line']}: Action block spans {wrapped_lines} wrapped lines (aim for <= 4-6 lines per beat)."
                if strict and wrapped_lines > 10:
                    errors.append(msg)
                else:
                    warnings.append(msg)

    if scene_count == 0:
        errors.append("No valid Fountain scene headings found (expected INT./EXT. or .FORCED slugline).")

    total_words = action_words + dialogue_words
    dialogue_ratio = round(dialogue_words / total_words, 3) if total_words else 0.0
    est_pages = round(max(0.1, courier_lines / 55.0), 1) if courier_lines else 0.0
    stats = {
        "scene_count": scene_count,
        "action_blocks": action_blocks,
        "action_words": action_words,
        "dialogue_blocks": dialogue_blocks,
        "dialogue_words": dialogue_words,
        "dialogue_ratio": dialogue_ratio,
        "estimated_pages": est_pages,
        "estimated_minutes": est_pages,
        "unfilmable_count": len(unfilmables),
        "long_action_block_count": len(long_action_blocks),
        "speakers": dict(sorted(speakers.items())),
    }
    return {
        "ok": not errors,
        "errors": errors,
        "warnings": warnings,
        "unfilmables": unfilmables,
        "long_action_blocks": long_action_blocks,
        "stats": stats,
    }

def _read_path(p: Path) -> str:
    if not p.is_file():
        raise FileNotFoundError(f"File not found: {p}")
    return p.read_text(encoding="utf-8")

def cmd_check(args: argparse.Namespace) -> int:
    results = []
    all_ok = True
    for raw in args.paths:
        p = Path(raw)
        try:
            res = evaluate_fountain_text(_read_path(p), strict=args.strict)
        except (OSError, UnicodeDecodeError, FileNotFoundError) as exc:
            res = {"ok": False, "errors": [str(exc)], "warnings": [], "unfilmables": [], "long_action_blocks": [], "stats": {}}
        if not res["ok"]:
            all_ok = False
        results.append({"file": str(p), **res})
    if args.json:
        out = results[0] if len(results) == 1 else {"ok": all_ok, "files": results}
        print(json.dumps(out, indent=2))
    else:
        for item in results:
            st = item["stats"]
            lbl = "PASS" if item["ok"] else "FAIL"
            print(f"[{lbl}] {item['file']}: scenes={st.get('scene_count', 0)}, ~{st.get('estimated_pages', 0)} pages, unfilmables={st.get('unfilmable_count', 0)}")
            for w in item["warnings"]:
                print(f"  WARN: {w}")
            for e in item["errors"]:
                print(f"  ERROR: {e}")
    return 0 if all_ok else 1

def cmd_stats(args: argparse.Namespace) -> int:
    p = Path(args.path)
    res = evaluate_fountain_text(_read_path(p), strict=False)
    if args.json:
        print(json.dumps({"file": str(p), **res["stats"]}, indent=2))
    else:
        st = res["stats"]
        print(
            f"{p}: scenes={st['scene_count']}, pages~={st['estimated_pages']}, minutes~={st['estimated_minutes']}, "
            f"action_words={st['action_words']}, dialogue_words={st['dialogue_words']} (ratio={st['dialogue_ratio']})"
        )
        if st["speakers"]:
            cues = ", ".join(f"{k}={v}" for k, v in st["speakers"].items())
            print(f"  speakers: {cues}")
    return 0

def cmd_clean_view(args: argparse.Namespace) -> int:
    p = Path(args.input_file)
    cleaned = clean_fountain_text(_read_path(p))
    if args.output:
        op = Path(args.output)
        op.parent.mkdir(parents=True, exist_ok=True)
        op.write_text(cleaned, encoding="utf-8")
    else:
        sys.stdout.write(cleaned)
    return 0

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="screenplay_tool.py", description="Fountain screenplay validator and clean-view CLI.")
    sub = ap.add_subparsers(dest="command", required=True)
    pc = sub.add_parser("check", help="Validate Fountain formatting, unfilmable leaks, and action density.")
    pc.add_argument("paths", nargs="+")
    pc.add_argument("--strict", action="store_true", help="Fail on action blocks > 10 wrapped lines as well as unfilmables.")
    pc.add_argument("--json", action="store_true")
    pc.set_defaults(func=cmd_check)

    ps = sub.add_parser("stats", help="Report scene count, word balance, speakers, and page/minute runtime estimate.")
    ps.add_argument("path")
    ps.add_argument("--json", action="store_true")
    ps.set_defaults(func=cmd_stats)

    pv = sub.add_parser("clean-view", help="Strip Fountain notes, boneyard, comments, and ## Verify blocks cleanly.")
    pv.add_argument("input_file")
    pv.add_argument("--output")
    pv.set_defaults(func=cmd_clean_view)
    return ap

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (OSError, UnicodeDecodeError, FileNotFoundError, ValueError) as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
