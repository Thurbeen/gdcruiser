# Output formats

Pick one with `-f`. The samples below come from `gdcruiser tests/fixtures`; this diagram draws
part of that graph:

![A dependency graph found by gdcruiser, with a cycle in red](output-formats.svg)

| Format | Use it for | Shows rule violations |
| --- | --- | --- |
| `text` | reading in a terminal or CI log (default) | yes |
| `json` | scripts and other tools | yes, under `rules` |
| `dot` | rendering with [GraphViz](https://graphviz.org/) | no |
| `mermaid` | pasting into Markdown that renders [Mermaid](https://mermaid.js.org/) | no |

## text

Counts, then cycles, then each module with its dependencies as `type: target:line`, then rule
violations, warnings and errors when there are any.

```text
============================================================
GDScript Dependency Analysis
============================================================

Modules: 15
Dependencies: 16

----------------------------------------
CIRCULAR DEPENDENCIES (1 found)
----------------------------------------

Cycle 1:
  -> res://cycle_b.gd
  -> res://cycle_a.gd
  -> res://cycle_b.gd (back to start)

----------------------------------------
MODULE DEPENDENCIES
----------------------------------------

res://player.gd
  class_name: Player
  extends_class: res://base_entity.gd:2
  preload: res://inventory.gd:5
```

## json

`graph.modules` maps each `res://` path to its class name and dependencies. `type` is one of
`extends_path`, `extends_class`, `preload`, `load`, `scene_script`, `class_ref` and
`resource_ref` (see [what gets parsed](dependencies.md)). `rules` appears when rules were
evaluated.

```json
{
  "graph": {
    "modules": {
      "res://player.gd": {
        "path": "res://player.gd",
        "class_name": "Player",
        "dependencies": [
          { "target": "res://base_entity.gd", "type": "extends_class", "line": 2, "resolved": true },
          { "target": "res://inventory.gd", "type": "preload", "line": 5, "resolved": true }
        ]
      }
    },
    "stats": { "module_count": 15, "dependency_count": 16 }
  },
  "cycles": [["res://cycle_b.gd", "res://cycle_a.gd"]],
  "symbols": { "Player": "res://player.gd" },
  "errors": [],
  "warnings": []
}
```

## dot

A left-to-right GraphViz digraph. Node labels hold the class name and the file; nodes in a cycle
are filled red and cycle edges are red and thick.

```bash
gdcruiser . -f dot -o deps.dot
dot -Tsvg deps.dot -o deps.svg
```

```dot
digraph dependencies {
    rankdir=LR;
    node [shape=box, fontname="monospace"];
    edge [fontname="monospace", fontsize=10];

    "res://player.gd" [label="Player\\nplayer.gd"];
    "res://base_entity.gd" [label="BaseEntity\\nbase_entity.gd"];

    "res://player.gd" -> "res://base_entity.gd" [label="extends"];
}
```

## mermaid

A `graph LR` flowchart with the same labels. Cycle nodes get a `cycle` class with a red fill and
cycle edges are thick (`==>`).

```text
graph LR
    res_player_gd["Player<br/>player.gd"]
    res_base_entity_gd["BaseEntity<br/>base_entity.gd"]
    res_cycle_a_gd["CycleA<br/>cycle_a.gd"]
    res_cycle_b_gd["CycleB<br/>cycle_b.gd"]

    res_player_gd -- extends --> res_base_entity_gd
    res_cycle_a_gd == preload ==> res_cycle_b_gd
    res_cycle_b_gd == preload ==> res_cycle_a_gd

    classDef cycle fill:#ffcccc,stroke:#cc0000
    class res_cycle_a_gd,res_cycle_b_gd cycle
```

Edge labels in DOT and Mermaid are short: `extends`, `preload`, `load`, `script`, `uses` (a
class-name reference) and `resource`.
