import json
from pathlib import Path
import fitz
from agents.graph import run_pipeline
from app.db.models import Document
from app.db.session import SessionLocal
from app.services.audit_service import record_event
from shared.ids import new_correlation_id

def extract_document_text(path: str) -> str:
    """Extract text from a bounded native PDF."""
    if Path(path).suffix.lower() != ".pdf":
        raise ValueError("Only native PDFs are supported in the current processing path")
    pdf = fitz.open(path)
    try:
        if pdf.page_count > 30:
            raise ValueError("PDF exceeds the 30 page processing limit")
        text = "\n".join(page.get_text() for page in pdf)
    finally:
        pdf.close()
    if len(text.strip()) < 20:
        raise ValueError("PDF has no extractable text; OCR fallback is not enabled")
    return text

def process_document(document_id: str) -> None:
    db = SessionLocal(); document = db.get(Document, document_id)
    if not document: return
    try:
        document.status = "processing"; db.commit()
        text = extract_document_text(document.stored_path)
        state = run_pipeline(document.id, text, new_correlation_id())
        document.result_json = json.dumps({key: value.model_dump(mode="json") if hasattr(value, "model_dump") else value for key, value in state.items()}, default=str)
        document.status = "done"
        record_event(db, actor_id=document.owner_id, action="process_finished", resource=f"document:{document.id}", outcome=state["decision"].decision.value)
    except Exception:
        document.status = "failed"
        record_event(db, actor_id=document.owner_id, action="process_finished", resource=f"document:{document.id}", outcome="failed")
    finally:
        db.commit(); db.close()
