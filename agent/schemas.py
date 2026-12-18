"""Validated request, evidence, and report models."""
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field, ConfigDict

class Confidence(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"

class HiringOutlook(str, Enum):
    FAVOURABLE = "FAVOURABLE"
    COMPETITIVE = "COMPETITIVE"
    HARD_TO_FILL = "HARD_TO_FILL"

class HiringRequest(BaseModel):
    role: str = Field(min_length=2)
    location: str = Field(min_length=2)
    seniority: str | None = None
    work_mode: str | None = None
    currency: str = "INR"
    date_range: str = "last 30 days"

class SearchPlan(BaseModel):
    original_title: str
    related_titles: list[str] = Field(default_factory=list)
    location: str
    country: str = "in"
    seniority: str | None = None
    work_mode: str | None = None
    date_range: str
    target_results: int
    queries: list[str]
    broadening_strategy: list[str] = Field(default_factory=list)

class JobPosting(BaseModel):
    model_config = ConfigDict(extra="ignore")
    job_id: str | None = None
    title: str
    company: str = "Unknown"
    location: str = "Unknown"
    description: str = ""
    salary_min: float | None = None
    salary_max: float | None = None
    salary_period: str = "annual"
    currency: str = "INR"
    url: str | None = None
    posted_date: str | None = None
    category: str | None = None

class MarketInsight(BaseModel):
    finding: str
    confidence: Confidence
    supporting_postings: int = Field(ge=0)
    evidence: list[str] = Field(default_factory=list)

class CompensationReport(BaseModel):
    currency: str
    minimum: float | None = None
    maximum: float | None = None
    median: float | None = None
    percentile_25: float | None = None
    percentile_75: float | None = None
    middle_50_range: str | None = None
    salary_disclosure_pct: float = 0
    sample_size: int = 0
    limitations: list[str] = Field(default_factory=list)

class SkillsReport(BaseModel):
    total_postings: int = 0
    frequencies: dict[str, int] = Field(default_factory=dict)
    percentages: dict[str, float] = Field(default_factory=dict)
    categories: dict[str, list[str]] = Field(default_factory=dict)
    common_combinations: list[str] = Field(default_factory=list)

class DemandReport(BaseModel):
    total_unique_relevant: int = 0
    recent_postings: int = 0
    employer_distribution: dict[str, int] = Field(default_factory=dict)
    top_companies: list[str] = Field(default_factory=list)
    title_distribution: dict[str, int] = Field(default_factory=dict)
    recency: dict[str, int] = Field(default_factory=dict)
    demand_level: str = "Insufficient evidence"

class Recommendation(BaseModel):
    suggested_job_title: str
    recommended_salary_band: str | None = None
    skills_to_highlight: list[str] = Field(default_factory=list)
    hiring_recommendations: list[str] = Field(default_factory=list)

class HiringOutlookReport(BaseModel):
    category: HiringOutlook
    explanation: str
    confidence: Confidence = Confidence.LOW

class RunNotes(BaseModel):
    original_request: dict[str, Any] = Field(default_factory=dict)
    clarification_questions: list[str] = Field(default_factory=list)
    user_answers: dict[str, str] = Field(default_factory=dict)
    search_parameters: dict[str, Any] = Field(default_factory=dict)
    retrieved_count: int = 0
    unique_count: int = 0
    retry_count: int = 0
    assumptions: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)

class TalentMarketBrief(BaseModel):
    summary: str
    insights: list[MarketInsight] = Field(default_factory=list)
    recommendations: Recommendation
    hiring_outlook: HiringOutlookReport
    demand: DemandReport
    compensation: CompensationReport
    skills: SkillsReport
    run_notes: RunNotes

