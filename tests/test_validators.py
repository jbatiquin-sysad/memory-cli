from pathlib import Path

from memory_cli.parser.parser import parse_memory
from memory_cli.parser.validators import validate_memory_file


def test_validate_valid_minimal_fixture_has_no_errors():
    fixture = Path(__file__).parent / "fixtures" / "valid_minimal_MEMORY.md"
    result = parse_memory(fixture.read_text(encoding="utf-8"))
    diagnostics = [*result.diagnostics, *validate_memory_file(result.file)]
    assert not [d for d in diagnostics if d.severity == "error"]


def test_validate_duplicate_ids_reports_error():
    fixture = Path(__file__).parent / "fixtures" / "invalid_duplicate_ids.md"
    result = parse_memory(fixture.read_text(encoding="utf-8"))
    diagnostics = [*result.diagnostics, *validate_memory_file(result.file)]
    assert any(d.code == "duplicate_id" for d in diagnostics)
