"""Index builders for parsed records."""

from __future__ import annotations

from memory_cli.models import ConflictEntry, MemoryEntry, MemoryFile


def build_indexes(memory_file: MemoryFile) -> dict[str, object]:
    by_id: dict[str, MemoryEntry | ConflictEntry] = {}
    memory_by_id: dict[str, MemoryEntry] = {}
    conflict_by_id: dict[str, ConflictEntry] = {}
    active_global: list[MemoryEntry] = []
    active_by_project: dict[str, list[MemoryEntry]] = {}
    conflicts_open: list[ConflictEntry] = []
    superseded: list[MemoryEntry] = list(memory_file.superseded)
    active_global_by_subject: dict[str, list[MemoryEntry]] = {}
    active_project_by_subject: dict[tuple[str, str], list[MemoryEntry]] = {}

    for entries in memory_file.active_memory.values():
        for entry in entries:
            by_id[entry.id] = entry
            memory_by_id[entry.id] = entry
            active_global.append(entry)
            active_global_by_subject.setdefault(entry.subject, []).append(entry)

    for overlay in memory_file.project_overlays:
        bucket = active_by_project.setdefault(overlay.project_path, [])
        for entry in overlay.entries:
            by_id[entry.id] = entry
            memory_by_id[entry.id] = entry
            bucket.append(entry)
            active_project_by_subject.setdefault((overlay.project_path, entry.subject), []).append(entry)

    for entry in memory_file.pending_review:
        by_id[entry.id] = entry
        if isinstance(entry, MemoryEntry):
            memory_by_id[entry.id] = entry
        else:
            conflict_by_id[entry.id] = entry
            if entry.status in {"pending_review", "blocked"}:
                conflicts_open.append(entry)

    for entry in memory_file.conflict_log:
        by_id[entry.id] = entry
        conflict_by_id[entry.id] = entry
        if entry.status in {"pending_review", "blocked"}:
            conflicts_open.append(entry)

    for entry in memory_file.superseded:
        by_id[entry.id] = entry
        memory_by_id[entry.id] = entry

    return {
        "by_id": by_id,
        "memory_by_id": memory_by_id,
        "conflict_by_id": conflict_by_id,
        "active_global": active_global,
        "active_global_by_subject": active_global_by_subject,
        "active_by_project": active_by_project,
        "active_project_by_subject": active_project_by_subject,
        "conflicts_open": conflicts_open,
        "superseded": superseded,
    }
