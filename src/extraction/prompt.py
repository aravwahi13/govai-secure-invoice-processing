EXTRACTION_PROMPT = """You extract invoice information from the supplied document.
Use only information present in the document. Do not infer or invent values.
Return one JSON object matching the Invoice schema. Use null for unavailable scalar values.
Keep money as numeric values without currency symbols. Use ISO dates (YYYY-MM-DD) when a date is explicit.
For each ambiguous or unreadable field, add a short explanation to extraction_uncertainty.
Do not perform approval, risk scoring, or policy decisions.

Document text:
{document_text}
"""
