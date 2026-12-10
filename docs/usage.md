# Usage

```text
gdcruiser [-h] [-f {text,json,dot,mermaid}] [-o FILE] [--no-cycles] [-v]
          [--config FILE] [--validate-config] [--ignore-rules]
          [--exclude PATTERN] [--cache] [--cache-file FILE] [path]
```

| Option | What it does |
| --- | --- |
| `path` | The Godot project to analyze. Default: the current directory. |
| `-f`, `--format` | `text` (default), `json`, `dot` or `mermaid`. See [output formats](output-formats.md). |
| `-o`, `--output FILE` | Write to `FILE` instead of stdout. |
| `--no-cycles` | Skip cycle detection. |
| `--config FILE` | Use this config file (`.json` or `pyproject.toml`) instead of discovering one. See [rules](rules.md). |
| `--validate-config` | Check the config, print the rule counts and exit. |
| `--ignore-rules` | Do not evaluate rules. |
| `--exclude PATTERN` | Leave out of the scan every file whose `res://` path matches this regex. Repeatable. Rules still check dependencies that point at those files; `options.exclude` in the config skips those too. |
| `--cache` | Reuse parse results from `.gdcruiser_cache.json` in the project. |
| `--cache-file FILE` | Use `FILE` as the cache. Turns `--cache` on. |
| `-v`, `--verbose` | Print file counts, cache hits and rule counts. |

## Exit codes

| Code | When |
| --- | --- |
| `0` | No cycle and no `error`-severity violation. `warn` and `info` violations do not fail the run. |
| `1` | A cycle was found (unless `--no-cycles`), a rule with severity `error` was violated, the config is invalid, or the path is missing or not a directory. |

## Examples

```bash
gdcruiser /path/to/project                 # analyze another directory
gdcruiser . --exclude addons --exclude test
gdcruiser . -f dot -o deps.dot && dot -Tpng deps.dot -o deps.png
gdcruiser . --validate-config
gdcruiser . --no-cycles --ignore-rules     # graph only, no checks
```

## Caching

With `--cache`, a file whose modification time and size have not changed is restored from the
cache instead of being parsed again. Symbol resolution and cycle detection still run on every
call, so the result matches an uncached run. Add `.gdcruiser_cache.json` to your `.gitignore`.

## Pre-commit hook

In your Godot project's `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/Thurbeen/gdcruiser
    rev: v1.8.0  # the latest release tag
    hooks:
      - id: gdcruiser
```

The hook runs `gdcruiser . --no-cycles` when a `.gd` or `.tscn` file changes, so it checks rules
but not cycles; `circular` rules report nothing there. Extra arguments go in `args`:

```yaml
      - id: gdcruiser
        args: ["--config", "rules.json", "--exclude", "addons"]
```
