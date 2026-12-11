#!/usr/bin/env python3
"""Check that no frozen file has changed, and that every frozen file is listed.

The frozen files are the owner's narrative theories in sources/ (every file
there, in any folder but raw/, except README.md). Their fingerprints are
listed in ../frozen-files.txt. A fingerprint (SHA-256) is a short code
worked out from a file's exact contents; change one character and the code
changes.

What it checks:
1. Every listed file exists and still has its fingerprint. Where an earlier
   commit is explicitly given with --against (or checked via --index / --commit)
   and already had the file, the file is compared with that earlier fingerprint.
2. No path is listed twice.
3. Every file that should be frozen is on the list. A new theory or a
   revision is added with --add, as step 2 or 3 of the add-source skill says.
4. When --against is passed, every active frozen-rule line in the earlier list
   is still present unchanged.

Git is told never to change these files' line endings (.gitattributes), so
a copy on Windows has the same bytes and the same fingerprints. With
--index or --commit, the contents are read from git itself, as they will be
or were committed, so a local setting that changes what git writes to disk
cannot show the check a different text; a frozen file stored as a link to
somewhere else is refused.

It prints each problem in plain words. Exit code 1 if there is any problem,
0 if there is none.

Usage:
  check_frozen_files.py [--git-root PATH] [--against COMMIT] [--index | --commit COMMIT] [REPOSITORY_ROOT]
      --git-root: where the git history is, when REPOSITORY_ROOT is a copy of
      the repository files (default REPOSITORY_ROOT);
      --against: optional commit whose list is compared as the earlier one;
      --index: read the frozen files and the list from what is staged;
      --commit: read them from that commit, and compare with its parent
  check_frozen_files.py --add PATH [REPOSITORY_ROOT]    fingerprint a newly stored frozen file
  check_frozen_files.py --list [REPOSITORY_ROOT]        print the frozen paths, one per line
"""
import hashlib
import os
import re
import subprocess
import sys

LIST_NAME = "frozen-files.txt"
LIST_IN_REPOSITORY = f".claude/skills/error-correction/{LIST_NAME}"
LIST_LINE = re.compile(r"^([0-9a-f]{64})\s+(.+?)\s+added\s+(\S.*)$")
SCRIPT_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))


def resolve_repository_root(arg=None):
    try:
        if arg:
            return os.path.abspath(arg)
        cwd = os.path.abspath(".")
        if os.path.lexists(os.path.join(cwd, LIST_IN_REPOSITORY)) or os.path.lexists(os.path.join(cwd, "sources")):
            return cwd
    except (OSError, ValueError):
        pass
    return SCRIPT_REPO_ROOT


def list_path(repository_root):
    return os.path.join(repository_root, LIST_IN_REPOSITORY)


def fingerprint(path):
    with open(path, "rb") as frozen_file:
        return hashlib.sha256(frozen_file.read()).hexdigest()


def list_lines(text):
    """The fingerprint lines of a list, with notes and blank lines left out."""
    return [line.strip() for line in text.splitlines() if line.strip() and not line.strip().startswith("#")]


def parse(lines):
    """Return ([(path, fingerprint)], [lines that could not be read]). The path is kept whole, spaces and all."""
    entries, unreadable = [], []
    for line in lines:
        match = LIST_LINE.match(line)
        if match:
            entries.append((match.group(2), match.group(1)))
        else:
            unreadable.append(line)
    return entries, unreadable


def read_list_or_problem(repository_root):
    """Read frozen-files.txt safely; return (lines, None) or (None, plain_problem)."""
    try:
        lf = list_path(repository_root)
        if os.path.islink(lf):
            return None, f"{LIST_IN_REPOSITORY}: frozen file list is a symbolic link; store the file itself"
        if not os.path.exists(lf):
            return None, f"{LIST_IN_REPOSITORY}: frozen file list is missing"
        if not os.path.isfile(lf):
            return None, f"{LIST_IN_REPOSITORY}: frozen file list is not a regular file"
        with open(lf, encoding="utf-8") as list_file:
            return list_lines(list_file.read()), None
    except (OSError, UnicodeDecodeError, ValueError) as problem:
        return None, f"{LIST_IN_REPOSITORY}: frozen file list could not be read as UTF-8 text ({problem})"


