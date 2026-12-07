---
name: rust-code
description: Rules for writing Rust code - compile-time safety first, the Rust API Guidelines, common traits, newtypes, docs and lints. Use whenever you write, change or review Rust code. Skills for kinds of Rust projects, such as rust-service, build on this one.
---

# Rust code

USE these rules for all Rust code. The project's own toolchain, lint settings and CI commands come first: where they differ from this skill, they win.

## Principles

1. **Compile-time safety over everything else.** WHEN two designs differ in whether a mistake is caught by the compiler or at run time, CHOOSE the compiler.
2. **Semantic and safe.** A type offers an operation only IF it means something for that type, and never one that can break its invariants.
3. **Operations that can fail return `Result`.** No panics on a path that can fail.
4. **Match enums exhaustively.** NEVER write a `_ =>` arm on an enum the crate controls: a new variant must be a compile error everywhere it matters.
5. **Prefer popular, maintained crates.** Check crates.io for recent releases and downloads before adding one.
6. **Avoid utils.** DO NOT add generic helper traits, `utils` modules or helper crates for convenience.
7. **Follow the Rust API Guidelines** (https://rust-lang.github.io/api-guidelines/). In a service crate, SKIP the ones written for published libraries: C-METADATA, C-RELNOTES, C-STABLE, C-PERMISSIVE, C-SEALED, C-HIDDEN, and C-EXAMPLE on every item.

## Topic files

READ the file for the topic your change touches:

| WHEN you | READ |
|---|---|
| add or change a type, a trait implementation, a constructor or a conversion | `guides/types-and-traits.md` |
| write doc comments, set up a crate, or fix a lint | `guides/docs-and-lints.md` |
| add, update or remove a dependency | `guides/dependencies.md` |

## Before you hand back

RUN, in this order, and fix what fails:

1. `cargo fmt --check`
2. `cargo clippy --all-targets -- -D warnings`
3. `cargo test`
4. `cargo deny check`, WHEN the change adds or updates a dependency.
