"""LangGraph node implementations. Numeric analysis stays deterministic."""
from datetime import datetime, timedelta
from langgraph.types import interrupt
from agent.schemas import HiringRequest, SearchPlan, TalentMarketBrief, MarketInsight, Confidence, Recommendation, HiringOutlookReport, HiringOutlook, RunNotes
from analysis.deduplication import deduplicate_jobs
from analysis.demand import analyze_demand
from analysis.compensation import analyze_compensation
from analysis.skills import analyze_skills
from output.formatter import to_markdown
from tools.adzuna import search_adzuna, AdzunaError
from config import settings

def intake_request(state):
    req=state.get("original_request",{})
    return {"role":req.get("role",state.get("role","")),"location":req.get("location",state.get("location","")),"seniority":req.get("seniority"),"work_mode":req.get("work_mode"),"currency":req.get("currency","INR"),"country":req.get("country",state.get("country",settings.adzuna_country)),"date_range":req.get("date_range","last 30 days"),"clarification_answers":state.get("clarification_answers",{}),"clarification_attempts":state.get("clarification_attempts",0),"assumptions":state.get("assumptions",[]),"limitations":state.get("limitations",[]),"errors":state.get("errors",[])}

def assess_clarity(state):
    role=(state.get("role") or "").strip(); loc=(state.get("location") or "").strip()
    vague={"engineer","developer","analyst","manager","designer","specialist","professional"}
    missing=[]
    if not role or role.lower() in vague: missing.append("Which specific job discipline or role should we research?")
    if not loc or loc.lower() in {"texas", "california", "new york", "ontario", "india", "united states", "usa"}: missing.append("Which city or region should we target?")
    if not state.get("seniority"): missing.append("What seniority level are you hiring for?")
    return {"clarification_required":bool(missing),"clarification_questions":missing[:3]}

def clarify_request(state):
    # interrupt() checkpoints the graph at this node. On resume, LangGraph replays
    # this node and returns the supplied Command(resume=answers) value here.
    answers=interrupt({"questions":state.get("clarification_questions",[]),"round":state.get("clarification_attempts",0)+1})
    if not isinstance(answers,dict): answers={"response":str(answers)}
    updated={"role":answers.get("role",state.get("role")),"location":answers.get("location",state.get("location")),"seniority":answers.get("seniority",state.get("seniority")),"work_mode":answers.get("work_mode",state.get("work_mode")),"clarification_answers":{**state.get("clarification_answers",{}),**{k:str(v) for k,v in answers.items()}},"clarification_attempts":state.get("clarification_attempts",0)+1}
    return updated

def plan_search(state):
    # Bind the real Adzuna tool to Gemini when configured; structured search terms
    # are validated before requests. Deterministic fallback keeps setup/test usable.
    related=[state["role"]]
    queries=[state["role"]]
    if settings.gemini_api_key:
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            from agent.schemas import SearchPlan as PlanSchema
            search_tool=__import__("tools.job_search",fromlist=["search_jobs"]).search_jobs
            model=ChatGoogleGenerativeAI(model=settings.gemini_model,google_api_key=settings.gemini_api_key,temperature=0).bind_tools([search_tool])
            structured=ChatGoogleGenerativeAI(model=settings.gemini_model,google_api_key=settings.gemini_api_key,temperature=0).with_structured_output(PlanSchema)
            prompt=f"Plan Adzuna job searches for role={state['role']}, location={state['location']}, seniority={state.get('seniority')}, work mode={state.get('work_mode')}. Return up to 5 related titles and queries."
            plan=structured.invoke(prompt)
            if isinstance(plan,dict): plan=PlanSchema.model_validate(plan)
            related=plan.related_titles or related; queries=plan.queries or related
            # Ask Gemini to select concrete Adzuna tool arguments. We execute searches
            # in fetch_jobs so each batch stays in checkpointed graph state.
            tool_choice=model.invoke("Choose up to five focused Adzuna search_jobs calls for this request: "+prompt)
            tool_queries=[call.get("args",{}).get("query","") for call in getattr(tool_choice,"tool_calls",[]) if call.get("name")==search_tool.name]
            if tool_queries: queries=tool_queries
        except Exception as exc:
            state.setdefault("errors",[]).append(f"Gemini planning unavailable; deterministic plan used: {exc}")
    queries=[q.strip()[:100] for q in queries if isinstance(q,str) and q.strip()][:5] or [state["role"]]
    plan=SearchPlan(original_title=state["role"],related_titles=related,location=state["location"],country=state.get("country",settings.adzuna_country),seniority=state.get("seniority"),work_mode=state.get("work_mode"),date_range=state.get("date_range","last 30 days"),target_results=settings.target_results,queries=queries,broadening_strategy=["Try related job titles", "Remove seniority wording", "Search the wider metro/region"]).model_dump()
    return {"search_plan":plan,"search_queries":queries,"max_retries":min(2,settings.max_retries),"minimum_results":settings.minimum_results,"retry_count":state.get("retry_count",0),"raw_jobs":state.get("raw_jobs",[]),"search_status":"planned"}

