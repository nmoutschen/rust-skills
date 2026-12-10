---
name: rust-service
description: How to build a Rust web service - hexagonal architecture with a domain model, commands and ports, axum/tonic/async-graphql adapters on tokio and tower, one error type, and a test pyramid. Use when you create, change or review a Rust service that serves HTTP, gRPC, GraphQL, a CLI or jobs.
---

# Rust service

FOLLOW the base `rust-code` skill first: its rules apply to all Rust code. This skill adds what is specific to services.

## Architecture

A service is hexagonal. The core holds the business; adapters connect it to the outside world.

```
   HTTP (axum)   gRPC (tonic)   GraphQL (async-graphql)   CLI, jobs     ← driving adapters
          \            |               |                  /
           ▼           ▼               ▼                 ▼
        ┌──────────────────────────────────────────────────┐
        │ commands     one async fn per operation          │
        │ domain       types, invariants, representations  │  ← the core
        │ ports        traits for what the core needs      │
        │ App, Context driven adapters; per-request data   │
        └──────────────────────────────────────────────────┘
           ▲                        ▲
     Postgres, ...           other services, queues        ← driven adapters
```

- **Commands hold all business logic.** Every operation is a command, reads included. A command is a bare `async fn` that takes `&Context` and its input, and returns `Result<Response, commands::Error>`. Its input and response types live in the same file.
- **The domain model holds types, not logic:** data, invariants, conversions and representations.
- **Ports are traits** the core declares and driven adapters implement. `App` holds them as `Box<dyn Port>`.
- **Driving adapters** convert input, call a command, and convert the result. They hold no business rule.
- **The core imports no adapter crate**, such as sqlx, axum, tonic, async-graphql, utoipa or schemars. `scripts/check_core_imports.py` checks it.
- **The base is tokio and tower.** One crate per service. A repository with several services, or with shared libraries, is a Cargo workspace.

## Crate layout

```
src/
  main.rs          reads configuration, builds the adapters and the App, starts the servers
  context.rs       App and Context
  domain/          domain types
  ports/           port traits, their error types, BoxError
  commands/        mod.rs holds Error; one file per command
  adapters/
    http/  grpc/  graphql/     driving adapters
    postgres/  ...             driven adapters
```

A command file follows the base skill's order within a file: the command `async fn` first, then its input type, then its response type, then private helpers, then tests. A `mod.rs` leads with its `//!` doc comment and the items it re-exports.

## Topic files

READ the file for the topic your change touches, before you change it:

| WHEN you | READ |
|---|---|
| change `App`, `Context`, a port, the `Store`, or a transaction | `guides/context-and-ports.md` |
| add or change a domain type, a newtype, or an operation on one | `guides/domain-model.md` |
| add or change a failure, a port error, or how an adapter reports errors | `guides/errors.md` |
| add or change an HTTP route, gRPC method, GraphQL resolver, CLI command or job | `guides/driving-adapters.md` |
| add or change a test or a test double | `guides/testing.md` |
| add or change logging, tracing, metrics or instrumentation | `guides/telemetry.md` |
| change `main`, the configuration, startup, shutdown or deployment | `guides/startup-and-config.md` |

## Before you hand back

RUN, and fix what fails:

1. The checks in the base `rust-code` skill: format, Clippy with `-D warnings`, `check_changed.py`, tests, `cargo deny check`.
2. `python3 scripts/check_core_imports.py <crate-dir>`. IF the crate uses another layout, PASS its core paths with `--core`.
3. The tests of the commands and adapters the change touched, then the full suite.
