from decimal import Decimal
from governance.audit import entry_hash, verify_chain
from governance.privacy import redact_text
from governance.validation import validate_invoice
from shared.schemas import InvoiceData, LineItem

def invoice():
    return InvoiceData(invoice_number="A-1", vendor_name="Vendor", vendor_gstin="27ABCDE1234F1Z5", subtotal=Decimal("100"), tax=Decimal("18"), total=Decimal("118"), line_items=[LineItem(description="work", quantity=Decimal("1"), unit_price=Decimal("100"), amount=Decimal("100"))])
def test_valid_invoice(): assert validate_invoice(invoice()).passed
def test_redaction():
    result = redact_text("PAN ABCDE1234F and phone 9876543210")
    assert "ABCDE1234F" not in result.redacted_text and set(result.pii_types) == {"PAN", "PHONE"}
def test_audit_tamper_detected():
    body = {"action":"upload"}; event = {**body, "prev_hash":"", "entry_hash":entry_hash(body)}
    assert verify_chain([event]) == (True, None)
    event["action"] = "altered"; assert verify_chain([event]) == (False, 0)
