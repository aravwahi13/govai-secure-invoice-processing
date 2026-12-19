"""Append-only audit helpers that keep sensitive document content out of logs."""

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.db.models import AuditEvent
from governance.audit import entry_hash


def record_event(
    db: Session,
    *,
    actor_id: str | None,
    action: str,
    resource: str,
    outcome: str,
    request_id: str = "system",
) -> AuditEvent:
    previous = db.query(AuditEvent).order_by(AuditEvent.id.desc()).first()
    previous_hash = previous.entry_hash if previous else ""
    created_at = datetime.now(timezone.utc).replace(tzinfo=None)
    body = {
        "actor_id": actor_id,
        "action": action,
        "resource": resource,
        "outcome": outcome,
        "request_id": request_id,
        "created_at": created_at,
    }
    event = AuditEvent(
        **body,
        prev_hash=previous_hash,
        entry_hash=entry_hash(body, previous_hash),
    )
    db.add(event)
    return event
