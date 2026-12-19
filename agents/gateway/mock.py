import re
from datetime import datetime
from decimal import Decimal
from agents.gateway.base import Generation, LLMProvider


class MockProvider(LLMProvider):
    """Predictable line-based extractor used in development and tests."""
    def generate(self, text: str, timeout: int = 20) -> Generation:
        def find(label: str) -> str | None:
            match = re.search(rf"^{re.escape(label)}\s*:\s*(.+)$", text, re.M | re.I)
            if match:
                return match.group(1).strip()
            match = re.search(rf"^{re.escape(label)}\.?\s*\n([^\n]+)$", text, re.M | re.I)
            if not match:
                return None
            value = match.group(1).strip()
            table_labels = {"invoice no.", "invoice date", "due date", "gstin", "currency", "description", "qty", "rate", "amount", "subtotal", "total"}
            return None if value.lower() in table_labels else value
        def money(label: str) -> str | None:
            value = find(label)
            match = re.search(r"[0-9][0-9,]*(?:\.\d{1,2})?", value or "")
            return match.group(0).replace(",", "") if match else None
        date_value = find("Invoice Date")
        parsed_date = None
        for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%d/%m/%Y"):
            try:
                parsed_date = datetime.strptime(date_value, fmt).date().isoformat() if date_value else None
                break
            except ValueError:
                continue
        items = []
        for line in re.findall(r"^Item:\s*(.+)$", text, re.M | re.I):
            values = dict(re.findall(r"(Quantity|Unit Price|Amount):\s*([^|]+)", line, re.I))
            if len(values) == 3:
                items.append({"description": line.split("|")[0].strip(), "quantity": values["Quantity"].strip(), "unit_price": values["Unit Price"].strip(), "amount": values["Amount"].strip()})
        table_item = re.search(r"Description\s*\nQty\s*\nRate\s*\nAmount\s*\n(.+?)\n([0-9.]+)\n([0-9.]+)\n([0-9.]+)\nSubtotal", text, re.S | re.I)
        if table_item and not items:
            items.append({"description": table_item.group(1).strip(), "quantity": table_item.group(2), "unit_price": table_item.group(3), "amount": table_item.group(4)})
        due_date = find("Due Date")
        parsed_due = None
        for fmt in ("%Y-%m-%d", "%d-%b-%Y", "%d/%m/%Y"):
            try:
                parsed_due = datetime.strptime(due_date, fmt).date().isoformat() if due_date else None
                break
            except ValueError:
                continue
        vendor = next((line.strip() for line in text.splitlines() if line.strip() and line.strip() != "TAX INVOICE" and not line.lower().startswith("invoice")), None)
        payload = {"invoice_number": find("Invoice No"), "vendor_name": vendor, "vendor_gstin": find("GSTIN"), "vendor_pan": find("PAN"), "invoice_date": parsed_date, "due_date": parsed_due, "line_items": items, "subtotal": money("Subtotal"), "tax": money("GST"), "total": money("Total"), "currency": find("Currency") or "INR", "field_confidence": {}}
        return Generation(content={key: value for key, value in payload.items() if value is not None}, provider="mock")
