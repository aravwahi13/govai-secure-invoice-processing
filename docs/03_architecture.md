# Architecture

```mermaid
flowchart LR
 UI[Streamlit UI] --> API[FastAPI]
 API --> DB[(SQLite/PostgreSQL)]
 API --> P[Pipeline]
 P --> Privacy --> Extraction --> Validation --> Risk --> Policy
 P --> Audit[Hash-chained audit]
```

The UI accesses the platform only through HTTP. The pipeline passes only redacted text to an external provider.
