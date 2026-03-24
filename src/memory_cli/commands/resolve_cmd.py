"""Resolve a memory conflict."""

from __future__ import annotations

import json
from datetime import date

from memory_cli.exit_codes import INVALID_TRANSITION, NOT_FOUND, SUCCESS, VALIDATION_ERROR
from memory_cli.models import MemoryEntry
from memory_cli.policy.ids import next_memory_id
from memory_cli.store import add_active_memory, load_memory_state, remove_conflict_by_id, remove_memory_by_id, write_memory_state


def run(args) -> int:
    path, parse_result, indexes, diagnostics = load_memory_state(args.file)
    if any(d.severity == "error" for d in diagnostics):
        return VALIDATION_ERROR

    conflict = indexes["conflict_by_id"].get(args.conflict_id)
    if conflict is None:
        return NOT_FOUND
    if conflict.status == "resolved":
        return INVALID_TRANSITION

    active_record_id = None
    superseded_ids: list[str] = []
    resolution_mode = "existing"
    today = date.today().isoformat()

    removed_conflict = remove_conflict_by_id(parse_result.file, conflict.id)
    if removed_conflict is None:
        return NOT_FOUND

    if args.choose == "existing":
        removed_conflict.status = "resolved"
        removed_conflict.resolution = "Kept existing memory."
    elif args.choose == "proposed":
        removed_conflict.status = "resolved"
        removed_conflict.resolution = "Accepted proposed memory."
        if removed_conflict.existing:
            existing = remove_memory_by_id(parse_result.file, removed_conflict.existing)
            if existing:
                existing.status = "superseded"
                existing.updated = today
                parse_result.file.superseded.append(existing)
                superseded_ids.append(existing.id)
        proposed_id = removed_conflict.existing or next_memory_id(removed_conflict.proposed_subject, set(indexes["by_id"].keys()))
        new_record = MemoryEntry(
            id=proposed_id,
            subject=args.subject or removed_conflict.proposed_subject,
            kind=args.kind or "fact",
            statement=removed_conflict.proposed_statement,
            scope=removed_conflict.proposed_scope,
            project=removed_conflict.proposed_project,
            status="active",
            consequence=removed_conflict.consequence,
            source=removed_conflict.proposed_source,
            confidence=removed_conflict.proposed_confidence,
            updated=today,
            created=today,
            evidence=args.evidence or removed_conflict.reason,
            notes=args.notes,
        )
        add_active_memory(parse_result.file, new_record)
        active_record_id = new_record.id
        resolution_mode = "proposed"
    elif args.merge:
        removed_conflict.status = "resolved"
        removed_conflict.resolution = "Merged existing and proposed memory."
        merged_id = removed_conflict.existing or next_memory_id(args.subject or removed_conflict.proposed_subject, set(indexes["by_id"].keys()))
        if removed_conflict.existing:
            existing = remove_memory_by_id(parse_result.file, removed_conflict.existing)
            if existing:
                existing.status = "superseded"
                existing.updated = today
                parse_result.file.superseded.append(existing)
                superseded_ids.append(existing.id)
        merged_record = MemoryEntry(
            id=merged_id,
            subject=args.subject or removed_conflict.proposed_subject,
            kind=args.kind or "fact",
            statement=args.merge,
            scope=args.scope or removed_conflict.proposed_scope,
            project=args.project or removed_conflict.proposed_project,
            status="active",
            consequence=args.consequence or removed_conflict.consequence,
            source=args.source,
            confidence=args.confidence or removed_conflict.proposed_confidence,
            updated=today,
            created=today,
            tags=[] if not args.tags else [tag.strip().lower() for tag in args.tags.split(",") if tag.strip()],
            evidence=args.evidence or removed_conflict.reason,
            notes=args.notes,
        )
        add_active_memory(parse_result.file, merged_record)
        active_record_id = merged_record.id
        resolution_mode = "merge"
    elif args.dismiss:
        removed_conflict.status = "resolved"
        removed_conflict.resolution = args.dismiss
        resolution_mode = "dismiss"
    else:
        return INVALID_TRANSITION

    parse_result.file.conflict_log.append(removed_conflict)
    write_memory_state(path, parse_result.file)

    payload = {
        "ok": True,
        "command": "resolve",
        "code": SUCCESS,
        "message": f"RESOLVED {conflict.id} using {resolution_mode}",
        "data": {
            "resolved": True,
            "conflict_id": conflict.id,
            "resolution_mode": resolution_mode,
            "active_record_id": active_record_id,
            "superseded_ids": superseded_ids,
        },
        "diagnostics": [d.__dict__ for d in diagnostics],
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(payload["message"])
    return SUCCESS