def read_list(repository_root):
    lines, problem = read_list_or_problem(repository_root)
    if problem is not None:
        raise ValueError(problem)
    return lines


def has_symlink_inside_root(repository_root, relative_path):
    """True if relative_path or any intermediate folder inside repository_root is a symbolic link."""
    current = repository_root
    for part in relative_path.replace("\\", "/").split("/"):
        if not part or part == ".":
            continue
        current = os.path.join(current, part)
        if os.path.islink(current):
            return True
    return False


def is_safe_relative_repo_path(path):
    if not path or "\x00" in path or os.path.isabs(path):
        return False
    normalized = os.path.normpath(path).replace(os.sep, "/")
    return normalized != ".." and not normalized.startswith("../")


def frozen_by_rule(path):
    """True if the working rules freeze this path (a path from the repository root)."""
    if not path.startswith("sources/") or path.startswith("sources/raw/") or path == "sources/README.md":
        return False
    return not os.path.basename(path).startswith(".")


def should_be_frozen(repository_root):
    """Every file the working rules freeze, as paths from the repository root."""
    paths = []
    try:
        sources_dir = os.path.join(repository_root, "sources")
        if os.path.islink(sources_dir) or not os.path.isdir(sources_dir):
            return paths
        for folder, folder_names, file_names in os.walk(sources_dir, onerror=lambda _err: None):
            kept_folders = []
            for name in sorted(folder_names):
                if name == "raw" or name == "__pycache__" or name.startswith("."):
                    continue
                candidate_dir = os.path.join(folder, name)
                if os.path.islink(candidate_dir):
                    rel_dir = os.path.relpath(candidate_dir, repository_root).replace(os.sep, "/")
                    if frozen_by_rule(rel_dir):
                        paths.append(rel_dir)
                    continue
                kept_folders.append(name)
            folder_names[:] = kept_folders
            for file_name in sorted(file_names):
                if file_name.startswith("."):
                    continue
                path = os.path.relpath(os.path.join(folder, file_name), repository_root).replace(os.sep, "/")
                if frozen_by_rule(path):
                    paths.append(path)
    except (OSError, ValueError):
        return sorted(paths)
    return sorted(paths)


def git_output(git_root, *arguments, binary=False):
    try:
        result = subprocess.run(
            ["git", "-C", git_root, "-c", "core.quotePath=false", *arguments],
            capture_output=True,
            check=False,
        )
        return result.returncode, (result.stdout if binary else result.stdout.decode("utf-8", "replace"))
    except (OSError, ValueError):
        return 127, (b"" if binary else "")


def commit_that_has(git_root, start, path, expected):
    """The most recent commit from start whose copy of path still has the fingerprint on the frozen list, so that
    the way back never restores a changed text an approved commit already holds; None if none is found."""
    code, listing = git_output(git_root, "log", "--format=%H", "-n", "200", start, "--", path)
    if code != 0:
        return None
    for commit in listing.split():
        found, content = git_output(git_root, "show", f"{commit}:{path}", binary=True)
        if found == 0 and hashlib.sha256(content).hexdigest() == expected:
            return commit
    return None


def way_back(git_root, start, path, expected):
    """The advice for a changed frozen file: the commit to take it from, and the command."""
    good = commit_that_has(git_root, start or "HEAD", path, expected) if git_root else None
    if good is None:
        return (f"put it back as it was when it was listed (no commit from {(start or 'HEAD')[:9]} back has that text;"
                " ask the owner for their copy)")
    return f"put it back as {good[:9]} has it (git checkout {good[:9]} -- '{path}')"


