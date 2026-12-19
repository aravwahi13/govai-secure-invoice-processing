from agents.gateway.router import get_provider
from shared.errors import ExtractionError
from shared.schemas import InvoiceData


def extract_invoice(text: str) -> InvoiceData:
    response = get_provider().generate(text)
    try:
        return InvoiceData.model_validate(response.content)
    except Exception as exc:
        raise ExtractionError("Structured extraction did not satisfy the contract") from exc
