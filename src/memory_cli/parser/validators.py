"""Validation helpers for parsed MEMORY.md files."""

from __future__ import annotations

from pathlib import Path
import re

from memory_cli.models import ConflictEntry, Diagnostic, MemoryEntry, MemoryFile
from memory_cli.parser.schema import (
    ALLOWED_CONFLICT_STATUS,
    ALLOWED_CONFLICT_TYPES,
    ALLOWED_CONSEQUENCE,
    ALLOWED_KINDS,
    ALLOWED_SCOPES,
    ALLOWED_SOURCES,
    ALLOWED_STATUS,
    CONFLICT_REQUIRED_FIELDS,
    MEMORY_REQUIRED_FIELDS,
)

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _diag(severity: str, code: str, message: str, record_id: str | None = None, line: int | None = None) -> Diagnostic:
    return Diagnostic(severity=severity, code=code, message=message, record_id=record_id, line=line)


def _field_presence_for_memory(entry: MemoryEntry) -> dict[str, str]:
    return {
        "Subject": entry.subject,
        "Kind": entry.kind,
        "Statement": entry.statement,
        "Scope": entry.scope,
        "Project": entry.project or "",
        "Status": entry.status,
        "Consequence": entry.consequence,
        "Source": entry.source,
        "Confidence": entry.confidence,
        "Updated": entry.updated,
        "Created": entry.created,
        "Tags": ",".join(entry.tags),
        "Evidence": entry.evidence,
        "Supersedes": ",".join(entry.supersedes),
        "Conflicts-With": ",".join(entry.conflicts_with),
        "Notes": entry.notes,
    }


def _field_presence_for_conflict(entry: ConflictEntry) -> dict[str, str]:
    return {
        "Type": entry.type,
        "Status": entry.status,
        "Consequence": entry.consequence,
        "Existing": entry.existing or "",
        "Proposed-Subject": entry.proposed_subject,
        "Proposed-Statement": entry.proposed_statement,
        "Proposed-Scope": entry.proposed_scope,
        "Proposed-Project": entry.proposed_project or "",
        "Proposed-Source": entry.proposed_source,
        "Proposed-Confidence": entry.proposed_confidence,
        "Created": entry.created,
        "Reason": entry.reason,
        "Resolution": entry.resolution,
    }


def _collect_records(memory_file: MemoryFile) -> list[MemoryEntry | ConflictEntry]:
    records: list[MemoryEntry | ConflictEntry] = []
    for entries in memory_file.active_memory.values():
        records.extend(entries)
    for overlay in memory_file.project_overlays:
        records.extend(overlay.entries)
    records.extend(memory_file.pending_review)
    records.extend(memory_file.conflict_log)
    records.extend(memory_file.superseded)
    return records


