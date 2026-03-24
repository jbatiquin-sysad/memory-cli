"""List memory records."""

from __future__ import annotations

import json

from memory_cli.exit_codes import SUCCESS, VALIDATION_ERROR
from memory_cli.models import ConflictEntry, MemoryEntry
from memory_cli.store import load_memory_state, record_to_dict


def run(args) -> int:
    path, _parse_result, indexes, diagnostics = load_memory_state(args.file)
    if any(d.severity == "error" for d in diagnostics):
        return VALIDATION_ERROR

    records = list(indexes["by_id"].values())

    def include(record: MemoryEntry | ConflictEntry) -> bool:
        if args.scope:
            scope = record.scope if isinstance(record, MemoryEntry) else record.proposed_scope
            if scope != args.scope:
                return False
        if args.status and record.status != args.status:
            return False
        if args.kind and (not isinstance(record, MemoryEntry) or record.kind != args.kind):
            return False
        if args.tag and (not isinstance(record, MemoryEntry) or args.tag not in record.tags):
            return False
        if args.source:
            source = record.source if isinstance(record, MemoryEntry) else record.proposed_source
            if source != args.source:
                return False
        if args.consequence and record.consequence != args.consequence:
            return False
        if args.id_prefix and not record.id.startswith(args.id_prefix):
            return False
        return True

    filtered = sorted([record for record in records if include(record)], key=lambda record: record.id)
    if args.json:
        payload = {
            "ok": True,
            "command": "list",
            "code": SUCCESS,
            "message": f"Listed {len(filtered)} records from {path}",
            "data": {"count": len(filtered), "records": [record_to_dict(record) for record in filtered]},
            "diagnostics": [d.__dict__ for d in diagnostics],
        }
        print(json.dumps(payload, indent=2))
        return SUCCESS

    for record in filtered:
        if isinstance(record, MemoryEntry):
            print(f"{record.id}\t{record.status}\t{record.scope}\t{record.subject}\t{record.kind}\t{record.statement}")
        else:
            print(f"{record.id}\t{record.status}\t{record.proposed_scope}\t{record.proposed_subject}\tconflict\t{record.proposed_statement}")
    return SUCCESS
