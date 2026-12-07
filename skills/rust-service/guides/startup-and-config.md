# Startup and configuration

READ this file when you change `main`, the configuration, how the service starts or stops, or how it is deployed.

## Deployment

- DEFAULT to Kubernetes. The configuration comes from a ConfigMap, mounted as a YAML file. Secrets come from Kubernetes Secrets, as environment variables.
- A service MAY also run on AWS Lambda, through `lambda_http`, as one more driving adapter: the architecture does not change.

## Configuration

- PARSE the command line and the environment with `clap` (derive, with the `env` feature):
  - the path to the YAML file, such as `--config`, with `env = "CONFIG_PATH"`;
  - each secret, with `env = ".."` and `hide_env_values = true`, so `--help` never prints it.
- READ the YAML file into one typed `Config` struct with `serde` and `serde-saphyr`. MARK each struct `#[serde(deny_unknown_fields)]`, so a misspelt key fails instead of being ignored.
- NEVER put a secret in the YAML file or the ConfigMap.
- USE domain types for values with rules, such as a port number, a URL or a pool size: parse, don't validate (see `domain-model.md`).
- VALIDATE everything at startup. IF any value is missing or invalid, the service REFUSES to start and says which value and why. NEVER fall back to a default for a value the operator got wrong.
- GIVE every type that holds a secret a hand-written `Debug` that hides it.
- PASS each adapter the part of `Config` it needs. NEVER read the environment or the file outside `main`.

(Checked with clap 4.6 and serde-saphyr 3.0. `serde_yaml` is deprecated: do not use it.)

## Startup

`main` does these steps, in order:

1. INITIALIZE telemetry (see `telemetry.md`), so the next steps can log.
2. PARSE the arguments and read the configuration. STOP with a clear error IF it is invalid.
3. BUILD the driven adapters from the configuration.
4. BUILD the `App` with its builder, and wrap it in an `Arc`.
5. START the driving adapters.

## Health and shutdown

- SERVE a liveness endpoint that answers while the process runs, and a readiness endpoint that answers only once the service can take requests. Kubernetes probes use them.
- ON SIGTERM, STOP accepting new requests, FINISH the requests in flight, then exit: axum's `with_graceful_shutdown`, tonic's `serve_with_shutdown`.
- FLUSH the telemetry exporter before the process exits.
