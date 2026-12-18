from types import SimpleNamespace
import pytest
from tools.adzuna import AdzunaError, search_adzuna
import tools.adzuna as api

def test_search_maps_mocked_adzuna_payload(monkeypatch):
    monkeypatch.setattr(api,"settings",SimpleNamespace(adzuna_app_id="test-id",adzuna_app_key="test-key",adzuna_country="in"))
    response=SimpleNamespace(status_code=200)
    response.raise_for_status=lambda: None
    response.json=lambda: {"results":[{"id":"42","title":"Data Analyst","company":{"display_name":"Example Co"},"location":{"display_name":"Bangalore"},"description":"SQL","salary_min":100,"salary_max":200,"redirect_url":"https://example.test/job","created":"2026-12-01T00:00:00Z","category":{"label":"IT"}}]}
    monkeypatch.setattr(api.requests,"get",lambda *a,**k: response)
    jobs=search_adzuna("Data Analyst","Bangalore")
    assert jobs[0]["job_id"]=="42" and jobs[0]["company"]=="Example Co"

def test_missing_credentials_and_malformed_payload(monkeypatch):
    monkeypatch.setattr(api,"settings",SimpleNamespace(adzuna_app_id="",adzuna_app_key="",adzuna_country="in"))
    with pytest.raises(AdzunaError,match="credentials are missing"): search_adzuna("Analyst","Pune")
    monkeypatch.setattr(api,"settings",SimpleNamespace(adzuna_app_id="x",adzuna_app_key="y",adzuna_country="in"))
    response=SimpleNamespace(status_code=200,raise_for_status=lambda:None,json=lambda:{"results":None})
    monkeypatch.setattr(api.requests,"get",lambda *a,**k:response)
    with pytest.raises(AdzunaError,match="unexpected response shape"): search_adzuna("Analyst","Pune")

def test_api_rate_limit_and_timeout_are_actionable(monkeypatch):
    monkeypatch.setattr(api,"settings",SimpleNamespace(adzuna_app_id="x",adzuna_app_key="y",adzuna_country="in"))
    response=SimpleNamespace(status_code=429)
    monkeypatch.setattr(api.requests,"get",lambda *a,**k:response)
    with pytest.raises(AdzunaError,match="rate limit"): search_adzuna("Analyst","Pune")
    def timeout(*args,**kwargs): raise api.requests.Timeout("slow")
    monkeypatch.setattr(api.requests,"get",timeout)
    with pytest.raises(AdzunaError,match="timed out"): search_adzuna("Analyst","Pune")

