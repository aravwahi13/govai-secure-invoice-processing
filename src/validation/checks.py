from dataclasses import dataclass, field
from decimal import Decimal

from src.schemas import Invoice


@dataclass
class ValidationResult:
    valid: bool
    issues: list[str] = field(default_factory=list)


def validate_invoice(invoice: Invoice) -> ValidationResult:
    """Rules are deterministic so arithmetic is not delegated to an LLM."""
    issues: list[str] = []
    if invoice.subtotal is not None and invoice.tax is not None and invoice.total is not None:
        if invoice.subtotal + invoice.tax != invoice.total:
            issues.append("Declared total does not equal subtotal plus tax.")
    for index, item in enumerate(invoice.items, start=1):
        if item.amount is not None and item.quantity * item.unit_price != item.amount:
            issues.append(f"Item {index} amount does not equal quantity multiplied by unit price.")
    if invoice.invoice_date and invoice.due_date and invoice.due_date < invoice.invoice_date:
        issues.append("Due date occurs before invoice date.")
    if not invoice.invoice_number:
        issues.append("Invoice number is missing.")
    return ValidationResult(valid=not issues, issues=issues)
