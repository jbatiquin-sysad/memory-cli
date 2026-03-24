"""Conflict policy helpers."""

from __future__ import annotations


def conflict_requires_block(consequence: str) -> bool:
    return consequence in {"medium", "high"}
