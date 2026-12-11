#!/usr/bin/env python3
"""StoryTest Opaque-Box Requirement-Driven E2E Test Runner (Python 3 stdlib only)."""

import os
import sys

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

import argparse
import ast
import builtins
import io
import json
from pathlib import Path
import subprocess
import tempfile
import time
import traceback
import unittest

DEFAULT_REPO_ROOT = Path(__file__).resolve().parent.parent
if str(DEFAULT_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(DEFAULT_REPO_ROOT))

from tests.e2e import set_active_repo_root  # noqa: E402
from tests.e2e.fixtures import (  # noqa: E402
    PLANTED_FAULT_SPECS,
    build_compliant_repo,
    planted_fault_context,
)
from tests.e2e.helpers import (  # noqa: E402
    discover_runtime_coordination_tokens,
    find_pycache_paths,
    snapshot_repo_tree,
)
from tests.e2e import (  # noqa: E402
    test_tier1_features,
    test_tier2_negative,
    test_tier3_combinations,
    test_tier4_scenarios,
    test_tier5_adversarial,
)

ALLOWED_TEST_IMPORTS = frozenset(
    {
        "argparse",
        "ast",
        "builtins",
        "contextlib",
        "hashlib",
        "io",
        "json",
        "os",
        "pathlib",
        "re",
        "shutil",
        "stat",
        "subprocess",
        "sys",
        "tempfile",
        "tests",
        "time",
        "traceback",
        "unittest",
    }
)

ALLOWED_TEST_BUILTINS = frozenset(
    {
        "abs",
        "all",
        "any",
        "bin",
        "bool",
        "bytes",
        "callable",
        "classmethod",
        "dict",
        "dir",
        "divmod",
        "enumerate",
        "filter",
        "float",
        "frozenset",
        "getattr",
        "hasattr",
        "hash",
        "hex",
        "id",
        "int",
        "isinstance",
        "issubclass",
        "iter",
        "len",
        "list",
        "map",
        "max",
        "min",
        "next",
        "oct",
        "open",
        "pow",
        "print",
        "property",
        "range",
        "repr",
        "reversed",
        "round",
        "set",
        "setattr",
        "sorted",
        "staticmethod",
        "str",
        "sum",
        "super",
        "tuple",
        "type",
        "zip",
    }
)

ALLOWED_MODULE_DUNDERS = frozenset(
    {
        "__doc__",
        "__file__",
        "__name__",
        "__package__",
        "__spec__",
    }
)

ALLOWED_DUNDER_ATTRS = frozenset(
    {
        "__doc__",
        "__enter__",
        "__exit__",
        "__file__",
        "__init__",
        "__module__",
        "__name__",
        "__package__",
        "__qualname__",
        "__subclasses__",
    }
)

ALLOWED_SYS_ATTRS = frozenset(
    {
        "dont_write_bytecode",
        "executable",
        "exit",
        "path",
        "stderr",
        "stdout",
    }
)

ALLOWED_BYTES_LITERAL_ATTRS = frozenset({"decode", "join"})

DISALLOWED_ATTR_NAMES = frozenset(
    {
        "literal_eval",
        "currentframe",
        "_getframe",
        "f_builtins",
        "f_globals",
        "f_locals",
        "f_back",
        "f_code",
        "getmembers",
        "to_bytes",
        "JSONDecoder",
        "decoder",
        "_default_decoder",
        "codecs",
        "load",
        "scanner",
    }
)

DISALLOWED_DYNAMIC_ATTRS = DISALLOWED_ATTR_NAMES | frozenset({"modules"})

MAX_CONST_LEN = 4096


def _builtin_exception_names() -> frozenset:
    """Collect Python exception class names via BaseException.__subclasses__() without module attribute lookup."""
    names = {"EnvironmentError", "IOError"}
    stack = [BaseException]
    while stack:
        cls = stack.pop()
        names.add(cls.__name__)
        stack.extend(cls.__subclasses__())
    return frozenset(names)


def _digits_exceed_limit(text: str) -> bool:
    """Return True if any contiguous ASCII digit run exceeds MAX_CONST_LEN or 12 digits."""
    run_len = 0
    val = 0
    for ch in text:
        if "0" <= ch <= "9":
            run_len += 1
            if run_len > 12:
                return True
            val = val * 10 + int(ch)
            if val > MAX_CONST_LEN:
                return True
        else:
            run_len = 0
            val = 0
    return False


def _has_large_format_width(spec_or_tmpl: str, mode: str = "spec") -> bool:
    """Reject oversized width/precision specifiers before calling %, .format(), or format_map()."""
    if len(spec_or_tmpl) > MAX_CONST_LEN:
        return True
    if mode == "spec":
        return len(spec_or_tmpl) > 64 or _digits_exceed_limit(spec_or_tmpl)
    if mode == "percent":
        i = 0
        n = len(spec_or_tmpl)
        while i < n:
            if spec_or_tmpl[i] != "%":
                i += 1
                continue
            i += 1
            if i >= n:
                break
            if spec_or_tmpl[i] == "%":
                i += 1
                continue
            if spec_or_tmpl[i] == "(":
                depth = 1
                i += 1
                while i < n and depth > 0:
                    if spec_or_tmpl[i] == "(":
                        depth += 1
                    elif spec_or_tmpl[i] == ")":
                        depth -= 1
                    i += 1
                if depth != 0:
                    return True
            spec_start = i
            while i < n and spec_or_tmpl[i] in "-+#0 .0123456789*hlL":
                i += 1
            if _digits_exceed_limit(spec_or_tmpl[spec_start:i]):
                return True
            if i < n:
                i += 1
        return False
    if mode == "brace":
        i = 0
        n = len(spec_or_tmpl)
        while i < n:
            ch = spec_or_tmpl[i]
            if ch == "{":
                if i + 1 < n and spec_or_tmpl[i + 1] == "{":
                    i += 2
                    continue
                depth = 1
                j = i + 1
                colon_pos = -1
                while j < n and depth > 0:
                    if spec_or_tmpl[j] == "{":
                        depth += 1
                    elif spec_or_tmpl[j] == "}":
                        depth -= 1
                    elif spec_or_tmpl[j] == ":" and depth == 1 and colon_pos == -1:
                        colon_pos = j
                    j += 1
                if colon_pos != -1 and _digits_exceed_limit(spec_or_tmpl[colon_pos + 1 : max(colon_pos + 1, j - 1)]):
                    return True
                i = j
            elif ch == "}" and i + 1 < n and spec_or_tmpl[i + 1] == "}":
                i += 2
            else:
                i += 1
        return False
    return _digits_exceed_limit(spec_or_tmpl)


def _has_large_fmt_arg(values) -> bool:
    """Return True if any integer or string operand could encode an oversized format width/precision."""
    for v in values:
        if isinstance(v, int) and not isinstance(v, bool) and abs(v) > MAX_CONST_LEN:
            return True
        if isinstance(v, str) and _digits_exceed_limit(v):
            return True
    return False


def _nested_brace_risk(tmpl: str) -> tuple:
    """Return (has_nested, has_compound_nested) for brace format templates."""
    has_nested = False
    has_compound = False
    i = 0
    n = len(tmpl)
    while i < n:
        if tmpl[i] == "{":
            if i + 1 < n and tmpl[i + 1] == "{":
                i += 2
                continue
            depth = 1
            j = i + 1
            nested_in_field = 0
            in_spec = False
            field_spec_digits = 0
            while j < n and depth > 0:
                ch = tmpl[j]
                if ch == "{":
                    depth += 1
                    nested_in_field += 1
                elif ch == "}":
                    depth -= 1
                elif ch == ":" and depth == 1 and not in_spec:
                    in_spec = True
                elif in_spec and depth == 1 and "0" <= ch <= "9":
                    field_spec_digits += 1
                j += 1
            if nested_in_field >= 1:
                has_nested = True
                if nested_in_field >= 2 or field_spec_digits > 0:
                    has_compound = True
            i = j
        elif tmpl[i] == "}" and i + 1 < n and tmpl[i + 1] == "}":
            i += 2
        else:
            i += 1
    return (has_nested, has_compound)


def _has_unsafe_nested_brace_args(tmpl: str, values) -> bool:
    """Return True if nested brace format spec args could produce an oversized width/precision."""
    has_nested, has_compound = _nested_brace_risk(tmpl)
    if not has_nested:
        return False
    if has_compound or _has_large_fmt_arg(values):
        return True
    return False