def validate_memory_file(memory_file: MemoryFile) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []
    seen_ids: set[str] = set()
    all_memory_ids: set[str] = set()

    if memory_file.title != "MEMORY":
        diagnostics.append(_diag("error", "invalid_title", "Document title must be MEMORY."))

    if not DATE_RE.match(memory_file.metadata.updated):
        diagnostics.append(_diag("error", "invalid_metadata_updated", "Metadata Updated must use YYYY-MM-DD."))
    if memory_file.metadata.default_scope != "global":
        diagnostics.append(_diag("error", "invalid_default_scope", "Default Scope must be global."))

    records = _collect_records(memory_file)
    for record in records:
        if record.id in seen_ids:
            diagnostics.append(_diag("error", "duplicate_id", f"Duplicate record id '{record.id}'.", record_id=record.id))
        seen_ids.add(record.id)
        if isinstance(record, MemoryEntry):
            all_memory_ids.add(record.id)

    for record in records:
        if isinstance(record, MemoryEntry):
            fields = _field_presence_for_memory(record)
            missing = [field for field in MEMORY_REQUIRED_FIELDS if field not in fields]
            for field in missing:
                diagnostics.append(_diag("error", "missing_field", f"Missing field '{field}'.", record_id=record.id))

            if record.kind not in ALLOWED_KINDS:
                diagnostics.append(_diag("error", "invalid_kind", f"Invalid Kind '{record.kind}'.", record_id=record.id))
            if not record.subject:
                diagnostics.append(_diag("error", "empty_subject", "Subject must not be empty.", record_id=record.id))
            if not record.statement:
                diagnostics.append(_diag("error", "empty_statement", "Statement must not be empty.", record_id=record.id))
            if record.scope not in ALLOWED_SCOPES:
                diagnostics.append(_diag("error", "invalid_scope", f"Invalid Scope '{record.scope}'.", record_id=record.id))
            if record.status not in ALLOWED_STATUS:
                diagnostics.append(_diag("error", "invalid_status", f"Invalid Status '{record.status}'.", record_id=record.id))
            if record.consequence not in ALLOWED_CONSEQUENCE:
                diagnostics.append(
                    _diag("error", "invalid_consequence", f"Invalid Consequence '{record.consequence}'.", record_id=record.id)
                )
            if record.source not in ALLOWED_SOURCES:
                diagnostics.append(_diag("error", "invalid_source", f"Invalid Source '{record.source}'.", record_id=record.id))
            if record.confidence not in ALLOWED_CONSEQUENCE:
                diagnostics.append(
                    _diag("error", "invalid_confidence", f"Invalid Confidence '{record.confidence}'.", record_id=record.id)
                )
            if not DATE_RE.match(record.updated):
                diagnostics.append(_diag("error", "invalid_updated", "Updated must use YYYY-MM-DD.", record_id=record.id))
            if not DATE_RE.match(record.created):
                diagnostics.append(_diag("error", "invalid_created", "Created must use YYYY-MM-DD.", record_id=record.id))
            if record.scope == "global" and record.project:
                diagnostics.append(
                    _diag("error", "global_has_project", "Global-scoped memory must leave Project blank.", record_id=record.id)
                )
            if record.scope == "project":
                if not record.project:
                    diagnostics.append(
                        _diag("error", "project_missing_path", "Project-scoped memory requires Project.", record_id=record.id)
                    )
                elif not Path(record.project).is_absolute():
                    diagnostics.append(
                        _diag("error", "project_not_absolute", "Project path must be absolute.", record_id=record.id)
                    )
            if record.consequence in {"medium", "high"} and not record.evidence:
                diagnostics.append(
                    _diag("warning", "missing_evidence", "Medium/high consequence memory should include Evidence.", record_id=record.id)
                )
            if record.status == "superseded" and record.location and record.location.top_section != "superseded":
                diagnostics.append(
                    _diag("warning", "misplaced_record", "Superseded record should be in Superseded section.", record_id=record.id)
                )
            for ref in record.supersedes + record.conflicts_with:
                if ref and ref == record.id:
                    diagnostics.append(_diag("error", "self_reference", "Record cannot reference itself.", record_id=record.id))
        else:
            fields = _field_presence_for_conflict(record)
            missing = [field for field in CONFLICT_REQUIRED_FIELDS if field not in fields]
            for field in missing:
                diagnostics.append(_diag("error", "missing_field", f"Missing field '{field}'.", record_id=record.id))

            if record.type not in ALLOWED_CONFLICT_TYPES:
                diagnostics.append(_diag("error", "invalid_type", f"Invalid Type '{record.type}'.", record_id=record.id))
            if not record.proposed_subject:
                diagnostics.append(
                    _diag("error", "empty_proposed_subject", "Proposed-Subject must not be empty.", record_id=record.id)
                )
            if record.status not in ALLOWED_CONFLICT_STATUS:
                diagnostics.append(_diag("error", "invalid_status", f"Invalid Status '{record.status}'.", record_id=record.id))
            if record.consequence not in ALLOWED_CONSEQUENCE:
                diagnostics.append(
                    _diag("error", "invalid_consequence", f"Invalid Consequence '{record.consequence}'.", record_id=record.id)
                )
            if record.proposed_scope not in ALLOWED_SCOPES:
                diagnostics.append(
                    _diag("error", "invalid_proposed_scope", f"Invalid Proposed-Scope '{record.proposed_scope}'.", record_id=record.id)
                )
            if record.proposed_source not in ALLOWED_SOURCES:
                diagnostics.append(
                    _diag("error", "invalid_proposed_source", f"Invalid Proposed-Source '{record.proposed_source}'.", record_id=record.id)
                )
            if record.proposed_confidence not in ALLOWED_CONSEQUENCE:
                diagnostics.append(
                    _diag(
                        "error",
                        "invalid_proposed_confidence",
                        f"Invalid Proposed-Confidence '{record.proposed_confidence}'.",
                        record_id=record.id,
                    )
                )
            if not DATE_RE.match(record.created):
                diagnostics.append(_diag("error", "invalid_created", "Created must use YYYY-MM-DD.", record_id=record.id))
            if record.proposed_scope == "global" and record.proposed_project:
                diagnostics.append(
                    _diag(
                        "error",
                        "global_has_project",
                        "Global proposed scope must leave Proposed-Project blank.",
                        record_id=record.id,
                    )
                )
            if record.proposed_scope == "project":
                if not record.proposed_project:
                    diagnostics.append(
                        _diag(
                            "error",
                            "project_missing_path",
                            "Project proposed scope requires Proposed-Project.",
                            record_id=record.id,
                        )
                    )
                elif not Path(record.proposed_project).is_absolute():
                    diagnostics.append(
                        _diag("error", "project_not_absolute", "Proposed-Project path must be absolute.", record_id=record.id)
                    )
            if record.existing and record.existing not in all_memory_ids:
                diagnostics.append(
                    _diag("error", "unknown_existing", f"Existing references unknown memory id '{record.existing}'.", record_id=record.id)
                )

    return diagnostics
