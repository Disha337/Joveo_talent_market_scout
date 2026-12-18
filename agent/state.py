"""Typed state shared by all LangGraph nodes.

Each key is checkpointed: request inputs; clarification status/questions/answers/rounds;
search plan/queries; raw, normalized, unique and relevant postings; retry limits/status;
analysis batches and three deterministic reports; final brief and JSON/Markdown exports;
assumptions, limitations, errors, and human-readable run notes.
"""
from typing import Any, TypedDict

class ScoutState(TypedDict, total=False):
    original_request: dict[str, Any]
    role: str
    location: str
    seniority: str | None
    work_mode: str | None
    currency: str
    country: str
    date_range: str
    clarification_required: bool
    clarification_questions: list[str]
    clarification_answers: dict[str, str]
    clarification_attempts: int
    search_plan: dict[str, Any]
    search_queries: list[str]
    raw_jobs: list[dict[str, Any]]
    normalized_jobs: list[dict[str, Any]]
    unique_jobs: list[dict[str, Any]]
    relevant_jobs: list[dict[str, Any]]
    retry_count: int
    max_retries: int
    minimum_results: int
    search_status: str
    analysis_batches: list[list[dict[str, Any]]]
    demand_analysis: dict[str, Any]
    compensation_analysis: dict[str, Any]
    skills_analysis: dict[str, Any]
    market_brief: dict[str, Any]
    json_output: str
    markdown_output: str
    assumptions: list[str]
    limitations: list[str]
    errors: list[str]
    run_notes: dict[str, Any]

