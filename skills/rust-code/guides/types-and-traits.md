# Types and traits

READ this file when you add or change a type, a trait implementation, a constructor or a conversion.

## Common traits

IMPLEMENT common traits when needed, never "for completeness":

- **Always:** `Debug`. WRITE it by hand WHEN a field holds a secret, so the secret never reaches a log. The `Debug` output is never empty (C-DEBUG, C-DEBUG-NONEMPTY).
- **By default on data types:** `Serialize`, `Deserialize`.
- **On IDs and other small value types**, such as `OrderId` or `Email`: `Clone`, `Copy` IF the data allows it, `PartialEq`, `Eq`, `Hash`.
- **Everything else**, such as `Clone` on other types, `PartialOrd`, `Ord`, `Display` or `Default`: only WHEN code in the same change uses it, such as a `HashMap` key, sorting, formatting into a message, or `default()`.

## `Default`

- IMPLEMENT `Default` only WHEN the type has an obvious, unsurprising default.
- NEVER make a test version of a type its `Default`, such as a value wired to in-memory doubles. GIVE it a named constructor, or build it in the test.
- IF a type has both `new()` and `Default`, they do the same thing (C-CTOR).

## Constructors and builders

- CONSTRUCTORS are static, inherent methods: `new`, or `with_..` for a variant (C-CTOR).
- USE a builder for a type with several inputs. DERIVE it with `bon` (`#[derive(bon::Builder)]`), so a missing required input is a compile error, not a run-time error.

## Conversions

- IMPLEMENT `From` WHEN the conversion cannot fail, and `TryFrom` WHEN it can. NEVER implement `Into` or `TryInto` directly (C-CONV-TRAITS).
- NAME ad-hoc conversions `as_` (free, borrowed to borrowed), `to_` (costly) and `into_` (takes ownership) (C-CONV).
- USE the standard trait WHEN one matches what you need: `TryFrom` to create, `AsRef` to read, `From<Wrapper> for Inner` to take the inner value.

## Newtypes

- USE a newtype to tell apart values that share a representation, such as an ID and a count (C-NEWTYPE).
- PASS meaning through types, not `bool` or `Option` arguments (C-CUSTOM-TYPE).
- KEEP fields private, so the type can keep its invariants (C-STRUCT-PRIVATE).
- NEVER implement `Deref` on a newtype: only smart pointers implement `Deref` (C-DEREF).

## Errors

- Error types implement `std::error::Error`, `Debug` and `Display`, and are `Send + Sync`. NEVER use `()` as an error type (C-GOOD-ERR).
- `Display` messages are lowercase, without trailing punctuation.
- DERIVE error types with `thiserror`.

## Traits you define

- A trait that may be used as `dyn Trait` stays dyn compatible: no generic methods, and no `Self` outside the receiver (C-OBJECT).
- DO NOT repeat derived traits as bounds on a generic struct (C-STRUCT-BOUNDS).
