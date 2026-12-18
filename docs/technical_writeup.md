# Talent Market Scout — Technical Write-Up

## Architecture

Talent Market Scout is a Python 3.11+ application with a Streamlit dashboard and CLI built over a shared LangGraph `StateGraph`. The graph manages orchestration and checkpoints workflow execution using `MemorySaver`. Gemini serves as an optional planning assistant, while Adzuna provides live job advertisements. Deterministic Python modules calculate all counts, salary statistics, and skill frequencies to keep quantitative findings reproducible.

A typed `ScoutState` (`TypedDict`) carries the original request, normalized search fields, clarification questions and answers, query plan, attempt count, retrieved postings, deduplication and relevance results, analysis batches, reports, assumptions, errors, and exports. This shared state makes execution inspectable and supports resuming interrupted workflows.

The graph processes requests through clarification, search planning, Adzuna retrieval, normalization, deduplication, relevance evaluation, demand and compensation analysis, skills extraction, Pydantic validation, and JSON/Markdown formatting. Conditional edges route unclear requests to clarification and insufficient results to broader searches, with a maximum of two retries.

## Human-in-the-Loop

When a request lacks essential search details, the graph uses LangGraph's `interrupt()` to pause execution and request clarification. The checkpoint is resumed with `Command(resume=answers)` using the same stable thread ID, allowing the workflow to continue from its saved state rather than starting a new run. Both the CLI and Streamlit interface support this interaction.

`MemorySaver` provides in-process checkpointing suitable for demonstrations. It is not durable across application restarts or multiple server workers; persistent database-backed checkpointing is a future improvement.

## Failure Modes and Trade-offs

The Adzuna API may return errors, rate limits, malformed responses, sparse results, or duplicate advertisements. The client uses request timeouts and response-shape validation, while failures and limitations are recorded in graph state. Missing credentials result in an explicit zero-evidence outcome rather than fabricated market findings. Synthetic data is never presented as real market evidence.

Salary disclosures are incomplete and may use different currencies or pay periods. Period conversions use documented assumptions of 2,080 working hours or 260 working days annually. Foreign-exchange rates are not guessed. Where the API does not provide a salary period, values are treated as annual, and this limitation is recorded. Job-ad volume is treated as a proxy for employer demand, not candidate supply.

Evidence confidence is based on the number of supporting postings: HIGH for at least 30, MEDIUM for 10–29, and LOW below 10 or when evidence is insufficient. These thresholds are a practical guide rather than a statistical guarantee.

For more than 200 postings, configurable sequential batches are recorded in state. Skill counting is performed over all unique postings to avoid double counting. Sequential processing was chosen for simplicity and reproducibility. Gemini is optional; if model planning fails or unsupported tool behavior occurs, deterministic search planning remains available. Quantitative findings do not depend on model-generated statistics.

## What's Next

Planned improvements include durable database-backed checkpoints, stronger country-specific salary-period metadata, verified foreign-exchange data with source provenance, configurable relevance review, richer skill taxonomies, source links for individual insights, and more robust confidence assessment that accounts for conflicting evidence.