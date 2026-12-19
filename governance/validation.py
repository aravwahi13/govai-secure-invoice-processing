from datetime import date
from decimal import Decimal
import re

from shared.schemas import InvoiceData, Issue, ValidationResult

GSTIN = re.compile(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z][1-9A-Z]Z[0-9A-Z]$")
PAN = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
IFSC = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")


def validate_invoice(invoice: InvoiceData, tolerance: Decimal = Decimal("0.01")) -> ValidationResult:
    issues: list[Issue] = []
    if not invoice.invoice_number:
        issues.append(Issue(code="MISSING_INVOICE_NUMBER", severity="high", message="Invoice number is missing"))
    if invoice.vendor_gstin and not GSTIN.fullmatch(invoice.vendor_gstin):
        issues.append(Issue(code="INVALID_GSTIN", severity="high", message="GSTIN format is invalid"))
    if invoice.vendor_pan and not PAN.fullmatch(invoice.vendor_pan):
        issues.append(Issue(code="INVALID_PAN", severity="medium", message="PAN format is invalid"))
    if invoice.subtotal is not None and invoice.tax is not None and invoice.total is not None:
        if abs(invoice.subtotal + invoice.tax - invoice.total) > tolerance:
            issues.append(Issue(code="TOTAL_MISMATCH", severity="critical", message="Subtotal plus tax does not match total"))
    for item in invoice.line_items:
        if abs(item.quantity * item.unit_price - item.amount) > tolerance:
            issues.append(Issue(code="LINE_ITEM_MISMATCH", severity="high", message="Line item amount does not match quantity times rate"))
    if invoice.line_items and invoice.subtotal is not None:
        item_total = sum((item.amount for item in invoice.line_items), Decimal("0"))
        if abs(item_total - invoice.subtotal) > tolerance:
            issues.append(Issue(code="SUBTOTAL_MISMATCH", severity="high", message="Line items do not match subtotal"))
    if invoice.due_date and invoice.invoice_date and invoice.due_date < invoice.invoice_date:
        issues.append(Issue(code="DUE_DATE_BEFORE_INVOICE", severity="medium", message="Due date is before invoice date"))
    if invoice.invoice_date and invoice.invoice_date > date.today():
        issues.append(Issue(code="FUTURE_INVOICE", severity="medium", message="Invoice date is in the future"))
    return ValidationResult(passed=not issues, issues=issues)
