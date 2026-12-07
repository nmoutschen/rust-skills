# Driving adapters

READ this file when you add or change how clients reach the service: an HTTP route, a gRPC method, a GraphQL resolver, a CLI command or a job.

## Crates

USE these by default, all on tokio:

| Protocol | Crate |
|---|---|
| HTTP | axum |
| gRPC | tonic |
| GraphQL | async-graphql, served through axum |

## What a handler does

A handler, resolver or gRPC method does these things, and nothing else:

1. VERIFY authentication, and map the transport's auth data (token claims, gRPC metadata) into the authorization properties in the `Context`.
2. CONVERT the input into the command's input with `TryFrom`.
3. CALL the command.
4. CONVERT the result with `From`, or map the error (see `errors.md`).

- NEVER put a business rule in a handler: an `if` that decides what the business allows goes in the command.
- A GraphQL resolver MAY call several commands to fill the fields of one response. They share the request's `Context`.

## Building the `Context`

- BUILD the `Context` with the framework's own mechanism: an axum extractor, a tonic interceptor, async-graphql request data. See `context-and-ports.md` for what goes into it.
- In async-graphql, STORE the `Context` once per request, so resolvers that call different commands share it.

## Adapter types

- An HTTP handler MAY return a domain type as its body, such as `Json<Order>`: domain types derive serde, which belongs to no adapter. BUT schema derives for the API document, such as utoipa's `ToSchema` or schemars' `JsonSchema`, go on adapter types only: WHEN a route's body must appear in the OpenAPI document, its body is an adapter type.
- DEFINE an adapter type WHEN the adapter needs something the domain type cannot carry: a derive from the adapter's crate (such as async-graphql's `SimpleObject`, so `GraphQLOrder`), or a different shape.
- HANDLE transport concerns in the adapter, as the protocol expects them: the transport side of pagination (page tokens, `Link` headers, GraphQL connections), response envelopes, links, and similar.
- CONVERT between adapter and domain types with `From` when the conversion cannot fail, and `TryFrom` when it can, such as for client input.

## API contracts

- gRPC: the `.proto` files are the contract; tonic generates the code from them.
- GraphQL: async-graphql generates the schema from the Rust types.
- HTTP: code-first. GENERATE the OpenAPI document from the Rust code with a popular crate, such as utoipa, or schemas from schemars. Their derives go on adapter types, never on domain types. NEVER hand-write an OpenAPI document next to the code.