def _eval_const_int(node: ast.AST, const_ctx: dict = None, depth: int = 0):
    """Evaluate constant integer literals, single-bound int names, and bounded integer arithmetic."""
    if depth > 16:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, int) and not isinstance(node.value, bool):
        return node.value
    int_env = const_ctx.get("int") if const_ctx else None
    if int_env and isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in int_env:
        return int_env[node.id]
    if isinstance(node, ast.UnaryOp):
        operand = _eval_const_int(node.operand, const_ctx, depth + 1)
        if operand is not None:
            if isinstance(node.op, ast.USub):
                return -operand
            if isinstance(node.op, ast.UAdd):
                return +operand
    if isinstance(node, ast.BinOp) and isinstance(node.op, (ast.Add, ast.Sub, ast.Mult)):
        left = _eval_const_int(node.left, const_ctx, depth + 1)
        right = _eval_const_int(node.right, const_ctx, depth + 1)
        if left is not None and right is not None:
            if isinstance(node.op, ast.Add):
                res = left + right
            elif isinstance(node.op, ast.Sub):
                res = left - right
            else:
                if abs(left) > 10000 and abs(right) > 10000:
                    return None
                res = left * right
            if abs(res) <= 10000:
                return res
    return None


def _eval_const_bytes_seq(node: ast.AST, const_ctx: dict = None, depth: int = 0):
    """Evaluate a constant sequence of bytes (list/tuple/reversed)."""
    if depth > 16:
        return None
    if isinstance(node, (ast.List, ast.Tuple)):
        if len(node.elts) > MAX_CONST_LEN:
            return None
        items = []
        for elem in node.elts:
            val = _eval_const_bytes(elem, const_ctx, depth + 1)
            if val is None:
                return None
            items.append(val)
        return items
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords:
        if node.func.id == "reversed":
            arg_seq = _eval_const_bytes_seq(node.args[0], const_ctx, depth + 1)
            if arg_seq is not None:
                return list(reversed(arg_seq))
        elif node.func.id in ("list", "tuple"):
            return _eval_const_bytes_seq(node.args[0], const_ctx, depth + 1)
    return None


def _eval_const_bytes(node: ast.AST, const_ctx: dict = None, depth: int = 0):
    """Evaluate constant bytes literals, single-bound bytes names, encode(), concatenation/repetition, slices, and join."""
    if depth > 16:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, bytes):
        return node.value
    bytes_env = const_ctx.get("bytes") if const_ctx else None
    if bytes_env and isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in bytes_env:
        return bytes_env[node.id]
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _eval_const_bytes(node.left, const_ctx, depth + 1)
        right = _eval_const_bytes(node.right, const_ctx, depth + 1)
        if left is not None and right is not None and (len(left) + len(right)) <= MAX_CONST_LEN:
            return left + right
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
        left_b = _eval_const_bytes(node.left, const_ctx, depth + 1)
        right_i = _eval_const_int(node.right, const_ctx, depth + 1)
        if left_b is not None and right_i is not None and 0 <= right_i <= 256 and (len(left_b) * right_i) <= MAX_CONST_LEN:
            return left_b * right_i
        left_i = _eval_const_int(node.left, const_ctx, depth + 1)
        right_b = _eval_const_bytes(node.right, const_ctx, depth + 1)
        if left_i is not None and right_b is not None and 0 <= left_i <= 256 and (len(right_b) * left_i) <= MAX_CONST_LEN:
            return left_i * right_b
    if isinstance(node, ast.Subscript):
        base = _eval_const_bytes(node.value, const_ctx, depth + 1)
        if base is not None and isinstance(node.slice, ast.Slice):
            lower = None if node.slice.lower is None else _eval_const_int(node.slice.lower, const_ctx, depth + 1)
            upper = None if node.slice.upper is None else _eval_const_int(node.slice.upper, const_ctx, depth + 1)
            step = None if node.slice.step is None else _eval_const_int(node.slice.step, const_ctx, depth + 1)
            if (node.slice.lower is not None and lower is None) or (
                node.slice.upper is not None and upper is None
            ) or (node.slice.step is not None and step is None) or step == 0:
                return None
            try:
                return base[lower:upper:step]
            except (OverflowError, ValueError, MemoryError):
                return None
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr == "join" and len(node.args) == 1 and not node.keywords:
            base = _eval_const_bytes(node.func.value, const_ctx, depth + 1)
            if base is not None and len(base) <= MAX_CONST_LEN:
                items = _eval_const_bytes_seq(node.args[0], const_ctx, depth + 1)
                if items is not None:
                    if not items:
                        return b""
                    total_len = sum(len(x) for x in items) + len(base) * (len(items) - 1)
                    if total_len <= MAX_CONST_LEN:
                        try:
                            return base.join(items)
                        except MemoryError:
                            return None
        elif node.func.attr == "encode":
            if any(isinstance(a, ast.Starred) for a in node.args):
                return None
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "str":
                if not node.args:
                    return None
                src = _eval_const_str(node.args[0], const_ctx, depth + 1)
                enc_args = node.args[1:]
            else:
                src = _eval_const_str(node.func.value, const_ctx, depth + 1)
                enc_args = node.args
            if src is not None and len(src) <= MAX_CONST_LEN:
                enc = "utf-8"
                errors = "strict"
                if len(enc_args) > 2:
                    return None
                if len(enc_args) >= 1:
                    enc_val = _eval_const_str(enc_args[0], const_ctx, depth + 1)
                    if enc_val is None:
                        return None
                    enc = enc_val
                if len(enc_args) == 2:
                    err_val = _eval_const_str(enc_args[1], const_ctx, depth + 1)
                    if err_val is None:
                        return None
                    errors = err_val
                for kw in node.keywords:
                    if kw.arg == "encoding" and len(enc_args) < 1:
                        enc_val = _eval_const_str(kw.value, const_ctx, depth + 1)
                        if enc_val is None:
                            return None
                        enc = enc_val
                    elif kw.arg == "errors" and len(enc_args) < 2:
                        err_val = _eval_const_str(kw.value, const_ctx, depth + 1)
                        if err_val is None:
                            return None
                        errors = err_val
                    else:
                        return None
                try:
                    encoded = src.encode(enc, errors)
                except (LookupError, UnicodeEncodeError, TypeError, ValueError, OverflowError, MemoryError, RecursionError):
                    return None
                return encoded if isinstance(encoded, bytes) and len(encoded) <= MAX_CONST_LEN else None
    return None


def _eval_const_str_seq(node: ast.AST, const_ctx: dict = None, depth: int = 0):
    """Evaluate a constant sequence of strings (list/tuple/reversed/single-bound name)."""
    if depth > 16:
        return None
    seq_env = const_ctx.get("seq") if const_ctx else None
    if seq_env and isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in seq_env:
        return list(seq_env[node.id])
    if isinstance(node, (ast.List, ast.Tuple)):
        if len(node.elts) > MAX_CONST_LEN:
            return None
        items = []
        for elem in node.elts:
            val = _eval_const_str(elem, const_ctx, depth + 1)
            if val is None:
                return None
            items.append(val)
        return items
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and len(node.args) == 1 and not node.keywords:
        if node.func.id == "reversed":
            arg_str = _eval_const_str(node.args[0], const_ctx, depth + 1)
            if arg_str is not None and len(arg_str) <= MAX_CONST_LEN:
                return list(reversed(arg_str))
            arg_seq = _eval_const_str_seq(node.args[0], const_ctx, depth + 1)
            if arg_seq is not None:
                return list(reversed(arg_seq))
        elif node.func.id in ("list", "tuple"):
            arg_str = _eval_const_str(node.args[0], const_ctx, depth + 1)
            if arg_str is not None and len(arg_str) <= MAX_CONST_LEN:
                return list(arg_str)
            arg_seq = _eval_const_str_seq(node.args[0], const_ctx, depth + 1)
            if arg_seq is not None:
                return arg_seq
    return None


