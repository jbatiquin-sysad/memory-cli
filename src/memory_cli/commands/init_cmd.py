"""Initialize a starter MEMORY.md file."""

from __future__ import annotations

from datetime import date

from memory_cli.exit_codes import SUCCESS
from memory_cli.io_atomic import atomic_write
from memory_cli.paths import resolve_memory_file
from memory_cli.renderer import render_memory_file
from memory_cli.models import MemoryFile, Metadata


def run(args) -> int:
    path = resolve_memory_file(args.file)
    if path.exists() and not args.force:
        raise SystemExit(f"{path} already exists. Use --force to overwrite.")
    memory_file = MemoryFile(metadata=Metadata(owner=args.owner, updated=date.today().isoformat()))
    atomic_write(path, render_memory_file(memory_file))
    if not args.quiet:
        print(f"CREATED {path}")
    return SUCCESS
