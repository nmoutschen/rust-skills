# Context and ports

READ this file when you add or change a command's access to the outside world: the `App`, the `Context`, a port trait, the `Store`, a transaction, or a test double for any of them.

## `App`: the global context

`App` holds the driven adapters, each as a `Box<dyn Port>`. The port traits are the only way the core reaches the outside world.

```rust
/// Driven adapters shared by every request.
///
/// Built once at startup. See [`Context`] for what is specific to one request.
#[derive(bon::Builder)]
pub struct App {
    /// Persistent storage for every kind of domain object.
    pub store: Box<dyn Store>,
    /// Takes payments from customers.
    pub payments: Box<dyn PaymentGateway>,
}

```

- CREATE an `App` with its builder, derived with `bon`: `App::builder().store(..).payments(..).build()`. A missing adapter is a compile error.
- BUILD every adapter outside `App`. The builder takes adapters that are already built, and builds none itself.
- In production, `main` reads the configuration, builds the real adapters and passes them to the builder.
- DO NOT implement `Default` for `App`, and DO NOT add a constructor that builds test doubles, such as `App::in_memory()`. Each test builds the `App` it needs (see [Test doubles](#test-doubles)).

## `Context`: one request

The driving adapter builds a `Context` for each request, with its framework's own mechanism: an axum extractor, a tonic interceptor, async-graphql request data. `Context` holds the `App` through an `Arc` and adds what is specific to that request. Every command takes `&Context` as its first argument.

```rust
/// What a command knows about the request it serves.
pub struct Context {
    /// The adapters shared by every request.
    pub app: Arc<App>,
    /// Who sent the request, and what they may do.
    pub caller: Caller,
    /// Identifies the request in logs and traces.
    pub request_id: RequestId,
    /// When the client stops waiting, if it said.
    pub deadline: Option<Instant>,
}
```

PUT a value in `Context` only IF all three hold:

1. It describes the request, not the operation: who asks and under what conditions, not what they ask for.
2. The driving adapter derives it from the transport: headers, the token, gRPC metadata, or the job that started the run.
3. Any command could need it, not just one.

| In `Context` | Not in `Context` |
|---|---|
| The authenticated caller and their authorization properties: user or service ID, tenant, roles or scopes | Business input, such as the order to ship: it goes in the command's input |
| The request ID | Anything only one command needs: it goes in the command's input |
| The client's deadline, if it sent one | Driven adapters: they are in `App`, reached through `ctx.app` |
| | Mutable state, caches and open transactions |

- HOLD the `App` as `Arc<App>`, NEVER as a borrow: async-graphql request data, tonic and axum request extensions, and axum extractors only accept `'static` values. Clone it with `Arc::clone(&app)`.
- NEVER leak the `App` with `Box::leak` to get a `&'static App`.
- In async-graphql, STORE the `Context` once per request, in the request's data, so resolvers that call different commands share it.

## Port traits

- DECLARE each port as a trait in the core, and implement it in a driven adapter.
- USE `#[async_trait]` on the trait and on each implementation. A plain `async fn` trait cannot be used as `Box<dyn ...>` (rustc error E0038, still true on rustc 1.96). DROP the macro once Rust supports `async fn` in `dyn` traits.
- REQUIRE `Send + Sync` on every port trait: `App` is shared across tokio tasks.
- KEEP each port dyn compatible: no generic methods, and no `Self` outside the receiver (API Guidelines, C-OBJECT).
- RETURN domain types and a port error type from port methods, never an adapter's types, such as `sqlx::Error` or `sqlx::postgres::PgRow`.

## The `Store`

Storage is one port: `Store`. WHEN it grows, SPLIT it into one trait per kind of domain object, and make `Store` their supertrait.

```rust
/// Persistent storage for every kind of domain object.
pub trait Store: OrderStore + CustomerStore + Send + Sync {}
```

### Transactions

BUILD transactions only when a command needs several changes to succeed or fail together, AND the store's production backend supports transactions.

- WHEN it does, ADD a method to `Store` that starts a transaction. It returns a value that borrows the store, and that value implements the same per-kind traits. The command makes its changes through it, then commits. Dropping it without committing rolls back.
- WHEN the backend has no transactions, the `Store` has no transaction method. WRITE each command so the data is valid after every single write: order the writes so a failure halfway leaves no broken state, and make each write safe to retry.
- NEVER emulate transactions over a backend that has none, such as by batching writes until commit. A command will rely on a guarantee the backend cannot give.

## Test doubles

- USE `mockall` mocks for ports in general.
- FOR a `Store`, an in-memory fake is also fine: an implementation backed by a `HashMap` behind a lock, reused across tests.
- BUILD the `App` inside each test, from the doubles that test set up:

```rust
let mut payments = MockPaymentGateway::new();
payments.expect_charge().returning(|_| Ok(ChargeId::new()));

let app = App::builder()
    .store(Box::new(InMemoryStore::new()))
    .payments(Box::new(payments))
    .build();
```
