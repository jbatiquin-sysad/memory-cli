"""Core in-memory models."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Diagnostic:
    severity: str
    code: str
    message: str
    record_id: str | None = None
    line: int | None = None


@dataclass
class Metadata:
    version: int = 1
    owner: str | None = None
    updated: str = ""
    default_scope: str = "global"
    extra: dict[str, str] = field(default_factory=dict)


@dataclass
class RecordLocation:
    top_section: str
    container_name: str | None = None
    project_path: str | None = None
    line_start: int | None = None


@dataclass
class MemoryEntry:
    id: str
    subject: str = ""
    kind: str = ""
    statement: str = ""
    scope: str = ""
    project: str | None = None
    status: str = ""
    consequence: str = ""
    source: str = ""
    confidence: str = ""
    updated: str = ""
    created: str = ""
    tags: list[str] = field(default_factory=list)
    evidence: str = ""
    supersedes: list[str] = field(default_factory=list)
    conflicts_with: list[str] = field(default_factory=list)
    notes: str = ""
    extra: dict[str, str] = field(default_factory=dict)
    location: RecordLocation | None = None
    record_type: str = "memory"


@dataclass
class ConflictEntry:
    id: str
    type: str = ""
    status: str = ""
    consequence: str = ""
    existing: str | None = None
    proposed_subject: str = ""
    proposed_statement: str = ""
    proposed_scope: str = ""
    proposed_project: str | None = None
    proposed_source: str = ""
    proposed_confidence: str = ""
    created: str = ""
    reason: str = ""
    resolution: str = ""
    extra: dict[str, str] = field(default_factory=dict)
    location: RecordLocation | None = None
    record_type: str = "conflict"


@dataclass
class ProjectOverlay:
    project_path: str
    entries: list[MemoryEntry] = field(default_factory=list)


@dataclass
class MemoryFile:
    title: str = "MEMORY"
    metadata: Metadata = field(default_factory=Metadata)
    active_memory: dict[str, list[MemoryEntry]] = field(default_factory=dict)
    project_overlays: list[ProjectOverlay] = field(default_factory=list)
    pending_review: list[MemoryEntry | ConflictEntry] = field(default_factory=list)
    conflict_log: list[ConflictEntry] = field(default_factory=list)
    superseded: list[MemoryEntry] = field(default_factory=list)
    unknown_sections: list[tuple[str, list[str]]] = field(default_factory=list)


@dataclass
class ParseResult:
    file: MemoryFile
    diagnostics: list[Diagnostic] = field(default_factory=list)
