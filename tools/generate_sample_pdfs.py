"""Create printable fictional GST-aligned invoice fixtures from text inputs."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

SOURCE = Path("data/samples")
TARGET = Path("output/pdf")


def fields(text: str) -> tuple[str, dict[str, str], list[dict[str, str]]]:
    lines = text.splitlines()
    vendor = lines[0]
    values: dict[str, str] = {}
    items: list[dict[str, str]] = []
    for line in lines[1:]:
        if line.startswith("Item: "):
            item = dict(part.strip().split(": ", 1) for part in line.split(" | "))
            items.append(item)
        elif ": " in line:
            key, value = line.split(": ", 1)
            values[key] = value
    return vendor, values, items


def build(source: Path) -> None:
    vendor, values, items = fields(source.read_text())
    destination = TARGET / f"{source.stem}.pdf"
    document = SimpleDocTemplate(str(destination), pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=16 * mm)
    styles = getSampleStyleSheet()
    story = [Paragraph("TAX INVOICE", styles["Title"]), Spacer(1, 5 * mm), Paragraph(vendor, styles["Heading2"])]
    info = [["Invoice no.", values.get("Invoice No", "")], ["Invoice date", values.get("Invoice Date", "")], ["Due date", values.get("Due Date", "")], ["GSTIN", values.get("GSTIN", "")], ["Currency", values.get("Currency", "INR")]]
    story.append(Table(info, colWidths=[45 * mm, 110 * mm], style=[("GRID", (0, 0), (-1, -1), .3, colors.HexColor("#CBD5E1")), ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EFF6FF")), ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"), ("PADDING", (0, 0), (-1, -1), 6)]))
    story += [Spacer(1, 7 * mm)]
    rows = [["Description", "Qty", "Rate", "Amount"]] + [[row.get("Item", ""), row.get("Quantity", ""), row.get("Unit Price", ""), row.get("Amount", "")] for row in items]
    story.append(Table(rows, colWidths=[85 * mm, 20 * mm, 25 * mm, 25 * mm], style=[("GRID", (0, 0), (-1, -1), .3, colors.HexColor("#CBD5E1")), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E3A5F")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("PADDING", (0, 0), (-1, -1), 6)]))
    story += [Spacer(1, 6 * mm)]
    totals = [["Subtotal", values.get("Subtotal", "")], ["GST", values.get("GST", "")], ["Total", values.get("Total", "")]]
    story.append(Table(totals, colWidths=[45 * mm, 35 * mm], hAlign="RIGHT", style=[("GRID", (0, 0), (-1, -1), .3, colors.HexColor("#CBD5E1")), ("BACKGROUND", (0, 2), (-1, 2), colors.HexColor("#DCFCE7")), ("FONTNAME", (0, 2), (-1, 2), "Helvetica-Bold"), ("PADDING", (0, 0), (-1, -1), 6)]))
    story += [Spacer(1, 14 * mm), Paragraph("This is a fictional GovAI test fixture, not a tax document.", styles["Normal"])]
    document.build(story)


if __name__ == "__main__":
    TARGET.mkdir(parents=True, exist_ok=True)
    for fixture in sorted(SOURCE.glob("[0-9][0-9]_*.txt")):
        build(fixture)
