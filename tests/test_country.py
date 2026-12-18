from config import infer_country_code

def test_location_country_inference_and_fallback():
    assert infer_country_code("Austin, Texas", "in") == "us"
    assert infer_country_code("Bangalore", "in") == "in"
    assert infer_country_code("Pune", "gb") == "in"
    assert infer_country_code("Unknown Metro", "ca") == "ca"
