"""Deterministic salary normalization and descriptive statistics."""
from statistics import median
from agent.schemas import CompensationReport

PERIODS_PER_YEAR = {"annual": 1, "yearly": 1, "monthly": 12, "daily": 260, "hourly": 2080}

def annualize(value: float, period: str) -> float | None:
    multiplier = PERIODS_PER_YEAR.get((period or "annual").lower())
    return float(value) * multiplier if multiplier else None

def analyze_compensation(jobs: list[dict], currency: str) -> dict:
    amounts = []
    disclosed = 0
    for job in jobs:
        lo, hi = job.get("salary_min"), job.get("salary_max")
        if lo is None and hi is None: continue
        disclosed += 1
        period = job.get("salary_period", "annual")
        for value in (lo, hi):
            if value is not None:
                annual = annualize(float(value), period)
                if annual is not None and job.get("currency", currency).upper() == currency.upper(): amounts.append(annual)
    amounts.sort()
    if not amounts:
        return CompensationReport(currency=currency, salary_disclosure_pct=round(100*disclosed/len(jobs), 1) if jobs else 0,
            limitations=["No comparable disclosed salary values in the requested currency; missing values were excluded."]).model_dump()
    p25, p75 = amounts[int((len(amounts)-1)*.25)], amounts[int((len(amounts)-1)*.75)]
    return CompensationReport(currency=currency, minimum=min(amounts), maximum=max(amounts), median=median(amounts),
        percentile_25=p25, percentile_75=p75, middle_50_range=f"{p25:,.0f}–{p75:,.0f} {currency}",
        salary_disclosure_pct=round(100*disclosed/len(jobs), 1) if jobs else 0, sample_size=len(amounts),
        limitations=["Hourly, daily, and monthly rates use 2,080 hours, 260 workdays, and 12 months per year.", "Non-matching currencies are excluded; no exchange-rate conversion is applied."]).model_dump()

