"""Streamlit dashboard for the checkpointed Talent Market Scout graph."""
import json, uuid
import pandas as pd
import streamlit as st
from langgraph.types import Command
from agent.graph import app as graph
from config import COUNTRY_LABELS, infer_country_code, settings

st.set_page_config(page_title="Talent Market Scout",page_icon="🔎",layout="wide")
st.markdown("<style>.main{background:#f7f9fc}.block-container{max-width:1200px;padding-top:2rem}h1{color:#123a67}</style>",unsafe_allow_html=True)
st.title("🔎 Talent Market Scout")
st.caption("AI-powered hiring intelligence grounded in live Adzuna job advertisements.")
if "thread_id" not in st.session_state: st.session_state.thread_id=str(uuid.uuid4())
if "run_result" not in st.session_state: st.session_state.run_result=None
with st.form("request"):
    c1,c2=st.columns(2)
    with c1: role=st.text_input("Job role",placeholder="Data Analyst"); location=st.text_input("Location",placeholder="Bangalore")
    with c2: seniority=st.selectbox("Seniority",["Unspecified","Entry-level","Mid-level","Senior","Lead"]); work=st.selectbox("Work mode",["Unspecified","On-site","Hybrid","Remote"])
    country_codes=list(COUNTRY_LABELS)
    inferred_country=infer_country_code(location,settings.adzuna_country)
    country=st.selectbox("Adzuna market",country_codes,index=country_codes.index(inferred_country) if inferred_country in country_codes else 0,format_func=lambda code:f"{COUNTRY_LABELS[code]} ({code})")
    currency_options=["INR","USD","GBP","EUR","CAD","AUD","NZD","SGD","ZAR","BRL","MXN","PLN","CHF"]
    default_currency={"in":"INR","us":"USD","gb":"GBP","ca":"CAD","au":"AUD","nz":"NZD","sg":"SGD","za":"ZAR","br":"BRL","mx":"MXN","pl":"PLN","ch":"CHF","de":"EUR","fr":"EUR","it":"EUR","es":"EUR","nl":"EUR","at":"EUR","be":"EUR"}.get(country,"INR")
    currency=st.selectbox("Currency",currency_options,index=currency_options.index(default_currency))
    submitted=st.form_submit_button("Search hiring market",type="primary")
if submitted:
    st.session_state.thread_id=str(uuid.uuid4()); cfg={"configurable":{"thread_id":st.session_state.thread_id}}
    with st.spinner("Running the market scout graph…"):
        st.session_state.run_result=graph.invoke({"original_request":{"role":role,"location":location,"country":country,"seniority":None if seniority=="Unspecified" else seniority,"work_mode":None if work=="Unspecified" else work,"currency":currency},"clarification_answers":{},"clarification_attempts":0,"retry_count":0,"raw_jobs":[],"assumptions":[],"limitations":[],"errors":[]},config=cfg)
result=st.session_state.run_result
if result:
    cfg={"configurable":{"thread_id":st.session_state.thread_id}}
    if "__interrupt__" in result:
        questions=result["__interrupt__"][0].value.get("questions",[])
        st.info("A few details will improve the search.")
        with st.form("clarification"):
            answers={}
            for i,q in enumerate(questions):
                key="seniority" if "seniority" in q.lower() else "location" if "city" in q.lower() or "region" in q.lower() else "role"
                answers[key]=st.text_input(q,key=f"clarify_{i}")
            col=st.columns([1,3])[0]
            resume=st.form_submit_button("Resume search",type="primary")
        if resume:
            # Same thread ID resumes the checkpointed graph at interrupt(), not at START.
            merged={k:v for k,v in answers.items() if v.strip()}
            with st.spinner("Resuming the interrupted graph…"): st.session_state.run_result=graph.invoke(Command(resume=merged),config=cfg)
            st.rerun()
    elif result.get("market_brief"):
        brief=result["market_brief"]; demand=brief["demand"]; comp=brief["compensation"]; outlook=brief["hiring_outlook"]
        st.success("Market brief ready")
        a,b,c,d=st.columns(4); a.metric("Relevant postings",demand["total_unique_relevant"]); b.metric("Retrieved",len(result.get("raw_jobs",[]))); c.metric("Salary disclosed",f"{comp['salary_disclosure_pct']}%"); d.metric("Retries",result.get("retry_count",0))
        st.subheader("Hiring outlook"); st.info(f"**{outlook['category']}** — {outlook['explanation']}")
        left,right=st.columns(2)
        with left:
            st.subheader("Demand analytics")
            if demand.get("top_companies"): st.bar_chart(pd.Series(demand["employer_distribution"]).sort_values(ascending=False).head(10))
            st.write("Posting recency",demand.get("recency",{}))
        with right:
            st.subheader("Compensation")
            st.write({k:comp.get(k) for k in ["minimum","percentile_25","median","percentile_75","maximum","middle_50_range","sample_size"]})
            st.caption("Only disclosed values in the requested currency; period conversions are annualized.")
        st.subheader("Requested skills")
        if brief["skills"]["frequencies"]: st.bar_chart(pd.Series(brief["skills"]["frequencies"]).head(15))
        st.subheader("Insights")
        for insight in brief["insights"]:
            st.markdown(f"**{insight['finding']}** · {insight['confidence']} · {insight['supporting_postings']} postings")
        st.subheader("Recommendations"); st.json(brief["recommendations"])
        st.download_button("Download JSON",result["json_output"],"talent_market_brief.json","application/json"); st.download_button("Download Markdown",result["markdown_output"],"talent_market_brief.md","text/markdown")
        with st.expander("Graph run state and errors"): st.json({"status":result.get("search_status"),"errors":result.get("errors",[]),"run_notes":brief["run_notes"]})
    elif result.get("errors"): st.error("; ".join(result["errors"]))

