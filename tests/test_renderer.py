from memory_cli.models import MemoryEntry, MemoryFile
from memory_cli.renderer import render_memory_file


def test_render_memory_file_contains_title():
    output = render_memory_file(MemoryFile())
    assert output.startswith("# MEMORY")


def test_render_memory_file_renders_active_entry():
    memory_file = MemoryFile(
        active_memory={
            "Preferences": [
                MemoryEntry(
                    id="mem_response_style_concise",
                    subject="response_style",
                    kind="preference",
                    statement="User prefers concise, direct answers by default.",
                    scope="global",
                    status="active",
                    consequence="medium",
                    source="user",
                    confidence="high",
                    updated="2026-03-24",
                    created="2026-03-24",
                )
            ]
        }
    )
    output = render_memory_file(memory_file)
    assert "### mem_response_style_concise" in output
    assert "- Subject: response_style" in output
    assert "- Statement: User prefers concise, direct answers by default." in output
