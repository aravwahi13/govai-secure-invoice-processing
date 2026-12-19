from datetime import date
from decimal import Decimal

from src.schemas import Invoice, InvoiceItem
from src.validation import validate_invoice


def invoice(**changes):
    values = dict(invoice_number="T-1", invoice_date=date(2026, 8, 1), due_date=date(2026, 9, 1), subtotal=Decimal("100"), tax=Decimal("18"), total=Decimal("118"), items=[InvoiceItem(description="Test", quantity=Decimal("2"), unit_price=Decimal("50"), amount=Decimal("100"))])
    values.update(changes)
    return Invoice(**values)


def test_valid_invoice(): assert validate_invoice(invoice()).valid
def test_incorrect_total(): assert not validate_invoice(invoice(total=Decimal("120"))).valid
def test_invalid_due_date(): assert not validate_invoice(invoice(due_date=date(2026, 7, 1))).valid
def test_missing_invoice_number(): assert not validate_invoice(invoice(invoice_number=None)).valid
def test_item_mismatch(): assert not validate_invoice(invoice(items=[InvoiceItem(description="Test", quantity=Decimal("2"), unit_price=Decimal("50"), amount=Decimal("90"))])).valid
