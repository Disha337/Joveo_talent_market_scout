import pytest
from pydantic import ValidationError
from agent.schemas import HiringRequest, MarketInsight, Confidence

def test_schema_validation():
    assert HiringRequest(role="Analyst",location="Pune").currency=="INR"
    with pytest.raises(ValidationError): MarketInsight(finding="x",confidence="certain",supporting_postings=-1)

