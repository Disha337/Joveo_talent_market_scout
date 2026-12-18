from analysis.deduplication import deduplicate_jobs

def test_dedup_by_url_and_normalized_fallback():
    jobs=[{"title":"Data Analyst","company":"Acme","location":"Bengaluru","url":"https://x.test/a?tracking=1"},{"title":"Other","company":"Other","url":"https://x.test/a"},{"title":"Dev","company":"Z","location":"Pune"},{"title":"Dev","company":"Z","location":"Pune"}]
    unique,n=deduplicate_jobs(jobs); assert len(unique)==2 and n==2

def test_numeric_adzuna_job_id_is_normalized_to_string():
    unique,duplicates=deduplicate_jobs([{"job_id":1712428599,"title":"Analyst","company":"Acme","location":"Pune"}])
    assert duplicates==0
    assert unique[0]["job_id"]=="1712428599"

