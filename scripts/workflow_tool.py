#!/usr/bin/env python3
"""Single-agent workflow CLI and plain-language validator for StoryTest (stdlib only)."""
from __future__ import annotations
import argparse, bisect, collections, datetime as dt, difflib, fnmatch, hashlib, html, json, os, re, sys, urllib.parse
from pathlib import Path
from typing import Any

RX, RI = re.compile, re.I
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_REPO_ROOT = SCRIPT_DIR.parent
DEFAULT_TEMPLATES_DIR = DEFAULT_REPO_ROOT / "templates"
DEFAULT_PROJECTS_DIR = DEFAULT_REPO_ROOT / "projects"

VALID_MODES = ("new-story", "revise-draft", "craft-diagnosis", "compare-drafts")
VALID_RUN_MODES = ("unaided", "interactive")
SLUG_RE = RX(r"^[a-z0-9][a-z0-9-]*$")
ARTIFACT_VER_RE = RX(r"^(?P<stem>.+?)-v(?P<ver>\d+)(?P<part>-(?:part|ep|ch|act)\d+)?\.(?P<ext>[A-Za-z0-9]+)$", RI)
HTML_COMMENT_PAT = r"<!--[^-]*(?:-(?!->)[^-]*)*-->"
HTML_COMMENT_RE = RX(HTML_COMMENT_PAT)
FROM_TAG_PAT = r"\[from:(?:[^\][]|\[[^\][]*\])*\]"
PIPELINE_TIERS = {"brief": 1, "pitches": 2, "premise": 3, "cast": 4, "characters": 4, "world": 5, "plot": 6, "scene-weave": 7, "outline": 7, "scenes": 8, "draft": 9}
MTIME_TOLERANCE_NS = 20_000_000
REQUIRED_FROZEN_THEORIES = ("sources/implied-world-theory.md", "sources/gap-theory-of-narrative.md", "sources/anticipation-theory.md", "sources/bond-theory.md")
TEXT_EXTENSIONS = (".md", ".txt", ".json", ".py", ".js", ".sh", ".html", ".csv", ".yaml", ".yml", ".xml", ".tex", ".rst", ".toml", ".cfg", ".ini")
EBOOK_EXTENSIONS = (".epub", ".mobi", ".azw3", ".azw", ".pdf", ".kfx")
LEGACY_ROOT_GLOBS = ("22 Questions*", "26 Test*", "27 Corrections.md", "37 Record*", "38 Findings*", "StoryTest - project story.md")
LEGACY_BANNED_PATHS = ("foundations", "iteration-data", ".githooks", ".claude/reviews", ".claude/agents", "kept-cases/runs", "kept-cases/run-kept-cases.js")
MULTI_AGENT_BLOCKERS = ("nobody grades their own work", "run by an agent that did not write it", "one agent each, none of whom wrote the target", "written by an agent that did not write", "reviewed by an agent that did not make it")

_WB_L, _WB_R, _QF = r"(?<![A-Za-z0-9])", r"(?![A-Za-z0-9])", r"""[*_`~"'“”‘’]"""
_BLK_START = r"(?:\n|$|[-*+][ \t]|\d{1,9}[.)][ \t]|#{1,6}(?:[ \t]|\n|$)|\||`{3,}|~{3,}|(?:-[ \t]*){3,}(?:\n|$)|(?:\*[ \t]*){3,}(?:\n|$)|(?:_[ \t]*){3,}(?:\n|$))"
_SWS = rf"(?:[ \t]*\n[ \t]*(?:>[ \t]*)*(?!{_BLK_START})|[ \t]+)"
_SEP = rf"(?:[-*_`~]*{_SWS}[-*_`~]*|[*`~]*[-_][-*_`~]*)"
_WSEP = rf"(?:[*_`~]*{_SWS}[*_`~]*|[*`~]*_[*_`~]*)"
_OWS = rf"[*_`~]*{_SWS}[*_`~]*"

ORDER_ASSUMING_PATTERNS = tuple((lbl, RX(rf"{_WB_L}(?:{rx}){_WB_R}", RI)) for lbl, rx in (
    ("was/were cut from", rf"(?:was|were|is|been){_OWS}cut{_OWS}from"),
    ("cut from version/draft", rf"cut{_OWS}from{_OWS}(?:version|draft)"),
    ("restored from", rf"restored?{_OWS}from"),
    ("originally", r"originally"),
    ("newer/older/earlier/later draft", rf"the{_OWS}(?:newer|older|earlier|later|original|revised){_OWS}(?:draft|version)"),
    ("new/old/original ending", rf"the{_OWS}(?:new|old|original){_OWS}ending"),
    ("you cut/added/removed/restored", rf"you{_OWS}(?:cut|added|removed|deleted|restored)"),
    ("was removed from", rf"(?:was|were){_OWS}removed{_OWS}from"),
    ("was added in/to", rf"(?:was|were){_OWS}added{_OWS}(?:in|to)"),
    ("in the revision", rf"in{_OWS}the{_OWS}revision"),
))

def _vpat(k: str, v: str) -> str:
    return rf"(?:{_WB_L}{k}{_QF}*[ \t]*:{_QF}*(?:{_SWS}{_QF}*)?{v}{_WB_R}|{_WB_L}{k}{_QF}*[ \t]*(?::[ \t]*(?:{_QF}+[ \t]*)?)?\|[ \t]*{_QF}*{v}{_WB_R}{_QF}*[ \t]*(?=\||$))"

def _jr(al: tuple[str, ...], pat: str, sug: str):
    return (al, RX(pat, RI | re.M), sug)

def _wr(al: tuple[str, ...], body: str, sug: str):
    return _jr(al, rf"{_WB_L}(?:{body}){_WB_R}", sug)

JARGON_RULES = [
    _jr(("[from: ...]", "[from:"), r"\[from:(?:[^\][]|\[[^\][]*\])+\]", 'Remove "[from: ...]" (or run "clean-view") and state what happens on the page, what the reader notices, and how it pays off.'),
    _jr(("provenance: fitted", "provenance: built", "provenance: asserted"), _vpat("provenance", r"(?:fitted|built|asserted|selected|constructed|declared)"), 'Remove raw "provenance: ..." codes; state plainly how the choice works on the page and lands on the reader.'),
    _jr(("status: held", "status: loose", "status: idle", "status: two routes"), _vpat("status", rf"(?:held(?:{_WSEP}if)?|loose|idle|two{_SEP}routes|unknown|not{_SEP}assessed)"), 'Remove raw "status: ..." codes; state whether cutting this detail on the page breaks a reader payoff or duplicates another scene.'),
    _jr(("standing: bears", "standing: held if", "standing: does not bear"), _vpat("standing", rf"(?:bears|held{_WSEP}if|does{_WSEP}not{_WSEP}bear(?:{_WSEP}yet)?)"), 'Remove raw "standing: ..." codes; state what falters on the page for the reader and what payoff revision restores.'),
    _wr(("llm",), r"LLMs?", 'Replace "LLM" with "language model" or "single AI assistant" (or omit AI talk) and focus on what changes on the page for the reader.'),
    _wr(("subagent", "sub-agent"), r"sub[-_]?agents?", 'Replace "subagent" with "focused reading pass" and name what page issue it catches for the reader.'),
    _wr(("context window",), rf"context{_SEP}windows?", 'Replace "context window" with "active working memory" or "per-step reading budget" for the story pages in focus.'),
    _wr(("layer 0", "layer 1", "layer 2", "layer 3", "layer 4"), rf"Layers?(?:{_WSEP}|-)[0-4](?:[ \t]*[-–—/][ \t]*[0-4])?", 'Replace "Layer 0-4" with plain file roles ("charter", "router", "stage playbook", "craft guide", or "project workspace").'),
    _wr(("icm",), r"ICM", 'Write out "Interpretable Context Methodology" or "step-by-step folder workflow" instead of "ICM".'),
    _wr(("sha256", "sha-256"), r"sha[-_]?256", 'Replace "sha256" with "exact byte-for-byte integrity check" or "file checksum".'),
    _wr(("commit gate",), rf"commit{_SEP}gates?", 'Replace "commit gate" with "automated quality check" and state plainly what rule it verifies.'),
    _wr(("githook", "git hook"), rf"git(?:{_SEP})?hooks?", 'Replace "githook" with "automatic check script" and explain what error it prevents.'),
    _wr(("review receipt",), rf"review{_SEP}receipts?", 'Replace "review receipt" with "recorded critique summary" or "verification note".'),
    _wr(("regex",), r"regex(?:es)?", 'Replace "regex" with "automated text-pattern check" or "exact phrase search".'),
    _wr(("heuristic",), r"heuristics?", 'Replace "heuristic" with "practical rule of thumb", explaining how it helps the reader on the page.'),
    _wr(("proxy metric",), rf"proxy{_SEP}metrics?", 'Replace "proxy metric" with "indirect stand-in measure" (versus testing how a scene reads on the page).'),
    _wr(("claude fable semantics", "fable semantics"), rf"(?:Claude{_SEP})?Fable{_SEP}Semantics", 'Omit "Claude Fable Semantics"; show on the page what breaks for the reader if you remove, swap, or flip this choice.'),
    _wr(("popperian",), r"Popperian", 'Omit "Popperian"; state concretely how a story choice is tested on the page and what reader failure it rules out.'),
    _wr(("edit-signature",), rf"edit{_SEP}signatures?", 'Replace "edit-signature" with "what changes on the page when altered" and how it pays off for the reader.'),
    _wr(("admitted edit",), rf"admitted{_SEP}edits?", 'Replace "admitted edit" with "a concrete story variation to test on the page" for the reader.'),
    _wr(("codomain",), r"codomains?", 'Replace "codomain" with plain words describing possible story outcomes on the page for the reader.'),
    _wr(("held if",), rf"held{_WSEP}if", 'Replace "held if" with plain cause and effect: which goal this choice serves on the page for the reader and when to pick an alternative.'),
    _wr(("does not bear yet",), rf"does{_WSEP}not{_WSEP}bear{_WSEP}yet", 'Replace "does not bear yet" with "depends on an unsettled story fact", naming how each answer changes the page for the reader.'),
    _wr(("departure gap",), rf"departure{_SEP}gaps?", 'Instead of "departure gap", describe how the story world differs from everyday reality on the page and how the reader grasps its payoff.'),
    _wr(("withholding gap",), rf"withholding{_SEP}gaps?", 'Instead of "withholding gap", state what earlier event is held back on the page, what curiosity the reader feels, and when it pays off.'),
    _wr(("perspective gap",), rf"perspective{_SEP}gaps?", 'Instead of "perspective gap", explain the gap between what the narrator claims on the page and what the reader suspects.'),
    _wr(("knowledge position",), rf"knowledge{_SEP}positions?", 'Instead of "knowledge position", state who knows more on the page (reader ahead, learning together, or character hiding knowledge) and its payoff.'),
    _wr(("terror rung",), rf"terror{_SEP}rungs?", 'Instead of "terror rung", show on the page how keeping the threat in shadow lets the reader imagine worse than a direct reveal.'),
    _wr(("horror rung",), rf"horror{_SEP}rungs?", 'Instead of "horror rung", explain that showing the threat in full light on the page spends the reader\'s imagination at once.'),
    _wr(("dread rung",), rf"dread{_SEP}rungs?", 'Instead of "dread rung", show how small wrong details on the page signal to the reader that something is off.'),
    _wr(("suspense rung",), rf"suspense{_SEP}rungs?", 'Instead of "suspense rung", name the visible danger on the page, what the reader fears losing, and how waiting sharpens the turn.'),
    _wr(("iceberg ratio",), rf"iceberg{_SEP}ratios?", 'Instead of "iceberg ratio", explain how one concrete detail on the page lets the reader sense deeper history without exposition.'),
    _wr(("value charge",), rf"value{_SEP}charges?", 'Instead of "value charge", name the stake that shifts on the page (e.g., trust to suspicion) and where the reader feels the turn.'),
    _wr(("pivot word",), rf"pivot{_SEP}words?", 'Instead of "pivot word", name the word a line\'s surprise hinges on and how placing it last on the page sharpens the reader\'s beat.'),
    _wr(("visible lever",), rf"visible{_SEP}levers?", 'Instead of "visible lever", explain why an unearned sympathy shortcut on the page feels manipulative to the reader.'),
    _wr(("fabula",), r"fabula", 'Replace "fabula" with "the underlying events in chronological order" versus when the reader discovers them on the page.'),
    _wr(("syuzhet",), r"syuzhet", 'Replace "syuzhet" with "the order in which scenes reveal events on the page" to build suspense for the reader.'),
    _wr(("diegetic", "non-diegetic"), rf"(?:non(?:{_SEP})?)?diegetic", 'Replace "diegetic / non-diegetic": state whether a sound occurs inside the scene on the page or outside, and its reader effect.'),
    _wr(("parasocial",), r"parasocial", 'Replace "parasocial" with "the personal bond a reader builds inside a character\'s choices on the page".'),
    _wr(("anomalous suspense",), rf"anomalous{_SEP}suspense", 'Replace "anomalous suspense": even when the reader knows the outcome, tension stays alive on the page through how it unfolds.'),
]

PLACEHOLDER_ANGLE_RE = RX(r"<(?!br\s*/?>|/br>|https?://|mailto:)[A-Za-z_.][A-Za-z0-9_./|,;:()?'\" -]*>|<\.\.\.>")
PLACEHOLDER_STUB_RE = RX(r"^(?:TODO|TBD|FIXME|XXX|PLACEHOLDER|UNSET|N/A)$", RI)
PLACEHOLDER_WORD_RE = RX(r"(?<![A-Za-z0-9])(?:TODO|TBD|FIXME)(?![A-Za-z0-9])")
_WORD_RE = RX(r"[A-Za-z][A-Za-z0-9']*")
_BOLD_COLON_RE = RX(r"^[ \t]*(?:(?:[-*+]|\d+[.)])[ \t]+(?:\[[ xX]\][ \t]+)?)?(?:\*\*[^*\n]+?:\*\*|\*\*[^*\n]+?\*\*[ \t]*:|__[^_\n]+?:__|__[^_\n]+?__[ \t]*:)[ \t]*(.*)$")
_TBL_SEP_RE = RX(r"^[ \t]*(?:\|[ \t]*)?(?::?-+:?[ \t]*\|[ \t]*)+:?-+:?[ \t]*(?:\|[ \t]*)?$")
_BQ_RE, _ATX_RE = RX(r"^(?: {0,3}>[ \t]?)+"), RX(r"^[ \t]{0,3}(#{1,6})(?:[ \t]+(.*))?$")
_BT_SPLIT_RE, _MTOK_RE = RX(r"(?m)`+|\n[ \t]*\n|^[ \t]{0,3}#"), RX(r"(?m)\\[^\n]|<!--|`+|\n[ \t]*\n|^[ \t]{0,3}#")
_EM_TRIM_RE = RX(r"(?<![A-Za-z0-9])[*_`]+|[*_`]+(?![A-Za-z0-9])")

