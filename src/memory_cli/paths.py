"""Filesystem path helpers."""

from __future__ import annotations

from pathlib import Path


def resolve_memory_file(path: str) -> Path:
    return Path(path).expanduser().resolve()
