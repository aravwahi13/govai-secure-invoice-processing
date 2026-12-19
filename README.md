# GovAI — Secure Multi-Agent Invoice Processing

GovAI is a university project for **Intelligent Model Designing Using Artificial Intelligence (IMD Using AI)**. It processes GST-style invoice PDFs through a governed, security-first pipeline rather than treating extraction as an automatic approval.

The project accepts a native-text PDF, extracts invoice fields, validates calculations and formats, masks sensitive data, detects suspicious instructions, scores risk, applies a policy decision, and records an auditable processing trail.

> This is an educational prototype. The default provider is deterministic and runs locally without an API key. It is not a production GST-compliance system and does not replace professional tax review.

## What the pipeline does

```text
User login → safe PDF upload → text extraction → structured invoice fields
          → privacy & injection checks → validation → risk score
          → policy decision → audit event
```

Decisions are one of:

- `AUTO_APPROVE` — no material issue was found in the supplied rules.
- `HUMAN_REVIEW` — a non-critical issue, risk signal, or suspicious input needs review.
- `REJECT` — a critical validation failure, such as a total mismatch, was found.

## Highlights

- JWT authentication, role-based access control, ownership checks, and Argon2 password hashing.
- PDF magic-byte checks, size limits, generated storage names, and active-content rejection.
- PII pattern detection/redaction for GSTIN, PAN, Aadhaar, phone, IFSC, and UPI values.
- Prompt-injection screening for untrusted document text.
- Pydantic schemas and `Decimal` arithmetic for invoice amounts.
- Configurable YAML policy thresholds and deterministic validation rules.
- Hash-chained audit events with an API verification endpoint.
- A Streamlit interface and a FastAPI backend.

## Technology

| Area | Tools used |
| --- | --- |
| API | FastAPI, Pydantic, SQLAlchemy |
| UI | Streamlit |
| PDF text | PyMuPDF |
| Security | Argon2, JWT, upload validation |
| Governance | Python rules, YAML policy, audit hash chain |
| Testing | pytest, coverage |
| Packaging | Docker Compose |

## Run locally

Use two terminals from the project directory.

```bash
cd /Users/aravxw/Desktop/IMDAI/govai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
```

Terminal 1 — API:

```bash
uvicorn app.api.main:app --reload
```

Terminal 2 — interface:

```bash
source .venv/bin/activate
streamlit run app/ui/Home.py
```

Open `http://localhost:8501`. The API health endpoint is `http://localhost:8000/health`.

### Docker

```bash
docker compose up --build
```

## Test and evaluate

```bash
pytest -q
python eval/run_eval.py
python governance/policy_cli.py --help
```

The evaluation fixtures are deliberately fictional GST-aligned PDFs and text files under `data/samples/`. They include clean invoices, arithmetic errors, missing fields, PII, malformed GSTINs, high values, and a prompt-injection attempt.

## Repository layout

```text
app/            FastAPI routes, services, Streamlit pages, and security controls
agents/         extraction, pipeline orchestration, mock provider, injection guard
governance/     validation, privacy, risk, policy, encryption, and audit logic
shared/         schemas, configuration, identifiers, and common utilities
data/samples/   fictional GST-aligned invoices for testing
tests/          unit and security regression tests
eval/           deterministic fixture evaluation
docs/           architecture, ADRs, threat model, workflow, and project notes
tools/          sample, report, and references generators
```

## Team

| Member | Enrollment | Contribution |
| --- | --- | --- |
| Arav Wahi | S24CSEU1949 | Agent flow, extraction interface, mock provider, injection defence, orchestration |
| Payal Kaushik | S24CSEU1669 | Validation, privacy, governance policy, risk rules, audit design, threat model |
| Sahil Yadav | S24CSEU1559 | API, UI, authentication/RBAC, integration, tests, and platform setup |

Submitted to Pooja Choudhary.

## Project status

Milestones 1–3 are implemented. Milestone 4 is substantially implemented; remaining work is documented in [docs/TODO_M4.md](docs/TODO_M4.md). Milestones 5–6 are intentionally left as extension points for review workflow and production deployment.

## References

The project report cites CBIC/GSTN invoice guidance, OWASP LLM and file-upload guidance, NIST digital-identity guidance, LayoutLM, Donut, FastAPI, and Pydantic. See `output/report/` after running the report builder, or the source list in the project report.