def _wcount(s: str) -> int:
    return len(_WORD_RE.findall(s))

def validate_slug(slug: str) -> bool:
    return bool(slug and SLUG_RE.fullmatch(slug))

def read_utf8(path: Path) -> str:
    return path.read_text(encoding="utf-8")

_w8 = lambda p, s: p.write_text(s, encoding="utf-8")
_nl = lambda s: (s or "").replace("\r\n", "\n").replace("\r", "\n")
_ws1 = lambda s: re.sub(r"\s+", " ", s)

def _try_read(path: Path, errs: list[str], lbl: str) -> str | None:
    try:
        return read_utf8(path)
    except (OSError, UnicodeDecodeError) as exc:
        errs.append(f"{lbl}: unable to read UTF-8 text ({exc})")
        return None

def unwrap_outer_backticks(val: str) -> str:
    s = val.strip()
    return s[1:-1].strip() if (len(s) >= 2 and s[0] == "`" and s[-1] == "`" and s.count("`") == 2) else s

def _blank_nl(s: str) -> str:
    return "".join("\n" if ch == "\n" else " " for ch in s)

def _strip_bq(ln: str) -> tuple[int, int, str]:
    return (m.group(0).count(">"), m.end(), ln[m.end():]) if (m := _BQ_RE.match(ln)) else (0, 0, ln)

def _parse_atx(ln: str) -> tuple[int, str] | None:
    if not (m := _ATX_RE.match(ln)):
        return None
    s = (m.group(2) or "").strip(" \t")
    if s.endswith("#"):
        j = len(s) - len(s.rstrip("#"))
        s = "" if j == 0 else (s[:j].rstrip(" \t") if s[j - 1] in " \t" else s)
    return len(m.group(1)), s

def iter_non_fenced_lines(text: str) -> list[tuple[int, str, bool]]:
    out, fc, fl, fb = [], "", 0, 0
    for idx, ln in enumerate(text.splitlines(), start=1):
        bq, _, rest = _strip_bq(ln)
        if fc and bq < fb:
            fc, fl, fb = "", 0, 0
        if not fc:
            if (m := re.match(r"^[ \t]*(`{3,}|~{3,})(.*)$", rest)) and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                fc, fl, fb = m.group(1)[0], len(m.group(1)), bq
                out.append((idx, ln, True))
            else:
                out.append((idx, ln, False))
        else:
            out.append((idx, ln, True))
            if bq == fb and (cm := re.match(r"^[ \t]*(`{3,}|~{3,})[ \t]*$", rest)) and cm.group(1)[0] == fc and len(cm.group(1)) >= fl:
                fc, fl, fb = "", 0, 0
    return out
_inf = iter_non_fenced_lines

def _tok_md(s1: str, stash: list[str] | None = None, keep_code: bool = False) -> str:
    if stash is None and "<!--" not in s1 and (keep_code or "`" not in s1):
        return s1
    blk, runs = 0, collections.defaultdict(collections.deque)
    for bm in _BT_SPLIT_RE.finditer(s1):
        if bm.group(0)[0] == "`":
            runs[(blk, bm.end() - bm.start())].append(bm.start())
        else:
            blk += 1
    out, i, n, nc, blk = [], 0, len(s1), -2, 0
    while i < n and (m := _MTOK_RE.search(s1, i)) is not None:
        ts, te, tok = m.start(), m.end(), m.group(0)
        if ts > i:
            out.append(s1[i:ts])
        if tok[0] in ("\n", "#", " ", "\t"):
            blk, i = blk + 1, te
            out.append(tok)
        elif tok[0] == "\\":
            if stash is not None and len(tok) == 2 and not tok[1].isalnum() and not tok[1].isspace():
                stash.append(tok[1])
                out.append(f"\x00{len(stash) - 1}\x00")
            else:
                out.append(tok)
            i = te
        elif tok == "<!--":
            if nc != -1 and nc < ts + 4:
                nc = s1.find("-->", ts + 4)
            if nc >= ts + 4:
                end = nc + 3
                blk += sum(1 for x in _BT_SPLIT_RE.finditer(s1, ts, end) if x.group(0)[0] != "`")
                if stash is None:
                    out.append(_blank_nl(s1[ts:end]))
                i = end
            else:
                out.append(tok)
                i = te
        else:
            k, dq = te - ts, runs.get((blk, te - ts))
            while dq and dq[0] <= ts:
                dq.popleft()
            if dq:
                cp = dq.popleft()
                if stash is not None:
                    inn = s1[te:cp]
                    stash.append(inn[1:-1] if (len(inn) >= 2 and inn[0] == " " and inn[-1] == " " and inn.strip(" ")) else inn)
                    out.append(f"\x00{len(stash) - 1}\x00")
                else:
                    out.append(s1[ts:cp + k] if keep_code else _blank_nl(s1[ts:cp + k]))
                i = cp + k
            else:
                out.append(tok)
                i = te
    return "".join(out + ([s1[i:]] if i < n else []))

def _blank_comments(text: str, *, drop_fences: bool = False) -> str:
    out, nf = [], []
    for _, ln, in_f in _inf(_nl(text)):
        if in_f:
            if nf:
                out.append(_tok_md("\n".join(nf), keep_code=True))
                nf = []
            out.append((" " * len(ln)) if drop_fences else ln)
        else:
            nf.append(ln)
    if nf:
        out.append(_tok_md("\n".join(nf), keep_code=True))
    return "\n".join(out)

def contains_placeholder(text: str) -> bool:
    cl = _blank_comments((text or "").strip()).strip()
    if not cl or PLACEHOLDER_ANGLE_RE.search(cl) or PLACEHOLDER_WORD_RE.search(cl):
        return True
    cl = _blank_comments(cl, drop_fences=True).strip()
    df = cl.lstrip(" \t\r\n\f\v*_`~>[]()+-").rstrip(" \t\r\n\f\v*_`~[]()+-")
    return not df or bool(PLACEHOLDER_STUB_RE.fullmatch(df)) or not bool(re.search(r"[A-Za-z0-9]", df))
_ph = contains_placeholder

def extract_visible_prose(text: str) -> str:
    lns, kept = _blank_comments(text or "", drop_fences=True).splitlines(), []
    _nbq = lambda x: re.sub(r"^(?:>[ \t]*)+", "", x.strip()).strip()
    for i, rln in enumerate(lns):
        sb = _nbq(rln)
        if not sb or re.match(r"^#{1,6}(?:[ \t]+.*|[ \t]*)$|^(?:[-*_][ \t]*){3,}$|^(?:={2,}|-{2,})$", sb) or _TBL_SEP_RE.match(sb):
            continue
        nx = _nbq(lns[i + 1]) if i + 1 < len(lns) else ""
        if ("|" in sb and nx and _TBL_SEP_RE.match(nx)) or re.match(r"^(?:[-*+]|\d+[.)])(?:[ \t]+\[[ xX]\])?[ \t]*$", sb):
            continue
        if nx and re.match(r"^(?:={2,}|-{2,})$", nx) and not re.match(r"^(?:[-*+]|\d+[.)])", sb) and _strip_bq(rln)[0] == _strip_bq(lns[i + 1])[0]:
            continue
        if (ml := _BOLD_COLON_RE.match(sb)) and _ph(ml.group(1)):
            continue
        if sc := re.sub(r"^(?:(?:[-*+]|\d+[.)])[ \t]+(?:\[[ xX]\][ \t]+)?)?", "", sb).strip():
            kept.append(sc)
    return "\n".join(kept).strip()

def _sec_empty(text: str | None, min_words: int = 1) -> bool:
    return text is None or _ph(text) or not (vis := extract_visible_prose(text)) or _ph(vis) or _wcount(vis) < min_words

def split_markdown_sections(text: str, level: int = 2) -> list[tuple[str, str]]:
    secs, title, buf = [], None, []
    for _, ln, in_f in _inf(_blank_comments(text)):
        if not in_f and (ph := _parse_atx(ln)) is not None:
            if ph[0] == level and ph[1]:
                if title is not None:
                    secs.append((title, buf))
                title, buf = ph[1], []
                continue
            if title is not None and ph[0] <= level:
                secs.append((title, buf))
                title, buf = None, []
                continue
        if title is not None:
            buf.append(ln)
    if title is not None:
        secs.append((title, buf))
    return [(t, "\n".join(lns).strip()) for t, lns in secs]
_sms = split_markdown_sections

def normalize_words_for_overlap(text: str) -> list[str]:
    for a, b in (("\u2019", "'"), ("\u2018", "'"), ("\u02bc", "'"), ("\u2032", "'"), ("\u201c", '"'), ("\u201d", '"'), ("\u2014", " "), ("\u2013", " ")):
        text = text.replace(a, b)
    if "](" in text:
        text = re.sub(r"!?\[([^\][]*)\]\([^()\n]*\)", r" \1 ", text)
    return [w for tok in re.findall(r"[a-z0-9']+", text.lower()) if (w := tok.strip("'"))]

def _find_sec(sections: list[tuple[str, str]], *kws: str) -> str | None:
    return next((b for t, b in sections if any(k in t.lower() for k in kws)), None)

def _in_root(root_res: Path, cand: Path) -> bool:
    try:
        return os.path.commonpath([str(root_res), str(cand.resolve())]) == str(root_res)
    except ValueError:
        return False

def _split_row(s: str) -> list[str]:
    s = s[1:] if s.startswith("|") else s
    s = s[:-1] if (s.endswith("|") and not s.endswith(r"\|")) else s
    return [c.replace(r"\|", "|").strip() for c in re.split(r"(?<!\\)\|", s)]

MODE_NEXT_ACTIONS = {
    "new-story": "Read `request.md`, log domain research and design-space axes in `NOTES.md`, and draft Round 1 brief/premise in `artifacts/`.",
    "revise-draft": "Save baseline as `artifacts/draft-v1.md`, pin constraints in `artifacts/brief-v1.md`, and map revision axes in `NOTES.md`.",
    "craft-diagnosis": "Pin target passage from `request.md`, note what works, map repair axes in `NOTES.md`, and run Round 1 analysis.",
    "compare-drafts": "Catalog setups, payoffs, and reader effects across drafts without assuming order, map aims in `NOTES.md`, and log Round 1.",
}

def cmd_init(args: argparse.Namespace) -> int:
    slug = args.slug
    if not validate_slug(slug) or args.max_rounds < 1:
        sys.stderr.write(f"Error: Invalid slug {slug!r} or --max-rounds {args.max_rounds}.\n")
        return 1
    req = args.request or ""
    if args.request_file is not None:
        rf = Path(args.request_file)
        if not rf.is_file():
            sys.stderr.write(f"Error: --request-file not found: {rf}\n")
            return 1
        req = read_utf8(rf)
    p_root = Path(args.projects_dir).resolve()
    raw_p = p_root / slug
    if raw_p.is_symlink() or (p_dir := raw_p.resolve()) != raw_p or (p_dir.exists() and not args.force):
        sys.stderr.write(f"Error: Cannot create {raw_p}.\n")
        return 1
    tpl_dir = Path(args.templates_dir).resolve()
    tpls = ("STATE.md", "NOTES.md", "DECISIONS.md", "OPEN_QUESTIONS.md", "PROPOSALS.md", "SUMMARY.md")
    if miss := [n for n in tpls if not (tpl_dir / n).is_file()]:
        sys.stderr.write(f"Error: Missing template(s): {', '.join(miss)}\n")
        return 1
    for sub in ("", "artifacts", "critiques", "revisions", "deliverables"):
        (p_dir / sub).mkdir(parents=True, exist_ok=True)
    _w8(p_dir / "request.md", (req if req.endswith("\n") else req + "\n") if req else "")
    sf, ck = ("true" if args.spoiler_free else "false"), ("true" if args.chronology_known else "false")
    st = read_utf8(tpl_dir / "STATE.md")
    for k, v in (("<slug>", slug), ("<new-story|revise-draft|craft-diagnosis|compare-drafts>", args.mode), ("<unaided|interactive>", args.run_mode), ("Spoiler Free**: <false|true>", f"Spoiler Free**: {sf}"), ("Chronology Known**: <false|true>", f"Chronology Known**: {ck}"), ("<stage>", "01-brief-and-premise"), ("<k> / <max_rounds>", f"1 / {args.max_rounds}"), ("<concrete cold-resumable instruction>", MODE_NEXT_ACTIONS[args.mode])):
        st = st.replace(k, v)
    _w8(p_dir / "STATE.md", st.replace("- [ ] Verbatim request", "- [x] Verbatim request", 1) if req.strip() else st)
    pv = " ".join(req.strip().split()).replace("<", "[").replace(">", "]")
    pin = f'- **Verbatim Request**: "{(pv[:277] + "...") if len(pv) > 280 else pv}" (saved in `request.md`)' if pv else f"- **Verbatim Request**: Record prompt in `request.md` (`{args.mode}` mode)."
    nt = re.sub(r"- \*\*Verbatim Request\*\*: <[^>]+>", lambda _: pin, read_utf8(tpl_dir / "NOTES.md"), count=1)
    nt = re.sub(r"- \*\*Hard Constraints[^:]*\*\*: <[^>]+>", "- **Hard Constraints & Must-Keep Elements**: Honor every explicit requirement in `request.md`, use plain English, and keep prior artifact versions.", nt, count=1)
    nt = re.sub(r"- <sensible default[^>]+>", f"- **Initial Operating Defaults**: `{args.mode}` / `{args.run_mode}` (`max_rounds: {args.max_rounds}`, `spoiler_free: {sf}`, `chronology_known: {ck}`).", nt, count=1)
    _w8(p_dir / "NOTES.md", nt)
    for n in tpls[2:]:
        _w8(p_dir / n, read_utf8(tpl_dir / n))
    print(f"Initialized '{slug}' ({args.mode}, {args.run_mode}) at {p_dir}")
    return 0

def parse_state_fields(state_text: str) -> dict[str, str]:
    flds = {}
    for _, ln, in_f in _inf(_blank_comments(state_text)):
        if in_f:
            continue
        if re.match(r"^[ \t]{0,3}##+[ \t]+", ln):
            break
        if mb := re.match(r"^\s*[-*+]\s*(?:\*\*([^*:]+?):?\*\*|__([^_:]+?):?__)\s*:?\s*(.*)$", ln):
            flds[re.sub(r"[\s-]+", "_", (mb.group(1) or mb.group(2) or "").strip().lower())] = unwrap_outer_backticks(mb.group(3))
        elif mt := re.match(r"^\s*\|([^|]+)\|([^|]*)\|\s*$", ln):
            kr = re.sub(r"^\*{1,2}|\*{1,2}$", "", mt.group(1).strip())
            kr = (kr[:-1] if kr.endswith(":") else kr).strip()
            if kr and "*" not in kr and ":" not in kr and not re.fullmatch(r"[-: ]+", kr) and kr.lower() not in ("field", "key", "property"):
                flds[re.sub(r"[\s-]+", "_", kr.lower())] = unwrap_outer_backticks(mt.group(2))
        elif (mk := re.match(r"^\s*([A-Za-z][A-Za-z0-9 _-]{1,40})\s*:\s*(.+)$", ln)) and not ln.lstrip().startswith("#") and mk.group(2).strip():
            flds.setdefault(re.sub(r"[\s-]+", "_", mk.group(1).strip().lower()), unwrap_outer_backticks(mk.group(2)))
    return flds