def check_from_git(git_root, spec, earlier):
    """The same check, reading everything from git: spec ':' is the staged files, or a commit id.

    earlier is the commit whose list is the earlier one (HEAD for the staged files, the parent for a commit)."""
    problems, notes = [], []
    code, raw_list = git_output(
        git_root,
        "show",
        f"{spec}{LIST_IN_REPOSITORY}" if spec == ":" else f"{spec}:{LIST_IN_REPOSITORY}",
        binary=True,
    )
    if code != 0:
        return [f"{LIST_NAME}: not found in {'the staged files' if spec == ':' else spec}"], notes
    try:
        list_text = raw_list.decode("utf-8")
    except UnicodeDecodeError as problem:
        return [f"{LIST_IN_REPOSITORY}: frozen file list could not be read as UTF-8 text ({problem})"], notes
    current = list_lines(list_text)
    entries, unreadable = parse(current)
    for line in unreadable:
        problems.append(f"{LIST_NAME}: a line that is not 'fingerprint  path  added commit': '{line[:60]}'")
    seen = {}
    for path, listed_fingerprint in entries:
        seen.setdefault(path, []).append(listed_fingerprint)
    for path, fingerprints in seen.items():
        if len(fingerprints) > 1:
            problems.append(f"{LIST_NAME}: {path} is listed {len(fingerprints)} times")
    earlier_fingerprints = {}
    previous = earlier_lines(git_root, earlier) if earlier else None
    if previous is None:
        notes.append(f"not checked: whether the list was only added to (no earlier list in {earlier or 'a parent'})")
    else:
        for line in previous:
            parsed_line, _ = parse([line])
            if parsed_line and not frozen_by_rule(parsed_line[0][0]):
                continue
            if line not in current:
                problems.append(f"{LIST_NAME}: a line from {earlier[:9]} has been removed or changed ('{line[:40]}...');"
                                " the list is only ever added to")
        earlier_fingerprints = {p: fp for p, fp in parse(previous)[0] if frozen_by_rule(p)}
    if spec == ":":
        _, listing = git_output(git_root, "ls-files", "-s", "-z")
        files = {}
        for record in listing.split("\0"):
            if record:
                mode_and_rest, _, path = record.partition("\t")
                files[path] = mode_and_rest.split()[0]
    else:
        _, listing = git_output(git_root, "ls-tree", "-r", "-z", spec)
        files = {}
        for record in listing.split("\0"):
            if record:
                mode_and_rest, _, path = record.partition("\t")
                files[path] = mode_and_rest.split()[0]
    for path, fingerprints in seen.items():
        expected = earlier_fingerprints.get(path, fingerprints[0])
        if path not in files:
            problems.append(f"{path}: frozen file is missing")
            continue
        if files[path] == "120000":
            problems.append(f"{path}: a frozen file is stored as a link to somewhere else; store the text itself")
            continue
        _, content = git_output(git_root, "show", f"{spec}{path}" if spec == ":" else f"{spec}:{path}", binary=True)
        if hashlib.sha256(content).hexdigest() != expected:
            problems.append(f"{path}: frozen file has changed. Frozen files are never edited; "
                            f"{way_back(git_root, earlier, path, expected)}, and add any change the owner wants as a"
                            " revision through the add-source skill")
    for path in sorted(files):
        if frozen_by_rule(path) and path not in seen:
            problems.append(f"{path}: should be frozen but is not on the list; if it is a new theory or revision,"
                            " run check_frozen_files.py --add after storing it (add-source step 2 or 3)")
    return problems, notes


def earlier_lines(git_root, commit):
    """The fingerprint lines in that commit's copy of the list, or None if it has none."""
    code, raw_stdout = git_output(git_root, "show", f"{commit}:{LIST_IN_REPOSITORY}", binary=True)
    if code != 0:
        return None
    return list_lines(raw_stdout.decode("utf-8", "replace"))


