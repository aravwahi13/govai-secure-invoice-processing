# Data protection

| Data | Purpose | Protection | Retention |
|---|---|---|---|
| Uploaded document | processing | generated private filename | configurable |
| PAN/bank identifiers | validation | redacted for display; encryption helper for stored sensitive values | minimum necessary |
| Audit event | accountability | hash chain; no raw PII | policy retention |

Encryption keys are supplied through environment configuration. Rotate by decrypting with the old key and re-encrypting with a new key during a maintenance window.
