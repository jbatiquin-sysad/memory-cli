"""Normalization helpers."""

from __future__ import annotations


def normalize_csv(value: str) -> list[str]:
    if not value.strip():
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


def normalize_tags(tags: list[str]) -> list[str]:
    normalized = [tag.strip().lower() for tag in tags if tag.strip()]
    return sorted(dict.fromkeys(normalized))
