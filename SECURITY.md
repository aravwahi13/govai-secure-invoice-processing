# Security policy

Do not report vulnerabilities in public issues. Send a concise report with reproduction steps and impact to the project maintainers. We aim to acknowledge reports within seven days.

Known limitations: the development profile uses SQLite and a FastAPI background task; production should use PostgreSQL, a durable queue, TLS termination, malware scanning, and managed key rotation.
