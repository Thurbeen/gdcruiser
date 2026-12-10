import json
from pathlib import Path

from gdcruiser.cli import create_parser, run


def _project(root: Path, files: dict[str, str], config: dict | None = None) -> Path:
    (root / "project.godot").write_text("[application]\n")
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    if config is not None:
        (root / ".gdcruiser.json").write_text(json.dumps(config))
    return root


def _run(capsys, *argv: str) -> tuple[int, str]:
    code = run(create_parser().parse_args(list(argv)))
    return code, capsys.readouterr().out


def test_circular_rule_reports_nothing_on_an_acyclic_graph(tmp_path, capsys):
    project = _project(
        tmp_path,
        {
            "core/a.gd": 'var b = preload("res://core/b.gd")\n',
            "core/b.gd": "extends Node\n",
        },
        {
            "forbidden": [
                {"name": "no-core-cycles", "circular": True, "from": {"path": "core/"}}
            ]
        },
    )

    code, out = _run(capsys, str(project), "-f", "json")

    assert json.loads(out)["rules"]["violations"] == []
    assert code == 0


def test_dot_label_joins_class_name_and_path_with_a_dot_newline(tmp_path, capsys):
    project = _project(tmp_path, {"player.gd": "class_name Player\nextends Node\n"})

    _, out = _run(capsys, str(project), "-f", "dot")

    assert '[label="Player\\nplayer.gd"]' in out


def test_cli_exclude_applies_to_rules(tmp_path, capsys):
    project = _project(
        tmp_path,
        {
            "game/main.gd": 'var lib = preload("res://addons/lib.gd")\n',
            "addons/lib.gd": "extends Node\n",
        },
        {
            "forbidden": [
                {
                    "name": "no-addons",
                    "from": {"path": "game/"},
                    "to": {"path": "addons/"},
                }
            ]
        },
    )

    code, out = _run(capsys, str(project), "-f", "json", "--exclude", "addons")

    assert json.loads(out)["rules"]["violations"] == []
    assert code == 0
