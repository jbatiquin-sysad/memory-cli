"""Propose a memory mutation."""

from __future__ import annotations

import json
from datetime import date

from memory_cli.exit_codes import BLOCKED_CONFLICT, PENDING_REVIEW_CREATED, SUCCESS, VALIDATION_ERROR
from memory_cli.models import ConflictEntry, MemoryEntry
from memory_cli.policy.conflicts import conflict_requires_block
from memory_cli.policy.ids import next_conflict_id, next_memory_id
from memory_cli.store import add_active_memory, find_memory_by_subject, load_memory_state, write_memory_state


def run(args) -> int:
    path, parse_result, indexes, diagnostics = load_memory_state(args.file)
    if any(d.severity == "error" for d in diagnostics):
        return VALIDATION_ERROR

    today = date.today().isoformat()
    project = args.project if args.scope == "project" else None
    all_ids = set(indexes["by_id"].keys())
    record_id = args.id or next_memory_id(args.subject, all_ids)
    existing = find_memory_by_subject(indexes, args.subject, args.scope, project)
    global_existing = find_memory_by_subject(indexes, args.subject, "global", None)

    proposal = MemoryEntry(
        id=record_id,
        subject=args.subject,
        kind=args.kind,
        statement=args.statement,
        scope=args.scope,
        project=project,
        status="active",
        consequence=args.consequence,
        source=args.source,
        confidence=args.confidence,
        updated=today,
        created=today,
        tags=[] if not args.tags else [tag.strip().lower() for tag in args.tags.split(",") if tag.strip()],
        evidence=args.evidence,
        notes=args.notes,
    )

    classification = "supplement"
    if existing:
        if (
            existing.subject == proposal.subject
            and existing.kind == proposal.kind
            and existing.statement == proposal.statement
            and existing.scope == proposal.scope
            and existing.project == proposal.project
        ):
            classification = "duplicate"
        elif existing.scope == "global" and proposal.scope == "project" and existing.subject == proposal.subject:
            classification = "pending_review"
        elif existing.subject == proposal.subject and existing.statement != proposal.statement:
            if conflict_requires_block(args.consequence):
                classification = "blocked_conflict"
            else:
                classification = "pending_review" if args.allow_provisional else "blocked_conflict"
        else:
            classification = "safe_update"
    elif proposal.scope == "project" and global_existing:
        existing = global_existing
        classification = "pending_review"

    if classification == "duplicate":
        message = f"NOOP duplicate of {record_id}"
        if args.json:
            print(json.dumps({"ok": True, "command": "propose", "code": SUCCESS, "message": message, "data": {"classification": classification, "record_id": record_id}, "diagnostics": [d.__dict__ for d in diagnostics]}, indent=2))
        else:
            print(message)
        return SUCCESS

    if classification == "safe_update":
        existing.kind = proposal.kind
        existing.statement = proposal.statement
        existing.scope = proposal.scope
        existing.project = proposal.project
        existing.consequence = proposal.consequence
        existing.source = proposal.source
        existing.confidence = proposal.confidence
        existing.updated = today
        existing.tags = proposal.tags
        existing.evidence = proposal.evidence
        existing.notes = proposal.notes
        if not args.dry_run:
            write_memory_state(path, parse_result.file)
        message = f"APPLIED {record_id}"
        exit_code = SUCCESS
    elif classification in {"pending_review", "blocked_conflict"}:
        conflict_id = next_conflict_id(all_ids)
        conflict = ConflictEntry(
            id=conflict_id,
            type="contradiction" if existing else "override_request",
            status="blocked" if classification == "blocked_conflict" else "pending_review",
            consequence=args.consequence,
            existing=existing.id if existing else None,
            proposed_subject=proposal.subject,
            proposed_statement=proposal.statement,
            proposed_scope=proposal.scope,
            proposed_project=proposal.project,
            proposed_source=proposal.source,
            proposed_confidence=proposal.confidence,
            created=today,
            reason="Proposal conflicts with existing memory." if existing else "Proposal requires review.",
            resolution="",
        )
        if not args.dry_run:
            parse_result.file.pending_review.append(conflict)
            write_memory_state(path, parse_result.file)
        message = f"{'BLOCKED' if classification == 'blocked_conflict' else 'PENDING'} {conflict_id} created"
        exit_code = BLOCKED_CONFLICT if classification == "blocked_conflict" else PENDING_REVIEW_CREATED
        record_id = None
    else:
        add_active_memory(parse_result.file, proposal)
        if not args.dry_run:
            write_memory_state(path, parse_result.file)
        message = f"APPLIED {proposal.id}"
        exit_code = SUCCESS

    payload = {
        "ok": exit_code == SUCCESS,
        "command": "propose",
        "code": exit_code,
        "message": message,
        "data": {
            "classification": classification,
            "record_id": record_id if classification != "supplement" else proposal.id,
            "proposal": {
                "id": proposal.id,
                "subject": proposal.subject,
                "kind": proposal.kind,
                "statement": proposal.statement,
                "scope": proposal.scope,
                "project": proposal.project,
            },
        },
        "diagnostics": [d.__dict__ for d in diagnostics],
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(message)
    return exit_code
