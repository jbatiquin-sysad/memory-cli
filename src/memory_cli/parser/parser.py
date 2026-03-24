"""Parser entrypoint."""

from __future__ import annotations

from memory_cli.diagnostics import make_diagnostic
from memory_cli.models import ConflictEntry, MemoryEntry, MemoryFile, Metadata, ParseResult, ProjectOverlay, RecordLocation
from memory_cli.normalize import normalize_csv, normalize_tags
from memory_cli.parser.schema import ACTIVE_MEMORY_CONTAINERS, TITLE, TOP_LEVEL_SECTIONS


def _new_memory_entry(record_id: str, location: RecordLocation) -> MemoryEntry:
    return MemoryEntry(id=record_id, location=location)


def _new_conflict_entry(record_id: str, location: RecordLocation) -> ConflictEntry:
    return ConflictEntry(id=record_id, location=location)


def _append_record(memory_file: MemoryFile, record, current_section: str, current_container: str | None, current_project: str | None) -> None:
    if current_section == "Active Memory":
        container_name = current_container or ACTIVE_MEMORY_CONTAINERS[0]
        memory_file.active_memory.setdefault(container_name, []).append(record)
        return
    if current_section == "Project Overlays":
        for overlay in memory_file.project_overlays:
            if overlay.project_path == current_project:
                overlay.entries.append(record)
                return
        overlay = ProjectOverlay(project_path=current_project or "", entries=[record])
        memory_file.project_overlays.append(overlay)
        return
    if current_section == "Pending Review":
        memory_file.pending_review.append(record)
        return
    if current_section == "Conflict Log":
        if isinstance(record, ConflictEntry):
            memory_file.conflict_log.append(record)
        else:
            memory_file.pending_review.append(record)
        return
    if current_section == "Superseded":
        if isinstance(record, MemoryEntry):
            memory_file.superseded.append(record)
        else:
            memory_file.conflict_log.append(record)


