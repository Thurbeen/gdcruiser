# Rules

Rules describe the dependencies your architecture allows. gdcruiser checks them on every run
unless you pass `--ignore-rules`, and exits `1` when a rule with severity `error` is violated.

## Where the config lives

The first one found wins:

1. the file given with `--config`;
2. `.gdcruiser.json` in the project root;
3. `gdcruiser.json` in the project root;
4. `pyproject.toml` in the project root, when it has a `[tool.gdcruiser]` table or a
   `[[tool.gdcruiser.…]]` array.

Check it with `gdcruiser . --validate-config`. Unknown keys are ignored with a warning; an
unknown severity falls back to `error`, with a warning.

## Rule types

| Type | A violation is |
| --- | --- |
| `forbidden` | a dependency from a `from` module to a `to` module. |
| `allowed` | a dependency from a `from` module to anything the `to` pattern does not match. |
| `required` | a `from` module with no dependency matching `to`. A rule without a `to` pattern is skipped. |

Two flags turn a `forbidden` rule into a different check:

| Flag | A violation is |
| --- | --- |
| `circular: true` | a cycle that passes through a `from` module. Never violated under `--no-cycles`, which skips cycle detection. |
| `orphan: true` | a `from` module with no dependencies and no dependents. |

## Rule fields

| Field | Type | Meaning |
| --- | --- | --- |
| `name` | string | Shown in each violation. Default `unnamed`. |
| `severity` | `error`, `warn`, `info`, `ignore` | Default `error`. Only `error` fails the run; `ignore` turns the rule off. |
| `comment` | string | Shown under the rule name. |
| `from.path`, `from.pathNot` | regex | Source modules to include, and to leave out. |
| `to.path`, `to.pathNot` | regex | Target modules to include, and to leave out. |
| `circular`, `orphan` | bool | See above. `forbidden` rules only. |

Patterns are Python regexes matched with `re.search` against the `res://` path, so `ui/`
matches `res://scenes/ui/menu.gd`. An empty `from` or `to` matches every module.

`options.exclude` is a list of regexes. Matching files are left out of the analysis, and rules
skip dependencies that point at them. `--exclude` on the command line only does the first.

## Examples

Keep UI and core apart, and warn on orphans outside autoloads:

```json
{
  "options": { "exclude": ["addons/"] },
  "forbidden": [
    {
      "name": "no-ui-to-core",
      "comment": "UI must not depend on core game logic",
      "from": { "path": "ui/" },
      "to": { "path": "core/" }
    },
    {
      "name": "no-orphans",
      "severity": "warn",
      "orphan": true,
      "from": { "pathNot": "autoloads/" }
    }
  ]
}
```

Let player scripts depend only on `shared/` and `components/`:

```json
{
  "allowed": [
    { "name": "player-deps", "from": { "path": "player/" }, "to": { "path": "(shared|components)/" } }
  ]
}
```

Make every autoload preload `config.gd`:

```json
{
  "required": [
    { "name": "autoloads-need-config", "from": { "path": "autoloads/" }, "to": { "path": "config\\.gd$" } }
  ]
}
```

Forbid cycles through `core/`:

```json
{
  "forbidden": [
    { "name": "no-cycles-in-core", "circular": true, "from": { "path": "core/" } }
  ]
}
```

The same config in `pyproject.toml`:

```toml
[tool.gdcruiser.options]
exclude = ["addons/"]

[[tool.gdcruiser.forbidden]]
name = "no-ui-to-core"
comment = "UI must not depend on core game logic"
from = { path = "ui/" }
to = { path = "core/" }
```

## Output

Violations follow the analysis in text output, under `RULE VIOLATIONS`, and in a `rules` key in
JSON output:

```text
[ERROR] no-ui-to-core
  UI must not depend on core game logic
    res://ui/hud.gd -> res://core/combat.gd
```