def _reg_stale(stale: set[str], raw_tok: str) -> None:
    if base := os.path.basename(raw_tok.strip()):
        stale.add(base.lower())
        if m := ARTIFACT_VER_RE.match(base):
            stale.add(m.group("stem").lower())

_VP = r"(?<![A-Za-z0-9_./-])[A-Za-z0-9_./-]+-v\d+"

def parse_stale_set(state_text: str) -> set[str]:
    stale: set[str] = set()
    for t, body in _sms(state_text, 2):
        if "stale" in t.lower():
            for _, rln, inf in _inf(body):
                if inf:
                    continue
                ln = rln.strip()
                if not ln or ln.startswith("| ---") or re.match(r"^\|\s*(?:file|artifact|role)\b", ln, RI):
                    continue
                cl = re.sub(r"^[-*+]\s*", "", ln).strip()
                if not re.fullmatch(r"(?:none|\(none\)|n/a|0|no stale artifacts\.?|—|-)", cl, RI):
                    for tok in (re.findall(r"`([^`]+)`", cl) or re.findall(_VP + r"[A-Za-z0-9_.-]*", cl) or ([cl] if cl and not _ph(cl) else [])):
                        _reg_stale(stale, tok)
    return stale

def parse_active_artifact_rows(state_text: str):
    rows = []
    for t, body in _sms(state_text, 2):
        if "active artifact" in t.lower():
            for _, rln, inf in _inf(body):
                if not inf and (ln := rln.strip()).startswith("|"):
                    cs = _split_row(ln)
                    if len(cs) >= 2 and not all(re.fullmatch(r"[-: ]*", c) for c in cs) and not (cs[0].lower() in ("role", "artifact", "stage") and "file" in cs[1].lower()):
                        if (act := unwrap_outer_backticks(cs[1])) and act not in ("—", "-"):
                            rows.append((act, re.findall(_VP + r"(?:-(?:part|ep|ch|act)\d+)?\.[A-Za-z0-9]+", cs[2] if len(cs) >= 3 else ""), cs[3].lower() if len(cs) >= 4 else "active"))
    return rows

def evaluate_status(p_dir: Path, slug: str) -> dict[str, Any]:
    errs, warns, stale = [], [], set()
    mode = stage = ""
    rnd = max_r = 0
    sf = ck = arch = False
    def _ret():
        return {"ok": not errs, "slug": slug, "mode": mode, "stage": stage, "round": rnd, "max_rounds": max_r, "spoiler_free": sf, "chronology_known": ck, "stale_set": stale, "errors": errs, "warnings": warns}
    if not p_dir.is_dir():
        errs.append(f"Workspace missing: {p_dir}")
        return _ret()
    p_res, sp, np = p_dir.resolve(), p_dir / "STATE.md", p_dir / "NOTES.md"
    st_txt = _try_read(sp, errs, "STATE.md") if sp.is_file() else None
    if not sp.is_file():
        errs.append("Missing STATE.md.")
    if st_txt is not None:
        if not st_txt.strip() or not _blank_comments(st_txt).strip():
            errs.append("STATE.md is empty.")
        flds = parse_state_fields(st_txt)
        arch = flds.get("archived_historical_run", "").lower() == "true"
        if (pv := flds.get("project")) is not None and (_ph(pv) or pv != slug):
            errs.append(f"STATE.md 'Project' {pv!r} mismatches {slug!r}.")
        mode = flds.get("workflow_mode", flds.get("mode", ""))
        if not mode or _ph(mode) or mode not in VALID_MODES:
            errs.append("STATE.md invalid 'Workflow Mode'.")
            mode = "" if _ph(mode) else mode
        if (rm := flds.get("run_mode", "")) not in VALID_RUN_MODES or _ph(rm):
            errs.append("STATE.md invalid 'Run Mode'.")
        for fk, lbl in (("spoiler_free", "Spoiler Free"), ("chronology_known", "Chronology Known")):
            if fk in flds:
                rb = flds[fk].strip().lower()
                if _ph(rb) or rb not in ("true", "false"):
                    errs.append(f"STATE.md '{lbl}' must be boolean.")
                elif fk == "spoiler_free":
                    sf = rb == "true"
                else:
                    ck = rb == "true"
        stage = flds.get("current_stage", flds.get("stage", ""))
        if not stage or _ph(stage):
            errs.append("STATE.md missing 'Current Stage'.")
            stage = ""
        rr = flds.get("iteration_round", flds.get("round", ""))
        if not rr or _ph(rr) or not (mr := re.match(r"^\s*(?:round\s+)?(\d+)\s*(?:/|of)\s*(\d+)\s*$", rr, RI)):
            errs.append("STATE.md malformed 'Iteration Round'.")
        else:
            rnd, max_r = int(mr.group(1)), int(mr.group(2))
            if max_r < 1 or not (1 <= rnd <= max_r):
                errs.append(f"STATE.md 'Iteration Round' {rnd}/{max_r} out of bounds.")
        if len((na := flds.get("next_action", "")).strip()) < 3 or _ph(na):
            errs.append("STATE.md missing 'Next Action'.")
        stale = parse_stale_set(st_txt)
        st_secs = [t.lower() for t, _ in _sms(st_txt, 2)]
        warns.extend(f"STATE.md missing '{es}' section." for es in ("active artifact", "stale artifact", "readiness") if not any(es in t for t in st_secs))
    if not np.is_file():
        if not arch:
            errs.append("Missing NOTES.md.")
    elif (nt := _try_read(np, errs, "NOTES.md")) is not None:
        ns = _sms(nt, 2)
        if _sec_empty(_find_sec(ns, "pinned", "hard constraint", "constraints"), 2):
            errs.append("NOTES.md missing 'Pinned Request & Hard Constraints'.")
        if _sec_empty(_find_sec(ns, "assumption"), 2):
            errs.append("NOTES.md missing 'Working Assumptions'.")
    rp = p_dir / "request.md"
    if not rp.is_file() or ((rt := _try_read(rp, errs, "request.md")) is not None and not rt.strip()):
        warns.append("request.md is missing or empty.")

    art_dir, grp, svers = p_dir / "artifacts", {}, {}
    if art_dir.is_dir():
        for e in sorted(art_dir.iterdir(), key=lambda p: p.name):
            if e.is_file() and (m := ARTIFACT_VER_RE.match(e.name)):
                st, v, pt, ext = m.group("stem").lower(), int(m.group("ver")), (m.group("part") or "").lower(), m.group("ext").lower()
                grp.setdefault((st, pt, ext), {})[v] = e
                svers.setdefault(st, {}).setdefault(v, []).append(e)
    for (st, pt, ext), vm in sorted(grp.items()):
        vs, lbl = sorted(vm), f"{st}{pt}.{ext}"
        if any(v < 1 for v in vs) or 1 not in vs:
            errs.append(f"Artifact monotonicity error for '{lbl}': missing v1.")
        elif not arch and vs != list(range(1, max(vs) + 1)):
            errs.append(f"Artifact monotonicity gap for '{lbl}': missing {', '.join(f'v{v}' for v in range(1, max(vs) + 1) if v not in vm)}.")

    exp_up: dict[str, set[str]] = {}
    if st_txt:
        for ar, dlist, rstat in parse_active_artifact_rows(st_txt):
            if _ph(ar):
                errs.append("STATE.md active artifact placeholder.")
                continue
            rst = "stale" in rstat
            if rst:
                _reg_stale(stale, ar)
            cand = (p_dir / ar) if (p_dir / ar).is_file() else (art_dir / ar)
            if not _in_root(p_res, cand) or not cand.is_file():
                errs.append(f"Active artifact invalid: {ar}")
                continue
            ab, ma = cand.name.lower(), ARTIFACT_VER_RE.match(cand.name)
            if rst:
                _reg_stale(stale, cand.name)
            mkd, wnd = rst or ab in stale or (ma is not None and ma.group("stem").lower() in stale), False
            def _flg(msg: str) -> None:
                nonlocal wnd
                if mkd:
                    warns.append(msg + " (stale)")
                    wnd = True
                else:
                    errs.append(msg + " Mark stale in STATE.md.")
            if ma and not arch:
                gk, vn = (ma.group("stem").lower(), (ma.group("part") or "").lower(), ma.group("ext").lower()), int(ma.group("ver"))
                if (km := max(grp.get(gk, {vn: cand}))) > vn:
                    _flg(f"STATE.md lists {cand.name}, newer v{km} exists.")
            for dr in ([] if arch else dlist):
                db = os.path.basename(dr)
                exp_up.setdefault(ab, set()).add(db.lower())
                dp = next((p for p in (p_dir / dr, art_dir / dr, art_dir / db) if p.exists()), p_dir / dr)
                if (md := ARTIFACT_VER_RE.match(db)) and (ldv := max(svers.get(md.group("stem").lower(), {int(md.group("ver")): []}))) > int(md.group("ver")):
                    _flg(f"{cand.name} depends on {db}, but v{ldv} exists.")
                if _in_root(p_res, dp) and dp.is_file() and cand.is_file() and (dp.stat().st_mtime_ns - cand.stat().st_mtime_ns > MTIME_TOLERANCE_NS):
                    _flg(f"{cand.name} older than {dp.name}.")
            if rst and not wnd:
                warns.append(f"{cand.name} marked stale.")

    if svers and not arch:
        trd = [s for s in svers if s in PIPELINE_TIERS]
        for us in trd:
            ufs = svers[us][uv := max(svers[us])]
            uns, urep = max(p.stat().st_mtime_ns for p in ufs), sorted(ufs, key=lambda p: p.name)[0]
            for ds in trd:
                if PIPELINE_TIERS[us] >= PIPELINE_TIERS[ds]:
                    continue
                dfs = svers[ds][dv := max(svers[ds])]
                dns, drep = min(p.stat().st_mtime_ns for p in dfs), sorted(dfs, key=lambda p: p.name)[0]
                if (uns - dns) > MTIME_TOLERANCE_NS or (not any(urep.name.lower() in exp_up.get(p.name.lower(), set()) for p in dfs) and uv > dv and uns >= dns - MTIME_TOLERANCE_NS):
                    if ds in stale or any(p.name.lower() in stale for p in dfs):
                        if (wm := f"{drep.name} stale vs {urep.name}.") not in warns:
                            warns.append(wm)
                    elif (em := f"{drep.name} invalidated by {urep.name} without stale mark.") not in errs:
                        errs.append(em)
    return _ret()

def _proj_dir(projects_dir: str, slug: str) -> Path | None:
    if not validate_slug(slug):
        return None
    raw = Path(projects_dir).resolve() / slug
    return pd if (not raw.is_symlink() and (pd := raw.resolve()) == raw) else None

def cmd_status(args: argparse.Namespace) -> int:
    pd = _proj_dir(args.projects_dir, args.slug)
    info = evaluate_status(pd, args.slug) if pd else {"ok": False, "slug": args.slug, "mode": "", "stage": "", "round": 0, "max_rounds": 0, "errors": [f"Invalid project slug: {args.slug!r}"], "warnings": []}
    pl = {k: info[k] for k in ("ok", "slug", "mode", "stage", "round", "max_rounds", "errors", "warnings")}
    if args.json:
        print(json.dumps(pl, indent=2))
    else:
        print(f"[{'OK' if pl['ok'] else 'INVALID'}] {args.slug} | {pl['mode']} | {pl['stage']} | {pl['round']}/{pl['max_rounds']}")
        for m in pl["warnings"] + pl["errors"]:
            print(f"  {m}")
    return 0 if pl["ok"] else 1

VACATED_SENTINEL = "\x00VACATED_LINE\x00"
VERIFY_HEADING_RE = RX(r"^##\s+Verify\s*:?\s*$", RI)

def _is_open_delim(pc: str, ppc: str) -> bool:
    return pc in "\u201c\u2018" or (pc in "*_\"'" and (not ppc or ppc in " \t\n([{\u2014\u2013-*_"))

def _is_close_delim(t: str, i: int) -> bool:
    return t[i] in "\u201d\u2019" or (t[i] in "*_\"'" and (i + 1 >= len(t) or t[i + 1] in " \t\n.,;:!?)]}\u2014\u2013-*_\"'\u201d\u2019"))

def _strip_span(txt: str, ps: str, fl: int = 0, et: str = "") -> str:
    n, spans = len(txt), []
    if et == "-->":
        pos = 0
        while (os_ := txt.find("<!--", pos)) != -1 and (ce := txt.find("-->", os_ + 4)) != -1:
            spans.append((os_, ce + 3))
            pos = ce + 3
    else:
        spans = [(m.start(), m.end()) for m in RX(ps, fl).finditer(txt)]
    if not spans:
        return txt
    mrg, pb = [], 0
    for a, b in spans:
        s, e = a, b
        while s > pb and txt[s - 1] in " \t":
            s -= 1
        while e < n and txt[e] in " \t":
            e += 1
        lw, rw, pb = s < a, e > b, b
        if mrg and s <= mrg[-1][1]:
            ps_, _, plw, prw, pmw = mrg[-1]
            mrg[-1] = (ps_, e, plw, rw, pmw or prw or lw)
        else:
            mrg.append((s, e, lw, rw, False))
    out, cur = [], 0
    for s, e, lw, rw, mw in mrg:
        ls = (cur if cur == 0 or txt[cur - 1] == "\n" else -1) if (nl := txt.rfind("\n", cur, s)) == -1 else nl + 1
        if ls != -1 and (pm := txt[ls:s].strip(" \t")) in ("*", "**", "_", "__") and txt[e:(le := n if (nr := txt.find("\n", e)) == -1 else nr)].strip(" \t") == pm:
            s, e = ls, le
        if s > cur:
            out.append(txt[cur:s])
        tl = ("".join(out[-2:]))[-2:]
        pc, ppc, nc = (tl[-1] if tl else ""), (tl[-2] if len(tl) >= 2 else ""), (txt[e] if e < n else "")
        rp = VACATED_SENTINEL if (pc in ("", "\n") and nc in ("", "\n")) else "" if (pc in ("", "\n") or nc in ("", "\n") or nc in ".,;:!?)]}" or pc in "([{") else " " if (lw and rw) else "" if ((not rw and nc and _is_close_delim(txt, e)) or (not lw and pc and _is_open_delim(pc, ppc))) else (" " if (lw or rw or mw) else "")
        if rp:
            out.append(rp)
        cur = e
    if cur < n:
        out.append(txt[cur:])
    return "".join(out)

