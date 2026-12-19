# Threat model

| Surface | Threat | Mitigation | Residual risk |
|---|---|---|---|
| Upload | Malicious file | magic bytes, size cap, PDF action rejection, generated storage path | parser vulnerabilities |
| Auth | Credential stuffing | Argon2, lockout, short JWTs | phishing |
| LLM boundary | Prompt injection / PII egress | scan, delimiters, redact before external provider | novel attacks |
| Database | IDOR / disclosure | RBAC and owner checks | privileged admin misuse |
| Audit | Tampering | append-only hash chain and verification | database deletion |
| UI | Token leakage | session-only token policy and no-store | browser compromise |
