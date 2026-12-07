# Types and traits

READ this file when you add or change a type, an optional value, a trait implementation, a constructor or a conversion.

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
- NEVER generate a fresh value, such as a random ID or the current time, in `Default`. NAME that constructor for what it does, such as `generate()`.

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
- A value from a fixed set, such as a kind, a status or a mode, is an enum, never a `String` or an integer. WHEN the set comes from outside and can grow, ADD a variant that keeps the unknown value, such as `Other(String)`.
- KEEP fields private, so the type can keep its invariants (C-STRUCT-PRIVATE).
- CHECK the value WHEN the newtype is built: IMPLEMENT `TryFrom`, and deserialize through it with `#[serde(try_from = "..")]`. NEVER offer a check such as `is_valid()` that callers must remember to call.
- NEVER implement `Deref` on a newtype: only smart pointers implement `Deref` (C-DEREF).

## Optional values

`Option<T>` says one thing: there may be no `T`, and that is a normal case the code handles.

- USE `Option<T>` only WHEN `None` has a meaning, and that meaning is "there is no `T`", such as a deadline the client did not send.
- WHEN `None` would stand for something more specific, such as "no limit", "use the default" or "inherit from the parent", USE an enum whose variants name each case.
- WHEN a value is always there in some states and never in others, SPLIT the type by state, so the compiler knows which one it has. DO NOT make the field `Option` and check it at run time.
- NEVER use `Option` to defer filling a value that is always there, such as a field set after construction. BUILD the value complete, with a builder IF it has several inputs.
- NEVER use `Option<T>` for "not found or failed": a failure is a `Result`.
- NEVER use a sentinel, such as an empty string, `0` or `-1`, to mean "no value". The compiler cannot tell it from a real value. USE `Option`, or an enum WHEN the absence has a more specific meaning.

## Errors

- Error types implement `std::error::Error`, `Debug` and `Display`, and are `Send + Sync`. NEVER use `()`, `String` or `&str` as an error type: a caller cannot match on the cause (C-GOOD-ERR).
- CARRY the values a caller needs to act on in the error's variants, not in a preformatted message.
- `Display` messages are lowercase, without trailing punctuation.
- DERIVE error types with `thiserror`.

## Traits you define

- A trait that may be used as `dyn Trait` stays dyn compatible: no generic methods, and no `Self` outside the receiver (C-OBJECT).
- DO NOT repeat derived traits as bounds on a generic struct (C-STRUCT-BOUNDS).