def clean_view_text(raw_text: str) -> str:
    t = _nl(raw_text)
    if "<!--" in t and "-->" in t:
        t = _strip_span(t, HTML_COMMENT_PAT, et="-->")
    if "]" in t:
        t = _strip_span(t, FROM_TAG_PAT, fl=RI)
    cln = []
    for rln in t.split("\n"):
        if rln != VACATED_SENTINEL:
            if not rln.strip():
                cln.append("")
            elif (ln := (_strip_span(rln, FROM_TAG_PAT, fl=RI) if "]" in rln else rln).rstrip(" \t")).strip() not in (VACATED_SENTINEL, "", "*", "**", "_", "__"):
                cln.append(ln)
    kept, iv = [], False
    for _, ln, inf in _inf("\n".join(cln)):
        st = ln.strip()
        if not inf and VERIFY_HEADING_RE.match(st):
            iv = True
        elif iv:
            if not inf and re.match(r"^#{1,2}\s+\S", st):
                iv = False
                kept.append(ln)
        else:
            kept.append(ln)
    res = re.sub(r"\n{3,}", "\n\n", "\n".join(kept)).strip("\n")
    return (res + "\n") if res else ""

def cmd_clean_view(args: argparse.Namespace) -> int:
    ip = Path(args.input_file)
    if not ip.is_file():
        sys.stderr.write(f"Error: Input missing: {ip}\n")
        return 1
    cl = clean_view_text(read_utf8(ip))
    if args.output:
        op = Path(args.output)
        op.parent.mkdir(parents=True, exist_ok=True)
        _w8(op, cl)
    else:
        sys.stdout.write(cl)
    return 0

def _load_guide(root: Path) -> dict[str, str]:
    gp = root / "stages" / "plain-language-guide.md"
    if not gp.is_file():
        return {}
    try:
        txt = read_utf8(gp)
    except (OSError, UnicodeDecodeError):
        return {}
    mp = {}
    for ln in txt.splitlines():
        if (s := ln.strip()).startswith("|") and len(cs := _split_row(s)) >= 2 and not all(re.fullmatch(r"[-: ]*", c) for c in cs):
            tk = _ws1(re.sub(r"[`*_\"']", "", cs[0]).strip().lower())
            if tk and len(cs[1].strip()) >= 15 and tk not in ("term", "jargon", "internal term"):
                mp[tk] = cs[1].strip()
    return mp

def collect_jargon_targets(raw_paths: list[str]):
    tgts, seen, errs = [], set(), []
    def _add(p: Path) -> None:
        if p.is_file() and (rp := p.resolve()) not in seen:
            seen.add(rp)
            tgts.append(p)
    def _walk(b: Path, tc: bool) -> None:
        for rt, ds, fs in os.walk(b, topdown=True):
            top = tc and os.path.relpath(rt, b) == "."
            ds[:] = sorted(d for d in ds if d != "__pycache__" and (not (d.startswith(".") and d != ".claude") if top else not d.startswith(".")))
            for fn in sorted(fs):
                if fn.lower().endswith((".md", ".txt")):
                    _add(Path(rt) / fn)
    for raw in raw_paths:
        p = Path(raw)
        if not p.exists():
            errs.append(f"Path not found: {raw}")
        elif p.is_file():
            _add(p)
        elif p.is_dir() and (p / "STATE.md").is_file() and any((p / m).exists() for m in ("request.md", "artifacts", "critiques", "revisions", "deliverables")):
            for n in ("PROPOSALS.md", "SUMMARY.md", "DECISIONS.md", "OPEN_QUESTIONS.md", "README.md"):
                _add(p / n)
            if (p / "deliverables").is_dir():
                _walk(p / "deliverables", False)
        elif p.is_dir():
            _walk(p, True)
    return tgts, errs

def scan_file_for_jargon(fp: Path, disp: str, gmap: dict[str, str] | None = None):
    gd, txt, cands = gmap or {}, _nl(read_utf8(fp)), []
    lo = txt.lower()
    for ri, (als, pat, sug) in enumerate(JARGON_RULES):
        tk = next((t for a in als for t in re.findall(r"[a-z]+", a) if all(t in x for x in als)), "")
        if tk and tk not in lo:
            continue
        rc: dict[str, tuple[str, str]] = {}
        for m in pat.finditer(txt):
            if (it := rc.get(rw := m.group(0))) is None:
                ds = _ws1(rw).strip()
                nt = re.sub(r"[\s>_-]+", " ", re.sub(rf"{_QF}+", "", ds).strip().lower())
                gh = gd.get(nt) or next((gd[a] for a in als if a in gd), None)
                it = rc[rw] = (ds, f"{sug} (Guide: {gh})" if gh else sug)
            cands.append((m.start(), m.end(), ri, it[0], it[1]))
    cands.sort(key=lambda x: (-(x[1] - x[0]), x[0], x[2]))
    nls, sts, eds, acc = [m.start() for m in re.finditer("\n", txt)], [], [], []
    for s, e, _, tm, sg in cands:
        ix = bisect.bisect_left(sts, s)
        if not ((ix > 0 and eds[ix - 1] > s) or (ix < len(sts) and sts[ix] < e)):
            sts.insert(ix, s)
            eds.insert(ix, e)
            acc.append((s, {"file": disp, "line": 1 + bisect.bisect_left(nls, s), "term": tm, "suggestion": sg}))
    return [x[1] for x in sorted(acc, key=lambda x: x[0])]

def cmd_check_jargon(args: argparse.Namespace) -> int:
    tgts, perrs = collect_jargon_targets(args.paths)
    gm, vs, cwd = _load_guide(DEFAULT_REPO_ROOT), [], Path.cwd().resolve()
    for t in tgts:
        dp = str(t.resolve().relative_to(cwd)) if _in_root(cwd, t) else str(t)
        try:
            vs.extend(scan_file_for_jargon(t, dp, gm))
        except (OSError, UnicodeDecodeError) as exc:
            perrs.append(f"Error reading {dp}: {exc}")
    ok = not vs and not perrs
    if args.json:
        out: dict[str, Any] = {"ok": ok, "violations": vs}
        if perrs:
            out["errors"] = perrs
        print(json.dumps(out, indent=2))
    else:
        for e in perrs:
            sys.stderr.write(f"ERROR: {e}\n")
        for v in vs:
            print(f'{v["file"]}:{v["line"]}: "{v["term"]}" -> {v["suggestion"]}')
        if ok:
            print(f"OK: 0 violations ({len(tgts)} files).")
    return 0 if ok else 1

LENS_PATTERNS = tuple((n, RX(rx, RI)) for n, rx in (
    ("Goal Check", r"\b(?:goal[\s_-]*check(?:er)?|raw[\s_-]*goal|excuse[- ]blind)\b"),
    ("Cold Reader", r"\b(?:cold|first[- ]time)[\s_-]*(?:first[- ]time[\s_-]*)?reader\b"),
    ("Craft / Counterfactual", r"\b(?:craft\s*(?:&|/|and|-)\s*counterfactual|craft[\s_-]*stress[- ]test|counterfactual|craft[\s_-]*lens)\b"),
    ("Plain-Language / Why-Not", r"\b(?:plain[- ]language|contrastive[- ]why|why[- ]not|comparative[- ]why)\b"),
))
PROPOSAL_HEADER_RE = RX(r"^Proposal\s+(\d+)\b(?:\s*[:\u2014\u2013-]\s*(.*))?$", RI)
DECISION_HEADER_RE = RX(r"^Decision\s+(\d+)\b(?:\s*[:\u2014\u2013-]\s*(.*))?$", RI)

def _extract_tables(sec: str):
    tbls, cur = [], []
    for _, ln, inf in _inf(_blank_comments(sec)):
        s = ln.strip()
        if not inf and s.startswith("|") and s.count("|") >= 3:
            cur.append(_split_row(s))
        else:
            if len(cur) >= 2:
                tbls.append(cur)
            cur = []
    if len(cur) >= 2:
        tbls.append(cur)
    return tbls

def _sole_prop(c: str, np: int) -> int:
    ps = {int(x) for x in re.findall(r"\bproposal\s+(\d+)\b", c, RI)}
    p = next(iter(ps)) if (len(ps) == 1 and not re.search(r"\bhybrid\b", c, RI) and not _ph(c)) else 0
    return p if 1 <= p <= np else 0

def _valid_cmp_table(sec: str, np: int) -> bool:
    if np < 2:
        return False
    meta = {"notes", "note", "coordinates", "design-space coordinates", "axes", "axis coordinates", "baseline", "default"}
    _cn = lambda s: _ws1(re.sub(r"[`*_~]+", "", s).lower()).strip()
    for t in _extract_tables(sec):
        if len(t) < 3 or len(t[0]) < 3 or len(t[1]) != len(t[0]) or _ph(t[0][0]) or not all(re.fullmatch(r":?-+:?", c.strip()) for c in t[1]):
            continue
        hdr, rows = t[0], t[2:]
        if any(re.search(r"\bproposal\s+\d+\b", c, RI) for c in hdr[1:]):
            pc = {}
            for ci in range(1, len(hdr)):
                if pn := _sole_prop(hdr[ci], np):
                    if pn in pc:
                        pc = {}
                        break
                    pc[pn] = ci
            if len(pc) == np:
                rc, mci = [pc[i] for i in range(1, np + 1)], max(pc.values())
                if len({_cn(r[0]) for r in rows if len(r) > mci and not _ph(r[0]) and not any(_ph(r[c]) for c in rc)}) >= 4:
                    return True
        else:
            cc = [ci for ci in range(1, len(hdr)) if not _ph(hdr[ci]) and _cn(hdr[ci]) not in meta]
            if len(cc) >= 4 and len({_cn(hdr[c]) for c in cc}) >= 4:
                mci, pr = max(cc), {}
                for ri, r in enumerate(rows):
                    if r and (pn := _sole_prop(r[0], np)):
                        if pn in pr or len(r) <= mci or any(_ph(r[c]) for c in cc):
                            pr = {}
                            break
                        pr[pn] = ri
                if len(pr) == np:
                    return True
    return False

def _extract_subblocks(body: str):
    cl = _blank_comments(body)
    blks = _sms(cl, 3) + _sms(cl, 4)
    lns, i = [ln for _, ln, inf in _inf(cl) if not inf], 0
    while i < len(lns):
        if m := re.match(r"^\s*(?:[-*+]\s*)?(?:\*\*([^*]+?):?\*\*|__([^_]+?):?__)\s*:?\s*(.*)$", lns[i]):
            lb, iv = (m.group(1) or m.group(2) or "").strip(), m.group(3).strip()
            vs, j = ([iv] if iv else []), i + 1
            while j < len(lns) and not re.match(r"^\s*(?:[-*+]\s*)?(?:\*\*[^*]+?\*\*|__[^_]+?__)|^\s*#{1,6}\s+", lns[j]):
                if not lns[j].strip():
                    if vs:
                        break
                else:
                    vs.append(lns[j].strip())
                j += 1
            blks.append((lb, " ".join(vs).strip()))
            i = j
        else:
            i += 1
    return blks

def _norm_coords(raw: str) -> str:
    cr = _blank_comments(raw).strip()
    if not cr or _ph(cr) or not (sgs := [s.strip() for s in re.split(r"[;|,]+", cr) if s.strip()]):
        return ""
    pts, sk = [], set()
    for sg in sgs:
        cs = _ws1(re.sub(r"[`*_]+", "", sg)).strip()
        if not cs or _ph(cs):
            return ""
        if re.search(r"[:=]", sg):
            kv = re.split(r"[:=]", cs, maxsplit=1)
            k, v = kv[0].strip().lower(), (kv[1].strip().lower() if len(kv) == 2 else "")
            if not k or not v or k in sk or _ph(k) or _ph(v):
                return ""
            sk.add(k)
            pts.append(f"{k}={v}")
        else:
            pts.append(cs.lower())
    return "; ".join(sorted(pts) if len(pts) > 1 else pts)

def _has_hybrid(ptxt: str) -> bool:
    nfl = [(ln, inf) for _, ln, inf in _inf(_blank_comments(ptxt, drop_fences=True))]
    for idx, (ln, inf) in enumerate(nfl):
        if inf:
            continue
        if (mh := re.match(r"^[ \t]{0,3}(#{2,4})[ \t]+(.+)$", ln)) and re.search(r"\bHybrid\b", mh.group(2), RI) and not PROPOSAL_HEADER_RE.match(mh.group(2).strip()):
            stp, bl = RX(rf"^[ \t]{{0,3}}#{{1,{len(mh.group(1))}}}[ \t]+"), []
            for nx, nf in nfl[idx + 1:]:
                if not nf and stp.match(nx):
                    break
                bl.append(nx)
            if not _sec_empty("\n".join(bl), 8):
                return True
        if mb := re.match(r"^[ \t]*(?:[-*+][ \t]*)?(?:\*\*|__)Hybrid(?:\s+(?:Option|Proposal|Path|Synthesis))?:?(?:\*\*|__)[ \t]*:?[ \t]*(.*)$", ln, RI):
            pts = [mb.group(1).strip()] if mb.group(1).strip() else []
            for nx, nf in nfl[idx + 1:]:
                if not nf and (not nx.strip() or re.match(r"^[ \t]*(?:#{1,6}[ \t]+|[-*+][ \t]*(?:\*\*|__))", nx)):
                    break
                if nx.strip():
                    pts.append(nx.strip())
            if not _sec_empty(" ".join(pts), 8):
                return True
    return False

