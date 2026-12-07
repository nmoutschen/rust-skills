# Docs and lints

READ this file when you write doc comments, set up a crate, or fix a lint.

## Doc comments

Every item has a doc comment, private items included. The lints below enforce it.

- WRITE each doc comment so it is understandable on its own, without reading the code that uses the item.
- FOLLOW the architecture's hierarchy. An item explains itself in terms of what it depends on, never in terms of what depends on it. A domain type is understandable without the code that uses it. A higher-level item does not re-explain a lower-level one: it links to it, such as ``[`Order`]``.
- ADD an `# Errors` section to a function that returns `Result`, and a `# Panics` section to one that can panic (C-FAILURE).
- PUT code names in backticks.
- WHEN code looks odd but is sound, such as building a value without its usual validation because it is valid by construction, WRITE a comment that says why.

## Lints

PUT this in the crate's `Cargo.toml`. In a workspace, PUT it under `[workspace.lints.rust]` and `[workspace.lints.clippy]`, and add `lints.workspace = true` to each crate.

```toml
[lints.rust]
missing_docs = "warn"
unsafe_code = "forbid"

[lints.clippy]
pedantic = { level = "warn", priority = -1 }
must_use_candidate = "allow"

# docs
missing_docs_in_private_items = "warn"
missing_errors_doc = "warn"
missing_panics_doc = "warn"
doc_markdown = "warn"

# no hidden crashes
unwrap_used = "warn"
expect_used = "warn"
panic = "warn"
todo = "warn"
unimplemented = "warn"
indexing_slicing = "warn"

# no silently dropped errors
let_underscore_must_use = "warn"
unused_result_ok = "warn"

# no debugging leftovers
dbg_macro = "warn"
print_stdout = "warn"
print_stderr = "warn"

# clarity
allow_attributes_without_reason = "warn"
clone_on_ref_ptr = "warn"
as_conversions = "warn"
wildcard_enum_match_arm = "warn"
```

PUT this in `clippy.toml`, so tests may unwrap, panic, index and print:

```toml
allow-unwrap-in-tests = true
allow-expect-in-tests = true
allow-panic-in-tests = true
allow-indexing-slicing-in-tests = true
allow-dbg-in-tests = true
allow-print-in-tests = true
```

- The lints are warnings while you work. `cargo clippy --all-targets -- -D warnings` fails on any of them before you hand back.
- IN a project that does not set these lints, DO NOT add them unless the user asks: on existing code they can raise thousands of warnings. RUN `scripts/check_changed.py` instead, which applies them to the lines you change.
- WHEN the user asks to adopt them in such a project, ADD them one crate at a time, and FIX that crate's warnings before the next.
- WHEN you set up a crate or a CI pipeline, RUN `cargo fmt --check` and `cargo clippy --all-targets -- -D warnings` in CI, so a warning fails the build.
- FIX the code, not the lint. IF a lint must be allowed, `#[allow(..)]` it on the smallest item, with `reason = ".."`.

## Unsafe code

`unsafe_code` is forbidden. IF a crate needs `unsafe`, such as to call C code, ASK the user before relaxing the lint. Then:

- `forbid` cannot be overridden: CHANGE it to `deny`, and `#[allow(unsafe_code, reason = "..")]` only the module that needs it.
- PUT the unsafe code in that one small module, behind a safe API that no caller can misuse.
- WRITE a `// SAFETY:` comment on each `unsafe` block, naming the condition it relies on and the code that ensures it. ENABLE `clippy::undocumented_unsafe_blocks`.
- REVIEW the safe code that sets up that condition as well: a safe method that changes it can break the `unsafe` block.
- RUN the module's tests under Miri (`cargo +nightly miri test`). A pass covers only the paths the tests run, not every caller.

(Lint and configuration names checked against clippy 0.1.96.)
