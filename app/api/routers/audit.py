from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.models import AuditEvent, Document, User
from app.db.session import get_db
from app.security.rbac import current_user, require_roles
from governance.audit import verify_chain

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/verify")
def verify(_: User = Depends(require_roles("admin", "reviewer")), db: Session = Depends(get_db)):
    events = db.query(AuditEvent).order_by(AuditEvent.id).all()
    payload = [
        {
            "actor_id": event.actor_id,
            "action": event.action,
            "resource": event.resource,
            "outcome": event.outcome,
            "request_id": event.request_id,
            "created_at": event.created_at,
            "prev_hash": event.prev_hash,
            "entry_hash": event.entry_hash,
        }
        for event in events
    ]
    valid, broken_index = verify_chain(payload)
    return {"valid": valid, "events_checked": len(payload), "first_broken_index": broken_index}


@router.get("/{document_id}")
def document_events(document_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    document = db.get(Document, document_id)
    if not document or (document.owner_id != user.id and user.role != "admin"):
        raise HTTPException(404, "Document not found")
    events = db.query(AuditEvent).filter(AuditEvent.resource == f"document:{document_id}").order_by(AuditEvent.id).all()
    return [
        {"action": event.action, "outcome": event.outcome, "created_at": event.created_at, "request_id": event.request_id}
        for event in events
    ]
