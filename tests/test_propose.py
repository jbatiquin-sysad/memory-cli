from pathlib import Path
from types import SimpleNamespace

from memory_cli.commands.propose_cmd import run as run_propose


def test_propose_adds_new_memory(tmp_path):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "valid_minimal_MEMORY.md"
    target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
    args = SimpleNamespace(
        file=str(target),
        project=None,
        json=False,
        subject="response_style",
        kind="preference",
        statement="User prefers concise answers.",
        scope="global",
        source="user",
        confidence="high",
        consequence="medium",
        id=None,
        tags="communication",
        evidence="Explicit user instruction.",
        notes="",
        allow_provisional=False,
        dry_run=False,
    )
    assert run_propose(args) == 0
    rendered = target.read_text(encoding="utf-8")
    assert "User prefers concise answers." in rendered
    assert "- Subject: response_style" in rendered


def test_propose_uses_subject_for_conflict_detection(tmp_path):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "valid_minimal_MEMORY.md"
    target.write_text(fixture.read_text(encoding="utf-8"), encoding="utf-8")
    first = SimpleNamespace(
        file=str(target),
        project=None,
        json=False,
        subject="response_style",
        kind="preference",
        statement="User prefers concise answers.",
        scope="global",
        source="user",
        confidence="high",
        consequence="medium",
        id="mem_response_style_concise",
        tags="communication",
        evidence="Explicit user instruction.",
        notes="",
        allow_provisional=False,
        dry_run=False,
    )
    second = SimpleNamespace(
        file=str(target),
        project=None,
        json=False,
        subject="timezone_primary",
        kind="fact",
        statement="User primarily operates in US Pacific timezone.",
        scope="global",
        source="agent",
        confidence="medium",
        consequence="high",
        id="mem_response_style_concise",
        tags="timezone",
        evidence="Conflicting inference.",
        notes="",
        allow_provisional=False,
        dry_run=False,
    )
    assert run_propose(first) == 0
    assert run_propose(second) == 0
    rendered = target.read_text(encoding="utf-8")
    assert "User prefers concise answers." in rendered
    assert "User primarily operates in US Pacific timezone." in rendered
