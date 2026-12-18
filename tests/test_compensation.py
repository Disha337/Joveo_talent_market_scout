from analysis.compensation import analyze_compensation, annualize

def test_period_conversion_and_missing():
    assert annualize(100,"monthly")==1200
    report=analyze_compensation([{"salary_min":None,"salary_max":None}],"INR")
    assert report["median"] is None

def test_only_same_currency_counts():
    r=analyze_compensation([{"salary_min":10,"salary_max":20,"currency":"INR","salary_period":"annual"},{"salary_min":10,"currency":"USD"}],"INR")
    assert r["sample_size"]==2

