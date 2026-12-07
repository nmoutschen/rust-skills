# rust-skills

Prescriptive skills for AI coding agents that write Rust. Each skill is a set of rules an agent
follows while it writes, changes or reviews code, so the result fits one consistent way of
building Rust software.

## Skills

| Skill | Use it for |
|---|---|
| [`rust-code`](skills/rust-code/SKILL.md) | All Rust code: compile-time safety first, the Rust API Guidelines, common traits, newtypes, docs, lints and dependency checks. |
| [`rust-service`](skills/rust-service/SKILL.md) | Web services, on top of `rust-code`: hexagonal architecture with commands, ports and adapters; axum, tonic and async-graphql on tokio and tower; errors, testing, telemetry, startup and configuration. |

## Layout

Each skill keeps its entry point short and loads detail only when a task needs it:

```
skills/<skill>/
  SKILL.md     principles, and an index of the guides
  guides/      one file per topic, read when a change touches it
  scripts/     checks the agent runs, where a rule can be checked mechanically
```

## Installing

Copy or symlink the skill folders into a directory your agent loads skills from. For Claude Code:

```sh
# for every project
ln -s "$PWD/skills/rust-code" "$PWD/skills/rust-service" ~/.claude/skills/

# or for one project
mkdir -p .claude/skills && cp -R skills/rust-code skills/rust-service .claude/skills/
```

`rust-service` builds on `rust-code`: install both.

## License

[MIT](LICENSE)
