"""Line-oriented lexer for MEMORY.md."""

from __future__ import annotations


def lex_lines(text: str) -> list[str]:
    return text.splitlines()