def _eval_const_str_dict(node: ast.AST, const_ctx: dict = None, depth: int = 0):
    """Evaluate a constant dict mapping strings to strings (literal or single-bound name)."""
    if depth > 16:
        return None
    dict_env = const_ctx.get("dict") if const_ctx else None
    if dict_env and isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in dict_env:
        return dict(dict_env[node.id])
    if isinstance(node, ast.Dict):
        if len(node.keys) > 256:
            return None
        mapping = {}
        for k_node, v_node in zip(node.keys, node.values):
            if k_node is None:
                return None
            k_val = _eval_const_str(k_node, const_ctx, depth + 1)
            v_val = _eval_const_str(v_node, const_ctx, depth + 1)
            if k_val is None or v_val is None:
                return None
            mapping[k_val] = v_val
        return mapping
    return None


def _eval_const_fmt_arg(node: ast.AST, const_ctx: dict = None, depth: int = 0):
    """Evaluate a constant string or integer operand for safe string formatting."""
    if depth > 16:
        return None
    s_val = _eval_const_str(node, const_ctx, depth + 1)
    if s_val is not None:
        return s_val
    return _eval_const_int(node, const_ctx, depth + 1)


def _eval_const_scalar(node: ast.AST, const_ctx: dict = None, depth: int = 0):
    """Evaluate a constant scalar for conditional/boolean string selection."""
    if depth > 16:
        return (False, None)
    if isinstance(node, ast.Constant) and (node.value is None or isinstance(node.value, (bool, int, str))):
        return (True, node.value)
    s_val = _eval_const_str(node, const_ctx, depth + 1)
    if s_val is not None:
        return (True, s_val)
    i_val = _eval_const_int(node, const_ctx, depth + 1)
    if i_val is not None:
        return (True, i_val)
    return (False, None)


def _safe_join_str(sep: str, items_or_str):
    """Bounded str.join() returning None if output would exceed MAX_CONST_LEN."""
    if len(sep) > MAX_CONST_LEN:
        return None
    if isinstance(items_or_str, str):
        n = len(items_or_str)
        if n == 0:
            return ""
        total_len = n + len(sep) * (n - 1)
        if total_len > MAX_CONST_LEN:
            return None
        try:
            res = sep.join(items_or_str)
        except MemoryError:
            return None
        return res if len(res) <= MAX_CONST_LEN else None
    n = len(items_or_str)
    if n == 0:
        return ""
    total_len = sum(len(x) for x in items_or_str) + len(sep) * (n - 1)
    if total_len > MAX_CONST_LEN:
        return None
    try:
        res = sep.join(items_or_str)
    except MemoryError:
        return None
    return res if len(res) <= MAX_CONST_LEN else None


def _eval_json_loads_call(node: ast.Call, const_ctx: dict, depth: int):
    """Safely evaluate constant json.loads(...) calls with bounded output length."""
    json_arg = None
    if len(node.args) == 1 and not isinstance(node.args[0], ast.Starred):
        json_arg = node.args[0]
    elif not node.args:
        for kw in node.keywords:
            if kw.arg == "s":
                json_arg = kw.value
                break
    if json_arg is None:
        return None
    raw_json = _eval_const_str(json_arg, const_ctx, depth + 1)
    if raw_json is None:
        raw_json = _eval_const_bytes(json_arg, const_ctx, depth + 1)
    if raw_json is None or len(raw_json) > MAX_CONST_LEN:
        return None
    try:
        parsed = json.loads(raw_json)
    except (json.JSONDecodeError, ValueError, TypeError, OverflowError, MemoryError, RecursionError):
        return None
    if isinstance(parsed, str):
        return parsed if len(parsed) <= MAX_CONST_LEN else None
    if isinstance(parsed, (list, dict)):
        try:
            dumped = json.dumps(parsed, ensure_ascii=False)
        except (ValueError, TypeError, OverflowError, MemoryError, RecursionError):
            return None
        return dumped if len(dumped) <= MAX_CONST_LEN else None
    return None


def _safe_format_str(base: str, arg_nodes: list, kw_nodes: list, const_ctx: dict, depth: int, prefix_args=None):
    """Bounded str.format() with oversized width, nested brace, and OverflowError guards."""
    if len(base) > MAX_CONST_LEN or _has_large_format_width(base, mode="brace"):
        return None
    fmt_args = list(prefix_args) if prefix_args else []
    for arg in arg_nodes:
        if isinstance(arg, ast.Starred):
            starred_seq = _eval_const_str_seq(arg.value, const_ctx, depth + 1)
            if starred_seq is None:
                return None
            fmt_args.extend(starred_seq)
        else:
            ev = _eval_const_fmt_arg(arg, const_ctx, depth + 1)
            if ev is None:
                return None
            fmt_args.append(ev)
    fmt_kwargs = {}
    for kw in kw_nodes:
        if kw.arg is None:
            kw_map = _eval_const_str_dict(kw.value, const_ctx, depth + 1)
            if kw_map is None:
                return None
            fmt_kwargs.update(kw_map)
        else:
            ev = _eval_const_fmt_arg(kw.value, const_ctx, depth + 1)
            if ev is None:
                return None
            fmt_kwargs[kw.arg] = ev
    all_vals = list(fmt_args) + list(fmt_kwargs.values())
    if _has_unsafe_nested_brace_args(base, all_vals):
        return None
    try:
        res = base.format(*fmt_args, **fmt_kwargs)
    except (AttributeError, IndexError, KeyError, ValueError, TypeError, OverflowError, MemoryError, RecursionError):
        return None
    return res if len(res) <= MAX_CONST_LEN else None


def _safe_format_map_str(base: str, map_node: ast.AST, const_ctx: dict, depth: int):
    """Bounded str.format_map() with oversized width, nested brace, and OverflowError guards."""
    if len(base) > MAX_CONST_LEN or _has_large_format_width(base, mode="brace"):
        return None
    mapping = None
    if isinstance(map_node, ast.Dict):
        if len(map_node.keys) > 256:
            return None
        mapping = {}
        for k_node, v_node in zip(map_node.keys, map_node.values):
            if k_node is None:
                return None
            k_val = _eval_const_str(k_node, const_ctx, depth + 1)
            v_val = _eval_const_fmt_arg(v_node, const_ctx, depth + 1)
            if k_val is None or v_val is None:
                return None
            mapping[k_val] = v_val
    else:
        mapping = _eval_const_str_dict(map_node, const_ctx, depth + 1)
    if mapping is None:
        return None
    if _has_unsafe_nested_brace_args(base, mapping.values()):
        return None
    try:
        res = base.format_map(mapping)
    except (AttributeError, IndexError, KeyError, ValueError, TypeError, OverflowError, MemoryError, RecursionError):
        return None
    return res if len(res) <= MAX_CONST_LEN else None


def _safe_replace_str(base: str, arg_nodes: list, const_ctx: dict, depth: int):
    """Bounded str.replace() with clamped count and OverflowError/MemoryError guards."""
    if len(base) > MAX_CONST_LEN or len(arg_nodes) not in (2, 3):
        return None
    old_s = _eval_const_str(arg_nodes[0], const_ctx, depth + 1)
    new_s = _eval_const_str(arg_nodes[1], const_ctx, depth + 1)
    if old_s is None or new_s is None:
        return None
    cnt = -1
    if len(arg_nodes) == 3:
        cnt = _eval_const_int(arg_nodes[2], const_ctx, depth + 1)
        if cnt is None:
            return None
        cnt = -1 if cnt < 0 else min(cnt, len(base) + 1)
    if old_s == "":
        max_ins = len(base) + 1
        ins = min(max_ins, cnt) if cnt >= 0 else max_ins
        out_len = len(base) + ins * len(new_s)
    else:
        occ = base.count(old_s)
        if cnt >= 0:
            occ = min(occ, cnt)
        out_len = len(base) + occ * (len(new_s) - len(old_s))
    if out_len > MAX_CONST_LEN:
        return None
    try:
        res = base.replace(old_s, new_s) if len(arg_nodes) == 2 else base.replace(old_s, new_s, cnt)
    except (OverflowError, ValueError, TypeError, MemoryError):
        return None
    return res if len(res) <= MAX_CONST_LEN else None


