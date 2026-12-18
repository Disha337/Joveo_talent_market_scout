"""Demand indicators computed only from retrieved unique postings."""
from collections import Counter
from datetime import date, datetime, timedelta
from agent.schemas import DemandReport

def analyze_demand(jobs: list[dict]) -> dict:
    companies=Counter(j.get("company", "Unknown") for j in jobs)
    titles=Counter(j.get("title", "Unknown") for j in jobs)
    recent=0; recency=Counter()
    for j in jobs:
        try:
            d=date.fromisoformat((j.get("posted_date") or "")[:10]); age=(date.today()-d).days
            bucket="0-7 days" if age<=7 else "8-30 days" if age<=30 else "31+ days"
            recency[bucket]+=1
            if age<=30: recent+=1
        except (ValueError, TypeError): recency["unknown"]+=1
    n=len(jobs)
    level="Insufficient evidence" if n<5 else "High observed posting volume" if n>=50 else "Moderate observed posting volume" if n>=15 else "Low observed posting volume"
    return DemandReport(total_unique_relevant=n,recent_postings=recent,employer_distribution=dict(companies),top_companies=[x for x,_ in companies.most_common(10)],title_distribution=dict(titles),recency=dict(recency),demand_level=level).model_dump()

