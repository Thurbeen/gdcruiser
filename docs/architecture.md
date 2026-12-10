# Architecture

gdcruiser is a pure-Python package with no runtime dependencies. One run is a straight
pipeline:

![How gdcruiser analyzes a project](architecture.svg)

| Step | Code | What it does |
| --- | --- | --- |
| CLI | `cli.py` | Parses options, loads and validates the config, runs the steps below, sets the exit code. |
| Config | `config/` | Finds and loads `.gdcruiser.json`, `gdcruiser.json` or `pyproject.toml`, and validates it. |
| Scanner | `scanner.py` | Walks the project once and returns the `.gd`, `.tscn` and `.tres` files not excluded. |
| Parsers | `parser/` | One parser per file type, plus `project_godot.py` for autoloads. Regexes live in `patterns.py`. |
| Symbol table | `symbols/` | Maps class names and autoload names to `res://` paths. |
| Parse cache | `cache.py` | Stores parsed modules keyed by modification time and size (`--cache`). |
| Analyzer | `analyzer.py` | Runs scanner, parsers and cycle detection in order and returns an `AnalysisResult`. |
| Graph | `graph/` | `Module` and `Dependency` (`node.py`), the graph (`dependency.py`), cycle detection (`cycles.py`). |
| Rules | `rules/` | Evaluates `forbidden`, `allowed` and `required` rules against the graph and the cycles. |
| Output | `output/` | One formatter per `-f` value, registered in `FORMATTERS`. |

## The two passes

A script can use a class declared in a file parsed after it. So the analyzer:

1. registers autoloads from `project.godot`;
2. parses every `.gd` file, registering each `class_name` and recording class references
   unresolved;
3. resolves those references against the symbol table and drops the ones that match nothing
   (an unresolved `extends` stays, with `resolved: false`);
4. parses `.tscn` and `.tres` files, which refer to paths directly.

## Decisions

- **Regexes, not a GDScript grammar.** The parsers match the few patterns that create a
  dependency, so the package needs no parser library. Unusual syntax can slip through; the
  edge-case tests in `tests/` pin down what is covered.
- **Cache the parse, not the result.** Cached modules skip parsing only. Symbol resolution and
  cycle detection run every time, so a cached run gives the same answer as a clean one.
- **Exit code as the interface.** Cycles and `error` violations exit `1` so CI and pre-commit
  need no extra glue; `warn` and `info` are reported but pass.
