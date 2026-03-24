from pathlib import Path
from types import SimpleNamespace

from memory_cli.commands.export_cmd import run as run_export


def test_export_json_runs_on_valid_fixture(tmp_path, capsys):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "overlay_memory.md"
    target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
    args = SimpleNamespace(file=str(target), project="/Users/jasonbatiquin/Projects/example-repo", format="json", json=False)
    assert run_export(args) == 0
    assert "conflicts_open" in capsys.readouterr().out