def check(repository_root, git_root=None, against=None):
    problems, notes = [], []
    current, list_problem = read_list_or_problem(repository_root)
    if list_problem is not None:
        return [list_problem], notes
    entries, unreadable = parse(current)
    for line in unreadable:
        problems.append(f"{LIST_NAME}: a line that is not 'fingerprint  path  added commit': '{line[:60]}'")
    if not entries and not unreadable:
        problems.append(f"{LIST_NAME}: no frozen files are listed")

    seen = {}
    for path, listed_fingerprint in entries:
        seen.setdefault(path, []).append(listed_fingerprint)
    for path, fingerprints in seen.items():
        if len(fingerprints) > 1:
            problems.append(f"{LIST_NAME}: {path} is listed {len(fingerprints)} times; a frozen file has one line,"
                            " and a changed version is a new file with its own name")

    earlier_fingerprints = {}
    if against is not None:
        earlier = earlier_lines(git_root or repository_root, against)
        if earlier is None:
            notes.append(f"not checked: whether the list was only added to (the list has no earlier version in {against})")
        else:
            for line in earlier:
                parsed_line, _ = parse([line])
                if parsed_line and not frozen_by_rule(parsed_line[0][0]):
                    continue
                if line not in current:
                    problems.append(f"{LIST_NAME}: a line from {against} has been removed or changed ('{line[:40]}...');"
                                    " the list is only ever added to")
            earlier_fingerprints = {p: fp for p, fp in parse(earlier)[0] if frozen_by_rule(p)}

    for path, fingerprints in seen.items():
        if not is_safe_relative_repo_path(path):
            problems.append(f"{LIST_NAME}: '{path}' is not a valid relative path inside the repository")
            continue
        expected = earlier_fingerprints.get(path, fingerprints[0])
        full_path = os.path.join(repository_root, path)
        try:
            is_link = os.path.islink(full_path) or has_symlink_inside_root(repository_root, path)
            exists = os.path.exists(full_path)
            is_regular = os.path.isfile(full_path)
        except (OSError, ValueError) as problem:
            problems.append(f"{path}: frozen file could not be inspected ({problem})")
            continue
        if is_link:
            problems.append(f"{path}: a frozen file is stored as a link to somewhere else; store the text itself")
        elif not exists:
            problems.append(f"{path}: frozen file is missing")
        elif not is_regular:
            problems.append(f"{path}: frozen file is not a regular file")
        else:
            try:
                actual_fingerprint = fingerprint(full_path)
            except OSError as problem:
                problems.append(f"{path}: frozen file could not be read ({problem})")
            else:
                if actual_fingerprint != expected:
                    problems.append(
                        f"{path}: frozen file has changed. Frozen files are never edited; "
                        f"{way_back(git_root or repository_root, against or 'HEAD', path, expected)}, and add any change"
                        " the owner wants as a revision through the add-source skill"
                    )
    sources_dir = os.path.join(repository_root, "sources")
    try:
        if os.path.islink(sources_dir) and not any(p.startswith("sources/") for p in seen):
            problems.append("sources: frozen sources folder is stored as a link to somewhere else; store the folder itself")
    except (OSError, ValueError):
        pass
    for path in should_be_frozen(repository_root):
        if path not in seen:
            problems.append(
                f"{path}: should be frozen but is not on the list; if it is a new theory or revision,"
                " run check_frozen_files.py --add after storing it (add-source step 2 or 3)"
            )
    return problems, notes


