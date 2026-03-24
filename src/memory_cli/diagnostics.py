"""Diagnostic helpers."""

from __future__ import annotations

from memory_cli.models import Diagnostic


def make_diagnostic(severity: str, code: str, message: str, record_id: str | None = None) -> Diagnostic:
    return Diagnostic(severity=severity, code=code, message=message, record_id=record_id)
