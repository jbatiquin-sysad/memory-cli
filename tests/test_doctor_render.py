from pathlib import Path
from types import SimpleNamespace

from memory_cli.commands.doctor_cmd import run as run_doctor
from memory_cli.commands.render_cmd import run as run_render
from memory_cli.exit_codes import SUCCESS, VALIDATION_ERROR, WARNINGS


def test_doctor_returns_success_for_valid_file(tmp_path):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "valid_minimal_MEMORY.md"
    target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
    args = SimpleNamespace(file=str(target), json=False, strict=False, quiet=True)
    assert run_doctor(args) == SUCCESS


def test_doctor_returns_validation_error_for_invalid_file(tmp_path):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "blocked_conflict.md"
    target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
    args = SimpleNamespace(file=str(target), json=False, strict=False, quiet=True)
    assert run_doctor(args) == VALIDATION_ERROR


def test_render_check_returns_warning_for_noncanonical_file(tmp_path):
    target = tmp_path / "MEMORY.md"
    target.write_text("# MEMORY\n\n## Metadata\n- Version: 1\n- Updated: 2026-03-24\n- Default Scope: global\n", encoding="utf-8")
    args = SimpleNamespace(file=str(target), json=False, strict=False, quiet=True, check=True)
    assert run_render(args) == WARNINGS


def test_render_rewrites_file_to_canonical_form(tmp_path):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "valid_minimal_MEMORY.md"
    target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
    args = SimpleNamespace(file=str(target), json=False, strict=False, quiet=True, check=False)
    assert run_render(args) == SUCCESS
    rendered = target.read_text(encoding="utf-8")
    assert "## Conflict Log" in rendered