def _eval_const_str(node: ast.AST, const_ctx: dict = None, depth: int = 0):
    """Evaluate constant string literals and bounded pure constant string assembly expressions."""
    if depth > 16:
        return None
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    str_env = const_ctx.get("str") if const_ctx else None
    if str_env and isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in str_env:
        return str_env[node.id]
    if isinstance(node, ast.BinOp):
        if isinstance(node.op, ast.Add):
            left = _eval_const_str(node.left, const_ctx, depth + 1)
            right = _eval_const_str(node.right, const_ctx, depth + 1)
            if left is not None and right is not None and (len(left) + len(right)) <= MAX_CONST_LEN:
                return left + right
        elif isinstance(node.op, ast.Mult):
            left_s = _eval_const_str(node.left, const_ctx, depth + 1)
            right_i = _eval_const_int(node.right, const_ctx, depth + 1)
            if left_s is not None and right_i is not None and 0 <= right_i <= 256 and (len(left_s) * right_i) <= MAX_CONST_LEN:
                return left_s * right_i
            left_i = _eval_const_int(node.left, const_ctx, depth + 1)
            right_s = _eval_const_str(node.right, const_ctx, depth + 1)
            if left_i is not None and right_s is not None and 0 <= left_i <= 256 and (len(right_s) * left_i) <= MAX_CONST_LEN:
                return left_i * right_s
        elif isinstance(node.op, ast.Mod):
            tmpl = _eval_const_str(node.left, const_ctx, depth + 1)
            if tmpl is not None and not _has_large_format_width(tmpl, mode="percent"):
                if isinstance(node.right, ast.Tuple):
                    vals = []
                    for elem in node.right.elts:
                        ev = _eval_const_fmt_arg(elem, const_ctx, depth + 1)
                        if ev is None:
                            return None
                        vals.append(ev)
                    if "*" in tmpl and _has_large_fmt_arg(vals):
                        return None
                    try:
                        res = tmpl % tuple(vals)
                    except (TypeError, ValueError, OverflowError, MemoryError, RecursionError):
                        return None
                    return res if len(res) <= MAX_CONST_LEN else None
                if isinstance(node.right, ast.Dict):
                    if len(node.right.keys) > 256:
                        return None
                    mapping = {}
                    for k_node, v_node in zip(node.right.keys, node.right.values):
                        if k_node is None:
                            return None
                        k_val = _eval_const_str(k_node, const_ctx, depth + 1)
                        v_val = _eval_const_fmt_arg(v_node, const_ctx, depth + 1)
                        if k_val is None or v_val is None:
                            return None
                        mapping[k_val] = v_val
                    if "*" in tmpl and _has_large_fmt_arg(mapping.values()):
                        return None
                    try:
                        res = tmpl % mapping
                    except (TypeError, ValueError, KeyError, OverflowError, MemoryError, RecursionError):
                        return None
                    return res if len(res) <= MAX_CONST_LEN else None
                named_map = _eval_const_str_dict(node.right, const_ctx, depth + 1)
                if named_map is not None:
                    if "*" in tmpl and _has_large_fmt_arg(named_map.values()):
                        return None
                    try:
                        res = tmpl % named_map
                    except (TypeError, ValueError, KeyError, OverflowError, MemoryError, RecursionError):
                        return None
                    return res if len(res) <= MAX_CONST_LEN else None
                single = _eval_const_fmt_arg(node.right, const_ctx, depth + 1)
                if single is not None:
                    if "*" in tmpl and _has_large_fmt_arg([single]):
                        return None
                    try:
                        res = tmpl % single
                    except (TypeError, ValueError, OverflowError, MemoryError, RecursionError):
                        return None
                    return res if len(res) <= MAX_CONST_LEN else None
    if isinstance(node, ast.JoinedStr):
        parts = []
        total_len = 0
        for val in node.values:
            if isinstance(val, ast.Constant) and isinstance(val.value, str):
                part = val.value
            elif isinstance(val, ast.FormattedValue):
                inner = _eval_const_fmt_arg(val.value, const_ctx, depth + 1)
                if inner is None:
                    return None
                try:
                    if val.conversion == -1:
                        conv_val = inner
                    elif val.conversion == 115:
                        conv_val = str(inner)
                    elif val.conversion == 114:
                        conv_val = repr(inner)
                    elif val.conversion == 97:
                        conv_val = f"{inner!a}"
                    else:
                        return None
                    if val.format_spec is None:
                        part = str(conv_val)
                    else:
                        spec = _eval_const_str(val.format_spec, const_ctx, depth + 1)
                        if spec is None or "{" in spec or "}" in spec or _has_large_format_width(spec, mode="spec"):
                            return None
                        part = ("{:" + spec + "}").format(conv_val)
                except (AttributeError, IndexError, KeyError, ValueError, TypeError, OverflowError, MemoryError, RecursionError):
                    return None
            else:
                return None
            total_len += len(part)
            if total_len > MAX_CONST_LEN:
                return None
            parts.append(part)
        return "".join(parts)
    if isinstance(node, ast.Subscript):
        base = _eval_const_str(node.value, const_ctx, depth + 1)
        if base is not None:
            if isinstance(node.slice, ast.Slice):
                lower = None if node.slice.lower is None else _eval_const_int(node.slice.lower, const_ctx, depth + 1)
                upper = None if node.slice.upper is None else _eval_const_int(node.slice.upper, const_ctx, depth + 1)
                step = None if node.slice.step is None else _eval_const_int(node.slice.step, const_ctx, depth + 1)
                if (node.slice.lower is not None and lower is None) or (
                    node.slice.upper is not None and upper is None
                ) or (node.slice.step is not None and step is None) or step == 0:
                    return None
                try:
                    return base[lower:upper:step]
                except (OverflowError, ValueError, MemoryError):
                    return None
            idx = _eval_const_int(node.slice, const_ctx, depth + 1)
            if idx is not None and -len(base) <= idx < len(base):
                return base[idx]
        elif not isinstance(node.slice, ast.Slice):
            seq = _eval_const_str_seq(node.value, const_ctx, depth + 1)
            if seq is not None:
                idx = _eval_const_int(node.slice, const_ctx, depth + 1)
                if idx is not None and -len(seq) <= idx < len(seq):
                    return seq[idx]
            mapping = _eval_const_str_dict(node.value, const_ctx, depth + 1)
            if mapping is not None:
                key = _eval_const_str(node.slice, const_ctx, depth + 1)
                if key is not None and key in mapping:
                    return mapping[key]
    if isinstance(node, ast.IfExp):
        ok_cond, cond_val = _eval_const_scalar(node.test, const_ctx, depth + 1)
        if ok_cond:
            branch = node.body if cond_val else node.orelse
            return _eval_const_str(branch, const_ctx, depth + 1)
    if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.Or, ast.And)):
        evaluated = []
        for elem in node.values:
            ok_elem, elem_val = _eval_const_scalar(elem, const_ctx, depth + 1)
            if not ok_elem:
                return None
            evaluated.append(elem_val)
        if not evaluated:
            return None
        chosen = evaluated[-1]
        if isinstance(node.op, ast.Or):
            for elem_val in evaluated:
                if elem_val:
                    chosen = elem_val
                    break
        else:
            for elem_val in evaluated:
                if not elem_val:
                    chosen = elem_val
                    break
        if isinstance(chosen, str):
            return chosen
    if isinstance(node, ast.Call):
        json_loads_aliases = const_ctx.get("json_loads") if const_ctx else None
        if json_loads_aliases and isinstance(node.func, ast.Name) and node.func.id in json_loads_aliases:
            return _eval_json_loads_call(node, const_ctx, depth)
        if isinstance(node.func, ast.Attribute):
            method = node.func.attr
            if method == "loads":
                return _eval_json_loads_call(node, const_ctx, depth)
            if method == "decode":
                raw = _eval_const_bytes(node.func.value, const_ctx, depth + 1)
                if raw is not None and len(raw) <= MAX_CONST_LEN:
                    enc = "utf-8"
                    errors = "strict"
                    if len(node.args) > 2 or any(isinstance(a, ast.Starred) for a in node.args):
                        return None
                    if len(node.args) >= 1:
                        enc_val = _eval_const_str(node.args[0], const_ctx, depth + 1)
                        if enc_val is None:
                            return None
                        enc = enc_val
                    if len(node.args) == 2:
                        err_val = _eval_const_str(node.args[1], const_ctx, depth + 1)
                        if err_val is None:
                            return None
                        errors = err_val
                    for kw in node.keywords:
                        if kw.arg == "encoding" and len(node.args) < 1:
                            enc_val = _eval_const_str(kw.value, const_ctx, depth + 1)
                            if enc_val is None:
                                return None
                            enc = enc_val
                        elif kw.arg == "errors" and len(node.args) < 2:
                            err_val = _eval_const_str(kw.value, const_ctx, depth + 1)
                            if err_val is None:
                                return None
                            errors = err_val
                        else:
                            return None
                    try:
                        decoded = raw.decode(enc, errors)
                    except (LookupError, UnicodeDecodeError, TypeError, ValueError, OverflowError, MemoryError, RecursionError):
                        return None
                    return decoded if isinstance(decoded, str) and len(decoded) <= MAX_CONST_LEN else None
            if isinstance(node.func.value, ast.Name) and node.func.value.id == "str":
                if method == "join" and len(node.args) == 2 and not node.keywords:
                    sep = _eval_const_str(node.args[0], const_ctx, depth + 1)
                    if sep is not None:
                        items = _eval_const_str_seq(node.args[1], const_ctx, depth + 1)
                        if items is not None:
                            return _safe_join_str(sep, items)
                        single_str = _eval_const_str(node.args[1], const_ctx, depth + 1)
                        if single_str is not None:
                            return _safe_join_str(sep, single_str)
                elif method == "format" and len(node.args) >= 1:
                    if isinstance(node.args[0], ast.Starred):
                        starred_seq = _eval_const_str_seq(node.args[0].value, const_ctx, depth + 1)
                        if starred_seq:
                            return _safe_format_str(
                                starred_seq[0], node.args[1:], node.keywords, const_ctx, depth, prefix_args=starred_seq[1:]
                            )
                    else:
                        base_u = _eval_const_str(node.args[0], const_ctx, depth + 1)
                        if base_u is not None:
                            return _safe_format_str(base_u, node.args[1:], node.keywords, const_ctx, depth)
                elif method == "format_map" and len(node.args) == 2 and not node.keywords:
                    base_u = _eval_const_str(node.args[0], const_ctx, depth + 1)
                    if base_u is not None:
                        return _safe_format_map_str(base_u, node.args[1], const_ctx, depth)
                elif method == "replace" and not node.keywords and len(node.args) in (3, 4):
                    base_u = _eval_const_str(node.args[0], const_ctx, depth + 1)
                    if base_u is not None:
                        return _safe_replace_str(base_u, node.args[1:], const_ctx, depth)
            base = _eval_const_str(node.func.value, const_ctx, depth + 1)
            if base is not None and len(base) <= MAX_CONST_LEN:
                if method == "join" and len(node.args) == 1 and not node.keywords:
                    items = _eval_const_str_seq(node.args[0], const_ctx, depth + 1)
                    if items is not None:
                        return _safe_join_str(base, items)
                    single_str = _eval_const_str(node.args[0], const_ctx, depth + 1)
                    if single_str is not None:
                        return _safe_join_str(base, single_str)
                elif method == "format":
                    return _safe_format_str(base, node.args, node.keywords, const_ctx, depth)
                elif method == "format_map" and len(node.args) == 1 and not node.keywords:
                    return _safe_format_map_str(base, node.args[0], const_ctx, depth)
                elif method == "replace" and not node.keywords and len(node.args) in (2, 3):
                    return _safe_replace_str(base, node.args, const_ctx, depth)
                elif method in ("lower", "upper") and not node.args and not node.keywords:
                    return base.lower() if method == "lower" else base.upper()
                elif method in ("strip", "lstrip", "rstrip") and not node.keywords and len(node.args) <= 1:
                    chars = None if not node.args else _eval_const_str(node.args[0], const_ctx, depth + 1)
                    if node.args and chars is None:
                        return None
                    if method == "strip":
                        return base.strip(chars)
                    if method == "lstrip":
                        return base.lstrip(chars)
                    return base.rstrip(chars)
                elif method in ("removeprefix", "removesuffix") and len(node.args) == 1 and not node.keywords:
                    affix = _eval_const_str(node.args[0], const_ctx, depth + 1)
                    if affix is not None:
                        return base.removeprefix(affix) if method == "removeprefix" else base.removesuffix(affix)
    return None


