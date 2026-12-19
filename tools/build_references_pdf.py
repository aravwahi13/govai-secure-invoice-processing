from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUTPUT = "output/pdf/GovAI_References_and_Viva_Sources.pdf"

sources = [
    ("GST invoice requirements", "Central Board of Indirect Taxes and Customs, Tax Invoice and other such instruments in GST.", "https://cbic-gst.gov.in/pdf/e-version-gst-fliers/tax-invoice-efliers.pdf", "Invoice number, supplier/recipient GSTIN, description, value, tax rate and tax amount fields used in invoice fixtures and validation."),
    ("GSTN e-invoice workflow", "Goods and Services Tax Network, e-Invoice Overview.", "https://tutorial.gst.gov.in/downloads/news/e_invoice_overview.pdf", "Why IRN, QR code, standard schema and validation matter for a GST e-invoice workflow."),
    ("LLM threat model", "OWASP, Top 10 for LLM Applications v2.0 (2025).", "https://genai.owasp.org/download/43299/", "Prompt injection, sensitive-information disclosure, improper output handling and excessive agency controls."),
    ("File upload security", "OWASP Cheat Sheet Series, File Upload Cheat Sheet.", "https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html", "Allow-listing, magic-byte checks, generated filenames, size limits and private storage."),
    ("Authentication design", "NIST SP 800-63B-4, Digital Identity Guidelines: Authentication and Authenticator Management (2025).", "https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=959882", "Short-lived authenticated sessions, account protection and risk-based security decisions."),
    ("Agent orchestration", "LangGraph documentation, Overview and Graph API.", "https://langchain-ai.github.io/langgraph/", "A stateful graph of nodes and conditional edges supports the pipeline trace and escalation workflow."),
    ("API framework", "FastAPI documentation.", "https://fastapi.tiangolo.com/", "Typed request validation, OpenAPI documentation and dependency-based authorization used by the API layer."),
    ("Data models", "Pydantic documentation.", "https://docs.pydantic.dev/latest/", "Strict schemas and structured output validation at service boundaries."),
]

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="Small", parent=styles["BodyText"], fontSize=8.5, leading=11, spaceAfter=4))
styles.add(ParagraphStyle(name="SourceTitle", parent=styles["Heading3"], textColor=colors.HexColor("#173B63"), spaceBefore=8, spaceAfter=2))
styles.add(ParagraphStyle(name="CoverTitle", parent=styles["Title"], alignment=TA_CENTER, textColor=colors.HexColor("#173B63"), fontSize=24, leading=30))

def paragraph(text, style="BodyText"):
    return Paragraph(text.replace("&", "&amp;"), styles[style])

story = [Spacer(1, 25 * mm), paragraph("GovAI", "CoverTitle"), Spacer(1, 4 * mm), paragraph("References and viva source guide", "Title"), Spacer(1, 8 * mm)]
story += [paragraph("Purpose", "Heading2"), paragraph("This document records the external sources that informed GovAI's requirements and security choices. It does not claim that any source provided the project code or that the prototype is government-certified.", "BodyText"), Spacer(1, 6 * mm)]
story += [paragraph("How to explain the project honestly", "Heading2")]
talking_points = [
    ["Question", "Answer to give"],
    ["Where did the invoice fields come from?", "From CBIC/GSTN tax-invoice and e-invoice guidance; our invoices are fictional test fixtures based on those fields."],
    ["Why redaction and injection checks?", "OWASP identifies prompt injection and sensitive-data disclosure as core LLM application risks. We treat document text as untrusted input."],
    ["Why strict upload checks?", "OWASP recommends defence in depth: permit only required types, validate signature, rename files, bound size and avoid public storage."],
    ["Why a graph pipeline?", "LangGraph documents a graph model with shared state, nodes and conditional edges. We use the same idea to make each decision traceable."],
]
story.append(Table([[paragraph(cell, "Small") for cell in row] for row in talking_points], colWidths=[53 * mm, 110 * mm], style=[("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#173B63")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white), ("GRID", (0, 0), (-1, -1), .3, colors.HexColor("#CBD5E1")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
story += [Spacer(1, 10 * mm), paragraph("Reference list", "Heading2")]
for number, (title, author, url, relevance) in enumerate(sources, 1):
    content = [paragraph(f"{number}. {title}", "SourceTitle"), paragraph(author, "Small"), paragraph(url, "Small"), paragraph(f"<b>Used for:</b> {relevance}", "Small")]
    story.append(KeepTogether(content))
story += [Spacer(1, 6 * mm), paragraph("Accessed: 17 November 2026. URLs should be checked again before final submission because online guidance can change.", "Small")]

document = SimpleDocTemplate(OUTPUT, pagesize=A4, rightMargin=18 * mm, leftMargin=18 * mm, topMargin=16 * mm, bottomMargin=16 * mm)
document.build(story)
