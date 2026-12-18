"""LangChain tool wrapper for Adzuna search."""
from langchain_core.tools import tool
from tools.adzuna import search_adzuna

@tool
def search_jobs(query: str, location: str, page: int = 1, country: str = "in") -> list[dict]:
    """Search real job postings on Adzuna for a role query and location."""
    return search_adzuna(query, location, page, country=country)

