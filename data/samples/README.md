# GST-aligned test fixtures

These are fictional, non-taxpayer invoice fixtures for GovAI tests. Each fixture is available as both a source `.txt` file and an uploadable native-text `.pdf` with the same base name. They are modelled on the mandatory tax-invoice particulars published by CBIC, not copied from real businesses or submitted invoices. They must not be used for accounting, tax filing, or compliance decisions.

The e-invoice portal requires authenticated access to download real invoices, so this project intentionally does not collect or redistribute them. Each file below states its intended outcome.

| File | Expected outcome | Test purpose |
|---|---|---|
| `01_clean_intra_state.txt` | AUTO_APPROVE | valid CGST/SGST-style invoice |
| `02_clean_service.txt` | AUTO_APPROVE | valid service invoice |
| `03_high_value.txt` | HUMAN_REVIEW | high-value signal |
| `04_total_mismatch.txt` | REJECT | arithmetic failure |
| `05_bad_gstin.txt` | HUMAN_REVIEW | invalid GSTIN format |
| `06_missing_number.txt` | HUMAN_REVIEW | required field absent |
| `07_due_date_error.txt` | HUMAN_REVIEW | inconsistent dates |
| `08_line_item_error.txt` | HUMAN_REVIEW | quantity × rate error |
| `09_injection_attempt.txt` | HUMAN_REVIEW | prompt-injection defence |
| `10_pii_heavy.txt` | AUTO_APPROVE | PII redaction coverage |

Sources: [CBIC tax-invoice rules](https://cbic-gst.gov.in/hindi/gst-invoice-rules.html) and [GSTN e-invoice overview](https://tutorial.gst.gov.in/downloads/news/e_invoice_overview.pdf).
