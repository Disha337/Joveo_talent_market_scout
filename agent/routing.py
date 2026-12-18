"""Conditional routing functions for the StateGraph."""
def after_clarity(state: dict) -> str:
    if state.get("clarification_required") and state.get("clarification_attempts", 0) < 2: return "clarify_request"
    if state.get("clarification_required"): return "clarification_blocked"
    return "plan_search"

def after_evaluation(state: dict) -> str:
    if len(state.get("relevant_jobs", [])) >= state.get("minimum_results", 20): return "analyze_demand"
    if state.get("retry_count",0) < min(2,state.get("max_retries",2)): return "broaden_search"
    return "analyze_demand"

