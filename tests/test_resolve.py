from pathlib import Path
from types import SimpleNamespace

from memory_cli.commands.resolve_cmd import run as run_resolve


def test_resolve_choose_existing_moves_conflict_to_log(tmp_path):
    target = tmp_path / "MEMORY.md"
    fixture = Path(__file__).parent / "fixtures" / "blocked_conflict.md"
    content = fixture.read_text(encoding="utf-8").replace(
        "## Pending Review\n\n### conflict_0001",
        "## Active Memory\n\n### Facts\n\n### mem_timezone_primary\n- Subject: timezone_primary\n- Kind: fact\n- Statement: User primarily operates in Asia/Singapore timezone.\n- Scope: global\n- Project: \n- Status: active\n- Consequence: high\n- Source: user\n- Confidence: high\n- Updated: 2026-03-24\n- Created: 2026-03-24\n- Tags: timezone\n- Evidence: Explicit user instruction.\n- Supersedes: \n- Conflicts-With: \n- Notes: \n\n## Project Overlays\n\n## Pending Review\n\n### conflict_0001",
    )
    target.write_text(content, encoding="utf-8")
    args = SimpleNamespace(
        file=str(target),
        json=False,
        conflict_id="conflict_0001",
        choose="existing",
        merge=None,
        dismiss=None,
        kind=None,
        scope=None,
        project=None,
        source="user",
        confidence=None,
        consequence=None,
        tags=None,
        evidence="",
        notes="",
        force=False,
    )
    assert run_resolve(args) == 0
    rendered = target.read_text(encoding="utf-8")
    assert "## Conflict Log" in rendered
    assert "- Status: resolved" in rendered


def test_resolve_choose_proposed_keeps_subject_semantics(tmp_path):
    target = tmp_path / "MEMORY.md"
    content = """# MEMORY

## Metadata
- Version: 1
- Owner: Jason Batiquin
- Updated: 2026-03-24
- Default Scope: global

## Active Memory

### Preferences

### Constraints

### Facts

### mem_timezone_primary
- Subject: timezone_primary
- Kind: fact
- Statement: User primarily operates in Asia/Singapore timezone.
- Scope: global
- Project: 
- Status: active
- Consequence: high
- Source: user
- Confidence: high
- Updated: 2026-03-24
- Created: 2026-03-24
- Tags: timezone
- Evidence: Explicit user instruction.
- Supersedes: 
- Conflicts-With: 
- Notes: 

### Workflows

### Relationships

## Project Overlays

## Pending Review

### conflict_0001
- Type: contradiction
- Status: blocked
- Consequence: high
- Existing: mem_timezone_primary
- Proposed-Subject: timezone_primary
- Proposed-Statement: User primarily operates in US Pacific timezone.
- Proposed-Scope: global
- Proposed-Project: 
- Proposed-Source: user
- Proposed-Confidence: high
- Created: 2026-03-24
- Reason: Conflicting high-consequence timezone memory.
- Resolution: 

## Conflict Log

## Superseded
"""
    target.write_text(content, encoding="utf-8")
    args = SimpleNamespace(
        file=str(target),
        json=False,
        conflict_id="conflict_0001",
        choose="proposed",
        merge=None,
        dismiss=None,
        kind="fact",
        subject=None,
        scope=None,
        project=None,
        source="user",
        confidence=None,
        consequence=None,
        tags=None,
        evidence="",
        notes="",
        force=False,
    )
    assert run_resolve(args) == 0
    rendered = target.read_text(encoding="utf-8")
    assert "- Subject: timezone_primary" in rendered
    assert "User primarily operates in US Pacific timezone." in rendered
