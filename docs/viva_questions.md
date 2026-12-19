# GovAI Viva Questions and Short Answers

1. **Why did you choose this project?** Invoice processing has repetitive extraction and checking work, while mistakes can affect financial records.
2. **What problem does GovAI solve?** It helps convert financial documents into structured data and later supports explainable review decisions.
3. **Why use AI?** Layouts and wording differ across invoices. AI can help identify fields where fixed templates are brittle.
4. **Why use an LLM?** An LLM can map document text to a defined schema while handling varied language and layouts.
5. **Why not use only an LLM?** Arithmetic, dates, and policy thresholds need predictable deterministic checks.
6. **What is structured extraction?** Turning text such as an invoice number and total into named, machine-readable fields.
7. **What does Pydantic do?** It defines and validates the expected Python data structure.
8. **What is deterministic validation?** A repeatable rule such as subtotal plus tax must equal total.
9. **What is hallucination?** A model returning information that is not supported by the input.
10. **How do you reduce hallucination?** The prompt asks for null on missing fields; schema and validation checks can flag problems.
11. **What is PII?** Personally identifiable information, such as a phone number or personal address.
12. **Why Microsoft Presidio?** It is planned for later PII detection and masking before sensitive text is sent to a model.
13. **What is risk assessment here?** Identifying indicators that need review, such as unusual amounts or duplicate invoices.
14. **What is governance?** Applying agreed policies, controls, and human oversight to AI-supported decisions.
15. **What is human in the loop?** A reviewer handles uncertain, high-risk, or policy-exception cases.
16. **What is an audit trail?** A record of input, extraction, checks, recommendation, and reviewer action.
17. **Why multi-agent AI?** Separate agents give each stage a focused responsibility and make the reasoning easier to trace.
18. **Why LangGraph?** It is planned for managing state and controlled transitions between future agents.
19. **Why not one large prompt?** One prompt mixes extraction, arithmetic, risk, and policy reasoning, which is harder to test.
20. **What has Milestone 2 implemented?** A small schema, synthetic invoice inputs, optional LLM adapter, and deterministic validation.
21. **What has not been implemented?** OCR, Presidio masking, LangGraph orchestration, risk scoring, policy decisions, and dashboards.
22. **What happens if a model fails?** The system should report an extraction failure and route the document for human review rather than invent a decision.
23. **What happens when a field is missing?** It is represented as null and recorded as uncertainty; a later policy can request review.
24. **How will you measure extraction quality?** Compare each extracted field with a labelled ground-truth invoice set.
25. **How will you measure validation quality?** Check whether deliberately introduced errors are correctly detected.
26. **What are current limitations?** The data is synthetic, document formats are limited, and OCR and multi-agent functions are not yet present.
27. **What is the difference between Milestone 1 and 2?** Milestone 1 defines the system; Milestone 2 proves the basic document-to-structured-data layer.
28. **What will Milestone 3 add?** Agent orchestration, risk and governance logic, human review, audit logs, and broader evaluation.
29. **What did Arav contribute?** AI/ML architecture, extraction design, and future agent reasoning planning, jointly with Payal on the foundation.
30. **What did Payal contribute?** Data processing, deterministic validation, privacy considerations, and risk/governance requirements, jointly with Arav on the foundation.

**60-second architecture answer:** A user submits a financial document through the application layer. The document-processing layer obtains usable text. In the current milestone, an extraction component maps that text to an Invoice schema and deterministic validation checks arithmetic and dates. In later milestones, LangGraph will coordinate specialized extraction, validation, risk, and policy agents. A supervisor will combine their evidence into an approve, human-review, or reject recommendation. Important steps and reviewer actions will be stored as audit events. High-risk cases remain with a human reviewer.
