# GovAI Presentation Outline

| Slide | Title and key points | Visual | Presenter note |
|---|---|---|---|
| 1 | **GovAI**; governed financial document assessment; team; course | Title with simple document-to-decision flow | Introduce the project and state that the first two milestones establish the foundation. |
| 2 | **Problem**; varied document formats; manual entry; arithmetic errors; privacy; weak traceability | Sample synthetic invoice | Explain why a reviewer must read many fields before making a decision. |
| 3 | **Motivation**; reduce repetitive checking; support consistency; retain human oversight | Manual workflow | Emphasize support for people, not autonomous financial transfers. |
| 4 | **Existing System**; read; enter; calculate; check policy; approve/reject | Manual process arrows | Point out time, inconsistency, and limited auditability. |
| 5 | **Proposed System**; processing; extraction; validation; risk; governance; audit trail | End-to-end flow | Clarify that risk and governance belong to later milestones. |
| 6 | **Planned Architecture**; application; orchestrator; specialist agents; supervisor; audit store | `architecture_diagram.svg` | Describe the separation of responsibilities in one minute. |
| 7 | **Milestone 1**; requirements; roles; use cases; technology plan; risks | Requirements table screenshot | State that this milestone answers what we are solving and how we plan it. |
| 8 | **Milestone 2**; raw text to schema; Pydantic; deterministic validation; synthetic data | PDF → text → JSON pipeline | State that this milestone proves the first intelligent processing layer. |
| 9 | **Prototype Example**; invoice NS-2026-1042; extracted JSON; subtotal plus GST check | Input beside JSON output | Walk through one field conversion and one arithmetic check. |
| 10 | **Evaluation Plan**; field accuracy; exact match; validation accuracy; processing time; failure rate | Metrics table | Do not report results until experiments are measured. |
| 11 | **Limitations and Future Work**; synthetic data; OCR absent; API dependency; LangGraph; PII masking | Roadmap | Explain the boundary between current work and Milestone 3. |
| 12 | **Conclusion**; defined problem; working base layer; clear next steps | Simple progression diagram | Finish with the practical value of reliable structured information. |
