from datetime import date, timedelta
from decimal import Decimal

from governance.validation import validate_invoice
from shared.schemas import InvoiceData, LineItem


def test_validation_reports_all_supported_issue_types():
    invoice = InvoiceData(
        vendor_name="Demo",
        vendor_gstin="not-a-gstin",
        vendor_pan="invalid",
        invoice_date=date.today() + timedelta(days=1),
        due_date=date.today() - timedelta(days=1),
        subtotal=Decimal("20"),
        tax=Decimal("2"),
        total=Decimal("99"),
        line_items=[LineItem(description="item", quantity=Decimal("2"), unit_price=Decimal("4"), amount=Decimal("10"))],
    )
    codes = {issue.code for issue in validate_invoice(invoice).issues}
    assert {"MISSING_INVOICE_NUMBER", "INVALID_GSTIN", "INVALID_PAN", "TOTAL_MISMATCH", "LINE_ITEM_MISMATCH", "SUBTOTAL_MISMATCH", "DUE_DATE_BEFORE_INVOICE", "FUTURE_INVOICE"} <= codes
