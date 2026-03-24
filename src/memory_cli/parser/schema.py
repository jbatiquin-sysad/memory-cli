"""Schema constants for MEMORY.md."""

from __future__ import annotations

TITLE = "MEMORY"

TOP_LEVEL_SECTIONS = [
    "Metadata",
    "Active Memory",
    "Project Overlays",
    "Pending Review",
    "Conflict Log",
    "Superseded",
]

ACTIVE_MEMORY_CONTAINERS = [
    "Preferences",
    "Constraints",
    "Facts",
    "Workflows",
    "Relationships",
]

MEMORY_FIELD_ORDER = [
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
]

CONFLICT_FIELD_ORDER = [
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
]

MEMORY_REQUIRED_FIELDS = set(MEMORY_FIELD_ORDER)
CONFLICT_REQUIRED_FIELDS = set(CONFLICT_FIELD_ORDER)

ALLOWED_KINDS = {"preference", "constraint", "fact", "workflow", "relationship", "open_question"}
ALLOWED_SCOPES = {"global", "project"}
ALLOWED_STATUS = {"active", "pending_review", "blocked", "superseded"}
ALLOWED_CONFLICT_STATUS = {"pending_review", "blocked", "resolved"}
ALLOWED_CONSEQUENCE = {"low", "medium", "high"}
ALLOWED_SOURCES = {"user", "agent", "skill", "system", "inferred"}
ALLOWED_CONFLICT_TYPES = {"contradiction", "override_request", "ambiguity"}
