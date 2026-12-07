#!/usr/bin/env python3
"""Fail when the core of a Rust service uses an adapter crate or the adapters module.

The core is the domain model, the ports, the commands and the context. In a single crate the
compiler cannot stop them from using a dependency that only adapters should use, so this script
does.

Usage:
    check_core_imports.py [CRATE_DIR] [--core PATH ...] [--forbid CRATE ...]

    CRATE_DIR   the crate to check (default: the current directory)
    --core      core paths relative to CRATE_DIR, replacing the default
                (src/domain src/ports src/commands src/context.rs)
    --forbid    crate names to forbid on top of the default list

Exit codes: 0 when the core is clean, 1 when it uses adapter code, 2 when no core path exists.
Comment lines are skipped, so doc comments may name adapter types.
"""

import argparse
import re
import sys
from pathlib import Path

DEFAULT_CORE = ["src/domain", "src/ports", "src/commands", "src/context.rs"]

# Crates that belong in adapters only. `aws_sdk_*` covers every AWS service SDK.
DEFAULT_CRATES = [
    # storage
    "sqlx", "diesel", "sea_orm", "tokio_postgres", "redis", "mongodb",
    # transports
    "axum", "hyper", "tonic", "prost", "async_graphql", "reqwest", "tower_http",
    # API schemas: OpenAPI and JSON Schema derives live on adapter types
    "utoipa", "schemars",
    # cloud and messaging
    "aws_config", r"aws_sdk_[a-z0-9_]+", "rdkafka", "lapin",
]

# Attributes and derives that only an adapter crate gives meaning to.
ADAPTER_ATTRIBUTES = ["sqlx", "graphql", "prost", "schema", "schemars"]
ADAPTER_DERIVES = ["FromRow", "SimpleObject", "InputObject", "ToSchema", "JsonSchema"]


def build_pattern(crates: list[str]) -> re.Pattern[str]:
    """Return a regex matching a line that uses one of `crates`, the adapters module, or an
    adapter attribute or derive."""
    names = "|".join(crates)
    attributes = "|".join(ADAPTER_ATTRIBUTES)
    derives = "|".join(ADAPTER_DERIVES)
    return re.compile(
        rf"(?:^|[^a-z0-9_])(?:{names})::"           # sqlx::query, axum::Json
        rf"|^\s*(?:pub\s+)?use\s+(?:{names})\b"     # use axum; use sqlx::{..}
        rf"|extern\s+crate\s+(?:{names})\b"
        rf"|crate::adapters\b"                      # the service's own adapters
        rf"|#\[(?:{attributes})\("                  # #[sqlx(rename = ..)]
        rf"|#\[derive\([^)]*\b(?:{derives})\b"      # #[derive(Debug, ToSchema)]
    )


def is_comment(line: str) -> bool:
    """Return whether `line` is a comment line, doc comments included."""
    return line.lstrip().startswith("//")


def find_violations(crate_dir: Path, core: list[str], pattern: re.Pattern[str]) -> tuple[list[str], list[str]]:
    """Return the core paths that exist, and each offending line as `path:line: text`."""
    existing = [p for p in core if (crate_dir / p).exists()]
    violations = []
    for rel in existing:
        root = crate_dir / rel
        files = [root] if root.is_file() else sorted(root.rglob("*.rs"))
        for file in files:
            for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), start=1):
                if not is_comment(line) and pattern.search(line):
                    violations.append(f"{file.relative_to(crate_dir)}:{number}: {line.strip()}")
    return existing, violations


def main() -> int:
    """Check the crate given on the command line and report the result."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("crate_dir", nargs="?", default=".", type=Path)
    parser.add_argument("--core", nargs="+", default=DEFAULT_CORE)
    parser.add_argument("--forbid", nargs="+", default=[])
    args = parser.parse_args()

    pattern = build_pattern(DEFAULT_CRATES + args.forbid)
    existing, violations = find_violations(args.crate_dir, args.core, pattern)

    if not existing:
        print(f"check_core_imports: no core path exists in {args.crate_dir}: {' '.join(args.core)}", file=sys.stderr)
        return 2
    if violations:
        print("The core uses adapter code. Move it into an adapter, behind a port:", file=sys.stderr)
        print("\n".join(violations), file=sys.stderr)
        return 1
    print(f"check_core_imports: the core uses no adapter code ({' '.join(existing)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