def _collect_file_ast_context(tree: ast.AST) -> tuple:
    """Collect module/builtin aliases and single-assignment constant bindings for a parsed module."""
    builtins_aliases = set()
    sys_aliases = set()
    json_aliases = set()
    json_loads_aliases = set()
    bytes_aliases = {"bytes", "bytearray"}
    type_aliases = {"type"}
    getattr_aliases = {"getattr"}
    bind_counts = {}
    assign_nodes = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                bound = alias.asname or alias.name.split(".")[0]
                bind_counts[bound] = bind_counts.get(bound, 0) + 1
                if alias.name == "builtins":
                    builtins_aliases.add(bound)
                elif alias.name == "sys":
                    sys_aliases.add(bound)
                elif alias.name == "json":
                    json_aliases.add(bound)
        elif isinstance(node, ast.ImportFrom):
            for alias in node.names:
                if alias.name != "*":
                    bound = alias.asname or alias.name
                    bind_counts[bound] = bind_counts.get(bound, 0) + 1
                    if node.module == "json" and alias.name == "loads":
                        json_loads_aliases.add(bound)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            bind_counts[node.id] = bind_counts.get(node.id, 0) + 1
        elif isinstance(node, ast.arg):
            bind_counts[node.arg] = bind_counts.get(node.arg, 0) + 1
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            bind_counts[node.name] = bind_counts.get(node.name, 0) + 1
        elif isinstance(node, ast.Assign):
            assign_nodes.append((node.targets, node.value))
        elif isinstance(node, ast.AnnAssign) and node.value is not None:
            assign_nodes.append(([node.target], node.value))

    alias_sets = (
        builtins_aliases,
        sys_aliases,
        json_aliases,
        json_loads_aliases,
        bytes_aliases,
        type_aliases,
        getattr_aliases,
    )
    for _ in range(3):
        changed = False
        for targets, value in assign_nodes:
            if isinstance(value, ast.Name):
                for tgt in targets:
                    if isinstance(tgt, ast.Name):
                        for alias_set in alias_sets:
                            if value.id in alias_set and tgt.id not in alias_set:
                                alias_set.add(tgt.id)
                                changed = True
            elif (
                isinstance(value, ast.Attribute)
                and isinstance(value.value, ast.Name)
                and value.value.id in json_aliases
                and value.attr == "loads"
            ):
                for tgt in targets:
                    if isinstance(tgt, ast.Name) and tgt.id not in json_loads_aliases:
                        json_loads_aliases.add(tgt.id)
                        changed = True
        if not changed:
            break

    str_env = {}
    seq_env = {}
    dict_env = {}
    bytes_env = {}
    int_env = {}
    const_ctx = {
        "str": str_env,
        "seq": seq_env,
        "dict": dict_env,
        "bytes": bytes_env,
        "int": int_env,
        "json_loads": json_loads_aliases,
    }

    def _bind_const(name: str, val_node: ast.AST) -> bool:
        if bind_counts.get(name, 0) != 1:
            return False
        did_change = False
        if name not in int_env:
            i_val = _eval_const_int(val_node, const_ctx)
            if i_val is not None:
                int_env[name] = i_val
                did_change = True
        if name not in bytes_env:
            b_val = _eval_const_bytes(val_node, const_ctx)
            if b_val is not None and len(b_val) <= MAX_CONST_LEN:
                bytes_env[name] = b_val
                did_change = True
        if name not in str_env:
            s_val = _eval_const_str(val_node, const_ctx)
            if s_val is not None and len(s_val) <= MAX_CONST_LEN:
                str_env[name] = s_val
                did_change = True
        if name not in seq_env:
            q_val = _eval_const_str_seq(val_node, const_ctx)
            if q_val is not None:
                seq_env[name] = q_val
                did_change = True
        if name not in dict_env:
            d_val = _eval_const_str_dict(val_node, const_ctx)
            if d_val is not None:
                dict_env[name] = d_val
                did_change = True
        return did_change

    for _ in range(4):
        changed = False
        for targets, value in assign_nodes:
            for tgt in targets:
                if isinstance(tgt, ast.Name):
                    if _bind_const(tgt.id, value):
                        changed = True
                elif (
                    isinstance(tgt, (ast.Tuple, ast.List))
                    and isinstance(value, (ast.Tuple, ast.List))
                    and len(tgt.elts) == len(value.elts)
                ):
                    for sub_t, sub_v in zip(tgt.elts, value.elts):
                        if isinstance(sub_t, ast.Name) and _bind_const(sub_t.id, sub_v):
                            changed = True
        if not changed:
            break

    return (
        builtins_aliases,
        sys_aliases,
        bytes_aliases,
        type_aliases,
        getattr_aliases,
        const_ctx,
    )


