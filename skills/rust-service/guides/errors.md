# Errors

READ this file when you add or change a command's failure, a port's error type, or how a driving adapter reports an error.

## The commands' error type

- ALL commands in a service return the same enum: `commands::Error`, or the crate's `Error`. One for the whole crate, never one per command.
- ADD a variant for a kind of failure that several commands share. NEVER add a variant for a single command's failure: 50 commands with 3 failures each must not give 150 variants. The enum grows with the domain, not with the number of commands.
- CARRY typed values from the domain in each variant, never preformatted strings. The adapter decides how to word the failure for its client.
- WHICH variants exist is the service's decision: this file prescribes the structure only.
- WRAP port errors in one variant of `Error`.

## Port errors

- GIVE each port its own error type.
- GIVE that type a variant that carries the adapter's error as a `BoxError`. The adapter boxes its error, such as a `sqlx::Error`, so it reaches the core without the core importing the adapter's types.
- DEFINE `BoxError` in the core, not from `tower::BoxError`:

```rust
/// An error from outside the core, kept whole for logs and `source()` chains.
pub type BoxError = Box<dyn std::error::Error + Send + Sync>;
```

## Reporting errors in driving adapters

- MAP `Error` in each driving adapter with an exhaustive `match`, so a new variant is a compile error until each adapter decides how to report it: an HTTP status, a gRPC status, or a GraphQL error.
- NEVER add a `_ =>` arm to that `match`. It silences the compile error the design relies on. `clippy::wildcard_enum_match_arm` flags it.
- ALL error types implement `std::error::Error`, `Debug` and `Display`, and are `Send + Sync`. `Display` messages are lowercase, without trailing punctuation (API Guidelines, C-GOOD-ERR).
