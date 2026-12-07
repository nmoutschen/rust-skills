# Testing

READ this file when you add or change a test, a test double, or code that needs tests.

## The pyramid

WRITE many unit tests, fewer service tests, and few end-to-end tests.

| Level | What it checks | Doubles |
|---|---|---|
| Domain types | Validation at its edges, and with generated inputs (`proptest`); operations keep the invariant | none |
| Commands | Each command's results, errors and calls to ports | `mockall` mocks; a fake `Store` |
| Driven adapters | Each port implementation against the real backend, such as Postgres in a container | none |
| Driving adapters | Input conversion, auth mapping, error mapping, pagination | an `App` built from doubles |
| End to end | The wiring and the deployment: configuration, permissions, and the assumptions the doubles make | none |

## Test doubles

- USE `mockall` for ports: `#[cfg_attr(test, mockall::automock)]` before `#[async_trait]`. CHECK the calls a command makes with `.times(..)` and `.with(..)`, and call `checkpoint()` to verify that every expected call happened.
- A fake `Store`, in memory, is fine WHEN comparing the state before and after says more than the calls do.
- TEST the fake: test code is code.
- DOCUMENT each shortcut the fake takes compared with the real backend, such as not deduplicating on an event ID. A bug can hide in that gap.

## Commands

- SPLIT complex logic into side-effect-free functions in the command's module, so each factor is tested alone: five factors with five outcomes each need 5 × 5 cases, not 5⁵.
- TEST those functions alone, AND the whole command with its doubles, so the parts are also checked together.
- USE `rstest`: `#[case]` for listed cases, `#[values]` for combinations.

## Domain types

- TEST validation at its edges, such as 0.0 and 1.0 for a probability.
- USE `proptest` to check validation and operations over generated inputs: valid values are accepted, invalid ones rejected, and each operation keeps the invariant.
- A round trip, such as decoding what you encoded, passes WHEN both sides share the same mistake. ALSO check representations against literal examples, or against an independent implementation.

## Writing a test

- COMMENT each test with `// GIVEN`, `// WHEN` and `// THEN`.
- WRITE expected values as literals, NEVER with the code's own constants: a constant changed by mistake must fail the test.
- RETURN `Result<(), BoxError>` from tests and use `?`.
- ASSERT with `assert_eq!`, `assert!` and `assert!(matches!(..))`.
- NEVER change an existing test's expected result to make it pass. IF a test conflicts with the request, STOP and say so.

## Deeper checks

- FUZZ code that parses input from outside the program, with `cargo-fuzz`.
- WHEN you port or rewrite code, RUN the old and the new implementation on the same inputs and compare the results, errors included.
- RUN `cargo mutants --in-diff` on the changed code to find logic the tests do not check. A surviving mutant calls for a missing assertion.