def _is_allowed_bytes_name_use(node: ast.Name, parent_map: dict) -> bool:
    """Allow bytes Name(Load) only in type annotations or isinstance(..., bytes) checks."""
    parent = parent_map.get(node)
    if isinstance(parent, ast.arg) and parent.annotation is node:
        return True
    if isinstance(parent, ast.AnnAssign) and parent.annotation is node:
        return True
    if isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef)) and parent.returns is node:
        return True
    if (
        isinstance(parent, ast.Call)
        and isinstance(parent.func, ast.Name)
        and parent.func.id == "isinstance"
        and len(parent.args) == 2
        and parent.args[1] is node
        and not parent.keywords
    ):
        return True
    if isinstance(parent, ast.Tuple):
        grand = parent_map.get(parent)
        if (
            isinstance(grand, ast.Call)
            and isinstance(grand.func, ast.Name)
            and grand.func.id == "isinstance"
            and len(grand.args) == 2
            and grand.args[1] is parent
            and not grand.keywords
        ):
            return True
    return False


def _scan_tests_ast_hygiene(tests_dir: Path, runtime_tokens: list) -> list:
    """Allowlist-based AST hygiene scan over tests/**/*.py with zero forbidden literals or self-exemptions."""
    all_builtin_names = frozenset(dir(builtins))
    exc_names = _builtin_exception_names()
    disallowed_builtin_names = all_builtin_names - exc_names - ALLOWED_TEST_BUILTINS - ALLOWED_MODULE_DUNDERS
    disallowed_bytes_attrs = frozenset(
        a
        for a in (frozenset(dir(b"")) - frozenset(dir("")) - ALLOWED_BYTES_LITERAL_ATTRS)
        if not (a.startswith("__") and a.endswith("__"))
    )
    base_dir = tests_dir.resolve().parent
    hits = []
    for py_path in sorted(tests_dir.rglob("*.py")):
        if not py_path.is_file():
            continue
        rel = py_path.resolve().relative_to(base_dir).as_posix()
        try:
            tree = ast.parse(py_path.read_text(encoding="utf-8", errors="ignore"), filename=rel)
        except (SyntaxError, ValueError, RecursionError) as exc:
            err_line = getattr(exc, "lineno", 0) or 0
            hits.append(f"{rel}:{err_line} syntax error: {exc}")
            continue

        parent_map = {}
        for parent_node in ast.walk(tree):
            for child_node in ast.iter_child_nodes(parent_node):
                parent_map[child_node] = parent_node

        (
            builtins_aliases,
            sys_aliases,
            bytes_aliases,
            type_aliases,
            getattr_aliases,
            const_ctx,
        ) = _collect_file_ast_context(tree)

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top not in ALLOWED_TEST_IMPORTS or (top == "json" and alias.name != "json"):
                        hits.append(f"{rel}:{node.lineno} disallowed import '{alias.name}'")
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    top = node.module.split(".")[0]
                    if top == "builtins" or top not in ALLOWED_TEST_IMPORTS:
                        hits.append(f"{rel}:{node.lineno} disallowed from-import '{node.module}'")
                    elif top == "sys":
                        for alias in node.names:
                            if alias.name not in ALLOWED_SYS_ATTRS:
                                hits.append(f"{rel}:{node.lineno} disallowed from-import 'sys.{alias.name}'")
                    elif top == "ast":
                        for alias in node.names:
                            if alias.name in ("*", "literal_eval"):
                                hits.append(f"{rel}:{node.lineno} disallowed from-import 'ast.{alias.name}'")
                    elif top == "json":
                        for alias in node.names:
                            if node.module != "json" or alias.name not in ("JSONDecodeError", "dumps", "loads"):
                                hits.append(f"{rel}:{node.lineno} disallowed from-import '{node.module}.{alias.name}'")
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                parent = parent_map.get(node)
                if node.id == "__builtins__":
                    hits.append(f"{rel}:{node.lineno} disallowed builtin reference '__builtins__'")
                elif node.id in disallowed_builtin_names:
                    hits.append(f"{rel}:{node.lineno} disallowed builtin reference '{node.id}'")
                if node.id in builtins_aliases:
                    if not (
                        isinstance(parent, ast.Call)
                        and isinstance(parent.func, ast.Name)
                        and parent.func.id == "dir"
                        and len(parent.args) == 1
                        and parent.args[0] is node
                        and not parent.keywords
                    ):
                        hits.append(f"{rel}:{node.lineno} disallowed builtins reference '{node.id}'")
                if node.id in sys_aliases:
                    if not (
                        isinstance(parent, ast.Attribute)
                        and parent.value is node
                        and parent.attr in ALLOWED_SYS_ATTRS
                    ):
                        hits.append(f"{rel}:{node.lineno} disallowed sys reference '{node.id}'")
                if node.id in type_aliases:
                    grand = parent_map.get(parent)
                    if not (
                        isinstance(parent, ast.Call)
                        and parent.func is node
                        and len(parent.args) == 1
                        and not parent.keywords
                        and not isinstance(parent.args[0], ast.Starred)
                        and isinstance(grand, ast.Attribute)
                        and grand.value is parent
                        and grand.attr == "__name__"
                    ):
                        hits.append(f"{rel}:{node.lineno} disallowed type() usage '{node.id}'")
                if node.id in bytes_aliases and not _is_allowed_bytes_name_use(node, parent_map):
                    hits.append(f"{rel}:{node.lineno} disallowed bytes reference '{node.id}'")
                if node.id in getattr_aliases:
                    if not (isinstance(parent, ast.Call) and parent.func is node):
                        hits.append(f"{rel}:{node.lineno} disallowed getattr reference '{node.id}'")
            elif isinstance(node, ast.Attribute):
                if node.attr.startswith("__") and node.attr.endswith("__") and node.attr not in ALLOWED_DUNDER_ATTRS:
                    hits.append(f"{rel}:{node.lineno} disallowed dunder attribute '{node.attr}'")
                if node.attr in DISALLOWED_ATTR_NAMES:
                    hits.append(f"{rel}:{node.lineno} disallowed attribute '{node.attr}'")
                if node.attr in disallowed_bytes_attrs:
                    hits.append(f"{rel}:{node.lineno} disallowed bytes attribute '{node.attr}'")
                if _eval_const_bytes(node.value, const_ctx) is not None and node.attr not in ALLOWED_BYTES_LITERAL_ATTRS:
                    hits.append(f"{rel}:{node.lineno} disallowed bytes attribute '{node.attr}'")
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in getattr_aliases:
                    if (
                        any(isinstance(a, ast.Starred) for a in node.args)
                        or any(kw.arg is None for kw in node.keywords)
                        or len(node.args) < 2
                    ):
                        hits.append(f"{rel}:{node.lineno} disallowed dynamic getattr() call")
                    else:
                        arg0 = node.args[0]
                        if (
                            isinstance(arg0, ast.Name)
                            and arg0.id in (builtins_aliases | sys_aliases | bytes_aliases)
                        ) or _eval_const_bytes(arg0, const_ctx) is not None or (
                            isinstance(arg0, ast.Call)
                            and isinstance(arg0.func, ast.Name)
                            and arg0.func.id in type_aliases
                        ):
                            hits.append(f"{rel}:{node.lineno} disallowed getattr() target")
                        attr_val = _eval_const_str(node.args[1], const_ctx)
                        if attr_val is not None:
                            if (
                                (attr_val.startswith("__") and attr_val.endswith("__") and attr_val not in ALLOWED_DUNDER_ATTRS)
                                or (attr_val in DISALLOWED_DYNAMIC_ATTRS)
                                or (attr_val in disallowed_builtin_names)
                                or (attr_val in disallowed_bytes_attrs)
                            ):
                                hits.append(f"{rel}:{node.lineno} disallowed getattr() attribute '{attr_val}'")
            const_val = _eval_const_str(node, const_ctx)
            if const_val is not None:
                for token in runtime_tokens:
                    if token in const_val:
                        hits.append(f"{rel}:{getattr(node, 'lineno', 0)} constant string contains '{token}'")
            const_bytes = _eval_const_bytes(node, const_ctx)
            if const_bytes is not None:
                for token in runtime_tokens:
                    if token.encode("utf-8") in const_bytes:
                        hits.append(f"{rel}:{getattr(node, 'lineno', 0)} constant bytes contains '{token}'")
    return hits

