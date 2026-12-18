from agent.graph import build_graph
from agent.routing import after_evaluation
from agent import nodes
from langgraph.types import Command

def _offline_search(query, location, page=1, results_per_page=50, country=None):
    return []

def test_clear_run_without_credentials_completes(monkeypatch):
    monkeypatch.setattr(nodes,"search_adzuna",_offline_search)
    g=build_graph(); cfg={"configurable":{"thread_id":"test-clear"}}
    r=g.invoke({"original_request":{"role":"Data Analyst","location":"Bangalore","seniority":"Mid-level"},"retry_count":0,"raw_jobs":[]},config=cfg)
    assert r["market_brief"]["demand"]["total_unique_relevant"]==0
    assert "JSON" not in r["json_output"]

def test_ambiguous_interrupt_and_resume(monkeypatch):
    monkeypatch.setattr(nodes,"search_adzuna",_offline_search)
    g=build_graph(); cfg={"configurable":{"thread_id":"test-hitl"}}
    r=g.invoke({"original_request":{"role":"Engineer","location":"Texas"},"raw_jobs":[]},config=cfg)
    assert "__interrupt__" in r
    r=g.invoke(Command(resume={"role":"Software Engineer","location":"Austin, Texas","seniority":"Mid-level"}),config=cfg)
    assert r["market_brief"]["run_notes"]["user_answers"]["role"]=="Software Engineer"

def test_retry_limit_routing():
    assert after_evaluation({"relevant_jobs":[],"retry_count":2,"max_retries":2,"minimum_results":20})=="analyze_demand"