_REJ_V = r"(?:falls?\s+short|weakens?|loses?|sacrifices?|crowds?\s+out|delays?|dilutes?|blunts?|lacks?|misses?|trades?\s+away|flattens?|buries|undercuts?|splits?|stalls?|sidelines?|shifts?\s+(?:attention|focus)\s+(?:onto|away)|keeps?\s+[^.!?;]{1,45}?\b(?:cool|cooler|flat|distant|slow|passive|procedural))"
_REJ_A = r"rejected|ruled\s+out|passed\s+over|turned\s+down"
_REJ_S = rf"(?:(?:was|is|were|would\s+be)\s+)?(?:not\s+(?:chosen|selected|recommended|picked)|{_REJ_A})"
_DID_N = r"(?:did\s+not|didn['\u2019]t)\s+(?:choose|select|pick|recommend)"
_REJ_PRED_RE = RX(rf"\b(?:why\s+not|{_DID_N}|{_REJ_S}|{_REJ_V})\b", RI)
_INST_H = r"\bwhen\s+(?:to|you\s+should|a\s+writer\s+should|a\s+human\s+should)\s+(?:pick|choose|prefer|select|use|opt\s+for)\b|\b(?:pick|choose|prefer|select)\s+an?\s+alternative\b|\balternative\s+fit\b|\binstead\s+if\b"
_INSTEAD_HDR_RE = RX(rf"(?:{_INST_H})", RI)
_INSTEAD_CL_RE = RX(rf"(?:{_INST_H}|\b(?:pick|choose|prefer|select|use|opt\s+for|go\s+with)\s+proposal\s+\d+(?:\s+instead)?(?:\s+(?:if|when|for|whenever|where))?\b|\bbetter\s+(?:fit|choice|option|path)\s+(?:if|when|for)\b|\bif\s+you\s+(?:prefer|want|prioritize|value|need)\b|\bif\s+your\s+(?:priority|goal|aim|preference)\b)", RI)
_NEG_ACT_RE = RX(r"\b(?:(?:did|do|would|should)(?:\s+not|n['\u2019]t)|never|not)\s+(?:pick|choose|prefer|select|use|opt\s+for|go\s+with)\s+(?:pure\s+)?proposal\s+\d+\b", RI)
_is_instead = lambda s: bool(_INSTEAD_CL_RE.search(_NEG_ACT_RE.sub(" ", _EM_TRIM_RE.sub("", s))))
_REC_LEAD_RE = RX(r"(?:\brecommended\s+(?:path|choice|proposal|option|direction|approach)\b|\bprimary\s+(?:recommendation|choice|path)\b|\bwe\s+recommend\b|\bour\s+recommendation\b|\bproposal\s+\d+\b[^.!?\n]{0,40}\b(?:wins|is\s+recommended|gives\s+the\s+strongest|is\s+the\s+strongest|best\s+serves)\b)", RI)
_WHYNOT_HDR_RE = RX(r"\b(?:why\s+not|not\s+chosen|not\s+selected|not\s+recommended|alternatives?\s+rejected|rejected\s+alternatives?|why\s+the\s+other\s+proposals?|why\s+proposal\s+\d+\s+was\s+(?:not|rejected))\b", RI)
_OV = r"over|instead\s+of|rather\s+than"
_T_OBJ = r"(?:pure\s+)?(?:proposal\s+\d+|it|this\s+(?:option|path|proposal)|them|both)"
_T_PRI = r"(?:as|for)\s+(?:(?:the|our|my|a)\s+)?primary(?:\s+(?:recommendation|choice|path|option|proposals?|slot|spot|role))?"
_T_TGT = r"(?:(?:pure\s+)?proposal\s+\d+|(?:the\s+)?hybrid(?:\s+(?:option|path|proposal))?)"
_T_SUF = rf"(?:\s+{_T_PRI}|\s+(?:{_OV}|in\s+favor\s+of|for)\s+{_T_TGT})*[.\s!]*$"
_TAUT_REJ_RE = RX(rf"^\s*(?:(?:(?:pure\s+)?proposal\s+\d+\s+)?(?:it\s+|this\s+(?:option|path|proposal)\s+|they\s+|both\s+)?{_REJ_S}|(?:we|i)\s+(?:{_DID_N}|{_REJ_A})\s+{_T_OBJ}|(?:(?:we|i)\s+(?:chose|picked|selected|preferred|recommended|went\s+with)\s+{_T_TGT}|{_T_TGT}\s+(?:was|is)\s+(?:chosen|picked|selected|preferred|recommended))\s+(?:(?:{_OV})\s+{_T_OBJ}|{_T_PRI})){_T_SUF}", RI)
_PLIST_PAT = r"proposals?\s+\d+(?:'s)?(?:\s*(?:,|and|or|&)\s*(?:proposals?\s+)?\d+(?:'s)?)*"
_FOIL1_RE = RX(rf"\b(?:unlike|compared\s+(?:to|with)|in\s+contrast\s+to|as\s+opposed\s+to|combining)\s+{_PLIST_PAT}\b", RI)
_FOIL2_L, _FOIL2_R = RX(r"\b(?:recommend|choose|pick|prefer|select|favor|wins?)\b", RI), RX(rf"\b(?:{_OV}|against)\s+{_PLIST_PAT}", RI)
_GRP_L = RX(rf"\b(?:we\s+(?:{_REJ_A}|{_DID_N})|proposals?\s+\d+(?:\s*(?:,|and|&)\s*(?:proposals?\s+)?\d+){{1,16}}\s+{_REJ_S})", RI)
_GRP_R, _REJ_R1, _REJ_R2 = RX(r"(?:\b(?:because|since|as)\b|:)\s*", RI), RX(r"\b(?:because|since|as|for|by|due\s+to)\b\s+\w+", RI), RX(r"(?:\?\s*\w+|\b(?:because|since|as|for|by|:)\s*\w+)", RI)

def _strip_foil(s: str) -> str:
    if not _FOIL2_R.search(s := _FOIL1_RE.sub(" ", s)):
        return s
    out = []
    for seg in re.split(r"([.!?;])", s):
        i = 0
        while (ml := _FOIL2_L.search(seg, i)) and (mr := _FOIL2_R.search(seg, ml.end())):
            out.append(seg[i:ml.start()] + " ")
            i = mr.end()
        out.append(seg[i:])
    return "".join(out)

def _pnums(text: str, valid: list[int]) -> list[int]:
    return list(dict.fromkeys(int(x) for x in re.findall(r"\bProposal\s+(\d+)\b", text, RI) if int(x) in valid))

def _clauses(text: str) -> list[str]:
    return [c.strip() for c in re.split(r"(?<=[.!?]) |; |,? (?=(?:whereas|while|though|although)\b)|, (?=(?:but|yet|however)\b)|(?<=,) and (?=(?:pure )?proposal \d+\b)| [\u2014\u2013] ", _ws1(text), flags=RI) if c.strip()]

def _rej_prop(clause: str, pn: int, in_wn: bool) -> bool:
    cl = _strip_foil(clause).strip()
    if not re.search(rf"\bProposal\s+{pn}\b", cl, RI) or _TAUT_REJ_RE.match(cl) or _wcount(cl) < 4:
        return False
    if in_wn and not _REC_LEAD_RE.search(cl):
        return True
    mod = r"(?:\s*\([^)]{1,60}\))?(?:,\s*(?![^,]*\bproposal\s+\d+\b)[^,]{1,40},\s*|\s+(?:alone|on\s+its\s+own|by\s+itself|by\s+contrast|however|ultimately|as\s+(?:the\s+)?primary(?:\s+\w+)?))?"
    if re.search(rf"\bProposal\s+{pn}\b{mod}\s+{_REJ_V}\b", cl, RI):
        return True
    p1 = RX(rf"\bProposal\s+{pn}\b{mod}\s+(?:{_REJ_S}|falls?\s+short)\b", RI)
    p2 = RX(rf"\b(?:why\s+not|we\s+(?:{_REJ_A}|{_DID_N}))\s+(?:pure\s+)?Proposal\s+{pn}\b(?!\s*(?:,|and|&|\bor\b)\s*(?:Proposal\s+)?\d+)", RI)
    return any(((m1 := p1.search(sg)) and _REJ_R1.search(sg, m1.end())) or ((m2 := p2.search(sg)) and _REJ_R2.search(sg, m2.end())) for sg in re.split(r"[.!?;]", cl))

def _valid_rec(rec_sec: str, pnums: list[int]) -> list[str]:
    crec = _blank_comments(rec_sec, drop_fences=True)
    errs = [f"Recommendation must address Proposal {n}." for n in pnums if not re.search(rf"\bProposal\s+{n}\b", crec, RI)]
    if not _REJ_PRED_RE.search(crec):
        errs.append("Recommendation missing 'Why Not' rejection rationale.")
    if not _is_instead(crec):
        errs.append("Recommendation missing when to pick an alternative.")
    if errs or len(pnums) < 2:
        return errs
    items = []
    for _, rln, in_f in _inf(crec):
        if in_f:
            continue
        s = rln.strip()
        if not s:
            items.append(("b", 0, ""))
        elif re.match(r"^#{2,6}[ \t]+", s):
            items.append(("h", 0, re.sub(r"^#{2,6}[ \t]+", "", s).strip()))
        elif mb := re.match(r"^([ \t]*)(?:[-*+]|\d+[.)])[ \t]+(.*)$", rln):
            items.append(("l", len(mb.group(1).expandtabs(4)), mb.group(2).strip()))
        elif items and items[-1][0] in ("l", "p"):
            items[-1] = (items[-1][0], items[-1][1], f"{items[-1][2]} {s}")
        else:
            items.append(("p", 0, s))

    pri, hyb, rec_ok = None, False, False
    for pl in (True, False):
        if pri is not None or hyb:
            break
        for idx, (k, _, t) in enumerate(items):
            if k == "b" or (not pl and (k == "h" or _WHYNOT_HDR_RE.search(t) or _is_instead(t))):
                continue
            prb = f"{t}: {next((nt for nk, _, nt in items[idx + 1:] if nk not in ('b', 'h')), '')}" if (pl and k == "h" and _REC_LEAD_RE.search(t)) else t
            pc = _EM_TRIM_RE.sub("", prb)
            if not pl or _REC_LEAD_RE.search(pc):
                mh, mp = re.search(r"\bhybrid\b", pc, RI), re.search(r"\bProposal\s+(\d+)\b", pc, RI)
                wc = _wcount(re.sub(r"^(?:\*\*[^*]+\*\*|__[^_]+__)[ \t]*:?[ \t]*", "", prb).strip())
                if mh and (not mp or mh.start() < mp.start()):
                    hyb, rec_ok = True, wc >= 4
                    break
                if mp and int(mp.group(1)) in pnums:
                    pri, rec_ok = int(mp.group(1)), wc >= 4
                    break
    if pri is None and not hyb:
        return errs + ["Recommendation missing primary choice."]
    if not rec_ok:
        errs.append("Recommendation missing why primary wins.")

    cov, inst_ok, zone, zi, pend = set(), False, "n", -1, None
    def _ri(txt: str) -> None:
        nonlocal inst_ok
        if not _ph(txt) and _wcount(txt) >= 4 and (hyb or pri is None or not (ips := _pnums(txt, pnums)) or any(p != pri for p in ips)):
            inst_ok = True

    for k, ind, t in items:
        if k == "b":
            continue
        if k == "h":
            pend = None
            if _INSTEAD_HDR_RE.search(t):
                zone, zi = "i", -1
            elif _WHYNOT_HDR_RE.search(t):
                hps = _pnums(t, pnums)
                zone, zi, pend = "w", -1, (hps[0] if len(hps) == 1 else None)
            else:
                zone, zi = "n", -1
            continue
        tc = _EM_TRIM_RE.sub("", t)
        if pend is not None and _wcount(tc) >= 4 and not _is_instead(tc) and not _ph(t) and not _TAUT_REJ_RE.match(tc):
            if hyb or pend != pri:
                cov.add(pend)
            pend = None
        if zi >= 0 and (k == "p" or (k == "l" and ind <= zi)):
            zone, zi = "n", -1
        ml = re.match(r"^(?:\*\*([^*]+?):?\*\*|__([^_]+?):?__)[ \t]*:?[ \t]*(.*)$", t) if k == "l" else None
        lbl, val = ((ml.group(1) or ml.group(2) or "").strip(), ml.group(3).strip()) if ml else ("", t)
        lps = _pnums(lbl, pnums)
        if k == "l" and lbl and not lps:
            if _is_instead(lbl):
                zone, zi = "i", ind
                if val:
                    _ri(val)
                continue
            if _WHYNOT_HDR_RE.search(lbl):
                zone, zi = "w", ind
                if not val:
                    continue
                t, lbl = val, ""
            elif _REC_LEAD_RE.search(lbl):
                zone, zi, t = "r", ind, val
        if zone == "i" or (lbl and _is_instead(lbl) and not _WHYNOT_HDR_RE.search(lbl)):
            _ri(t)
            continue
        irb = (zone == "r") or bool(lbl and _REC_LEAD_RE.search(lbl))
        if len(lps) == 1 and not irb and (zone == "w" or _WHYNOT_HDR_RE.search(lbl) or _REJ_PRED_RE.search(lbl)):
            for vcl in _clauses(_EM_TRIM_RE.sub("", val)):
                if _is_instead(vcl) and not _WHYNOT_HDR_RE.search(vcl):
                    _ri(f"Proposal {lps[0]} {vcl}")
                elif _wcount(vcl) >= 4 and not _ph(vcl) and not _TAUT_REJ_RE.match(vcl) and (hyb or lps[0] != pri):
                    cov.add(lps[0])
            continue
        st = _ws1(_EM_TRIM_RE.sub("", val if (lbl and (irb or len(lps) > 1)) else t))
        ewn = (zone == "w" or (len(lps) > 1 and (_WHYNOT_HDR_RE.search(lbl) or _REJ_PRED_RE.search(lbl)))) and not irb
        qp = None
        for ss in (x.strip() for x in re.split(r"(?<=[.!?]) ", st) if x.strip()):
            if mq := re.match(r"^Why\s+not\s+Proposal\s+(\d+)\s*\?\s*(.*)$", ss, RI):
                qpn, qr = int(mq.group(1)), mq.group(2).strip()
                if qr and _wcount(qr) >= 3 and not _TAUT_REJ_RE.match(qr) and qpn in pnums and (hyb or qpn != pri):
                    cov.add(qpn)
                    qp = None
                else:
                    qp = qpn if (not qr and qpn in pnums) else None
                continue
            if qp is not None:
                if not _is_instead(ss) and _wcount(ss) >= 3 and not _TAUT_REJ_RE.match(ss) and (hyb or qp != pri):
                    cov.add(qp)
                qp = None
            gi = 0
            while mg := _GRP_L.search(ss, gi):
                se = ss.find(";", mg.end())
                if mr := _GRP_R.search(ss, mg.end(), se if se != -1 else len(ss)):
                    for scl in re.split(r"; |,? \b(?:while|whereas|and) (?=(?:pure )?proposal \d+\b)", ss[mr.end():], flags=RI):
                        _ri(scl) if _is_instead(scl) else cov.update(pn for pn in _pnums(scl, pnums) if (hyb or pn != pri) and _rej_prop(scl, pn, True))
                    break
                if se == -1:
                    break
                gi = se + 1
            for cl in _clauses(ss):
                _ri(cl) if (_is_instead(cl) and not _WHYNOT_HDR_RE.search(cl)) else cov.update(pn for pn in _pnums(cl, pnums) if (hyb or pn != pri) and _rej_prop(cl, pn, ewn))
    if not inst_ok:
        errs.append("Recommendation missing concrete alternative fit.")
    errs.extend(f"Recommendation missing Why Not for Proposal {pn}." for pn in (list(pnums) if hyb else [n for n in pnums if n != pri]) if pn not in cov)
    return errs

