from agent.nodes import assess_clarity

def test_vague_role_requires_clarification():
    assert assess_clarity({"role":"Engineer","location":"Texas"})["clarification_required"]
    assert not assess_clarity({"role":"Data Analyst","location":"Bangalore","seniority":"Mid-level"})["clarification_required"]

