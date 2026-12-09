---
name: rust-code
description: Rules for writing Rust code - compile-time safety first, the Rust API Guidelines, common traits, newtypes, docs and lints. Use whenever you write, change or review Rust code. Skills for kinds of Rust projects, such as rust-service, build on this one.
---

# Rust code

USE these rules for all Rust code. The project's own toolchain and CI commands come first. A project's lint settings decide what its CI accepts, not what you write: WHEN they are looser than this skill's, the code you add or change still follows this skill. DO NOT change the project's lint settings unless the user asks.

## Principles

1. **Compile-time safety over everything else.** WHEN two designs differ in whether a mistake is caught by the compiler or at run time, CHOOSE the compiler.
2. **Semantic and safe.** A type offers an operation only IF it means something for that type, and never one that can break its invariants.
3. **Operations that can fail return `Result`, and no failure is dropped.** No panics on a path that can fail. NEVER turn an error into nothing: PROPAGATE it with `?`, HANDLE it, or LOG it with the reason it is safe to go on.
4. **Match enums exhaustively.** NEVER write a `_ =>` arm on an enum the crate controls: a new variant must be a compile error everywhere it matters.
5. **Prefer popular, maintained crates.** Check crates.io for recent releases and downloads before adding one.
6. **Avoid utils.** DO NOT add generic helper traits, `utils` modules or helper crates for convenience.
7. **Name collections in the plural.** A variable, field, parameter or function that holds or returns a collection, such as a `Vec`, a slice, a `HashMap`, a `HashSet` or an iterator, MUST have a plural name: `orders`, NEVER `order_list`, `order_vec` or `order_map`. A single value MUST have a singular name.
8. **Optional only when absence means something.** USE `Option<T>` only WHEN "no `T`" is a meaning the code acts on. See `guides/types-and-traits.md`.
9. **Follow the Rust API Guidelines** (https://rust-lang.github.io/api-guidelines/). In a service crate, SKIP the ones written for published libraries: C-METADATA, C-RELNOTES, C-STABLE, C-PERMISSIVE, C-SEALED, C-HIDDEN, and C-EXAMPLE on every item.

## Before you write

- READ the imports, constructors, trait implementations and call sites around the code you change, before you change a signature or call a method. Wrong names, paths and methods are the most common compile errors in agent-written Rust.
- READ the documentation of the dependency version in `Cargo.lock`, not the API you remember. A function whose behaviour changed between versions still compiles.

## Order within a file

A reader, human or agent, reads a file from the top and often stops after the first screen. LEAD with what the file is for, and PUT detail below it, so the top of a file explains the rest.

WRITE a file's items in this order:

1. The `//!` doc comment: what the file holds, in one or two sentences.
2. `use` statements, then `mod` declarations, as the Rust Style Guide requires.
3. The item the file exists for, such as the command, the type or the trait its name refers to. IF a file has several public items, PUT the most important first.
4. The other public items, in order of importance. PUT each type's `impl` blocks right after the type: inherent `impl` first, then trait implementations.
5. Private helpers, constants and types, each below the first item that uses it. A caller comes before what it calls.
6. `#[cfg(test)] mod tests`, last (`clippy::items_after_test_module`).

- NEVER put a private helper, a constant or a support type above the item that uses it.
- WHEN you add an item to an existing file, PUT it where this order places it. DO NOT reorder the rest of the file unless the user asks: a moved item hides the real change in the diff.
- DO NOT enable `clippy::arbitrary_source_item_ordering`. Its default configuration groups a module's items by kind (constants, then types, then functions) and sorts struct fields and enum variants by name. That puts a constant above the function that uses it and a command's input type above the command.

## Topic files

READ the file for the topic your change touches:

| WHEN you | READ |
|---|---|
| add or change a type, an optional value, a trait implementation, a constructor or a conversion | `guides/types-and-traits.md` |
| write doc comments, set up a crate, or fix a lint | `guides/docs-and-lints.md` |
| add, update or remove a dependency | `guides/dependencies.md` |
| write logic over iterators, collections, numbers, strings, errors, guards, clones, async code or serde types | `guides/footguns.md` |

## While you work

- RUN `cargo check` on the crate you change after each step. It skips code generation, so also RUN `cargo test --no-run` before you rely on the build.
- RUN the focused test for the behaviour you change, such as `cargo test <name>`, before the full suite.

## Before you hand back

RUN, in this order, and fix what fails:

1. `cargo fmt --check`
2. `cargo clippy --all-targets -- -D warnings`
3. `python3 scripts/check_changed.py <workspace-dir> --base <ref>`, with `--base` set to where your change starts, such as `main` for a branch. It checks only the lines you changed: with this skill's lints, which the project may not set, and with the rules Clippy has no lint for.
4. `cargo test`. IF the project runs tests with `cargo nextest`, RUN `cargo test --doc` as well: nextest does not run doctests.
5. `cargo deny check`, WHEN the change adds or updates a dependency.

## When you review

RUN `scripts/check_changed.py` with `--base` set to where the change starts. Then CHECK the rules no tool checks:

- A `String` or integer field that holds one of a fixed set of values, such as a kind or a status, is an enum.
- An `Option` field that is always set in some states and never in others is a type split by state.
- A `bool` or `Option` argument is a type that names its meaning.
- A `Result` turned into a value, by `unwrap_or_default`, `unwrap_or` or `ok`, does not hide a failure the caller must see.
- An `async fn` does no blocking work, such as `std::fs`, and holds no `std::sync::Mutex` guard while it does slow work.
- A newtype checks its value when it is built, not in a method callers must remember to call.
- Each file the change adds or extends leads with the item it exists for, and no private helper, constant or support type sits above the item that uses it.
