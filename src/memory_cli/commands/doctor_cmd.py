"""Validate MEMORY.md."""

from __future__ import annotations

from memory_cli.exit_codes import SUCCESS, VALIDATION_ERROR, WARNINGS
from memory_cli.parser.parser import parse_memory
from memory_cli.parser.validators import validate_memory_file
from memory_cli.paths import resolve_memory_file


def run(args) -> int:
    path = resolve_memory_file(args.file)
    text = path.read_text(encoding="utf-8")
    parse_result = parse_memory(text)
    diagnostics = [*parse_result.diagnostics, *validate_memory_file(parse_result.file)]

    if args.json:
        import json

        payload = {
            "ok": not any(d.severity == "error" for d in diagnostics),
            "command": "doctor",
            "code": SUCCESS,
            "message": f"Validated {path}",
            "data": {
                "file": str(path),
                "errors": sum(1 for d in diagnostics if d.severity == "error"),
                "warnings": sum(1 for d in diagnostics if d.severity == "warning"),
                "infos": sum(1 for d in diagnostics if d.severity == "info"),
                "valid": not any(d.severity == "error" for d in diagnostics),
            },
            "diagnostics": [d.__dict__ for d in diagnostics],
        }
        print(json.dumps(payload, indent=2))
    else:
        for diagnostic in diagnostics:
            record = f" {diagnostic.record_id}:" if diagnostic.record_id else ":"
            print(f"{diagnostic.severity.upper()}{record} {diagnostic.message}")
        if not diagnostics and not args.quiet:
            print(f"OK {path}")

    if any(d.severity == "error" for d in diagnostics):
        return VALIDATION_ERROR
    if args.strict and any(d.severity == "warning" for d in diagnostics):
        return WARNINGS
    return SUCCESS
