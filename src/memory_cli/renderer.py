"""Canonical MEMORY.md renderer."""

from __future__ import annotations

from datetime import date

from memory_cli.models import ConflictEntry, MemoryEntry, MemoryFile
from memory_cli.parser.schema import ACTIVE_MEMORY_CONTAINERS


def _render_memory_entry(entry: MemoryEntry) -> list[str]:
    tags = ", ".join(entry.tags)
    supersedes = ", ".join(entry.supersedes)
    conflicts_with = ", ".join(entry.conflicts_with)
    return [
        f"### {entry.id}",
        f"- Subject: {entry.subject}",
        f"- Kind: {entry.kind}",
        f"- Statement: {entry.statement}",
        f"- Scope: {entry.scope}",
        f"- Project: {entry.project or ''}",
        f"- Status: {entry.status}",
        f"- Consequence: {entry.consequence}",
        f"- Source: {entry.source}",
        f"- Confidence: {entry.confidence}",
        f"- Updated: {entry.updated}",
        f"- Created: {entry.created}",
        f"- Tags: {tags}",
        f"- Evidence: {entry.evidence}",
        f"- Supersedes: {supersedes}",
        f"- Conflicts-With: {conflicts_with}",
        f"- Notes: {entry.notes}",
    ]


def _render_conflict_entry(entry: ConflictEntry) -> list[str]:
    return [
        f"### {entry.id}",
        f"- Type: {entry.type}",
        f"- Status: {entry.status}",
        f"- Consequence: {entry.consequence}",
        f"- Existing: {entry.existing or ''}",
        f"- Proposed-Subject: {entry.proposed_subject}",
        f"- Proposed-Statement: {entry.proposed_statement}",
        f"- Proposed-Scope: {entry.proposed_scope}",
        f"- Proposed-Project: {entry.proposed_project or ''}",
        f"- Proposed-Source: {entry.proposed_source}",
        f"- Proposed-Confidence: {entry.proposed_confidence}",
        f"- Created: {entry.created}",
        f"- Reason: {entry.reason}",
        f"- Resolution: {entry.resolution}",
    ]


def render_memory_file(memory_file: MemoryFile) -> str:
    memory_file.metadata.updated = date.today().isoformat()
    metadata_owner = memory_file.metadata.owner or ""
    lines = [
        "# MEMORY",
        "",
        "## Metadata",
        f"- Version: {memory_file.metadata.version}",
        f"- Owner: {metadata_owner}",
        f"- Updated: {memory_file.metadata.updated}",
        f"- Default Scope: {memory_file.metadata.default_scope}",
        "",
        "## Active Memory",
        "",
    ]

    for container in ACTIVE_MEMORY_CONTAINERS:
        lines.append(f"### {container}")
        lines.append("")
        entries = sorted(memory_file.active_memory.get(container, []), key=lambda entry: entry.id)
        for entry in entries:
            lines.extend(_render_memory_entry(entry))
            lines.append("")

    lines.extend(["## Project Overlays", ""])
    for overlay in sorted(memory_file.project_overlays, key=lambda item: item.project_path):
        lines.append(f"### {overlay.project_path}")
        lines.append("")
        for entry in sorted(overlay.entries, key=lambda item: item.id):
            lines.extend(_render_memory_entry(entry))
            lines.append("")

    lines.extend(["## Pending Review", ""])
    for entry in sorted(memory_file.pending_review, key=lambda item: item.id):
        render_fn = _render_conflict_entry if isinstance(entry, ConflictEntry) else _render_memory_entry
        lines.extend(render_fn(entry))
        lines.append("")

    lines.extend(["## Conflict Log", ""])
    for entry in sorted(memory_file.conflict_log, key=lambda item: item.id):
        lines.extend(_render_conflict_entry(entry))
        lines.append("")

    lines.extend(["## Superseded", ""])
    for entry in sorted(memory_file.superseded, key=lambda item: item.id):
        lines.extend(_render_memory_entry(entry))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
