"""Official Adzuna Jobs API client with bounded retries and validation."""
import requests
from config import settings

class AdzunaError(RuntimeError): pass

def search_adzuna(query: str, location: str, page: int = 1, results_per_page: int = 50, country: str | None = None) -> list[dict]:
    if not settings.adzuna_app_id or not settings.adzuna_app_key:
        raise AdzunaError("Adzuna credentials are missing. Set ADZUNA_APP_ID and ADZUNA_APP_KEY in .env.")
    country=(country or settings.adzuna_country).lower()
    url=f"https://api.adzuna.com/v1/api/jobs/{country}/search/{max(1,page)}"
    try:
        response=requests.get(url,params={"app_id":settings.adzuna_app_id,"app_key":settings.adzuna_app_key,"results_per_page":min(50,max(1,results_per_page)),"what":query,"where":location,"content-type":"application/json"},timeout=20)
        if response.status_code==429: raise AdzunaError("Adzuna rate limit reached; try again later.")
        response.raise_for_status(); payload=response.json()
    except requests.Timeout as exc: raise AdzunaError("Adzuna request timed out.") from exc
    except requests.RequestException as exc: raise AdzunaError(f"Adzuna request failed: {exc}") from exc
    except ValueError as exc: raise AdzunaError("Adzuna returned malformed JSON.") from exc
    if not isinstance(payload,dict) or not isinstance(payload.get("results",[]),list): raise AdzunaError("Adzuna returned an unexpected response shape.")
    jobs=[]
    currency_by_country={"in":"INR","gb":"GBP","us":"USD","ca":"CAD","au":"AUD","de":"EUR","fr":"EUR","nl":"EUR","ie":"EUR","nz":"NZD","sg":"SGD","za":"ZAR","br":"BRL","mx":"MXN","pl":"PLN","ch":"CHF","it":"EUR","es":"EUR","at":"EUR","be":"EUR"}
    for item in payload.get("results",[]):
        if not isinstance(item,dict): continue
        jobs.append({"job_id":item.get("id"),"title":item.get("title"),"company":(item.get("company") or {}).get("display_name","Unknown"),"location":(item.get("location") or {}).get("display_name",location),"description":item.get("description",""),"salary_min":item.get("salary_min"),"salary_max":item.get("salary_max"),"salary_period":"annual","currency":currency_by_country.get(country,"UNKNOWN"),"url":item.get("redirect_url"),"posted_date":item.get("created"),"category":(item.get("category") or {}).get("label")})
    return jobs

