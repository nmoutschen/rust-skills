#!/usr/bin/env python3
"""Check the Rust lines a change touches against the rust-code skill, in any project.

A project that never adopted the skill's lints passes its own Clippy run with code the skill
forbids. Turning the lints on for the whole project can raise thousands of warnings, so this
script reports only the lines changed since a base commit:

1. Clippy, with the lint set from `guides/docs-and-lints.md` on top of the project's own.
2. Text checks for rules Clippy has no lint for, such as `String` error types.

Usage:
    check_changed.py [WORKSPACE_DIR] [--base REF]

    WORKSPACE_DIR   the Cargo workspace or crate to check (default: the current directory)
    --base          the commit to compare against (default: HEAD, so uncommitted changes).
                    PASS the branch's base, such as `main`, to check a whole branch.

Exit codes: 0 when the changed lines are clean, 1 when they break a rule, 2 when the script
cannot run. A project's own `clippy.toml` is used when it has one; otherwise the script supplies
the skill's, so tests may unwrap, panic, index and print.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
LINTS_GUIDE = SKILL_DIR / "guides" / "docs-and-lints.md"

# Rules Clippy cannot check. Each pattern runs on one added line, outside comments.
TEXT_CHECKS = [
    (
        re.compile(r"Result<.*,\s*(String|&'static str|&str|\(\))\s*>"),
        "an error type must be a type that implements `std::error::Error`, never `String`, "
        "`&str` or `()` (guides/types-and-traits.md, Errors)",
    ),
    (
        re.compile(r"\bstruct\s+\w+(<[^>]*>)?\s*\(\s*pub\b"),
        "a newtype keeps its field private and checks its value when it is built "
        "(guides/types-and-traits.md, Newtypes)",
    ),
    (
        re.compile(r'skip_serializing_if\s*=\s*"(String|Vec)::is_empty"'),
        "an empty value standing for \"none\" is a sentinel: USE `Option` or an enum "
        "(guides/types-and-traits.md, Optional values)",
    ),
    (
        re.compile(r"\bfs::\w+\([^;]*\)\s*\.\s*(unwrap_or_default|unwrap_or|ok)\(\)"),
        "a failed read becomes an empty value: return the error, or match the `ErrorKind` "
        "that means \"absent\" (guides/footguns.md, Errors)",
    ),
]


def run(cmd, cwd, env=None):
    """Run a command and return its standard output, or exit 2 with its error."""
    proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True)
    if proc.returncode != 0 and cmd[0] == "git":
        sys.exit(f"`{' '.join(cmd)}` failed: {proc.stderr.strip()}")
    return proc


def lint_flags():
    """Read the skill's lint set from its guide and turn it into Clippy flags."""
    text = LINTS_GUIDE.read_text()
    match = re.search(r"```toml\n(\[lints\.rust\].*?)```", text, re.S)
    if not match:
        sys.exit(f"no lint block found in {LINTS_GUIDE}")
    table = tomllib.loads(match.group(1))["lints"]
    letters = {"allow": "A", "warn": "W", "deny": "W", "forbid": "W"}
    entries = []
    for tool, lints in table.items():
        for name, setting in lints.items():
            level, priority = (
                (setting["level"], setting.get("priority", 0))
                if isinstance(setting, dict)
                else (setting, 0)
            )
            full = name if tool == "rust" else f"{tool}::{name}"
            entries.append((priority, f"-{letters[level]}", full))
    # Lower priority first, so a group such as `pedantic` comes before the lints it holds.
    entries.sort(key=lambda entry: entry[0])
    return [flag for _, letter, name in entries for flag in (letter, name)]


def changed_lines(repo, base):
    """Map each changed `.rs` file (absolute path) to the set of its added line numbers."""
    changes = {}
    diff = run(["git", "diff", "-U0", "--no-color", base, "--", "*.rs"], repo).stdout
    current = None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            path = line[4:]
            current = None if path == "/dev/null" else (repo / path[2:]).resolve()
            if current:
                changes.setdefault(current, set())
        elif line.startswith("@@") and current:
            hunk = re.search(r"\+(\d+)(?:,(\d+))?", line)
            start, count = int(hunk.group(1)), int(hunk.group(2) or 1)
            changes[current].update(range(start, start + count))
    untracked = run(
        ["git", "ls-files", "--others", "--exclude-standard", "--", "*.rs"], repo
    ).stdout
    for path in untracked.splitlines():
        full = (repo / path).resolve()
        changes[full] = set(range(1, len(full.read_text().splitlines()) + 1))
    return changes


def clippy_findings(workspace, changes):
    """Run Clippy with the skill's lints and keep the findings on changed lines."""
    env = dict(os.environ)
    conf = None
    if not any((workspace / name).exists() for name in ("clippy.toml", ".clippy.toml")):
        conf = tempfile.TemporaryDirectory()
        Path(conf.name, "clippy.toml").write_text(test_allowances())
        env["CLIPPY_CONF_DIR"] = conf.name
    cmd = ["cargo", "clippy", "--all-targets", "--message-format=json", "--", *lint_flags()]
    proc = run(cmd, workspace, env)
    findings, seen = [], set()
    for line in proc.stdout.splitlines():
        message = json.loads(line)
        if message.get("reason") != "compiler-message":
            continue
        diagnostic = message["message"]
        code = (diagnostic.get("code") or {}).get("code")
        if diagnostic["level"] == "error" and not code:
            sys.exit(diagnostic["rendered"])
        primaries = [span for span in diagnostic["spans"] if span["is_primary"]]
        if not code or not primaries:
            continue
        span = primaries[0]
        path = (workspace / span["file_name"]).resolve()
        lines = range(span["line_start"], span["line_end"] + 1)
        key = (code, path, span["line_start"], span["column_start"])
        if key in seen or not changes.get(path, set()).intersection(lines):
            continue
        seen.add(key)
        findings.append((path, span["line_start"], f"{code}: {diagnostic['message']}"))
    if conf:
        conf.cleanup()
    return findings


def test_allowances():
    """The `clippy.toml` block from the lints guide."""
    text = LINTS_GUIDE.read_text()
    match = re.search(r"```toml\n(allow-unwrap-in-tests.*?)```", text, re.S)
    return match.group(1) if match else ""


def text_findings(changes):
    """Run the text checks on the added lines, skipping comments."""
    findings = []
    for path, numbers in changes.items():
        if not path.exists():
            continue
        for number, line in enumerate(path.read_text().splitlines(), start=1):
            if number not in numbers or line.lstrip().startswith("//"):
                continue
            for pattern, rule in TEXT_CHECKS:
                if pattern.search(line):
                    findings.append((path, number, rule))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("workspace", nargs="?", default=".")
    parser.add_argument("--base", default="HEAD")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    repo = Path(run(["git", "rev-parse", "--show-toplevel"], workspace).stdout.strip())
    changes = changed_lines(repo, args.base)
    if not changes:
        print(f"no Rust lines changed since {args.base}")
        return 0

    findings = sorted(text_findings(changes) + clippy_findings(workspace, changes))
    for path, number, rule in findings:
        print(f"{path.relative_to(repo)}:{number}: {rule}")
    total = sum(len(numbers) for numbers in changes.values())
    print(f"{len(findings)} finding(s) on {total} changed line(s) since {args.base}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
