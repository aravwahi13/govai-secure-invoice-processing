from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs"
NAVY = "1F4E79"

def shade(cell, color):
    tcPr = cell._tc.get_or_add_tcPr(); shd = OxmlElement("w:shd"); shd.set(qn("w:fill"), color); tcPr.append(shd)
def border(cell):
    tcPr = cell._tc.get_or_add_tcPr(); borders = OxmlElement("w:tcBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}"); el.set(qn("w:val"), "single"); el.set(qn("w:sz"), "6"); el.set(qn("w:color"), "D9D9D9"); borders.append(el)
    tcPr.append(borders)
def setup(doc):
    sec=doc.sections[0]; sec.top_margin=Inches(.72); sec.bottom_margin=Inches(.72); sec.left_margin=Inches(.78); sec.right_margin=Inches(.78)
    st=doc.styles["Normal"]; st.font.name="Aptos"; st._element.rPr.rFonts.set(qn("w:eastAsia"),"Aptos"); st.font.size=Pt(10.5); st.paragraph_format.space_after=Pt(6)
    for name,size in [("Title",24),("Heading 1",16),("Heading 2",12)]:
        s=doc.styles[name]; s.font.name="Aptos"; s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor(0,0,0)
        s.paragraph_format.space_before=Pt(14); s.paragraph_format.space_after=Pt(6)
        if name == "Title":
            pPr = s._element.get_or_add_pPr()
            for child in list(pPr):
                if child.tag == qn("w:pBdr"):
                    pPr.remove(child)
def p(doc,text="",bold=False,style=None):
    para=doc.add_paragraph(style=style); run=para.add_run(text); run.bold=bold; return para