def parse_memory(text: str) -> ParseResult:
    lines = text.splitlines()
    memory_file = MemoryFile(
        active_memory={name: [] for name in ACTIVE_MEMORY_CONTAINERS},
        metadata=Metadata(),
    )
    diagnostics = []

    if not lines:
        diagnostics.append(make_diagnostic("error", "missing_title", "MEMORY.md is empty."))
        return ParseResult(file=memory_file, diagnostics=diagnostics)

    title_line = lines[0].strip()
    if title_line != f"# {TITLE}":
        diagnostics.append(make_diagnostic("error", "invalid_title", "First line must be '# MEMORY'.", line=1))
    else:
        memory_file.title = TITLE

    current_section: str | None = None
    current_container: str | None = None
    current_project: str | None = None
    current_record = None
    current_record_fields: dict[str, str] = {}

    def flush_record() -> None:
        nonlocal current_record, current_record_fields
        if current_record is None or current_section is None:
            current_record = None
            current_record_fields = {}
            return

        if isinstance(current_record, MemoryEntry):
            current_record.subject = current_record_fields.get("Subject", "")
            current_record.kind = current_record_fields.get("Kind", "")
            current_record.statement = current_record_fields.get("Statement", "")
            current_record.scope = current_record_fields.get("Scope", "")
            project_value = current_record_fields.get("Project", "").strip()
            current_record.project = project_value or None
            current_record.status = current_record_fields.get("Status", "")
            current_record.consequence = current_record_fields.get("Consequence", "")
            current_record.source = current_record_fields.get("Source", "")
            current_record.confidence = current_record_fields.get("Confidence", "")
            current_record.updated = current_record_fields.get("Updated", "")
            current_record.created = current_record_fields.get("Created", "")
            current_record.tags = normalize_tags(normalize_csv(current_record_fields.get("Tags", "")))
            current_record.evidence = current_record_fields.get("Evidence", "")
            current_record.supersedes = normalize_csv(current_record_fields.get("Supersedes", ""))
            current_record.conflicts_with = normalize_csv(current_record_fields.get("Conflicts-With", ""))
            current_record.notes = current_record_fields.get("Notes", "")
            current_record.extra = {
                key: value
                for key, value in current_record_fields.items()
                if key
                not in {
                    "Subject",
                    "Kind",
                    "Statement",
                    "Scope",
                    "Project",
                    "Status",
                    "Consequence",
                    "Source",
                    "Confidence",
                    "Updated",
                    "Created",
                    "Tags",
                    "Evidence",
                    "Supersedes",
                    "Conflicts-With",
                    "Notes",
                }
            }
        else:
            current_record.type = current_record_fields.get("Type", "")
            current_record.status = current_record_fields.get("Status", "")
            current_record.consequence = current_record_fields.get("Consequence", "")
            existing_value = current_record_fields.get("Existing", "").strip()
            current_record.existing = existing_value or None
            current_record.proposed_subject = current_record_fields.get("Proposed-Subject", "")
            current_record.proposed_statement = current_record_fields.get("Proposed-Statement", "")
            current_record.proposed_scope = current_record_fields.get("Proposed-Scope", "")
            proposed_project = current_record_fields.get("Proposed-Project", "").strip()
            current_record.proposed_project = proposed_project or None
            current_record.proposed_source = current_record_fields.get("Proposed-Source", "")
            current_record.proposed_confidence = current_record_fields.get("Proposed-Confidence", "")
            current_record.created = current_record_fields.get("Created", "")
            current_record.reason = current_record_fields.get("Reason", "")
            current_record.resolution = current_record_fields.get("Resolution", "")
            current_record.extra = {
                key: value
                for key, value in current_record_fields.items()
                if key
                not in {
                    "Type",
                    "Status",
                    "Consequence",
                    "Existing",
                    "Proposed-Subject",
                    "Proposed-Statement",
                    "Proposed-Scope",
                    "Proposed-Project",
                    "Proposed-Source",
                    "Proposed-Confidence",
                    "Created",
                    "Reason",
                    "Resolution",
                }
            }

        _append_record(memory_file, current_record, current_section, current_container, current_project)
        current_record = None
        current_record_fields = {}

    for index, raw_line in enumerate(lines[1:], start=2):
        line = raw_line.rstrip("\n")
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith("## "):
            flush_record()
            current_section = stripped[3:].strip()
            current_container = None
            current_project = None
            if current_section not in TOP_LEVEL_SECTIONS:
                diagnostics.append(
                    make_diagnostic("warning", "unknown_section", f"Unknown top-level section '{current_section}'.", line=index)
                )
            continue

        if stripped.startswith("### "):
            flush_record()
            heading = stripped[4:].strip()
            if heading.startswith(("mem_", "conflict_", "question_")):
                location = RecordLocation(
                    top_section=(current_section or "").lower().replace(" ", "_"),
                    container_name=current_container,
                    project_path=current_project,
                    line_start=index,
                )
                if heading.startswith("conflict_"):
                    current_record = _new_conflict_entry(heading, location)
                else:
                    current_record = _new_memory_entry(heading, location)
                current_record_fields = {}
                continue
            if current_section == "Active Memory":
                current_container = heading
                memory_file.active_memory.setdefault(heading, [])
                continue
            if current_section == "Project Overlays" and heading.startswith("/"):
                current_project = heading
                if not any(overlay.project_path == heading for overlay in memory_file.project_overlays):
                    memory_file.project_overlays.append(ProjectOverlay(project_path=heading))
                continue
            diagnostics.append(make_diagnostic("warning", "unknown_container", f"Unknown container heading '{heading}'.", line=index))
            continue

        if stripped.startswith("- "):
            payload = stripped[2:]
            if ":" not in payload:
                diagnostics.append(make_diagnostic("warning", "invalid_field", f"Field line missing ':' -> {stripped}", line=index))
                continue
            key, value = payload.split(":", 1)
            key = key.strip()
            value = value.strip()

            if current_section == "Metadata" and current_record is None:
                if key == "Version":
                    try:
                        memory_file.metadata.version = int(value)
                    except ValueError:
                        diagnostics.append(
                            make_diagnostic("error", "invalid_metadata_version", "Metadata Version must be an integer.", line=index)
                        )
                elif key == "Owner":
                    memory_file.metadata.owner = value or None
                elif key == "Updated":
                    memory_file.metadata.updated = value
                elif key == "Default Scope":
                    memory_file.metadata.default_scope = value
                else:
                    memory_file.metadata.extra[key] = value
                continue

            if current_record is None:
                diagnostics.append(make_diagnostic("warning", "orphan_field", f"Field outside a record: {key}", line=index))
                continue
            current_record_fields[key] = value
            continue

        diagnostics.append(make_diagnostic("warning", "unknown_line", f"Unrecognized line content: {stripped}", line=index))

    flush_record()
    return ParseResult(file=memory_file, diagnostics=diagnostics)
