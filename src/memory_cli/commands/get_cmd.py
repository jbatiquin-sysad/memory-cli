"""Get a memory record by ID."""

from __future__ import annotations

import json

from memory_cli.exit_codes import NOT_FOUND, SUCCESS, VALIDATION_ERROR
from memory_cli.store import load_memory_state, record_to_dict


def run(args) -> int:
    path, _parse_result, indexes, diagnostics = load_memory_state(args.file)
    if any(d.severity == "error" for d in diagnostics):
        return VALIDATION_ERROR
    record = indexes["by_id"].get(args.record_id)
    if record is None:
        return NOT_FOUND

    if args.json:
        payload = {
            "ok": True,
            "command": "get",
            "code": SUCCESS,
            "message": f"Fetched {args.record_id} from {path}",
            "data": {"record": record_to_dict(record)},
            "diagnostics": [d.__dict__ for d in diagnostics],
        }
        print(json.dumps(payload, indent=2))
        return SUCCESS

    for key, value in record_to_dict(record).items():
        print(f"{key}: {value}")
    return SUCCESS
