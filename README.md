# gdcruiser

Static dependency analyzer for [Godot](https://godotengine.org/) projects, inspired by
[dependency-cruiser](https://github.com/sverweij/dependency-cruiser). It reads your `.gd`,
`.tscn` and `.tres` files, builds the dependency graph, finds circular dependencies and checks
architecture rules. It exits non-zero on a cycle or a rule error, so it fits in CI and pre-commit.

![A dependency graph found by gdcruiser, with a cycle in red](docs/output-formats.svg)

## Install

Requires Python 3.13+.

```bash
pip install gdcruiser
# or
uv tool install gdcruiser
```

## Quick start

```bash
gdcruiser .                          # analyze the current project
gdcruiser . -f json -o deps.json     # write JSON instead of text
gdcruiser . -f dot | dot -Tsvg > deps.svg
```

Add rules in `.gdcruiser.json` at the project root:

```json
{
  "forbidden": [
    { "name": "no-ui-to-core", "from": { "path": "ui/" }, "to": { "path": "core/" } }
  ]
}
```

Then run `gdcruiser .` again: each matching dependency is reported and the exit code is 1.

## Documentation

- [Usage](docs/usage.md): every option, exit codes, caching, pre-commit
- [Rules](docs/rules.md): config files, rule types and examples
- [Output formats](docs/output-formats.md): text, JSON, DOT, Mermaid
- [What gets parsed](docs/dependencies.md): GDScript patterns, scenes, resources, autoloads
- [Architecture](docs/architecture.md) and [development](docs/development.md)

## License

[MIT](LICENSE)
