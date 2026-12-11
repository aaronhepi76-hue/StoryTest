#!/usr/bin/env python3
"""Refuse an edit to a frozen file before it happens.

Claude Code runs this by itself before every file edit (the Edit, Write,
MultiEdit and NotebookEdit tools; see .claude/settings.json). It reads the
file the tool is about to change and, if that file is on a frozen list
(.claude/skills/error-correction/frozen-files.txt), refuses the edit and
says why in plain words. It looks at the frozen list in the repository
the edited file belongs to and in the session's own project folder, so an
edit made from a scratch copy is still caught. Any other edit goes ahead
untouched.

It cannot see edits made by shell commands or by scripts; the fingerprint
check (check_frozen_files.py) catches those. If this script itself goes
wrong, it lets the edit through and prints a notice, so that a fault here
never stops ordinary work.
"""
import json
import os
import re
import subprocess
import sys

LIST_PATH = os.path.join(".claude", "skills", "error-correction", "frozen-files.txt")
LIST_LINE = re.compile(r"^([0-9a-f]{64})\s+(.+?)\s+added\s+\S.*$")
SCRIPT_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))


def safe_realpath(path):
    if not isinstance(path, str) or not path or "\x00" in path:
        return ""
    try:
        return os.path.realpath(path)
    except (OSError, ValueError):
        return ""


def frozen_paths(repository_root):
    """The frozen files listed in this repository, as real paths; empty if it has no readable list."""
    if not repository_root:
        return set()
    try:
        list_file = os.path.join(repository_root, LIST_PATH)
        if not os.path.isfile(list_file):
            return set()
    except (OSError, ValueError):
        return set()
    paths = set()
    try:
        with open(list_file, encoding="utf-8", errors="replace") as frozen_list:
            for line in frozen_list:
                if "\x00" in line:
                    continue
                match = LIST_LINE.match(line.strip())
                if match:
                    entry = os.path.join(repository_root, match.group(2))
                    resolved_entry = safe_realpath(entry)
                    if resolved_entry:
                        paths.add(resolved_entry)
                    try:
                        paths.add(os.path.abspath(entry))
                    except (OSError, ValueError):
                        continue
    except (OSError, UnicodeDecodeError, ValueError):
        return paths
    return paths


def ancestor_with_list(folder):
    if not isinstance(folder, str) or "\x00" in folder:
        return ""
    try:
        current = os.path.abspath(folder or ".")
        while True:
            if os.path.isfile(os.path.join(current, LIST_PATH)):
                return current
            parent = os.path.dirname(current)
            if parent == current:
                return ""
            current = parent
    except (OSError, ValueError):
        return ""


def repository_of(folder):
    if not isinstance(folder, str) or not folder or "\x00" in folder:
        return ""
    try:
        current = os.path.abspath(folder)
        while current and not os.path.isdir(current):
            parent = os.path.dirname(current)
            if parent == current:
                break
            current = parent
        found = ancestor_with_list(current)
        if found:
            return found
        return subprocess.run(
            ["git", "-C", current or ".", "rev-parse", "--show-toplevel"],
            capture_output=True,
            text=True,
            errors="replace",
            check=False,
        ).stdout.strip()
    except (OSError, ValueError):
        return ""


def main():
    try:
        hook_input = json.load(sys.stdin)
        if not isinstance(hook_input, dict):
            raise ValueError("hook input must be a JSON object")
        raw_cwd = hook_input.get("cwd")
        if isinstance(raw_cwd, str) and raw_cwd and "\x00" not in raw_cwd:
            working_folder = raw_cwd
        else:
            try:
                working_folder = os.getcwd()
            except OSError:
                working_folder = SCRIPT_REPO_ROOT
        tool_input = hook_input.get("tool_input")
        if tool_input is None:
            tool_input = {}
        if not isinstance(tool_input, dict):
            raise ValueError("tool_input must be a JSON object")
        target = tool_input.get("file_path") or tool_input.get("notebook_path")
        if not target:
            return 0
        if not isinstance(target, str):
            raise ValueError("target path must be a string")
        if "\x00" in target:
            return 0
        raw_target_abs = os.path.abspath(target if os.path.isabs(target) else os.path.join(working_folder, target))
        resolved_target = safe_realpath(raw_target_abs)
        if not resolved_target:
            return 0
        candidates = (
            repository_of(os.path.dirname(resolved_target)),
            ancestor_with_list(os.path.dirname(raw_target_abs)),
            SCRIPT_REPO_ROOT,
            os.environ.get("CLAUDE_PROJECT_DIR"),
            repository_of(working_folder),
        )
        roots = list(dict.fromkeys(r for r in (safe_realpath(root) for root in candidates) if r))
        target_forms = {resolved_target, raw_target_abs}
        for repository_root in roots:
            matched = target_forms & frozen_paths(repository_root)
            if matched:
                display_target = resolved_target
                if not display_target.startswith(repository_root + os.sep) and raw_target_abs.startswith(repository_root + os.sep):
                    display_target = raw_target_abs
                reason = (
                    f"{os.path.relpath(display_target, repository_root)} is a frozen file: the owner's own text, never"
                    " edited, not even a typo. A changed version is added as a new revision file through the"
                    " add-source skill (step 3). If you think the frozen text itself is wrong, note the question"
                    " for the owner rather than editing the frozen file."
                )
                json.dump({"hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }}, sys.stdout)
                return 0
        return 0
    except Exception as problem:  # a fault here must never block ordinary work
        print(f"protect_frozen_files hook could not run ({problem}); the edit was not checked", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
