import hashlib, json
from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.db.models import Document, User
from app.db.session import get_db
from app.security.rbac import current_user
from app.security.upload_guard import validate_upload
from app.services.pipeline_service import process_document
from app.services.audit_service import record_event
from shared.config import get_settings

router = APIRouter(prefix="/documents", tags=["documents"])
def owned(document_id: str, user: User, db: Session) -> Document:
    document = db.get(Document, document_id)
    if not document or (document.owner_id != user.id and user.role != "admin"): raise HTTPException(404, "Document not found")
    return document
@router.post("")
async def upload(file: UploadFile = File(...), db: Session = Depends(get_db), user: User = Depends(current_user)):
    config = get_settings(); data = await file.read(config.max_upload_bytes + 1); suffix = validate_upload(data, config.max_upload_bytes)
    digest = hashlib.sha256(data).hexdigest(); config.upload_dir.mkdir(parents=True, exist_ok=True)
    path = config.upload_dir / f"{uuid4()}.{suffix}"; path.write_bytes(data)
    document = Document(owner_id=user.id, original_name=Path(file.filename or "upload").name, stored_path=str(path), sha256=digest)
    db.add(document)
    db.flush()
    record_event(db, actor_id=user.id, action="upload", resource=f"document:{document.id}", outcome="success")
    db.commit()
    db.refresh(document)
    return {"id": document.id, "status": document.status, "sha256": digest}
@router.get("")
def list_documents(db: Session = Depends(get_db), user: User = Depends(current_user)):
    query = db.query(Document)
    if user.role != "admin": query = query.filter_by(owner_id=user.id)
    return [{"id": d.id, "name": d.original_name, "status": d.status, "created_at": d.created_at} for d in query.order_by(Document.created_at.desc()).limit(100)]
@router.post("/{document_id}/process")
def process(document_id: str, tasks: BackgroundTasks, db: Session = Depends(get_db), user: User = Depends(current_user)):
    document = owned(document_id, user, db)
    if document.status == "processing": return {"id": document.id, "status": document.status}
    record_event(db, actor_id=user.id, action="process_requested", resource=f"document:{document.id}", outcome="queued")
    db.commit()
    tasks.add_task(process_document, document.id)
    return {"id": document.id, "status": "queued"}
@router.get("/{document_id}/result")
def result(document_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    document = owned(document_id, user, db)
    return {"id": document.id, "status": document.status, "result": json.loads(document.result_json) if document.result_json else None}
@router.delete("/{document_id}")
def delete(document_id: str, db: Session = Depends(get_db), user: User = Depends(current_user)):
    document = owned(document_id, user, db)
    Path(document.stored_path).unlink(missing_ok=True)
    record_event(db, actor_id=user.id, action="document_deleted", resource=f"document:{document.id}", outcome="success")
    db.delete(document)
    db.commit()
    return {"deleted": True}
