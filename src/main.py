import argparse
import json
import re
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from src.extraction.provider import OpenAIExtractor
from src.schemas import Invoice, InvoiceItem
from src.validation import validate_invoice


def demo_extract(text: str) -> Invoice:
    """Small fixture parser for local, repeatable demonstrations only."""
    def field(label: str):
        m = re.search(rf"^{label}:\s*(.+)$", text, re.MULTILINE)
        return m.group(1).strip() if m else None
    def money(label: str):
        value = field(label)
        return Decimal(re.search(r"[0-9]+(?:\.[0-9]+)?", value).group()) if value else None
    items = []
    for line in re.findall(r"^Item:\s*(.+)$", text, re.MULTILINE):
        values = dict(re.findall(r"(Quantity|Unit Price|Amount):\s*([^|]+)", line))
        description = line.split("|")[0].strip()
        items.append(InvoiceItem(description=description, quantity=Decimal(values["Quantity"].strip()), unit_price=Decimal(values["Unit Price"].strip()), amount=Decimal(values["Amount"].strip())))
    parse_date = lambda value: datetime.strptime(value, "%d-%b-%Y").date() if value else None
    return Invoice(invoice_number=field("Invoice No"), vendor_name=text.splitlines()[0].strip(), invoice_date=parse_date(field("Invoice Date")), due_date=parse_date(field("Due Date")), currency=field("Currency"), subtotal=money("Subtotal"), tax=money("GST"), total=money("Total"), items=items)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("invoice")
    parser.add_argument("--demo", action="store_true")
    parser.add_argument("--provider", choices=["openai"], default="openai")
    args = parser.parse_args()
    text = Path(args.invoice).read_text(encoding="utf-8")
    invoice = demo_extract(text) if args.demo else OpenAIExtractor().extract(text)
    result = validate_invoice(invoice)
    print(json.dumps({"invoice": invoice.model_dump(mode="json"), "validation": result.__dict__}, indent=2, default=str))


if __name__ == "__main__":
    main()
