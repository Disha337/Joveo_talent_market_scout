"""Transparent skill extraction and per-posting frequency counts."""
import re
from collections import Counter

ALIASES = {"postgres": "PostgreSQL", "postgresql": "PostgreSQL", "js": "JavaScript", "javascript": "JavaScript", "ml": "Machine Learning", "machine learning": "Machine Learning", "amazon web services": "AWS", "aws": "AWS", "gcp": "Google Cloud", "google cloud": "Google Cloud", "ms excel": "Excel"}
SKILLS = sorted(set(ALIASES.values()) | {"Python","SQL","Java","C++","R","Tableau","Power BI","Looker","Excel","Spark","Hadoop","Airflow","Machine Learning","Deep Learning","AWS","Azure","Google Cloud","Docker","Kubernetes","Git","React","Node.js","Django","Flask","FastAPI","PostgreSQL","MySQL","MongoDB","Snowflake","BigQuery","Communication","Leadership","Stakeholder Management","Problem Solving","Agile"}, key=len, reverse=True)

def extract_skills(text: str) -> set[str]:
    found=set(); low=text.lower()
    for term in SKILLS:
        if re.search(r"(?<!\w)"+re.escape(term.lower())+r"(?!\w)", low): found.add(ALIASES.get(term.lower(), term))
    for alias, canonical in ALIASES.items():
        if re.search(r"(?<!\w)"+re.escape(alias)+r"(?!\w)", low): found.add(canonical)
    return found

def analyze_skills(jobs: list[dict]) -> dict:
    per_job=[extract_skills((j.get("title","")+" "+j.get("description", ""))) for j in jobs]
    counts=Counter(s for skills in per_job for s in skills); total=len(jobs)
    return {"total_postings":total,"frequencies":dict(counts.most_common()),"percentages":{s:round(100*n/total,1) for s,n in counts.items()} if total else {},"categories":{},"common_combinations":[]}

