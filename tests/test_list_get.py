from pathlib import Path
from types import SimpleNamespace

from memory_cli.commands.get_cmd import run as run_get
from memory_cli.commands.list_cmd import run as run_list


def test_list_outputs_record_ids(tmp_path, capsys):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "overlay_memory.md"
    target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
    args = SimpleNamespace(
        file=str(target),
        json=False,
        scope=None,
        status=None,
        kind=None,
        tag=None,
        source=None,
        consequence=None,
        id_prefix=None,
    )
    assert run_list(args) == 0
    output = capsys.readouterr().out
    assert "mem_repo_explanations_detailed" in output
    assert "explanation_style" in output


def test_get_json_outputs_record(tmp_path, capsys):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "overlay_memory.md"
    target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
    args = SimpleNamespace(file=str(target), json=True, record_id="mem_repo_explanations_detailed")
    assert run_get(args) == 0
    assert "mem_repo_explanations_detailed" in capsys.readouterr().out