TIER_MODULES = {
    1: test_tier1_features,
    2: test_tier2_negative,
    3: test_tier3_combinations,
    4: test_tier4_scenarios,
    5: test_tier5_adversarial,
}

WAVE_FEATURES = {
    "1": frozenset({"F1", "F2", "F3", "F4", "F5", "F6"}),
    "all": None,
}


def discover_test_records(tier_filter: str = "all", only_ids=None, wave_filter: str = "all") -> list:
    """Discover registered unittest test methods across requested tier(s) and milestone wave."""
    selected_tiers = [1, 2, 3, 4, 5] if tier_filter == "all" else [int(tier_filter)]
    only_set = set(only_ids) if only_ids is not None else None
    allowed_features = WAVE_FEATURES.get(wave_filter)
    records = []

    for tier_num in selected_tiers:
        mod = TIER_MODULES[tier_num]
        t5_seq = 0
        for name in sorted(dir(mod)):
            cls = getattr(mod, name)
            try:
                is_tc = issubclass(cls, unittest.TestCase)
            except TypeError:
                continue
            if not is_tc or cls.__module__ != mod.__name__:
                continue
            for method_name in sorted(dir(cls)):
                if not method_name.startswith("test_"):
                    continue
                fn = getattr(cls, method_name)
                if not callable(fn):
                    continue
                t5_seq += 1
                t_tier = int(getattr(fn, "_e2e_tier", tier_num))
                t_feat = str(getattr(fn, "_e2e_feature", f"T{tier_num}"))
                t_id = str(getattr(fn, "_e2e_id", f"T{tier_num}-ADV-{t5_seq:02d}"))
                if allowed_features is not None and t_feat not in allowed_features:
                    continue
                if only_set is not None and t_id not in only_set:
                    continue
                records.append(
                    {
                        "id": t_id,
                        "name": f"{cls.__name__}.{method_name}",
                        "method_name": method_name,
                        "cls": cls,
                        "tier": t_tier,
                        "feature": t_feat,
                    }
                )
    records.sort(key=lambda r: (r["tier"], r["id"], r["name"]))
    return records


def execute_single_record(record: dict) -> dict:
    """Execute one unittest TestCase method cleanly and capture timing & status."""
    instance = record["cls"](record["method_name"])
    result = unittest.TestResult()
    t0 = time.perf_counter()
    buf_out, buf_err = io.StringIO(), io.StringIO()
    old_out, old_err = sys.stdout, sys.stderr
    try:
        sys.stdout, sys.stderr = buf_out, buf_err
        instance.run(result)
    except Exception:
        duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        return {
            "id": record["id"],
            "name": record["name"],
            "tier": record["tier"],
            "feature": record["feature"],
            "status": "ERROR",
            "duration_ms": duration_ms,
            "message": traceback.format_exc().strip(),
        }
    finally:
        sys.stdout, sys.stderr = old_out, old_err

    duration_ms = round((time.perf_counter() - t0) * 1000.0, 2)
    if result.errors:
        status = "ERROR"
        message = result.errors[0][1].strip()
    elif result.failures:
        status = "FAIL"
        message = result.failures[0][1].strip()
    else:
        status = "PASS"
        message = ""

    return {
        "id": record["id"],
        "name": record["name"],
        "tier": record["tier"],
        "feature": record["feature"],
        "status": status,
        "duration_ms": duration_ms,
        "message": message,
    }


def run_suite(repo_root: Path, tier: str = "all", only_ids=None, wave: str = "all") -> dict:
    """Run selected E2E tests against repo_root and return structured report dictionary."""
    target_root = Path(repo_root).resolve()
    set_active_repo_root(target_root)
    records = discover_test_records(tier_filter=tier, only_ids=only_ids, wave_filter=wave)

    results = []
    by_tier = {}
    by_feature = {}
    passed = failed = errors = 0

    for rec in records:
        outcome = execute_single_record(rec)
        results.append(outcome)

        t_key = f"tier_{outcome['tier']}"
        f_key = outcome["feature"]
        for bucket_map, key in ((by_tier, t_key), (by_feature, f_key)):
            if key not in bucket_map:
                bucket_map[key] = {"total": 0, "passed": 0, "failed": 0, "errors": 0}
            bucket_map[key]["total"] += 1

        if outcome["status"] == "PASS":
            passed += 1
            by_tier[t_key]["passed"] += 1
            by_feature[f_key]["passed"] += 1
        elif outcome["status"] == "FAIL":
            failed += 1
            by_tier[t_key]["failed"] += 1
            by_feature[f_key]["failed"] += 1
        else:
            errors += 1
            by_tier[t_key]["errors"] += 1
            by_feature[f_key]["errors"] += 1

    ok = (failed == 0) and (errors == 0)
    return {
        "ok": ok,
        "repo_root": str(target_root),
        "tier": tier,
        "wave": wave,
        "summary": {
            "total": len(results),
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "by_tier": dict(sorted(by_tier.items())),
            "by_feature": dict(sorted(by_feature.items())),
        },
        "results": results,
    }


def print_human_report(report: dict) -> None:
    s = report["summary"]
    print(
        f"StoryTest E2E Verification Suite (repo_root={report['repo_root']}, "
        f"tier={report['tier']}, wave={report.get('wave', 'all')})"
    )
    print("=" * 88)
    for item in report["results"]:
        mark = item["status"]
        print(f"[{mark:5s}] {item['id']:10s} (T{item['tier']} {item['feature']:3s}) {item['name']} [{item['duration_ms']:.1f}ms]")
        if mark != "PASS" and item["message"]:
            last_line = item["message"].splitlines()[-1]
            print(f"        -> {last_line}")
    print("-" * 88)
    print(
        f"SUMMARY: total={s['total']} passed={s['passed']} failed={s['failed']} errors={s['errors']} "
        f"verdict={'PASS' if report['ok'] else 'FAIL'}"
    )


