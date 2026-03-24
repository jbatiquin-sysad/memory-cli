"""Render MEMORY.md canonically."""

from __future__ import annotations

from memory_cli.exit_codes import IO_ERROR, SUCCESS, VALIDATION_ERROR, WARNINGS
from memory_cli.io_atomic import atomic_write
from memory_cli.parser.parser import parse_memory
from memory_cli.parser.validators import validate_memory_file
from memory_cli.paths import resolve_memory_file
from memory_cli.renderer import render_memory_file


def run(args) -> int:
    path = resolve_memory_file(args.file)
    original = path.read_text(encoding="utf-8")
    parse_result = parse_memory(original)
    diagnostics = [*parse_result.diagnostics, *validate_memory_file(parse_result.file)]

    if any(d.severity == "error" for d in diagnostics):
        if not args.quiet:
            for diagnostic in diagnostics:
                print(f"{diagnostic.severity.upper()}: {diagnostic.message}")
        return VALIDATION_ERROR

    rendered = render_memory_file(parse_result.file)
    changed = rendered != original

    if args.check:
        if args.json:
            import json

            payload = {
                "ok": not changed,
                "command": "render",
                "code": SUCCESS if not changed else WARNINGS,
                "message": "Canonical check completed",
                "data": {"file": str(path), "rendered": False, "changed": changed},
                "diagnostics": [d.__dict__ for d in diagnostics],
            }
            print(json.dumps(payload, indent=2))
        elif not args.quiet:
            print("CANONICAL" if not changed else "NON-CANONICAL file requires render")
        return SUCCESS if not changed else WARNINGS

    try:
        atomic_write(path, rendered)
    except OSError:
        return IO_ERROR

    if args.json:
        import json

        payload = {
            "ok": True,
            "command": "render",
            "code": SUCCESS,
            "message": f"Rendered {path}",
            "data": {"file": str(path), "rendered": True, "changed": changed},
            "diagnostics": [d.__dict__ for d in diagnostics],
        }
        print(json.dumps(payload, indent=2))
    elif not args.quiet:
        print(f"RENDERED {path}")

    if args.strict and any(d.severity == "warning" for d in diagnostics):
        return WARNINGS
    return SUCCESS
