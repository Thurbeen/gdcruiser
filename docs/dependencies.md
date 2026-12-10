# What gets parsed

gdcruiser scans the project for `.gd`, `.tscn` and `.tres` files and reads `project.godot`.
Each file becomes a module named by its `res://` path, and the references below become edges.

## GDScript (`.gd`)

| Pattern | Example | Edge type |
| --- | --- | --- |
| `extends` a path | `extends "res://base.gd"` | `extends_path` |
| `extends` a class | `extends BaseEntity` | `extends_class` |
| `preload()` | `preload("res://inventory.gd")` | `preload` |
| `load()` | `load("res://config.gd")` | `load` |
| Type annotation | `var p: Player`, `func f(c: Player) -> Player:` | `class_ref` |
| Generic parameter | `Array[Player]`, `Dictionary[String, Player]` | `class_ref` |
| Type check or cast | `obj is Player`, `obj as Player` | `class_ref` |
| Static or constant access | `Player.spawn()`, `Player.MAX_HP` | `class_ref` |

`class_name Player` registers the file under that name. Class-name references resolve against
those names; built-in Godot types (`Node`, `Vector2`, `Resource`, …) and names that resolve to
nothing are dropped, and so are names inside strings and comments. A class used several times in
one file gives one `class_ref` edge, at its first line.

## Scenes (`.tscn`)

Each `path="res://….gd"` in the scene, as in an `[ext_resource]` line, becomes a `scene_script`
edge. Other resources a scene uses are not followed.

## Resources (`.tres`)

- `script_class="HealSkill"` in the `[gd_resource]` header registers the resource under that
  class name.
- Each `path="res://…"`, as in an `[ext_resource]` line, becomes an edge: `scene_script` when it points at a `.gd`
  file, `resource_ref` otherwise. Rules can then constrain the data layer too.

## Autoloads (`project.godot`)

```ini
[autoload]
TurnManager="*res://scripts/autoload/turn_manager.gd"
EventBus="*res://scripts/autoload/event_bus.gd"
```

Each autoload name is registered like a `class_name`, pointing at its script (the leading `*`
is stripped). `TurnManager.end_turn()` or `EventBus.emit_signal(...)` anywhere in the project
then becomes a `class_ref` edge to that script, so a rule such as
`{"from": {"path": "skills/"}, "to": {"path": "autoload/"}}` catches it with no extra setup.

When two files register the same name, the later one wins and the analysis reports a
`Duplicate symbol` warning.
