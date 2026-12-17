#!/usr/bin/env python3
"""Shared text, jargon, order-neutrality, and Markdown link helpers for StoryTest (stdlib only)."""
from __future__ import annotations
import bisect, collections, html, os, re, urllib.parse
from pathlib import Path
from typing import Any

RX, RI = re.compile, re.I
SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_REPO_ROOT = SCRIPT_DIR.parent

HTML_COMMENT_PAT = r"<!--[^-]*(?:-(?!->)[^-]*)*-->"
HTML_COMMENT_RE = RX(HTML_COMMENT_PAT)
FROM_TAG_PAT = r"\[from:(?:[^\][]|\[[^\][]*\])*\]"
FOUNTAIN_BONEYARD_PAT = r"/\*[\s\S]*?\*/"
FOUNTAIN_NOTE_PAT = r"\[\[(?:[^\]]|\](?!\]))+\]\]"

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
    _wr(("sthayibhava", "sthayi bhava"), rf"sth[aā]y[iī](?:{_SEP})?bh[aā]vas?", 'Replace "sthayibhava" with "the steady dominant emotional current carried across the story".'),
    _wr(("vyabhicharibhava", "vyabhichari bhava"), rf"vyabhich[aā]r[iī](?:{_SEP})?bh[aā]vas?", 'Replace "vyabhicharibhava" with "a brief contrasting emotional ripple that keeps the main feeling alive".'),
    _wr(("kishotenketsu",), rf"kish[oō]tenketsu", 'Spell out "four-part observational structure built around a fresh perspective turn rather than a fight" alongside or in place of "kishotenketsu".'),
    _wr(("unfilmable",), r"unfilmables?", 'Replace "unfilmable" with "inner thought or summary the camera cannot photograph or hear, translated into visible behaviour".'),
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
                if fn.lower().endswith((".md", ".txt", ".fountain")):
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
