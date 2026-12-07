# Footguns

READ this file when you write logic over iterators, collections, numbers, strings, guards or serde types. Each entry is standard-library or common-crate behaviour that compiles and passes the lints, but does something a reader does not expect.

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
- `f64::NAN` is not equal to itself, and `partial_cmp` returns `None` for it. SORT and compare floats with `total_cmp`.

## Strings

- `str::len` counts bytes, not characters. `chars().count()` counts Unicode scalar values, which are not what a user sees as characters either. STATE which one a limit uses, in the type's doc comment.
- `"".split(',')` yields one empty string, not nothing. FILTER out empty parts WHEN an empty input means an empty list.

## Guards

- `let _ = guard_returning_call();` drops the guard at once, so the lock, span or scope ends on the same line. BIND guards to a named variable, such as `let _guard = span.enter();`.

## Serde

- A missing field deserializes to `None` WHEN the field is an `Option`, so "the client left it out" and "the client sent null" look the same. WHEN they mean different things, USE a type that tells them apart.
- `Deserialize` ignores unknown fields by default, so a misspelled field name is silently dropped. DECIDE per input type, and ADD `#[serde(deny_unknown_fields)]` WHEN a typo must be an error.