def add(path, repository_root):
    current, list_problem = read_list_or_problem(repository_root)
    if list_problem is not None:
        print(list_problem, file=sys.stderr)
        sys.exit(1)
    try:
        relative_path = os.path.relpath(os.path.abspath(path), repository_root).replace(os.sep, "/")
    except (OSError, ValueError) as problem:
        print(f"Could not resolve frozen file path ({problem})", file=sys.stderr)
        sys.exit(1)
    if not is_safe_relative_repo_path(relative_path):
        print(f"{relative_path}: path is outside the repository", file=sys.stderr)
        sys.exit(1)
    listed = [listed_path for listed_path, _ in parse(current)[0]]
    if relative_path in listed:
        sys.exit(f"{relative_path} is already on the frozen list; a frozen file is never refingerprinted.")
    in_last_commit = [
        listed_path for listed_path, _ in parse(earlier_lines(repository_root, "HEAD") or [])[0]
        if frozen_by_rule(listed_path)
    ]
    if relative_path in in_last_commit:
        sys.exit(f"{relative_path} was on the frozen list in the last commit; it cannot be added again.")
    full_target = os.path.join(repository_root, relative_path)
    if os.path.islink(full_target) or has_symlink_inside_root(repository_root, relative_path):
        print(f"{relative_path}: a frozen file is stored as a link to somewhere else; store the text itself", file=sys.stderr)
        sys.exit(1)
    if not os.path.exists(full_target):
        print(f"{relative_path}: frozen file is missing", file=sys.stderr)
        sys.exit(1)
    if not os.path.isfile(full_target):
        print(f"{relative_path}: frozen file is not a regular file", file=sys.stderr)
        sys.exit(1)
    added_by = "not yet committed"
    _, log_stdout = git_output(repository_root, "log", "--diff-filter=A", "--format=%h", "--", relative_path)
    commits = log_stdout.split()
    if commits:
        added_by = commits[-1]
    try:
        digest = fingerprint(full_target)
        with open(list_path(repository_root), "a", encoding="utf-8") as list_file:
            list_file.write(f"{digest}  {relative_path}  added {added_by}\n")
    except OSError as problem:
        print(f"{relative_path}: frozen file could not be added ({problem})", file=sys.stderr)
        sys.exit(1)
    print(f"Added {relative_path} to the frozen list.")


def main():
    arguments = sys.argv[1:]
    if arguments and arguments[0] == "--add":
        if len(arguments) < 2:
            sys.exit(__doc__)
        repository_root = resolve_repository_root(arguments[2] if len(arguments) > 2 else None)
        add(arguments[1], repository_root)
        return
    if arguments and arguments[0] == "--list":
        repository_root = resolve_repository_root(arguments[1] if len(arguments) > 1 else None)
        current, list_problem = read_list_or_problem(repository_root)
        if list_problem is not None:
            print(list_problem, file=sys.stderr)
            sys.exit(1)
        entries, unreadable = parse(current)
        if unreadable:
            for line in unreadable:
                print(f"{LIST_NAME}: a line that is not 'fingerprint  path  added commit': '{line[:60]}'", file=sys.stderr)
            sys.exit(1)
        for path, _ in entries:
            print(path)
        return
    git_root, against, spec = None, None, None
    while arguments[:1] and arguments[0] in ("--git-root", "--against", "--index", "--commit"):
        if arguments[0] == "--index":
            spec, arguments = ":", arguments[1:]
            continue
        if len(arguments) < 2:
            sys.exit(__doc__)
        if arguments[0] == "--git-root":
            try:
                git_root = os.path.abspath(arguments[1])
            except (OSError, ValueError) as problem:
                print(f"--git-root: invalid path ({problem})", file=sys.stderr)
                sys.exit(1)
        elif arguments[0] == "--against":
            against = arguments[1]
        else:
            spec = arguments[1]
        arguments = arguments[2:]
    if any("\x00" in arg for arg in arguments):
        print(f"{LIST_IN_REPOSITORY}: invalid path containing NUL byte", file=sys.stderr)
        print("TOTAL problems: 1")
        sys.exit(1)
    repository_root = resolve_repository_root(arguments[0] if arguments else None)
    if spec is None:
        problems, notes = check(repository_root, git_root, against)
    else:
        git_root = git_root or repository_root
        if spec == ":":
            target_against = against or "HEAD"
            earlier = target_against if git_output(git_root, "rev-parse", "-q", "--verify", target_against)[0] == 0 else None
        else:
            code, parent = git_output(git_root, "rev-parse", "-q", "--verify", f"{spec}^")
            earlier = parent.strip() if code == 0 else None
        problems, notes = check_from_git(git_root, spec, earlier)
    for problem in problems:
        print(problem)
    for note in notes:
        print(f"note: {note}")
    print(f"TOTAL problems: {len(problems)}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
