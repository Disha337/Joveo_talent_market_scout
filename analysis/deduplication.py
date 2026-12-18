"""Normalization and stable deduplication of job postings."""
import hashlib, re
from urllib.parse import urlsplit, urlunsplit
from agent.schemas import JobPosting

def clean_text(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()

def normalize_job(raw: dict) -> dict:
    data = dict(raw)
    data.setdefault("title", "Untitled role")
    data.setdefault("company", "Unknown")
    data.setdefault("location", "Unknown")
    data["title"] = clean_text(data["title"])
    data["company"] = clean_text(data["company"])
    data["location"] = clean_text(data["location"])
    data["description"] = clean_text(data.get("description"))
    if data.get("job_id") is not None:
        data["job_id"] = str(data["job_id"])
    data["url"] = clean_text(data.get("url")) or None
    data["posted_date"] = clean_text(data.get("posted_date")) or None
    data["salary_period"] = clean_text(data.get("salary_period") or "annual").lower()
    data["currency"] = clean_text(data.get("currency") or "INR").upper()
    return JobPosting.model_validate(data).model_dump()

def _key(job: dict) -> str:
    url = job.get("url")
    if url:
        parsed = urlsplit(url.strip())
        normalized = urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), parsed.path.rstrip("/"), "", ""))
        return "url:" + normalized
    if job.get("job_id"):
        return "id:" + str(job["job_id"])
    basis = "|".join(clean_text(job.get(k, "")).lower() for k in ("title", "company", "location"))
    return "hash:" + hashlib.sha256(basis.encode()).hexdigest()

def deduplicate_jobs(jobs: list[dict]) -> tuple[list[dict], int]:
    seen, unique = set(), []
    for raw in jobs:
        job = normalize_job(raw)
        key = _key(job)
        if key not in seen:
            seen.add(key); unique.append(job)
    return unique, len(jobs) - len(unique)

