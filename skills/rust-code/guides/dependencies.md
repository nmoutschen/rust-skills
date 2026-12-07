# Dependencies

READ this file when you add, update or remove a dependency, or set up a crate.

## Choosing a crate

- PREFER popular, maintained crates: check crates.io for recent releases and downloads.
- CHECK that the crate exists and has the API you plan to call, in the version the project resolves: names and methods invented from memory are a common cause of failed builds. A crate name that does not exist can also be registered later by an attacker.

## `cargo-deny`

RUN `cargo deny check` WHEN a change adds or updates a dependency. PUT this `deny.toml` at the root of a crate or workspace that has none:

```toml
[graph]
all-features = true

[advisories]
version = 2
yanked = "deny"

[licenses]
version = 2
allow = [
    "MIT", "MIT-0", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause",
    "ISC", "Zlib", "Unicode-3.0", "MPL-2.0",
]
confidence-threshold = 0.9

[licenses.private]
ignore = true

[bans]
multiple-versions = "warn"
wildcards = "deny"

[sources]
unknown-registry = "deny"
unknown-git = "deny"
allow-registry = ["https://github.com/rust-lang/crates.io-index"]
```

- Advisories: a dependency with a known vulnerability, or a yanked version, fails the check.
- Licences: only those listed. MPL-2.0 is weak copyleft, at file level. A crate the project does not publish (`publish = false` in its `Cargo.toml`) needs no licence of its own.
- Bans: no wildcard versions; duplicate versions of a crate are a warning.
- Sources: crates.io only.

NEVER add a licence to `allow`, or an exception, to make the check pass: ASK the user.

(Checked with cargo-deny 0.19.8.)
