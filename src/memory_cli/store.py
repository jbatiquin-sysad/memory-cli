"""Shared file load and mutation helpers."""

from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

from memory_cli.io_atomic import atomic_write
from memory_cli.models import ConflictEntry, MemoryEntry, MemoryFile, ParseResult, ProjectOverlay
from memory_cli.parser.indexes import build_indexes
from memory_cli.parser.parser import parse_memory
from memory_cli.parser.validators import validate_memory_file
from memory_cli.paths import resolve_memory_file
from memory_cli.renderer import render_memory_file


def load_memory_state(path_str: str) -> tuple[Path, ParseResult, dict[str, object], list]:
    path = resolve_memory_file(path_str)
    text = path.read_text(encoding="utf-8")
    parse_result = parse_memory(text)
    diagnostics = [*parse_result.diagnostics, *validate_memory_file(parse_result.file)]
    indexes = build_indexes(parse_result.file)
    return path, parse_result, indexes, diagnostics


def write_memory_state(path: Path, memory_file: MemoryFile) -> None:
    atomic_write(path, render_memory_file(memory_file))


def add_active_memory(memory_file: MemoryFile, entry: MemoryEntry) -> None:
    if entry.scope == "project":
        for overlay in memory_file.project_overlays:
            if overlay.project_path == (entry.project or ""):
                overlay.entries.append(entry)
                return
        memory_file.project_overlays.append(ProjectOverlay(project_path=entry.project or "", entries=[entry]))
        return

    kind_map = {
        "preference": "Preferences",
        "constraint": "Constraints",
        "fact": "Facts",
        "workflow": "Workflows",
        "relationship": "Relationships",
        "open_question": "Relationships",
    }
    container = kind_map.get(entry.kind, "Preferences")
    memory_file.active_memory.setdefault(container, []).append(entry)


def remove_memory_by_id(memory_file: MemoryFile, record_id: str) -> MemoryEntry | None:
    for entries in memory_file.active_memory.values():
        for index, entry in enumerate(entries):
            if entry.id == record_id:
                return entries.pop(index)
    for overlay in memory_file.project_overlays:
        for index, entry in enumerate(overlay.entries):
            if entry.id == record_id:
                return overlay.entries.pop(index)
    for index, entry in enumerate(memory_file.pending_review):
        if isinstance(entry, MemoryEntry) and entry.id == record_id:
            return memory_file.pending_review.pop(index)
    for index, entry in enumerate(memory_file.superseded):
        if entry.id == record_id:
            return memory_file.superseded.pop(index)
    return None


def remove_conflict_by_id(memory_file: MemoryFile, record_id: str) -> ConflictEntry | None:
    for index, entry in enumerate(memory_file.pending_review):
        if isinstance(entry, ConflictEntry) and entry.id == record_id:
            return memory_file.pending_review.pop(index)
    for index, entry in enumerate(memory_file.conflict_log):
        if entry.id == record_id:
            return memory_file.conflict_log.pop(index)
    return None


def record_to_dict(record: MemoryEntry | ConflictEntry) -> dict[str, object]:
    payload = asdict(record)
    payload.pop("location", None)
    return payload


def find_memory_by_subject(indexes: dict[str, object], subject: str, scope: str, project: str | None) -> MemoryEntry | None:
    if scope == "project":
        matches = indexes["active_project_by_subject"].get((project or "", subject), [])
        return matches[0] if matches else None
    matches = indexes["active_global_by_subject"].get(subject, [])
    return matches[0] if matches else None
