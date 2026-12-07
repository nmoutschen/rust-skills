# Footguns

READ this file when you write logic over iterators, collections, numbers, strings, errors, guards, clones, async code or serde types. Each entry is standard-library or common-crate behaviour that compiles and passes the lints, but does something a reader does not expect.

## Iterators

- `all` returns `true` on an empty iterator, and `any` returns `false`. WHEN an empty input has its own meaning, such as "no rules configured", CHECK for it before calling `all` or `any`.
- `max` and `max_by_key` return the **last** of several equal elements, while `min` and `min_by_key` return the **first**. WHEN ties matter, BREAK them explicitly in the key or the comparison.
- `zip` stops at the shorter iterator, without an error. WHEN both sides must have the same length, CHECK the lengths first, or use `itertools::zip_eq`, which panics on a mismatch.
- Iterator adapters are lazy: `map` with a side effect does nothing until the iterator is consumed. USE a `for` loop for side effects.

## Collections

- `Vec::dedup` removes only **consecutive** duplicates. SORT first, or collect into a set.
- `HashMap` and `HashSet` iterate in an order that changes between runs. WHEN the order reaches an output, a hash, a test assertion or a stored value, USE `BTreeMap` or `BTreeSet`, or sort.

## Numbers

- Integer arithmetic panics on overflow in debug builds and wraps silently in release builds. WHEN a value can overflow, USE `checked_*` and return the error, `saturating_*` WHEN clamping is the meaning, or `wrapping_*` WHEN wrapping is the meaning.
- `Duration` subtraction panics WHEN the result would be negative. USE `checked_sub` or `saturating_sub`.
- Float arithmetic and parsing overflow to infinity without an error: `"1e400".parse::<f64>()` returns `Ok(inf)`. WHEN a result must be finite, CHECK `is_finite()` and return an error.
- `f64::NAN` is not equal to itself, and `partial_cmp` returns `None` for it. SORT and compare floats with `total_cmp`.

## Strings

- `str::len` counts bytes, not characters. `chars().count()` counts Unicode scalar values, which are not what a user sees as characters either. STATE which one a limit uses, in the type's doc comment.
- `"".split(',')` yields one empty string, not nothing. FILTER out empty parts WHEN an empty input means an empty list.

## Errors

- `unwrap_or_default()`, `unwrap_or(..)` and `ok()` on a `Result` turn a failure into a normal value: a file that could not be read for lack of permission looks empty. WHEN one failure means "absent", such as `std::io::ErrorKind::NotFound`, MATCH that kind and return the others.

## Guards

- `let _ = guard_returning_call();` drops the guard at once, so the lock, span or scope ends on the same line. BIND guards to a named variable, such as `let _guard = span.enter();`.

## Ownership

- `clone` on an `Arc` or `Rc` shares the data, but `clone` on most other types copies all of it. WHEN code only reads a value, BORROW it. CHECK that each `clone` serves an ownership need.
- `RefCell`, and `Rc<RefCell<T>>`, move the borrow check from compile time to run time, where a conflict panics. USE them only WHEN the ownership design needs shared mutation, NEVER to silence the borrow checker.

## Async

- A future can be dropped at any `.await`, such as by a timeout, a `select!`, or a server dropping the request of a client that went away. The code after that `.await` never runs. KEEP each change that must be all-or-nothing on one side of an `.await`, or in one transaction, and TEST what happens WHEN the future is dropped between steps.
- A lock guard held across an `.await` can deadlock. Clippy catches the standard library's guards, but a guard that is `Send`, from some other crates, compiles without a warning. DROP every guard before the next `.await`, by locking inside a block or a function. USE an async mutex, such as `tokio::sync::Mutex`, only WHEN the guard must be held across an `.await`.
- An `async fn` that never awaits is a synchronous function behind an `.await`: callers expect it to yield, but its work, such as file I/O, blocks the runtime thread. MARK a function `async` only WHEN it awaits (`clippy::unused_async`).
- Blocking work in a future, such as `std::fs`, a synchronous client or a long computation, stalls every task on that thread. USE the async API, or move the work off the runtime, such as with `tokio::task::spawn_blocking`.

## Serde

- A missing field deserializes to `None` WHEN the field is an `Option`, so "the client left it out" and "the client sent null" look the same. WHEN they mean different things, USE a type that tells them apart.
- `Deserialize` ignores unknown fields by default, so a misspelled field name is silently dropped. DECIDE per input type, and ADD `#[serde(deny_unknown_fields)]` WHEN a typo must be an error.
