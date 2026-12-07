# Domain model

READ this file when you add or change a domain type: a newtype, an enum, or a struct in the domain model.

## What belongs in the domain model

- PUT the service's types in the domain model: their data, their invariants, and their representations.
- PUT business logic in commands, never in domain types. A domain type MAY have methods and trait impls for transformations and representations: conversions, formatting, parsing. A rule about what the business allows is logic, and it goes in a command.

## Parse, don't validate

A type, or an enum variant, means exactly what it says. IF a value exists, it is valid: no code that holds one ever checks it again.

- ENFORCE each invariant inside the type, with no way around it. IF a name holds at most 10 characters, NOTHING can make it hold 12:
  - no public field;
  - no setter or `&mut` access to the inner value that skips the check;
  - no unchecked constructor, and never `nutype`'s `new_unchecked` feature;
  - no `Deserialize` that skips the check. `nutype`'s `Deserialize` runs the same validation.
- BALANCE the invariant with usability and UX. The type must stay easy to create, read and convert, and a rejected value must say why:
  - derive `AsRef`, `Display` and `TryFrom` where callers need them (common traits are derived when code uses them; see the base `rust-code` skill);
  - read the inner value through `as_ref()` or `into_inner()`;
  - NEVER derive `Deref` to make a newtype easier to use: only smart pointers implement `Deref` (API Guidelines, C-DEREF);
  - keep the error type `nutype` generates, such as `LenCharMaxViolated`, so the adapter can tell the client which rule the value broke.

## Representation

A newtype MAY store its value in a different form from the one it is parsed from or shown as. `url::Url` is parsed from a string, but stores the normalized string together with the position of each part (where the scheme ends, where the host starts and ends, the port, and so on), so `url.host()` does not parse again. (Checked in url 2.5.9.)

- CHOOSE the internal form that best serves what the type means and what code does with it. Parse once, in the constructor, and NEVER parse the same value again in each method.
- KEEP the internal form private. Expose it through methods and conversions, so it can change without changing callers (API Guidelines, C-NEWTYPE-HIDE).
- The serialized form MAY differ from the internal one. WHEN it does, SERIALIZE through the same conversions callers use, such as `#[serde(try_from = "String", into = "String")]`, so deserializing still runs the validation.

## Operations on a newtype

A newtype offers the operations its inner type has, IF they make sense for what the type means, and keeps its invariant through each of them. For example, a `Probability(f64)` between 0 and 1:

- the product of two probabilities is always between 0 and 1, so `Probability` implements `Mul`;
- the sum of two probabilities can exceed 1 (0.6 + 0.6), so `Probability` does NOT implement `Add`;
- an ID wrapping a `u64` has no arithmetic at all: adding two IDs means nothing.

- IMPLEMENT an operation only IF it makes sense for the type's meaning. Operators behave as their symbol promises (API Guidelines, C-OVERLOAD).
- USE the standard trait when one matches what the operation does: the `std::ops` traits for arithmetic, `TryFrom` to create, `AsRef` to read, `From<Probability> for f64` to take the inner value. DO NOT add a helper trait of your own, such as `TryAdd`.
- IF the result is valid for every valid input, IMPLEMENT the operator with `Output = Self`. `Probability * Probability`.
- IF the result can break the invariant, IMPLEMENT the operator with `Output = Result<Self, Error>`, built through the same validation as `try_from`. `Probability + Probability` returns `Result<Probability, ProbabilityError>`, so 0.6 + 0.6 is an `Err`, never a panic, a wrapped value or a clamped one.
  - To allow chains such as `p1 + p2 + p3`, ALSO IMPLEMENT the operator for `Result<Self, Error>` on the left: it applies the operation to an `Ok` and passes an `Err` through.
  - DO NOT implement the assigning operators (`AddAssign` and others) for these: they cannot return a `Result`.
  - IMPLEMENT the four forms the inner type has, owned and borrowed on each side (`Add<Probability> for Probability`, `Add<&Probability> for Probability`, and so on). A `macro_rules!` macro in the type's module may generate them.
- WHEN the code builds the inner value directly because the result is valid by construction, such as `Probability(self.0 * rhs.0)`, WRITE a comment that says why it is always valid. Code that looks odd but is sound always says why.

## Newtypes with `nutype`

USE `nutype` for a newtype with an invariant. Example, from no particular service:

```rust
use nutype::nutype;

/// A name shown to other users: 1 to 10 characters, without surrounding spaces.
#[nutype(
    sanitize(trim),
    validate(not_empty, len_char_max = 10),
    derive(Debug, Clone, PartialEq, Eq, Hash, AsRef, Display, TryFrom, Serialize, Deserialize),
)]
pub struct DisplayName(String);
```

- `DisplayName::try_new("  Nico  ")` returns `Ok`, with the value trimmed to `"Nico"`.
- `DisplayName::try_new("abcdefghijkl")` returns `Err(DisplayNameError::LenCharMaxViolated)`.
- Deserializing `"abcdefghijkl"` from JSON fails with the same rule.

(Checked with nutype 0.8.0.)

## Enums with `strum`

USE `strum` for an enum that converts to and from strings, instead of hand-written `match`es on string literals:

```rust
/// How a notification reaches its recipient.
#[derive(Debug, Clone, Copy, PartialEq, Eq, strum::EnumString, strum::Display, strum::IntoStaticStr)]
#[strum(serialize_all = "snake_case")]
pub enum Channel {
    Email,
    Sms,
}
```

`"sms".parse::<Channel>()` returns `Ok(Channel::Sms)`, and `Channel::Email` displays as `email`. (Checked with strum 0.28.0.)
