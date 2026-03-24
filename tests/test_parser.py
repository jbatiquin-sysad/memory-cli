from pathlib import Path

from memory_cli.parser.parser import parse_memory


def test_parse_memory_returns_title():
    result = parse_memory("# MEMORY\n")
    assert result.file.title == "MEMORY"


def test_parse_memory_reads_project_overlay_fixture():
    fixture = Path(__file__).parent / "fixtures" / "overlay_memory.md"
    result = parse_memory(fixture.read_text(encoding="utf-8"))
    assert result.file.project_overlays[0].project_path == "/Users/jasonbatiquin/Projects/example-repo"
    assert result.file.project_overlays[0].entries[0].id == "mem_repo_explanations_detailed"
