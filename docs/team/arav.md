# Arav — AI and agents

Owns gateway abstraction, mock extraction, injection guard, pipeline graph, and evaluation. The graph consumes `shared` contracts and hands deterministic results to governance.

## Viva prompts

1. Why use a mock provider? Repeatable offline tests. 2. Why redact first? To minimise PII egress. 3. Why schema validation? To constrain output. 4. Why a pipeline? Each control is isolated. 5. Can agents write DB rows? No. 6. How is injection handled? Scan plus review flag. 7. Why fallback? Availability. 8. Why confidence? It signals uncertainty. 9. Why version prompts? Reproducibility. 10. Why deterministic validation? LLMs are not arithmetic authorities.