def run_self_test(as_json: bool = False) -> int:
    """Execute 5-stage deterministic harness & meta-suite verification (S1..S5)."""
    t_start = time.perf_counter()
    stages_report = []

    def record_stage(stage_id: str, ok: bool, details: dict):
        stages_report.append({"stage": stage_id, "ok": bool(ok), **details})

    # -------------------------------------------------------------------------
    # Stage S1: Suite Discovery, Count Thresholds, Unique IDs & CLI Exit Codes
    # -------------------------------------------------------------------------
    all_recs = discover_test_records("all")
    ids = [r["id"] for r in all_recs]
    unique_ids_ok = len(ids) == len(set(ids))

    t1 = [r for r in all_recs if r["tier"] == 1]
    t2 = [r for r in all_recs if r["tier"] == 2]
    t3 = [r for r in all_recs if r["tier"] == 3]
    t4 = [r for r in all_recs if r["tier"] == 4]
    features = [f"F{i}" for i in range(1, 11)]
    t1_per_f = {f: sum(1 for r in t1 if r["feature"] == f) for f in features}
    t2_per_f = {f: sum(1 for r in t2 if r["feature"] == f) for f in features}

    wave1_recs = discover_test_records("all", wave_filter="1")
    wave1_features_ok = len(wave1_recs) >= 70 and all(r["feature"] in WAVE_FEATURES["1"] for r in wave1_recs)

    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    t5_cli = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--tier", "5", "--wave", "1", "--json"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    t5_wave_json_ok = False
    if t5_cli.returncode == 0 and (t5_cli.stdout or "").strip():
        try:
            t5_wave_json_ok = json.loads(t5_cli.stdout).get("wave") == "1"
        except json.JSONDecodeError:
            t5_wave_json_ok = False

    bad_tier_cli = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--tier", "99"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    bad_wave_cli = subprocess.run(
        [sys.executable, "-B", str(Path(__file__).resolve()), "--wave", "99"],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    s1_ok = (
        unique_ids_ok
        and len(t1) >= 50
        and all(c >= 5 for c in t1_per_f.values())
        and len(t2) >= 50
        and all(c >= 5 for c in t2_per_f.values())
        and len(t3) >= 15
        and len(t4) >= 6
        and (len(t1) + len(t2) + len(t3) + len(t4)) >= 121
        and wave1_features_ok
        and t5_cli.returncode == 0
        and t5_wave_json_ok
        and bad_tier_cli.returncode == 2
        and bad_wave_cli.returncode == 2
    )
    record_stage(
        "S1_discovery_and_count_gates",
        s1_ok,
        {
            "tier_counts": {"T1": len(t1), "T2": len(t2), "T3": len(t3), "T4": len(t4)},
            "total_t1_t4": len(t1) + len(t2) + len(t3) + len(t4),
            "wave1_count": len(wave1_recs),
            "unique_ids": unique_ids_ok,
            "t1_min_per_feature": min(t1_per_f.values()),
            "t2_min_per_feature": min(t2_per_f.values()),
            "tier5_exit_code": t5_cli.returncode,
            "wave1_json_field_ok": t5_wave_json_ok,
            "invalid_tier_exit_code": bad_tier_cli.returncode,
            "invalid_wave_exit_code": bad_wave_cli.returncode,
        },
    )

    # -------------------------------------------------------------------------
    # Stage S2: Zero Runtime Coordination Tokens, Obfuscation & Bytecode in tests/**
    # -------------------------------------------------------------------------
    tests_dir = DEFAULT_REPO_ROOT / "tests"
    runtime_tokens = discover_runtime_coordination_tokens(DEFAULT_REPO_ROOT)
    token_hits = []
    for p in sorted(tests_dir.rglob("*")):
        if p.is_file():
            txt = p.read_text(encoding="utf-8", errors="ignore")
            for token in runtime_tokens:
                if token in txt:
                    token_hits.append(f"{p.relative_to(DEFAULT_REPO_ROOT)} ({token})")
    obfuscation_hits = _scan_tests_ast_hygiene(tests_dir, runtime_tokens)
    pycache_hits = find_pycache_paths(tests_dir)
    s2_ok = (len(token_hits) == 0) and (len(obfuscation_hits) == 0) and (len(pycache_hits) == 0)
    record_stage(
        "S2_tests_hygiene_and_zero_bytecode",
        s2_ok,
        {
            "hidden_token_hits": token_hits,
            "obfuscation_hits": obfuscation_hits,
            "pycache_hits": pycache_hits,
        },
    )

    # -------------------------------------------------------------------------
    # Stage S3 & S4: 100% Pass on Synthetic Compliant Repo + 12 Planted Faults
    # -------------------------------------------------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        synthetic_root = build_compliant_repo(Path(tmp) / "compliant_repo", DEFAULT_REPO_ROOT)
        t1_t4_ids = tuple(r["id"] for r in all_recs if r["tier"] <= 4)
        s3_report = run_suite(repo_root=synthetic_root, tier="all", only_ids=t1_t4_ids)
        s3_failures = [
            {"id": r["id"], "status": r["status"], "message": r["message"].splitlines()[-1] if r["message"] else ""}
            for r in s3_report["results"]
            if r["status"] != "PASS"
        ]
        s3_ok = (
            s3_report["ok"]
            and s3_report["summary"]["total"] >= 121
            and s3_report["summary"]["failed"] == 0
            and s3_report["summary"]["errors"] == 0
        )
        record_stage(
            "S3_compliant_synthetic_repo_100pct_pass",
            s3_ok,
            {"summary": s3_report["summary"], "failures": s3_failures},
        )

        fault_outcomes = []
        s4_all_killed = True
        for fault_id, desc, target_test_ids in PLANTED_FAULT_SPECS:
            with planted_fault_context(synthetic_root, fault_id):
                pf_report = run_suite(repo_root=synthetic_root, tier="all", only_ids=target_test_ids)
            failed_ids = [r["id"] for r in pf_report["results"] if r["status"] == "FAIL"]
            error_ids = [r["id"] for r in pf_report["results"] if r["status"] == "ERROR"]
            killed = (
                (not pf_report["ok"])
                and len(error_ids) == 0
                and set(target_test_ids).issubset(set(failed_ids))
            )
            if not killed:
                s4_all_killed = False
            fault_outcomes.append(
                {
                    "fault_id": fault_id,
                    "description": desc,
                    "expected_failed_ids": list(target_test_ids),
                    "actual_failed_ids": failed_ids,
                    "error_ids": error_ids,
                    "killed": killed,
                }
            )
        record_stage(
            "S4_planted_fault_kill_matrix",
            s4_all_killed,
            {
                "total_faults": len(PLANTED_FAULT_SPECS),
                "killed_faults": sum(1 for f in fault_outcomes if f["killed"]),
                "faults": fault_outcomes,
            },
        )

    # -------------------------------------------------------------------------
    # Stage S5: Live Repository Non-Mutation & Zero-Bytecode Proof
    # -------------------------------------------------------------------------
    snap_before = snapshot_repo_tree(DEFAULT_REPO_ROOT)
    pycache_before = set(find_pycache_paths(DEFAULT_REPO_ROOT))
    live_probe = run_suite(repo_root=DEFAULT_REPO_ROOT, tier="1", only_ids=("T1-F2-01", "T1-F3-01", "T1-F3-05"))
    t5_expected = len([r for r in all_recs if r["tier"] == 5])
    t5_res = run_suite(repo_root=DEFAULT_REPO_ROOT, tier="5")
    snap_after = snapshot_repo_tree(DEFAULT_REPO_ROOT)
    pycache_after = set(find_pycache_paths(DEFAULT_REPO_ROOT))
    set_active_repo_root(DEFAULT_REPO_ROOT)

    added_files = sorted(set(snap_after) - set(snap_before))
    deleted_files = sorted(set(snap_before) - set(snap_after))
    modified_files = sorted(k for k in (set(snap_before) & set(snap_after)) if snap_before[k] != snap_after[k])
    new_pycache = sorted(pycache_after - pycache_before)
    t5_ok = (
        t5_res["ok"]
        and t5_res["summary"]["errors"] == 0
        and t5_res["summary"]["total"] == t5_expected
        and t5_res["summary"]["total"] > 0
    )
    s5_ok = (
        not added_files
        and not deleted_files
        and not modified_files
        and not new_pycache
        and live_probe["summary"]["errors"] == 0
        and t5_ok
    )
    record_stage(
        "S5_live_working_tree_non_mutation",
        s5_ok,
        {
            "added_files": added_files,
            "deleted_files": deleted_files,
            "modified_files": modified_files,
            "new_pycache": new_pycache,
            "probe_errors": live_probe["summary"]["errors"],
            "tier5_total": t5_res["summary"]["total"],
            "tier5_ok": t5_ok,
        },
    )

    overall_ok = all(st["ok"] for st in stages_report)
    elapsed_s = round(time.perf_counter() - t_start, 2)
    payload = {
        "ok": overall_ok,
        "mode": "self-test",
        "elapsed_seconds": elapsed_s,
        "stages": stages_report,
    }
    if as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"StoryTest E2E --self-test ({elapsed_s:.2f}s)")
        print("=" * 72)
        for st in stages_report:
            verdict = "PASS" if st["ok"] else "FAIL"
            print(f"[{verdict}] {st['stage']}")
            if not st["ok"]:
                print(f"       details={json.dumps(st)}")
        print("-" * 72)
        print(f"SELF-TEST VERDICT: {'PASS (100%)' if overall_ok else 'FAIL'}")
    return 0 if overall_ok else 1


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Run StoryTest opaque-box E2E verification suite.")
    parser.add_argument(
        "--tier",
        default="all",
        choices=("1", "2", "3", "4", "5", "all"),
        help="Run a single tier (1..5) or all tiers (default: all).",
    )
    parser.add_argument(
        "--wave",
        default="all",
        choices=("1", "all"),
        help="Filter executed tests by milestone wave: '1' (Wave 1 features F1-F6) or 'all' (default: all).",
    )
    parser.add_argument("--json", action="store_true", help="Emit structured JSON report to stdout.")
    parser.add_argument(
        "--repo-root",
        default=str(DEFAULT_REPO_ROOT),
        help="Target repository root directory (defaults to StoryTest root).",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run 5-stage meta-verification (count gates, hygiene, compliant fixture pass, 12 planted faults, non-mutation).",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test(as_json=args.json)

    report = run_suite(repo_root=Path(args.repo_root), tier=args.tier, wave=args.wave)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print_human_report(report)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
