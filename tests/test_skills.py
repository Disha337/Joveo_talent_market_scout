from analysis.skills import extract_skills, analyze_skills
from agent.nodes import analyze_skills_node

def test_alias_normalization_and_once_per_job():
    assert "PostgreSQL" in extract_skills("postgres postgres")
    r=analyze_skills([{"description":"Python, Python, postgres"},{"description":"PostgreSQL"}])
    assert r["frequencies"]["PostgreSQL"]==2

def test_large_dataset_batches_supported():
    jobs=[{"description":"SQL"} for _ in range(250)]
    r=analyze_skills(jobs)
    assert r["frequencies"]["SQL"]==250
    state=analyze_skills_node({"relevant_jobs":jobs})
    assert sum(map(len,state["analysis_batches"]))==250