def _jaccard_body(body: str) -> str:
    out = []
    for _, ln, in_f in _inf(_blank_comments(body)):
        if in_f and re.match(r"^[ \t]*(`{3,}|~{3,})", _strip_bq(ln)[2]):
            continue
        s = ln.strip()
        if not s or re.match(r"^#{1,6}\s+", s) or re.match(r"^(?:[-*+]\s*)?[*_]{0,2}(?:design[- ]space\s+)?(?:axis\s+|axes\s+|structural\s+)?(?:coordinates?|axes):?[*_]{0,2}\s*:", s, RI):
            continue
        if s := re.sub(r"^(?:[-*+]\s*)?(?:\*\*[^*]{1,80}\*\*|__[^_]{1,80}__)\s*:?\s*", "", s):
            out.append(s)
    return "\n".join(out)

def _has_lens(text: str, l_re: re.Pattern[str]) -> bool:
    lns, tm, skip, ntm = _blank_comments(text, drop_fences=True).splitlines(), 0, -1, 0
    for idx, ln in enumerate(lns):
        sl = ln.strip()
        if idx == skip:
            tm = ntm
            continue
        if "|" in sl and idx + 1 < len(lns) and _TBL_SEP_RE.match(lns[idx + 1].strip()) and len(cs := _split_row(sl)) == len(_split_row(lns[idx + 1].strip())):
            tm, skip, ntm = 0, idx + 1, 1 if any(rx.search(sl) for _, rx in LENS_PATTERNS) else 2
            if cis := [ci for ci, cell in enumerate(cs) if l_re.search(cell)]:
                for nxt in lns[idx + 2:]:
                    if "|" not in (ns := nxt.strip()):
                        break
                    r = _split_row(ns)
                    if any(ci < len(r) and not _sec_empty(r[ci], 2) for ci in cis):
                        return True
            continue
        if tm and "|" not in sl:
            tm = 0
        if not (m := l_re.search(ln)):
            continue
        if tm:
            if tm == 2 and sum(1 for _, rx in LENS_PATTERNS if rx.search(sl)) < 2:
                cs = _split_row(sl)
                if any(l_re.search(cell) and any(not _sec_empty(c, 2) for c in cs[ci + 1:]) for ci, cell in enumerate(cs)):
                    return True
            continue
        if "|" in sl and (sl.count("|") >= 2 or (not re.match(r"^[ \t]*(?:#{1,6}[ \t]+|(?:[-*+]|\d+[.)])[ \t]+)", ln) and ":" not in ln)):
            continue
        if mh := re.match(r"^[ \t]{0,3}(#{1,6})[ \t]+", ln):
            sh, ch = RX(rf"^[ \t]{{0,3}}#{{1,{len(mh.group(1))}}}[ \t]+"), []
            for nxt in lns[idx + 1:]:
                if sh.match(nxt):
                    break
                ch.append(nxt)
            if not _sec_empty("\n".join(ch), 2):
                return True
            continue
        af = ln[m.end():]
        tl = af.split(":", 1)[1] if ":" in af else (md.group(1) if (md := re.search(r"(?:[\u2014\u2013]|--|[ \t]-[ \t])[ \t]*(.*)$", af)) else "")
        if (tc := re.sub(r"^[\s*_`]+", "", tl).strip()) and not _sec_empty(tc, 2):
            return True
        bi, ib, cb = len(re.match(r"^[ \t]*", ln).group(0).expandtabs(4)), bool(re.match(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t]+", ln)), []
        for nxt in lns[idx + 1:idx + 30]:
            if not (ns := nxt.strip()):
                if cb:
                    break
                continue
            if re.match(r"^[ \t]{0,3}#{1,6}[ \t]+", nxt) or (ib and len(re.match(r"^[ \t]*", nxt).group(0).expandtabs(4)) <= bi) or (not ib and (re.match(r"^[ \t]*(?:[-*+][ \t]+)?(?:\*\*[^*]+\*\*|__[^_]+__|[A-Za-z][^:\n]{1,60}:[ \t]*$)", nxt) or any(rx.search(nxt) for _, rx in LENS_PATTERNS))):
                break
            cb.append(ns)
        if cb and not _sec_empty("\n".join(cb), 2):
            return True
    return False

_PROP_PARTS = (("Core Idea", r"core\s+idea|central\s+(?:idea|move)"), ("Step-by-Step", r"step[- ]by[- ]step|connecting\s+the\s+pieces|how\s+the\s+pieces\s+connect"), ("Concrete Sample", r"concrete\s+sample|demonstration|scene\s+or\s+outline|sample\s+excerpt"), ("Why This Works", r"why\s+this\s+(?:choice|proposal|option|path)\s+works|why\s+it\s+works"))
_DEC_PARTS = (("Chosen Path", r"chosen\s+(?:path|option|choice|direction)|^choice$"), ("Reader Effect", r"reader\s+effect|how\s+it\s+works\s+on\s+the\s+page"), ("Alternatives Rejected", r"alternatives?\s+rejected|rejected\s+alternatives?|why\s+not"), ("Trade-Off Accepted", r"trade-?offs?\s+accepted|accepted\s+trade-?offs?|^trade-?offs?$"))

def _has_sub(blocks, rx: str) -> bool:
    return any(re.search(rx, l, RI) and not _sec_empty(v, 2) for l, v in blocks)

_VAL_CHECKS = ("status_cold_resume", "iteration_rounds_and_lenses", "request_and_notes", "proposals_structure", "proposals_distinctness", "decisions_contrastive", "mode_specific", "jargon_clean")

def evaluate_deliverable(p_dir: Path, slug: str) -> dict[str, Any]:
    errors = []
    checks = {k: False for k in _VAL_CHECKS}
    si = evaluate_status(p_dir, slug)
    se = list(si["errors"]) + ([f"STATE.md unresolved stale artifacts: {', '.join(sorted(si['stale_set']))}."] if si["stale_set"] else [])
    checks["status_cold_resume"] = not se
    errors.extend(se)
    if not p_dir.is_dir():
        return {"ok": False, "checks": checks, "errors": errors}

    np = p_dir / "NOTES.md"
    nt = (_try_read(np, errors, "NOTES.md") or "") if np.is_file() else ""
    ns = _sms(nt, 2) if nt else []

    rr = [f"Requires round >= 2 (got {si['round']})."] if si["round"] < 2 else []
    led = _find_sec(ns, "iteration", "critique", "ledger") or ""
    cfs = [(p.name, ct) for p in (sorted((p_dir / "critiques").rglob("*")) if (p_dir / "critiques").is_dir() else []) if p.is_file() and p.suffix.lower() in (".md", ".txt") and (ct := _try_read(p, rr, f"critiques/{p.name}")) is not None]
    if led and _ph(led):
        rr.append("NOTES.md ledger has placeholders.")
    rr.extend(f"critiques/{cn} has placeholders." for cn, ct in cfs if _sec_empty(ct, 2))
    lr = [int(m.group(1)) for t, b in _sms(led, 3) if (m := re.search(r"\bround\s+(\d+)\b", t, RI)) and int(m.group(1)) >= 1 and not _sec_empty(b, 3)]
    if len(lr) != len(set(lr)):
        rr.append("Duplicate '### Round N' headings.")
    fr = {int(mr.group(1)) for cn, ct in cfs if not _sec_empty(ct, 3) for mr in re.finditer(r"(?<![A-Za-z0-9])round[-_ ]?(\d+)(?![0-9])", cn, RI) if int(mr.group(1)) >= 1}
    fr |= {int(m.group(1)) for _, ct in cfs if not _sec_empty(ct, 3) for t, b in _sms(ct, 3) if (m := re.search(r"\bround\s+(\d+)\b", t, RI)) and int(m.group(1)) >= 1 and not _sec_empty(b, 3)}
    if not {1, 2}.issubset(set(lr) | fr):
        rr.append("Requires >= 2 distinct rounds (Round 1, Round 2).")
    cc = "\n\n".join(([led] if not _sec_empty(led, 2) else []) + [f"### {n}\n{t}" for n, t in cfs if not _sec_empty(t, 2)]).strip()
    rr.extend(f"Missing lens '{ln}'." for ln, lrx in LENS_PATTERNS if not _has_lens(cc, lrx))
    checks["iteration_rounds_and_lenses"] = not rr
    errors.extend(rr)

    rn, rp = [], p_dir / "request.md"
    rt = _try_read(rp, rn, "request.md") if rp.is_file() else None
    if not rp.is_file() or not (rt or "").strip() or (rt is not None and _sec_empty(rt, 1)):
        rn.append("request.md empty or placeholder.")
    for sl, ks in (("Pinned Constraints", ("pinned", "hard constraint", "constraints")), ("Working Assumptions", ("assumption",)), ("Design-Space Axes", ("design-space", "design space", "axes"))):
        if _sec_empty(_find_sec(ns, *ks), 2):
            rn.append(f"NOTES.md missing {sl}.")
    sp = p_dir / "SUMMARY.md"
    stxt = (_try_read(sp, rn, "SUMMARY.md") or "") if sp.is_file() else ""
    if not sp.is_file() or _sec_empty(stxt, 3):
        rn.append("SUMMARY.md missing or placeholder.")
    checks["request_and_notes"] = not rn
    errors.extend(rn)

    pe, de, tbp, ptxt, pp = [], [], [], "", p_dir / "PROPOSALS.md"
    if not pp.is_file():
        pe.append("Missing PROPOSALS.md.")
        de.append("Missing PROPOSALS.md.")
    else:
        pr = _try_read(pp, pe, "PROPOSALS.md")
        ptxt = pr or ""
        if pr is not None and _ph(ptxt):
            pe.append("PROPOSALS.md has placeholders.")
        ov = cmp_s = rec = kn = None
        props = []
        for t, b in _sms(ptxt, 2):
            tl = t.lower()
            if mp := PROPOSAL_HEADER_RE.match(t):
                props.append((int(mp.group(1)), (mp.group(2) or "").strip(), b))
            elif ov is None and any(k in tl for k in ("putting the pieces together", "overview", "how the pieces")):
                ov = b
            elif cmp_s is None and any(k in tl for k in ("side-by-side", "side by side", "comparison", "at-a-glance")):
                cmp_s = b
            elif rec is None and any(k in tl for k in ("recommended", "recommendation", "why this and why not")):
                rec = b
            elif kn is None and any(k in tl for k in ("what we assumed", "assumptions", "easy knobs", "knobs")):
                kn = b
        if _sec_empty(ov, 2):
            pe.append("PROPOSALS.md missing Overview.")
        n_p, pnums = len(props), [n for n, _, _ in props]
        if pnums and pnums != list(range(1, n_p + 1)):
            pe.append(f"Proposals not sequential 1..N ({pnums}).")
        mb = re.search(r"binary[_ -]axis[_ -]justification[ \t]*[*_]{0,2}[ \t]*:[ \t]*[*_]{0,2}[ \t]*([^\r\n]+)", _blank_comments(f"{nt}\n{ptxt}", drop_fences=True), RI)
        if n_p < 2 or (n_p == 2 and not (bool(mb and not _ph(mb.group(1)) and _wcount(mb.group(1)) >= 6) and _has_hybrid(ptxt))):
            pe.append("Requires >= 3 proposals (or 2 with binary_axis_justification + Hybrid).")
        if cmp_s is None or _ph(cmp_s) or not _valid_cmp_table(cmp_s, n_p):
            pe.append("Comparison table requires all proposals across >= 4 criteria.")
        coords = []
        for pn, pt, pb in props:
            if (pt and _ph(pt)) or _sec_empty(pb, 10):
                pe.append(f"Proposal {pn} has placeholders.")
            sbs = _extract_subblocks(pb)
            pe.extend(f"Proposal {pn} missing '{nm}'." for nm, prx in _PROP_PARTS if not _has_sub(sbs, prx))
            if not (_has_sub(sbs, r"why\s+choose\s+this|over\s+the\s+(?:other|alternatives?)|compared\s+to\s+alternatives") and _has_sub(sbs, r"what\s+you\s+give\s+up|trade-?offs?|what\s+(?:this|it)\s+sacrifices|cost\s+accepted")):
                pe.append(f"Proposal {pn} missing trade-off subsection.")
            mc = re.search(r"(?m)^[ \t]*(?:[-*+]\s*)?[*_]{0,2}(?:Design[- ]Space\s+|Structural\s+|Axis\s+|Axes\s+)?(?:Coordinates?|Axes):?[*_]{0,2}[ \t]*:?[ \t]*([^\r\n]+)$", _blank_comments(pb, drop_fences=True), RI)
            rc = mc.group(1).strip() if (mc and ":" in mc.group(0)) else ""
            if nc := (_norm_coords(rc) if (rc and not rc.startswith("#")) else ""):
                coords.append((pn, nc))
            else:
                de.append(f"Proposal {pn} missing coordinates.")
            wl = normalize_words_for_overlap(_jaccard_body(pb))
            if len(wl) < 25:
                pe.append(f"Proposal {pn} too short ({len(wl)} words).")
            tbp.append((pn, set(wl)))
        if n_p < 2:
            de.append("Need >= 2 proposals.")
        de.extend(f"Proposal {pa} and Proposal {pb_n} duplicate coordinates ({ca!r})." for ia, (pa, ca) in enumerate(coords) for pb_n, cb in coords[ia + 1:] if ca == cb)
        for ia, (pa, sa) in enumerate(tbp):
            for pb_n, sb in tbp[ia + 1:]:
                if (jc := (len(sa & sb) / len(sa | sb)) if (sa | sb) else 1.0) >= 0.72:
                    de.append(f"Proposal {pa} and Proposal {pb_n} homogenized (Jaccard {jc:.3f} >= 0.72).")
        if _sec_empty(rec, 4):
            pe.append("Missing Comparative Recommendation.")
        elif rec is not None:
            pe.extend(_valid_rec(rec, pnums))
        if _sec_empty(kn, 2):
            pe.append("Missing Easy Knobs section.")

    checks["proposals_structure"] = not pe
    errors.extend(pe)
    checks["proposals_distinctness"] = pp.is_file() and len(tbp) >= 2 and not de
    errors.extend(de)

    dce, dp = [], p_dir / "DECISIONS.md"
    if not dp.is_file():
        dce.append("Missing DECISIONS.md.")
    else:
        dtt_all = _try_read(dp, dce, "DECISIONS.md") or ""
        if dtt_all and _ph(dtt_all):
            dce.append("DECISIONS.md has placeholders.")
        ds = [(int(m.group(1)), t, b) for t, b in _sms(dtt_all, 2) if (m := DECISION_HEADER_RE.match(t))]
        if len(ds) < 2:
            dce.append(f"DECISIONS.md requires >= 2 decisions (got {len(ds)}).")
        if (dns := [dn for dn, _, _ in ds]) and dns != list(range(1, len(ds) + 1)):
            dce.append(f"DECISIONS.md numbering not 1..N ({dns}).")
        sdb: set[str] = set()
        for _, dtt, dtb in ds:
            if _ph(dtt) or _sec_empty(dtb, 4):
                dce.append(f"Decision '{dtt}' has placeholders.")
            if (ndb := _ws1(extract_visible_prose(dtb).lower())) in sdb and ndb:
                dce.append(f"Decision '{dtt}' duplicates another.")
            sdb.add(ndb)
            dbs = _extract_subblocks(dtb)
            dce.extend(f"'{dtt}' missing '{fl}'." for fl, frx in _DEC_PARTS if not _has_sub(dbs, frx))
    checks["decisions_contrastive"] = not dce
    errors.extend(dce)

    me = []
    if si["mode"] == "compare-drafts" and not si["chronology_known"]:
        for dn, dtxt in (("PROPOSALS.md", ptxt), ("SUMMARY.md", stxt)):
            cd = _blank_comments(dtxt) if dtxt else ""
            for lbl, pat in ORDER_ASSUMING_PATTERNS:
                if cd and (mo := pat.search(cd)):
                    me.append(f"{dn}:{cd.count(chr(10), 0, mo.start()) + 1}: order-assuming {mo.group(0)!r} ({lbl}) forbidden.")
    if si["spoiler_free"] and stxt:
        srcs = ([p for p in sorted((p_dir / "deliverables").rglob("*")) if p.is_file()] if (p_dir / "deliverables").is_dir() else []) + ([p for p in sorted((p_dir / "artifacts").rglob("draft-*")) if p.is_file()] if (p_dir / "artifacts").is_dir() else [])
        grams: dict[tuple[str, ...], str] = {}
        for src in srcs:
            try:
                cs = clean_view_text(read_utf8(src))
            except (OSError, UnicodeDecodeError):
                continue
            ws = normalize_words_for_overlap("\n".join(ln for ln in cs.splitlines() if not re.match(r"^\s*#{1,6}\s+", ln)))
            for i in range(0, max(0, len(ws) - 7)):
                grams.setdefault(tuple(ws[i:i + 8]), src.name)
        if grams:
            sws = normalize_words_for_overlap(re.sub(r"(?m)^\s*#{1,6}\s+", "", _blank_comments(stxt)))
            for i in range(0, max(0, len(sws) - 7)):
                if (g := tuple(sws[i:i + 8])) in grams:
                    me.append(f"Spoiler-free violation in SUMMARY.md: \"{' '.join(g)}\" from {grams[g]}.")
                    break
    checks["mode_specific"] = not me
    errors.extend(me)

    je, g_map = [], _load_guide(DEFAULT_REPO_ROOT)
    j_tgts = [(p_dir / d, d) for d in ("PROPOSALS.md", "SUMMARY.md", "DECISIONS.md") if (p_dir / d).is_file()]
    if (p_dir / "deliverables").is_dir():
        j_tgts.extend((p, p.relative_to(p_dir).as_posix()) for p in sorted((p_dir / "deliverables").rglob("*")) if p.is_file() and p.suffix.lower() in (".md", ".txt"))
    for p, disp in j_tgts:
        try:
            je.extend(f'{v["file"]}:{v["line"]}: jargon "{v["term"]}"' for v in scan_file_for_jargon(p, disp, g_map))
        except (OSError, UnicodeDecodeError) as exc:
            je.append(f"{disp}: ({exc})")
    checks["jargon_clean"] = not je
    errors.extend(je)
    return {"ok": all(checks.values()) and not errors, "checks": checks, "errors": errors}

def _emit_checks(res: dict[str, Any], as_json: bool, header: str) -> int:
    if as_json:
        print(json.dumps(res, indent=2))
    else:
        print(header)
        for ck, ok in res["checks"].items():
            print(f"  [{'PASS' if ok else 'FAIL'}] {ck}")
        for err in res["errors"]:
            print(f"  ERROR: {err}")
    return 0 if res["ok"] else 1

def cmd_validate_deliverable(args: argparse.Namespace) -> int:
    pd = _proj_dir(args.projects_dir, args.slug)
    res = evaluate_deliverable(pd, args.slug) if pd else {"ok": False, "checks": {k: False for k in _VAL_CHECKS}, "errors": [f"Invalid project slug: {args.slug!r}"]}
    return _emit_checks(res, args.json, f"[{'VALID' if res['ok'] else 'INVALID'}] {args.slug}:")

def _snapshot_pairs(p_dir: Path) -> list[tuple[Path, Path, str]]:
    pairs, seen, deliv, p_res = [], set(), p_dir / "deliverables", p_dir.resolve()
    def _reg(b: Path, e: Path) -> None:
        if b.is_file() and e.is_file() and _in_root(p_res, b) and _in_root(p_res, e) and (k := (b.resolve(), e.resolve()))[0] != k[1] and k not in seen:
            seen.add(k)
            pairs.append((b, e, e.relative_to(p_dir).as_posix()))
    if (ho := p_dir / "handed-over").is_dir():
        for bf in sorted(ho.rglob("*")):
            if bf.is_file() and (cand := next((cr / bf.relative_to(ho) for cr in (deliv, p_dir / "artifacts", p_dir) if (cr / bf.relative_to(ho)).is_file()), None)):
                _reg(bf, cand)
    for rb in ("deliverables/.baseline", "deliverables/baseline", "deliverables/handed-over", "deliverables/.handed-over", ".baseline", "revisions/baseline", "snapshots"):
        if (br := p_dir / rb).is_dir():
            for bf in sorted(br.rglob("*")):
                if bf.is_file():
                    rel = bf.relative_to(br)
                    _reg(bf, (deliv / rel) if (deliv / rel).is_file() else (p_dir / rel))
    if deliv.is_dir():
        for bf in sorted(deliv.rglob("*")):
            if bf.is_file() and (ms := re.match(r"^(.+?)(?:\.baseline|-baseline|\.orig)(\.[^.]+)$", bf.name)):
                _reg(bf, bf.with_name(ms.group(1) + ms.group(2)))
    return pairs

def cmd_diff_edits(args: argparse.Namespace) -> int:
    pr, pd = Path(args.projects_dir).resolve(), _proj_dir(args.projects_dir, args.slug)
    if pd is None or not pd.is_dir():
        sys.stderr.write(f"Error: Invalid slug or workspace missing: {args.slug}\n")
        return 1
    sp = pd / "STATE.md"
    sr = _try_read(sp, [], "STATE.md") if sp.is_file() else None
    stg = st.replace("|", "/") if (sr and (st := parse_state_fields(sr).get("current_stage", "")) and not _ph(st)) else "09-revision"
    rows, td, mre = [], dt.date.today().isoformat(), RX(FROM_TAG_PAT, RI)
    for bp, ep, dp in _snapshot_pairs(pd):
        bt, et = read_utf8(bp).replace("\r\n", "\n"), read_utf8(ep).replace("\r\n", "\n")
        if bt.rstrip("\n") == et.rstrip("\n"):
            continue
        bw, ew = len(re.findall(r"\S+", bt)), len(re.findall(r"\S+", et))
        d = ew - bw
        kd = f"trimmed ({d}w)" if (bw > 0 and ew < bw * 0.85) else f"expanded (+{d}w)" if (bw > 0 and ew > bw * 1.15) else "reworded" if d == 0 else f"edited ({d:+d}w)"
        bl, el, mk = bt.splitlines(), et.splitlines(), "none"
        for tg, i1, i2, _, _ in difflib.SequenceMatcher(a=bl, b=el).get_opcodes():
            if tg != "equal" and (hm := next((m for ln in bl[max(0, i1 - 3):min(len(bl), i2 + 2)] if (m := mre.search(ln))), None)):
                mk = f"`{hm.group(0).replace('|', '/')}`"
                break
        rows.append(f"| {td} | {args.slug} | {stg} | `{dp}` | {kd} | {mk} | *watching* |")
    if not rows:
        print("No post-handover edits detected")
        return 0
    tgt = Path(args.owner_edits) if args.owner_edits else (DEFAULT_REPO_ROOT / "stages/owner-edits.md") if pr == DEFAULT_PROJECTS_DIR.resolve() else (pr.parent / "stages/owner-edits.md") if (pr.parent / "stages").is_dir() else None
    if tgt is not None:
        tgt.parent.mkdir(parents=True, exist_ok=True)
        if not tgt.is_file():
            _w8(tgt, "# Your edits to stage outputs\n\n| Date | Project | Stage | File | Kind | Marker | Status |\n|---|---|---|---|---|---|---|\n")
        ex = read_utf8(tgt)
        with tgt.open("a", encoding="utf-8") as fh:
            fh.write(("" if (not ex or ex.endswith("\n")) else "\n") + "\n".join(rows) + "\n")
    for r in rows:
        print(r)
    return 0

def walk_repo_files(root: Path):
    out, rr = [], root.resolve()
    for dp, dns, fns in os.walk(root, topdown=True):
        top = Path(dp).resolve() == rr
        dns[:] = sorted(d for d in dns if d != "__pycache__" and (not (d.startswith(".") and d != ".claude") if top else True))
        out.extend((fp := Path(dp) / fn, fp.relative_to(root).as_posix()) for fn in sorted(fns))
    return out

def _is_text(p: Path) -> bool:
    nl = p.name.lower()
    if nl.endswith(EBOOK_EXTENSIONS):
        return False
    if nl.endswith(TEXT_EXTENSIONS) or nl in (".gitignore", ".gitattributes"):
        return True
    try:
        with p.open("rb") as fh:
            return b"\x00" not in fh.read(8192)
    except OSError:
        return False

_ISTEP_RE, _P0 = RX(r"\\[\s\S]|\[|\]"), r"(?:\\[^\s]|[^()\s\\])"
_P1 = rf"(?:{_P0}|\({_P0}*\))"
_DEST_RE = RX(rf"<((?:\\[^\n]|[^<>\\\n])*)>|((?:{_P0}|\((?:{_P0}|\({_P1}*\))*\))+)")
_TITLE_RE = RX(r"""(?:"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*'|\((?:\\[\s\S]|[^()\\])*\))""")
_REFLBL_RE = RX(r"[ \t]*\[((?:\\[\s\S]|[^\[\]\\]){1,999})\]:[ \t]*(?:\n(?![ \t]*(?:\n|$))[ \t]*)?")
_PBREAK_RE, _BLNL_RE = RX(r"\n(?:[ \t]*\n)+"), RX(r"[ \t]*(?:\n|$)")
_HTAG_RE, _ATAG_RE, _SETEXT_RE = RX(r"</?[A-Za-z][A-Za-z0-9-]*(?:[ \t][^<>\n]*)?>"), RX(r"""<a\b[^<>]*\b(?:id|name)=["']([^"']+)["']""", RI), RX(r"^ {0,3}(=+|-+)[ \t]*$")
_EM_US_RES = tuple(RX(rf"(?<![A-Za-z0-9_]){'_' * k}(?=\S)((?:[^_]|(?<=[A-Za-z0-9])_(?=[A-Za-z0-9]))*?\S){'_' * k}(?![A-Za-z0-9_])") for k in (3, 2, 1))

def _mask_inert(txt: str):
    nm, lns, ok = _nl(txt), [], []
    for _, ln, inf in _inf(nm):
        if inf:
            lns.append(" " * len(ln))
            ok.append(False)
            continue
        _, be, rem = _strip_bq(ln)
        if lm := re.match(r"^( {0,3}(?:[-*+]|\d{1,9}[.)])[ \t]+)(.*)$", rem):
            ra = lm.group(2)
            lns.append((" " * (be + len(lm.group(1)))) + ra)
            ok.append(not ra.startswith("\t") and len(ra) - len(ra.lstrip(" ")) <= 3)
        else:
            lns.append(((" " * be) + rem) if be else ln)
            ok.append(not rem.startswith("\t") and len(rem) - len(rem.lstrip(" ")) <= 3)
    s1 = "\n".join(lns) + ("\n" if nm.endswith("\n") else "")
    return _tok_md(s1), [m.start() for m in re.finditer(r"\n", s1)], ok

def _scan_dest(s: str, j: int, lim: int):
    return ((m.group(1).strip() if m.group(1) is not None else m.group(2)), m.end()) if (m := _DEST_RE.match(s, j, lim)) else None

def _m_title(s: str, j: int, lim: int, dead: set[str]):
    if j >= lim or (op := s[j]) not in ('"', "'", "(") or op in dead:
        return None
    if m := _TITLE_RE.match(s, j, lim):
        return m.end()
    if op != "(":
        dead.add(op)
    return None

def _scan_links(s: str, ps: int, pe: int, ws: str = " \t\n"):
    if "](" not in s[ps:pe] or ")" not in s[ps:pe]:
        return []
    bst, fnd, dead, i = [], [], set(), ps
    while i < pe and (m := _ISTEP_RE.search(s, i, pe)) is not None:
        ts, tok = m.start(), m.group(0)
        if tok[0] == "\\":
            i = m.end()
        elif tok == "[":
            k = ts - 2
            while k >= ps and s[k] == "\\":
                k -= 1
            img = ts > ps and s[ts - 1] == "!" and (((ts - 2 - k) & 1) == 0)
            bst.append((ts - 1 if img else ts, ts + 1, img))
            i = ts + 1
        elif not bst:
            i = ts + 1
        else:
            ops, ls, img = bst.pop()
            hit, j = None, ts + 2
            if ts + 1 < pe and s[ts + 1] == "(":
                while j < pe and s[j] in ws:
                    j += 1
                if j < pe and s[j] == ")":
                    hit = ("", j + 1)
                elif (dp := _scan_dest(s, j, pe)) is not None:
                    dst, j2 = dp
                    w0 = j2
                    while j2 < pe and s[j2] in ws:
                        j2 += 1
                    if j2 < pe and s[j2] == ")":
                        hit = (dst, j2 + 1)
                    elif j2 > w0 and (ta := _m_title(s, j2, pe, dead)) is not None:
                        while ta < pe and s[ta] in ws:
                            ta += 1
                        if ta < pe and s[ta] == ")":
                            hit = (dst, ta + 1)
            if hit is not None:
                fnd.append((ops, ls, ts, hit[1], hit[0]))
                if not img:
                    bst = [b for b in bst if b[2]]
                i = hit[1]
            else:
                i = ts + 1
    return fnd

def _parse_ref(s: str, ls: int, li: int, ok: list[bool], n: int):
    if li >= len(ok) or not ok[li] or not (m := _REFLBL_RE.match(s, ls)) or not (lb := m.group(1)).strip() or lb.startswith("^") or re.search(r"\n[ \t]*\n", lb):
        return None
    bp, j = s.index("[", ls), m.end()
    le = n if (nl := s.find("\n", j)) == -1 else nl
    if j >= le or (dp := _scan_dest(s, j, le)) is None:
        return None
    dst, pos = dp
    rem = s[pos:le]
    eol = not rem.strip(" \t")
    ts = (pos + len(rem) - len(rem.lstrip(" \t"))) if (not eol and rem[:1] in (" ", "\t")) else (le + 1 if (eol and le < n and not _BLNL_RE.match(s, le + 1)) else -1)
    if ts != -1 and eol:
        while ts < n and s[ts] in " \t":
            ts += 1
    if 0 <= ts < n and s[ts] in ('"', "'", "("):
        pe = pm.start() if (pm := _PBREAK_RE.search(s, ts)) else n
        if (ta := _m_title(s, ts, pe, set())) is not None and (em := _BLNL_RE.match(s, ta)):
            return bp, dst, em.end()
    return (bp, dst, (le + 1 if le < n else n)) if eol else None

def extract_markdown_links(text: str) -> list[tuple[int, str]]:
    mk, nls, ok = _mask_inert(text)
    n, hits, buf, pos, li = len(mk), [], list(mk), 0, 0
    while pos < n:
        nl = mk.find("\n", pos)
        if (rd := _parse_ref(mk, pos, li, ok, n)) is not None:
            bp, dst, ep = rd
            hits.append((bp, 1 + bisect.bisect_right(nls, bp), dst))
            for idx in range(pos, ep):
                if buf[idx] != "\n":
                    buf[idx] = " "
            li, pos = li + mk.count("\n", pos, ep), ep
        else:
            li, pos = li + 1, (n if nl == -1 else nl + 1)
    s, ps = "".join(buf), 0
    for pm in _PBREAK_RE.finditer(s):
        hits.extend((o, 1 + bisect.bisect_right(nls, o), d) for o, _, _, _, d in _scan_links(s, ps, pm.start()))
        ps = pm.end()
    if ps < n:
        hits.extend((o, 1 + bisect.bisect_right(nls, o), d) for o, _, _, _, d in _scan_links(s, ps, n))
    return [(ln, tg) for _, ln, tg in sorted(hits, key=lambda x: x[0])]

def _clean_link_target(rt: str) -> str:
    t = rt.strip()
    if (dp := _scan_dest(t, 0, len(t))) is not None:
        dst, pos = dp
        rem = t[pos:].strip()
        if not rem or ((ta := _m_title(rem, 0, len(rem), set())) is not None and not rem[ta:].strip()):
            t = dst
    return re.sub(r"""\\([!"#$%&'()*+,\-./:;<=>?@\[\\\]^_`{|}~])""", r"\1", t)

def _slugify_heading(rh: str) -> tuple[str, str]:
    st: list[str] = []
    s = _HTAG_RE.sub("", _tok_md(rh.replace("\x00", "").strip(" \t"), stash=st))
    if sp := _scan_links(s, 0, len(s), " \t"):
        dr = bytearray(len(s))
        for os_, ls, le, ei, _ in sp:
            dr[os_:ls], dr[le:ei] = b"\x01" * (ls - os_), b"\x01" * (ei - le)
        s = "".join(ch for i, ch in enumerate(s) if not dr[i])
    s = re.sub(r"(?<!\w)\*|\*(?!\w)", "", html.unescape(s).replace("**", "").replace("~~", ""))
    for rx in _EM_US_RES:
        s = rx.sub(r"\1", s)
    if st:
        s = re.sub(r"\x00(\d+)\x00", lambda m: st[int(m.group(1))], s)
    gh = "".join(ch for ch in s.replace("\t", " ").lower() if ch.isalnum() or ch in (" ", "-", "_")).replace(" ", "-")
    return gh, re.sub(r"-+", "-", gh).strip("-")

def extract_markdown_anchors(mp: Path, cache: dict[Path, set[str]]) -> set[str]:
    if (rs := mp.resolve()) in cache:
        return cache[rs]
    anc, cnts = set(), {}
    try:
        txt = read_utf8(rs)
    except (OSError, UnicodeDecodeError):
        cache[rs] = anc
        return anc
    for m in _ATAG_RE.finditer(_mask_inert(txt)[0]):
        if a := m.group(1).strip():
            anc.update((a, a.lower()))
    def _rg(rh: str) -> None:
        for c in dict.fromkeys(_slugify_heading(rh)):
            if c:
                n = cnts.get(c, 0)
                anc.add(c if n == 0 else f"{c}-{n}")
                cnts[c] = n + 1
    pb: list[str] = []
    for i, (_, ln, inf) in enumerate(iter_non_fenced_lines(_blank_comments(txt))):
        if inf:
            pb.clear()
        elif (ph := _parse_atx(ln)) is not None:
            pb.clear()
            if ph[1]:
                _rg(ph[1])
        elif pb and _SETEXT_RE.match(ln):
            _rg(" ".join(x.strip() for x in pb))
            pb.clear()
        elif not (st := ln.strip()) or (i == 0 and st == "---") or re.match(r"^ {0,3}(?:>|[-*+][ \t]|\d{1,9}[.)][ \t]|<!--)", ln) or len(ln) - len(ln.lstrip(" ")) >= 4 or ln.startswith("\t"):
            pb.clear()
        else:
            pb.append(ln)
    cache[rs] = anc
    return anc

def _link_files(root: Path):
    cs = [root / d for d in ("README.md", "CLAUDE.md", "WORKFLOW.md", "CONTEXT.md") if (root / d).is_file()]
    for fd in ("_config", "templates"):
        if (root / fd).is_dir():
            cs.extend(sorted(p for p in (root / fd).glob("*.md") if p.is_file()))
    for rd in ("docs", "stages", ".claude/skills"):
        if (root / rd).is_dir():
            for rt, ds, fs in os.walk(root / rd, topdown=True):
                ds[:] = sorted(x for x in ds if x != "__pycache__")
                cs.extend(Path(rt) / fn for fn in sorted(fs) if fn.lower().endswith(".md"))
    seen, out = set(), []
    for p in cs:
        if (rp := p.resolve()) not in seen:
            seen.add(rp)
            out.append((p, p.relative_to(root).as_posix()))
    return out

def _has_sym(root: Path, rel: str) -> bool:
    cur = root
    for pt in rel.replace("\\", "/").split("/"):
        if pt and pt != "." and (cur := cur / pt).is_symlink():
            return True
    return False

def _is_ebook_bin(p: Path) -> bool:
    if p.name.lower().endswith(EBOOK_EXTENSIONS):
        return True
    try:
        with p.open("rb") as fh:
            hd = fh.read(128)
    except OSError:
        return False
    return hd.startswith(b"%PDF-") or (hd.startswith(b"PK\x03\x04") and b"application/epub+zip" in hd) or hd[60:68] == b"BOOKMOBI"

def evaluate_repo(repo_root: Path) -> dict[str, Any]:
    errors = []
    checks = {k: True for k in ("frozen_theories", "file_size_ceiling", "no_ebook_binaries", "no_legacy_clutter", "no_stage_outputs", "markdown_links", "single_agent_entrypoints")}
    if not repo_root.is_dir():
        return {"ok": False, "checks": {k: False for k in checks}, "errors": [f"Missing root: {repo_root}"]}
    def _fail(k: str, m: str) -> None:
        checks[k] = False
        errors.append(m)

    r_res, fm_rel = repo_root.resolve(), ".claude/skills/error-correction/frozen-files.txt"
    fm = repo_root / fm_rel
    if _has_sym(repo_root, fm_rel) or not fm.is_file():
        _fail("frozen_theories", f"Missing/symlinked {fm_rel}")
    elif (m_txt := _try_read(fm, errors, "frozen-files.txt")) is None:
        checks["frozen_theories"] = False
    else:
        e_re, mmap = RX(r"^([0-9a-f]{64})\s+(.+)$"), {}
        for lno, rln in enumerate(m_txt.splitlines(), 1):
            if not (ln := rln.strip()) or ln.startswith("#"):
                continue
            if not (m := e_re.match(ln)):
                _fail("frozen_theories", f"frozen-files.txt:{lno}: malformed")
            else:
                dig, raw_p = m.group(1), m.group(2)
                rp = (raw_p[:ma.start()] if (ma := re.search(r"[ \t]added[ \t]+\S", raw_p)) else raw_p).strip()
                if rp in mmap:
                    _fail("frozen_theories", f"frozen-files.txt:{lno}: duplicate {rp}")
                mmap[rp] = dig
        for rt in REQUIRED_FROZEN_THEORIES:
            if rt not in mmap:
                _fail("frozen_theories", f"Missing frozen theory: {rt}")
        for rp, exp in sorted(mmap.items()):
            fp = repo_root / rp
            if os.path.isabs(rp) or _has_sym(repo_root, rp) or not fp.is_file() or not _in_root(r_res, fp):
                _fail("frozen_theories", f"Invalid frozen file: {rp}")
            else:
                try:
                    if hashlib.sha256(fp.read_bytes()).hexdigest() != exp:
                        _fail("frozen_theories", f"Checksum mismatch: {rp}")
                except OSError as exc:
                    _fail("frozen_theories", f"Unreadable {rp}: {exc}")

    for fp, rp in walk_repo_files(repo_root):
        if _is_ebook_bin(fp):
            _fail("no_ebook_binaries", f"{rp}: ebook/PDF binary")
        elif _is_text(fp):
            try:
                if (sz := fp.stat().st_size) >= 100_000:
                    _fail("file_size_ceiling", f"{rp}: {sz}B >= 100,000B")
            except OSError:
                pass
    try:
        for en in sorted(os.listdir(repo_root)):
            if any(fnmatch.fnmatchcase(en.lower(), pat.lower()) for pat in LEGACY_ROOT_GLOBS):
                _fail("no_legacy_clutter", f"{en}: legacy clutter")
    except OSError:
        pass
    for br in LEGACY_BANNED_PATHS:
        if os.path.lexists(repo_root / br):
            _fail("no_legacy_clutter", f"{br}: legacy clutter")

    sd = repo_root / "stages"
    if sd.is_dir():
        for ch in sorted(sd.iterdir(), key=lambda p: p.name):
            if ch.is_dir() and os.path.lexists(ch / "output"):
                _fail("no_stage_outputs", f"stages/{ch.name}/output prohibited")

    ac: dict[Path, set[str]] = {}
    for mp, rmd in _link_files(repo_root):
        if (mt := _try_read(mp, errors, rmd)) is None:
            checks["markdown_links"] = False
            continue
        for lno, rt in extract_markdown_links(mt):
            cl = _clean_link_target(rt)
            if not cl or cl.lower().startswith(("http://", "https://", "mailto:", "tel:", "data:")):
                continue
            pp, sep, ap = cl.partition("#")
            pp, ap = urllib.parse.unquote(pp.strip()), urllib.parse.unquote(ap.strip())
            tp = None if pp.startswith("//") else (mp if pp == "" else Path(os.path.normpath((repo_root / pp[1:]) if pp.startswith("/") else (mp.parent / pp))))
            if tp is None or not _in_root(r_res, tp) or not tp.exists() or ((pts := tp.resolve().relative_to(r_res).parts) and pts[0].startswith(".") and pts[0] != ".claude"):
                _fail("markdown_links", f"{rmd}:{lno}: broken link {cl!r}")
            elif sep == "#" and ap:
                if not tp.is_file():
                    _fail("markdown_links", f"{rmd}:{lno}: anchor #{ap} on dir")
                elif ap not in (va := extract_markdown_anchors(tp, ac)) and ap.lower() not in va:
                    _fail("markdown_links", f"{rmd}:{lno}: broken anchor '#{ap}'")

    eps = [repo_root / p for p in ("CLAUDE.md", "WORKFLOW.md", "CONTEXT.md", "_config/writer.md", "stages/how-stages-work.md")]
    if sd.is_dir():
        eps.extend(ch / "CONTEXT.md" for ch in sorted(sd.iterdir(), key=lambda p: p.name) if ch.is_dir() and (ch / "CONTEXT.md").is_file())
    w_cfg = (repo_root / "_config" / "writer.md").resolve()
    for ep in eps:
        if not ep.is_file():
            continue
        rep = ep.relative_to(repo_root).as_posix()
        if (er := _try_read(ep, errors, rep)) is None:
            checks["single_agent_entrypoints"] = False
            continue
        bqc = "\n".join(_strip_bq(ln)[2] for ln in er.splitlines())
        nl = _ws1(re.sub(r"[*_`]+", "", bqc).lower())
        for ph in MULTI_AGENT_BLOCKERS:
            if ph in nl:
                _fail("single_agent_entrypoints", f"{rep}: directive {ph!r}")
        if ep.resolve() == w_cfg and re.search(r"[*_`\[<]\s*to\s+confirm\s*[*_`\]>]", bqc, RI):
            _fail("single_agent_entrypoints", "_config/writer.md: '*to confirm*' trap")
    return {"ok": all(checks.values()) and not errors, "checks": checks, "errors": errors}

def cmd_check_repo(args: argparse.Namespace) -> int:
    rr = Path(args.root).resolve()
    return _emit_checks(r := evaluate_repo(rr), args.json, f"[{'CLEAN' if r['ok'] else 'FAILED'}] {rr}:")

def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="workflow_tool.py")
    sub, pdef = ap.add_subparsers(dest="command", required=True), str(DEFAULT_PROJECTS_DIR)
    pi = sub.add_parser("init")
    pi.add_argument("slug")
    pi.add_argument("--mode", required=True, choices=VALID_MODES)
    rg = pi.add_mutually_exclusive_group()
    for a in ("--request", "--request-file"):
        rg.add_argument(a)
    for a, d in (("--projects-dir", pdef), ("--templates-dir", str(DEFAULT_TEMPLATES_DIR))):
        pi.add_argument(a, default=d)
    pi.add_argument("--run-mode", default="unaided", choices=VALID_RUN_MODES)
    pi.add_argument("--max-rounds", type=int, default=3)
    for fl in ("--spoiler-free", "--chronology-known", "--force"):
        pi.add_argument(fl, action="store_true")
    pi.set_defaults(func=cmd_init)
    for nm, fn, al in (("status", cmd_status, []), ("validate-deliverable", cmd_validate_deliverable, ["validate-project"]), ("diff-edits", cmd_diff_edits, [])):
        p = sub.add_parser(nm, aliases=al)
        p.add_argument("slug")
        p.add_argument("--projects-dir", default=pdef)
        p.add_argument("--owner-edits") if nm == "diff-edits" else p.add_argument("--json", action="store_true")
        p.set_defaults(func=fn)
    for nm, fn, pos, opt in (("clean-view", cmd_clean_view, ("input_file", {}), ("--output", {})), ("check-jargon", cmd_check_jargon, ("paths", {"nargs": "+"}), ("--json", {"action": "store_true"})), ("check-repo", cmd_check_repo, ("--root", {"default": str(DEFAULT_REPO_ROOT)}), ("--json", {"action": "store_true"}))):
        p = sub.add_parser(nm)
        p.add_argument(pos[0], **pos[1])
        p.add_argument(opt[0], **opt[1])
        p.set_defaults(func=fn)
    return ap

def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        sys.stderr.write(f"Error: {exc}\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())
