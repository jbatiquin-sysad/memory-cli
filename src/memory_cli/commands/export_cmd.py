"""Export memory in machine- or prompt-friendly formats."""

from __future__ import annotations

import json

from memory_cli.exit_codes import SUCCESS, VALIDATION_ERROR
from memory_cli.store import load_memory_state, record_to_dict


def run(args) -> int:
    path, _parse_result, indexes, diagnostics = load_memory_state(args.file)
    if any(d.severity == "error" for d in diagnostics):
        return VALIDATION_ERROR

    global_records = [record_to_dict(record) for record in sorted(indexes["active_global"], key=lambda item: item.id)]
    project_path = args.project
    project_records = [
        record_to_dict(record)
        for record in sorted(indexes["active_by_project"].get(project_path, []), key=lambda item: item.id)
    ] if project_path else []
    open_conflicts = [record_to_dict(record) for record in sorted(indexes["conflicts_open"], key=lambda item: item.id)]

    if args.format == "prompt":
        lines = ["Global memory:"]
        for record in global_records:
            lines.append(f"- {record['statement']}")
        if project_path:
            lines.extend(["", "Project memory:"])
            for record in project_records:
                lines.append(f"- {record['statement']}")
        lines.extend(["", "Open conflicts:"])
        if open_conflicts:
            for conflict in open_conflicts:
                lines.append(f"- {conflict['proposed_statement']}")
        else:
            lines.append("- None")
        print("\n".join(lines))
        return SUCCESS

    if args.format == "markdown":
        print(path.read_text(encoding="utf-8"), end="")
        return SUCCESS

    payload = {
        "ok": True,
        "command": "export",
        "code": SUCCESS,
        "message": f"Exported memory from {path}",
        "data": {
            "global": global_records,
            "project": project_records,
            "conflicts_open": open_conflicts,
        },
        "diagnostics": [d.__dict__ for d in diagnostics],
    }
    print(json.dumps(payload, indent=2))
    return SUCCESS
