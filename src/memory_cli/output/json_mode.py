"""JSON output helpers."""

from __future__ import annotations

import json


def emit(payload: dict[str, object]) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))
