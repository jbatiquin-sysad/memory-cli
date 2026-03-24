"""ID generation helpers."""

from __future__ import annotations

import re


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return slug or "memory"


def next_conflict_id(existing_ids: set[str]) -> str:
    numbers = []
    for record_id in existing_ids:
        if record_id.startswith("conflict_"):
            suffix = record_id.removeprefix("conflict_")
            if suffix.isdigit():
                numbers.append(int(suffix))
    return f"conflict_{(max(numbers, default=0) + 1):04d}"


def next_memory_id(statement: str, existing_ids: set[str]) -> str:
    base = f"mem_{slugify(statement)[:40]}"
    if base not in existing_ids:
        return base
    suffix = 2
    while f"{base}_{suffix}" in existing_ids:
        suffix += 1
    return f"{base}_{suffix}"
