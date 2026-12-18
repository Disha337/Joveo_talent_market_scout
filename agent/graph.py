"""Genuine checkpointed LangGraph workflow with HITL and retry routing."""
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from agent.state import ScoutState
from agent import nodes
from agent.routing import after_clarity, after_evaluation

def build_graph(checkpointer=None):
    graph=StateGraph(ScoutState)
    for name,fn in [("intake_request",nodes.intake_request),("assess_clarity",nodes.assess_clarity),("clarify_request",nodes.clarify_request),("plan_search",nodes.plan_search),("fetch_jobs",nodes.fetch_jobs),("deduplicate_jobs",nodes.deduplicate_node),("evaluate_postings",nodes.evaluate_postings),("broaden_search",nodes.broaden_search),("analyze_demand",nodes.analyze_demand_node),("analyze_compensation",nodes.analyze_compensation_node),("analyze_skills",nodes.analyze_skills_node),("generate_market_brief",nodes.generate_market_brief),("finalize_output",nodes.finalize_output)]: graph.add_node(name,fn)
    graph.add_node("clarification_blocked",lambda s:{"search_status":"clarification_needed","errors":s.get("errors",[])+["Request remains ambiguous after two clarification rounds; refine the request and start a new run."]})
    graph.add_edge(START,"intake_request"); graph.add_edge("intake_request","assess_clarity")
    graph.add_conditional_edges("assess_clarity",after_clarity,{"clarify_request":"clarify_request","plan_search":"plan_search","clarification_blocked":"clarification_blocked"})
    graph.add_edge("clarify_request","assess_clarity"); graph.add_edge("clarification_blocked",END)
    graph.add_edge("plan_search","fetch_jobs"); graph.add_edge("fetch_jobs","deduplicate_jobs"); graph.add_edge("deduplicate_jobs","evaluate_postings")
    graph.add_conditional_edges("evaluate_postings",after_evaluation,{"broaden_search":"broaden_search","analyze_demand":"analyze_demand"})
    graph.add_edge("broaden_search","fetch_jobs"); graph.add_edge("analyze_demand","analyze_compensation"); graph.add_edge("analyze_compensation","analyze_skills"); graph.add_edge("analyze_skills","generate_market_brief"); graph.add_edge("generate_market_brief","finalize_output"); graph.add_edge("finalize_output",END)
    return graph.compile(checkpointer=checkpointer or MemorySaver())

app=build_graph()

