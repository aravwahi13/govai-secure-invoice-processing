from time import perf_counter
from typing import Callable

from agents.extraction_agent import extract_invoice
from agents.safety.injection_guard import has_injection_attempt
from governance.policy_engine import decide
from governance.privacy import redact_text
from governance.risk_rules import score_risk
from governance.validation import validate_invoice
from shared.config import get_settings
from shared.schemas import PipelineState


def _step(state: PipelineState, name: str, action: Callable[[], None]) -> None:
    started = perf_counter()
    try:
        action()
        status = "ok"
    except Exception as exc:
        state.setdefault("errors", []).append(f"{name}: {exc}")
        status = "failed"
        raise
    finally:
        state.setdefault("trace", []).append({"node": name, "status": status, "duration_ms": round((perf_counter() - started) * 1000, 2)})


def run_pipeline(document_id: str, text: str, correlation_id: str) -> PipelineState:
    state: PipelineState = {"document_id": document_id, "correlation_id": correlation_id, "raw_text": text, "trace": [], "errors": []}
    def privacy() -> None:
        result = redact_text(text)
        result.injection_detected = has_injection_attempt(text)
        state["privacy"] = result
        state["redacted_text"] = result.redacted_text
    _step(state, "privacy", privacy)
    extraction_text = state["redacted_text"] if get_settings().external_llm else text
    _step(state, "extraction", lambda: state.__setitem__("invoice", extract_invoice(extraction_text)))
    _step(state, "validation", lambda: state.__setitem__("validation", validate_invoice(state["invoice"])))
    _step(state, "risk", lambda: state.__setitem__("risk", score_risk(state["invoice"], state["validation"], state["privacy"])))
    _step(state, "policy", lambda: state.__setitem__("decision", decide(state["risk"], state["validation"])))
    return state