def fetch_jobs(state):
    raw=list(state.get("raw_jobs",[])); errors=list(state.get("errors",[]))
    pages=max(1,min(3,(settings.target_results+49)//50))
    try:
        for query in state.get("search_queries",[state["role"]]):
            for page in range(1,pages+1):
                raw.extend(search_adzuna(query,state["location"],page,50,state.get("country")))
                if len(raw)>=settings.target_results: break
            if len(raw)>=settings.target_results: break
        status="retrieved"
    except AdzunaError as exc:
        errors.append(str(exc)); status="credentials_missing" if "credentials are missing" in str(exc) else "api_error"
    except Exception as exc:
        errors.append(f"Unexpected search error: {exc}"); status="api_error"
    return {"raw_jobs":raw,"errors":errors,"search_status":status}

def deduplicate_node(state):
    unique,dupes=deduplicate_jobs(state.get("raw_jobs",[]))
    return {"normalized_jobs":unique,"unique_jobs":unique,"duplicate_count":dupes}

def evaluate_postings(state):
    role_tokens=set(state.get("role","").lower().split())
    jobs=state.get("unique_jobs",[])
    relevant=[j for j in jobs if not role_tokens or any(t in (j.get("title","")+" "+j.get("description","")).lower() for t in role_tokens)]
    # If a query's API results have weak title overlap, do not overclaim relevance.
    return {"relevant_jobs":relevant,"search_status":state.get("search_status","evaluated")}

def broaden_search(state):
    retry=state.get("retry_count",0)+1
    queries=state.get("search_queries",[]) or [state["role"]]
    broad=queries + [f"{state['role']} jobs", f"{state['role']} {state['location']}"]
    return {"retry_count":retry,"search_queries":list(dict.fromkeys(broad))[:5],"raw_jobs":state.get("raw_jobs",[])}

def analyze_demand_node(state): return {"demand_analysis":analyze_demand(state.get("relevant_jobs",[]))}
def analyze_compensation_node(state): return {"compensation_analysis":analyze_compensation(state.get("relevant_jobs",[]),state.get("currency","INR"))}
def analyze_skills_node(state):
    jobs=state.get("relevant_jobs",[]); batch_size=settings.batch_size
    return {"skills_analysis":analyze_skills(jobs),"analysis_batches":[jobs[i:i+batch_size] for i in range(0,len(jobs),batch_size)]}

def generate_market_brief(state):
    jobs=state.get("relevant_jobs",[]); n=len(jobs); demand=state.get("demand_analysis",{}); comp=state.get("compensation_analysis",{}); skills=state.get("skills_analysis",{})
    confidence=Confidence.HIGH if n>=30 else Confidence.MEDIUM if n>=10 else Confidence.LOW
    top=list(skills.get("frequencies",{}).keys())[:5]
    insights=[MarketInsight(finding=f"Observed {n} unique relevant job postings for {state.get('role')} in {state.get('location')}.",confidence=confidence,supporting_postings=n,evidence=["Count is computed from deduplicated Adzuna search results."]),MarketInsight(finding=f"Demand indicator: {demand.get('demand_level','Insufficient evidence')}.",confidence=confidence,supporting_postings=n,evidence=["Posting volume measures employer advertisement activity, not candidate supply."])]
    if comp.get("median") is not None: insights.append(MarketInsight(finding=f"Annualized disclosed salary median is {comp['median']:,.0f} {state.get('currency')}.",confidence=Confidence.MEDIUM if comp.get("sample_size",0)>=10 else Confidence.LOW,supporting_postings=comp.get("sample_size",0),evidence=["Computed from disclosed salary bounds only; non-matching currencies excluded."]))
    band=comp.get("middle_50_range")
    outlook=HiringOutlook.HARD_TO_FILL if n>=50 else HiringOutlook.COMPETITIVE if n>=20 or n<5 else HiringOutlook.FAVOURABLE
    run=RunNotes(original_request=state.get("original_request",{}),clarification_questions=state.get("clarification_questions",[]),user_answers=state.get("clarification_answers",{}),search_parameters=state.get("search_plan",{}),retrieved_count=len(state.get("raw_jobs",[])),unique_count=len(jobs),retry_count=state.get("retry_count",0),assumptions=state.get("assumptions",[]),limitations=state.get("limitations",[])+(["Insufficient relevant postings after bounded retries."] if n<state.get("minimum_results",20) else [])+["Posting volume is a proxy for employer demand, not a direct measurement of available talent."])
    brief=TalentMarketBrief(summary=f"Observed {n} unique relevant postings for {state.get('role')} in {state.get('location')}. This directional view is based on retrieved advertisements and disclosed compensation only.",insights=insights,recommendations=Recommendation(suggested_job_title=state.get("role",""),recommended_salary_band=band,skills_to_highlight=top,hiring_recommendations=["Review the cited postings and calibrate role scope before launch.","Treat posting volume as employer demand, not candidate availability."]),hiring_outlook=HiringOutlookReport(category=outlook,explanation="Directional classification based on observed posting count; candidate supply is not measured.",confidence=confidence),demand=demand,compensation=comp,skills=skills,run_notes=run.model_dump()).model_dump(mode="json")
    return {"market_brief":brief}

def finalize_output(state):
    import json
    brief=state.get("market_brief",{})
    return {"json_output":json.dumps(brief,indent=2,ensure_ascii=False),"markdown_output":to_markdown(brief),"run_notes":brief.get("run_notes",{})}

