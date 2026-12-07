# Telemetry

READ this file when you add or change logging, tracing, metrics, or a command's instrumentation.

## Tracing

- USE `tracing` for every log and span. NEVER `println!` or `eprintln!`: the lints reject them.
- WRITE logs as JSON to stdout, with `tracing-subscriber`'s JSON formatter. FILTER levels with `RUST_LOG` (`EnvFilter`).
- INSTRUMENT each command with `#[instrument(skip_all, fields(..))]`. LIST the fields it records explicitly, so no input, and no secret, reaches a log by accident.
- RECORD the request ID from the `Context` on every request's span, so logs from one request can be found together.
- LOG an error once, where it is handled, with its `source()` chain: not at every layer it passes through.

## OpenTelemetry

- EXPORT traces and metrics over OTLP only WHEN the environment provides a collector: `OTEL_EXPORTER_OTLP_ENDPOINT` is set. OTHERWISE, logs only.
- BRIDGE `tracing` spans to OpenTelemetry with `tracing-opentelemetry`, so the same spans become traces.
- PROPAGATE the trace context from incoming requests (W3C `traceparent`) and into outgoing calls from driven adapters.
- FLUSH the exporter on shutdown, so the last spans are not lost.

## Secrets

- NEVER log a secret: a token, a password, a key, personal data. Types holding one get a hand-written `Debug` that hides it.
