# memory-cli

Harness-agnostic CLI for managing a canonical `MEMORY.md` file as the source
of truth for user and project memory.

## Status

Scaffold only. Parser, validation, rendering, and command behavior are stubs.

## Quick Start

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .[dev]
memory --help
pytest
```