def heading(doc,text,level=1): doc.add_heading(text,level)
def bullet(doc,text): doc.add_paragraph(text,style="List Bullet")
def numbered(doc,text): doc.add_paragraph(text,style="List Number")
def table(doc, headers, rows, widths=None):
    t=doc.add_table(rows=1, cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style="Table Grid"
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=h; shade(c,NAVY); border(c); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for r in c.paragraphs[0].runs: r.font.color.rgb=RGBColor(255,255,255); r.bold=True
    trPr = t.rows[0]._tr.get_or_add_trPr(); repeat = OxmlElement("w:tblHeader"); repeat.set(qn("w:val"), "true"); trPr.append(repeat)
    for ridx,row in enumerate(rows):
        cells=t.add_row().cells
        for i,val in enumerate(row):
            cells[i].text=str(val); border(cells[i]); cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if ridx%2==1: shade(cells[i],"F2F6FA")
    if widths:
        for row in t.rows:
            for i,w in enumerate(widths): row.cells[i].width=Inches(w)
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr(); no_split = OxmlElement("w:cantSplit"); trPr.append(no_split)
    doc.add_paragraph()
    return t
def cover(doc, milestone, subtitle):
    for _ in range(5): doc.add_paragraph()
    x=doc.add_paragraph(); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.add_run("UNIVERSITY NAME").bold=True
    x=doc.add_paragraph(); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.add_run("School of Computer Science and Engineering")
    for _ in range(3): doc.add_paragraph()
    x=doc.add_paragraph(style="Title"); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.add_run("GovAI")
    pPr = x._p.get_or_add_pPr()
    for child in list(pPr):
        if child.tag == qn("w:pBdr"):
            pPr.remove(child)
    x=doc.add_paragraph(); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.add_run("A Governed Multi Agent AI System for Financial Document Risk Assessment and Decision Making").bold=True
    x=doc.add_paragraph(); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.add_run(subtitle)
    for _ in range(4): doc.add_paragraph()
    data=[["Course","Intelligent Model Designing Using AI"],["Submitted by","Arav Wahi\nPayal Kaushik\nThird Member Name Placeholder"],["Faculty Mentor","Faculty Mentor Name Placeholder"],["Academic Year","2026 to 2027"],["Submission","Milestone " + milestone]]
    table(doc,["Item","Details"],data,[1.6,4.6]); doc.add_page_break()

def m1():
    d=Document(); setup(d); cover(d,"1","Problem Definition and System Requirements")
    heading(d,"Abstract")
    p(d,"Financial documents such as invoices contain vendor details, invoice numbers, dates, line items, taxes, totals, and sometimes sensitive business or personal information. In many organisations, staff read these documents manually, enter values into another system, check arithmetic, and apply approval rules. This takes time and can lead to inconsistent data entry, missed duplicates, and limited traceability. GovAI is proposed as a governed AI-assisted system for financial document assessment. It will use specialised components to process a document, extract structured fields, validate calculations, identify possible risk indicators, apply configurable policies, and recommend approve, human review, or reject. The system is intended to support a reviewer rather than make legally binding or irreversible financial decisions. The planned multi-agent design separates extraction, validation, risk analysis, governance, and supervision so that each stage can be inspected and tested. Privacy and auditability are included from the start: later milestones will add PII detection and masking, and important processing events will be recorded. The expected outcome is a demonstrable student project that shows reliable structured extraction, deterministic checks, explainable recommendations, and a clear route for human oversight.")
    heading(d,"Introduction")
    p(d,"Invoices are commonly semi-structured. Two invoices can represent the same business information but use different layouts, labels, date formats, tax presentation, and item descriptions. A typical invoice may include vendor information, an invoice number, issue and due dates, payment information, amounts, taxes, and business contact details. Extracting these fields consistently is useful because later accounting and review steps require machine-readable data.")
    p(d,"Automation can reduce repeated entry work, but it must be careful. A system should not treat a plausible-looking extracted value as correct without checking it. GovAI therefore combines AI-assisted field extraction with rules for arithmetic and data consistency, followed by planned governance and human review.")
    heading(d,"Problem Statement")
    p(d,"The project addresses the difficulty of converting unstructured or semi-structured financial documents into reliable information for review. Manual extraction is slow and may introduce errors. Documents can contain arithmetic inconsistencies, duplicate invoice numbers, unusual transactions, or missing fields. A purely automated black-box approach also makes it difficult to explain why a recommendation was made, protect sensitive information, or retain an audit trail. The required system must support structured extraction, deterministic validation, risk indicators, policy-based recommendations, privacy controls, and human oversight.")
    heading(d,"Motivation")
    p(d,"This problem is appropriate for a BTech AI and ML project because it links a practical document-processing task with model reliability, validation, privacy, and software design. It also provides a staged implementation path. The first prototype can be evaluated on synthetic invoices before expanding to a multi-agent workflow. The team can explain the difference between what an LLM helps with and what ordinary program rules should verify.")
    heading(d,"Existing System")
    p(d,"A traditional workflow is Document → Human reads document → Human enters information → Human checks calculations → Human checks approval policy → Human approves or rejects. It depends heavily on individual attention. Repetitive data entry can be slow, similar documents can be handled differently by different users, and the reasons for a decision may not be recorded in a consistent format. The proposed project does not remove the reviewer; it prepares evidence and flags cases that need review.")
    heading(d,"Proposed System")
    p(d,"The planned flow is Financial Document → Document Processing → Information Extraction → Validation → Risk Analysis → Policy and Governance → Decision Recommendation → Audit Trail. AI is planned mainly for reading varied document content and mapping it to a schema. Deterministic rules are used for calculations, required fields, dates, duplicate checks, and configured policy conditions. This split makes the system easier to test and explain.")
    heading(d,"Why Multi Agent AI")
    p(d,"One large prompt would mix several responsibilities and make errors harder to locate. GovAI plans separate future agents: a Document Agent prepares document text; an Extraction Agent creates structured fields; a Validation Agent checks data consistency; a Risk Agent identifies indicators; a Policy and Governance Agent applies configured controls; and a Supervisor Agent combines evidence into a recommendation. This is a planned architecture, not a claim that every agent is implemented in Milestone 1.")
    heading(d,"Objectives")
    for x in ["Extract selected fields from invoices into a defined schema.","Validate totals, item arithmetic, dates, and required fields.","Identify candidate risk indicators such as duplicate identifiers or high values in later milestones.","Plan privacy handling for sensitive information before model processing.","Apply configurable approval policies in later milestones.","Provide evidence for each recommendation so a reviewer can understand it.","Record processing and reviewer events for auditability.","Evaluate extraction and validation using labelled synthetic test documents."]: bullet(d,x)
    heading(d,"Scope")
    table(d,["In Scope","Out of Scope"],[["Invoice and financial document processing; structured extraction; validation; planned risk analysis, governance, privacy, audit logging, and human review.","Real banking transactions; financial transfers; production banking infrastructure; legally binding decisions; fully autonomous approval of high-risk transactions."]],[3.2,3.2])
    heading(d,"Functional Requirements")
    table(d,["ID","Requirement","Description"],[["FR01","Document Upload","Accept supported financial documents."],["FR02","Text Extraction","Obtain usable text from a document."],["FR03","Field Extraction","Identify relevant invoice fields."],["FR04","Validation","Check arithmetic, dates, and required data."],["FR05","Risk Analysis","Identify configured risk indicators in later work."],["FR06","Policy Evaluation","Apply configurable policies in later work."],["FR07","Decision","Generate a recommendation, not a final binding decision."],["FR08","Audit","Record important processing events."],["FR09","Human Review","Allow a reviewer to inspect evidence and act."],["FR10","Duplicate Check","Identify repeated invoice identifiers when a document store is available."]],[.6,1.5,4.3])
    heading(d,"Non Functional Requirements")
    table(d,["Area","Requirement"],[["Accuracy","Measure field extraction against labelled test data."],["Reliability","Handle missing values and provider failures without inventing results."],["Explainability","Show extracted fields and triggered rules."],["Privacy and Security","Use minimal data exposure; plan PII masking and secure secrets."],["Maintainability","Keep schema, extraction, and validation modules separate."],["Scalability","Allow a future database and queued processing path."],["Performance","Record processing time during evaluation."],["Auditability","Retain relevant input references, results, and reviewer actions."]],[1.5,4.9])
    heading(d,"User Roles")
    table(d,["Role","Responsibilities"],[["Finance User","Uploads a document and views extraction status and recommendation."],["Reviewer or Manager","Checks evidence, resolves uncertain cases, and records a final human action."],["Administrator","Configures policies, manages access, and monitors audit records."]],[1.7,4.7])
    heading(d,"Use Cases")
    for title,flow in [("UC01 Process Invoice","Finance User uploads an invoice; the system extracts fields, validates them, produces a recommendation, and records an event."),("UC02 Review Flagged Case","Reviewer views failed checks and source fields, then records an approve, review, or reject action."),("UC03 Correct Extracted Field","Reviewer corrects a field when document evidence differs and the correction is audit logged."),("UC04 Configure Policy","Administrator updates a threshold or required-field policy for later decision logic."),("UC05 Find Duplicate","System compares a new invoice number with stored identifiers and flags a possible duplicate."),("UC06 View Audit History","Authorised user views processing stages, checks, and reviewer actions for a case.")]:
        p(d,title,True); p(d,flow)
    heading(d,"High Level Architecture")
    p(d,"The architecture starts with the user and application layer. Document Processing obtains text. A future AI Orchestrator coordinates the specialist agents. Extraction, Validation, and Risk agents provide separate evidence to a Policy and Governance component. A Supervisor creates an APPROVE, HUMAN REVIEW, or REJECT recommendation, and an Audit Store records the relevant events. The attached architecture diagram is also supplied as a separate SVG for reports and slides.")
    heading(d,"Technology Selection")
    table(d,["Proposed technology","Planned use"],[["Python","Core prototype and service language."],["LangGraph and LangChain","Later milestone orchestration and prompt workflow."],["LiteLLM and OpenAI or Gemini","Provider abstraction and model access in later integration."],["Microsoft Presidio","Later PII detection and masking."],["Pydantic","Structured invoice schema and input validation."],["PyMuPDF or pdfplumber","Planned PDF text extraction."],["FastAPI and Streamlit","Later API and reviewer dashboard."],["SQLite or PostgreSQL","Prototype and future audit or document storage."],["Git and GitHub","Version control and team collaboration."]],[2.2,4.2])
    heading(d,"Risks and Challenges")
    p(d,"An LLM may hallucinate a field, documents may vary widely, OCR may introduce mistakes, and a model API may be unavailable or slow. False positives can create unnecessary review work, while false negatives may miss a real issue. Model use can also create cost and privacy concerns. Integration becomes more complex as more agents are added. The project reduces these risks through synthetic data, explicit null values, deterministic checks, modular code, planned PII controls, evaluation, and human review for uncertain or high-risk cases.")
    heading(d,"Expected Outcome")
    p(d,"The completed project should demonstrate a controlled path from a financial document to structured information and an explainable recommendation. It should show which fields were extracted, which checks passed or failed, what policy or risk evidence was considered, and when a person must review the case. It will be an academic prototype, not a production financial approval system.")
    heading(d,"Milestone 1 Deliverables")
    for x in ["Problem definition and scope", "Functional and non-functional requirements", "User roles and use cases", "Planned architecture and technology selection", "Risks, challenges, and expected outcome", "Milestone 2 implementation plan"]: bullet(d,"Completed: " + x)
    return d

def m2():
    d=Document(); setup(d); cover(d,"2","Intelligent Document Processing")
    heading(d,"Milestone 2 Introduction")
    p(d,"Milestone 2 demonstrates the first working document-processing layer of GovAI. Its narrow objective is to transform a synthetic financial document from raw text into structured, machine-readable invoice data and then apply deterministic checks. It does not claim to implement the full multi-agent governance system described in Milestone 1.")
    heading(d,"Synthetic Input Documents")
    table(d,["File","Scenario","Key detail"],[["invoice_01_normal.txt","Normal invoice","INR 118000 total with 18 percent GST."],["invoice_02_high_value.txt","High-value invoice","INR 1003000 hosting plan; later risk policy may flag it."],["invoice_03_tax.txt","Tax invoice","Stationery invoice with GST."],["invoice_04_multiple_items.txt","Multiple items","Three line items and a matching total."],["invoice_05_inconsistent_total.txt","Inconsistent invoice","Declared total is INR 125000 instead of INR 118000."]],[1.9,1.6,2.9])
    p(d,"All examples are fictional and contain no real personal data. They are deliberately small so the extraction and validation behaviour can be inspected in a viva.")
    heading(d,"Document Processing Pipeline")
    p(d,"PDF or text document → text extraction → cleaning → LLM extraction → structured schema → validation. A future PDF path can use PyMuPDF or pdfplumber to obtain text. Cleaning removes obvious spacing noise while preserving original values. The LLM stage maps text to named fields. Pydantic validates the shape and types of the returned data. Finally, deterministic rules check calculations and dates. In the supplied offline demonstration, a small fixture parser is used in place of an API call so tests remain repeatable; the OpenAI adapter is provided as an optional abstraction.")
    heading(d,"Structured Data Schema")
    table(d,["Field","Type","Required","Purpose and example"],[["invoice_number","string or null","No","Document identifier, e.g. NS-2026-1042."],["vendor_name","string or null","No","Supplier name, e.g. Northstar Office Solutions Private Limited."],["invoice_date","date or null","No","Issue date in ISO form."],["due_date","date or null","No","Payment deadline in ISO form."],["currency","string or null","No","Currency code such as INR."],["subtotal","Decimal or null","No","Amount before tax."],["tax","Decimal or null","No","Tax amount."],["total","Decimal or null","No","Declared invoice total."],["items","list of InvoiceItem","Yes","Description, quantity, unit price, optional amount."],["extraction_uncertainty","list of strings","Yes","Notes for fields that are unclear or unavailable."]],[1.4,1.4,.8,2.8])
    heading(d,"AI Extraction")
    p(d,"The optional provider adapter sends the document text with a constrained extraction instruction. The instruction says: use only information present in the document; do not invent missing values; return one JSON object matching the Invoice schema; use null for unavailable scalar values; preserve numeric values without currency symbols; use ISO dates only when explicit; and add a short uncertainty note for ambiguous fields. The model is not asked to approve, score risk, or apply a policy at this stage.")
    heading(d,"Example Input")
    p(d,"NORTHSTAR OFFICE SOLUTIONS PRIVATE LIMITED\nInvoice No: NS-2026-1042\nInvoice Date: 25-Aug-2026\nDue Date: 25-Sep-2026\nCurrency: INR\nItem: Ergonomic Office Chair | Quantity: 10 | Unit Price: 10000 | Amount: 100000\nSubtotal: INR 100000\nGST: INR 18000\nTotal: INR 118000")
    heading(d,"Example Output")
    p(d,'{\n  "invoice_number": "NS-2026-1042",\n  "vendor_name": "NORTHSTAR OFFICE SOLUTIONS PRIVATE LIMITED",\n  "invoice_date": "2026-08-25",\n  "due_date": "2026-09-25",\n  "currency": "INR",\n  "subtotal": 100000,\n  "tax": 18000,\n  "total": 118000,\n  "items": [{"description": "Ergonomic Office Chair", "quantity": 10, "unit_price": 10000, "amount": 100000}]\n}')
    p(d,"The raw labels are mapped to stable field names. Date values are normalised to ISO format, and monetary values are stored as Decimal values in the schema so they can be checked without relying on an LLM calculation.")
    heading(d,"Deterministic Validation")
    p(d,"The prototype checks that subtotal plus tax equals total, each item amount equals quantity multiplied by unit price when an amount is present, due date is not before invoice date, and an invoice number exists. These checks are conventional program rules because their expected result is exact. Delegating basic arithmetic entirely to a language model would make an otherwise deterministic step less predictable.")
    heading(d,"Error Cases")
    table(d,["Scenario","Expected behaviour"],[["Subtotal INR 100000, GST INR 18000, total INR 125000","Flag that declared total does not equal subtotal plus tax."],["Quantity 4, unit price INR 2500, item amount INR 9000","Flag item arithmetic mismatch."],["Invoice date 20-Sep-2026, due date 15-Sep-2026","Flag due date before invoice date."],["No invoice number","Flag missing invoice identifier; later workflow may request human review."],["Repeated identifier in stored data","Planned duplicate check flags a possible duplicate; it does not automatically reject."]],[2.9,3.5])
    heading(d,"Initial PII Consideration")
    p(d,"The sample invoices avoid real personal data. Later milestones will evaluate Microsoft Presidio for detecting and masking PII before text is shared with an external model. This Milestone 2 code does not claim a full Presidio integration. Privacy handling also requires secure environment variables, access control, minimal retention, and a clear policy for audit data.")
    heading(d,"Initial Prototype")
    p(d,"The supplied Python 3.11 prototype has a Pydantic schema in src/schemas, an extraction prompt and optional OpenAI adapter in src/extraction, deterministic checks in src/validation, five synthetic input files, and pytest tests. API keys are read from environment variables and are never placed in source files. Run `python -m src.main data/sample_invoices/invoice_01_normal.txt --demo` for the offline demonstration. The `--demo` mode is intentionally labelled as a fixture parser; it is not presented as LLM evaluation.")
    heading(d,"Test Plan")
    table(d,["Test","Method","Expected result"],[["Correct extraction","Run normal synthetic invoice","Schema contains expected fields."],["Missing field","Remove invoice number","Validation reports missing identifier."],["Incorrect total","Use invoice_05_inconsistent_total","Validation reports total mismatch."],["Multiple items","Use invoice_04_multiple_items","All lines are represented and arithmetic is checked."],["Incorrect date","Create due date before invoice date","Validation reports date problem."],["Duplicate invoice number","Load same identifier twice in later storage test","Possible duplicate is flagged."]],[1.5,2.2,2.7])
    heading(d,"Evaluation Metrics")
    table(d,["Metric","How it will be measured"],[["Field extraction accuracy","Correct extracted fields divided by evaluated fields against labelled ground truth."],["Exact match accuracy","Documents where all selected fields exactly match the ground truth divided by documents evaluated."],["Validation accuracy","Correctly classified valid and invalid cases divided by validation cases."],["Error detection rate","Seeded error cases detected divided by seeded error cases."],["Processing time","Elapsed time from input to schema and validation result."],["Failure rate","Documents that fail extraction or schema validation divided by documents processed."]],[2.0,4.4])
    p(d,"Illustrative Example Not Actual Experimental Result: a later report may show a worked metric calculation using a labelled test set. No measured percentage is reported in this milestone document.")
    heading(d,"Milestone 2 Results")
    p(d,"[Insert measured extraction accuracy after testing]\n[Insert validation accuracy after testing]\n[Insert average processing time after testing]\n[Insert qualitative examples of correct and failed extraction after testing]")
    heading(d,"Limitations")
    p(d,"The prototype uses a small synthetic dataset and is sensitive to document quality and layout changes. OCR is not yet included. An LLM provider may be unavailable, slow, or return unsupported content. The fixture parser only understands the supplied demonstration format and is not a general document extractor. Multi-agent orchestration, risk scoring, governance decisions, Presidio integration, audit storage, and dashboards are not complete in this milestone.")
    heading(d,"Future Work")
    p(d,"Milestone 2 → Multi-Agent Architecture → LangGraph → Risk Agent → Governance Agent → Human in the Loop → Audit Trail. The next milestone will use the structured extraction and deterministic validation result as evidence for specialised agents. The team will then add controlled state transitions, policy checks, reviewer handoff, and broader evaluation.")
    return d

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    m1().save(OUT / "GovAI_Milestone_1.docx")
    m2().save(OUT / "GovAI_Milestone_2.docx")
    print("Created reports in", OUT)
