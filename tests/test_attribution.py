import sys; sys.path.insert(0, "src")
from attribution import build_events, phone_hashes, sha256, read_sales

def test_demo_data():
    events, omitted = build_events(read_sales("data/sample_sales.csv"))
    assert len(events) == 4 and omitted == 2   # una sin contacto, una reembolsada por completo

def test_refund_is_subtracted():
    events, _ = build_events(read_sales("data/sample_sales.csv"))
    assert any(e["custom_data"]["value"] == 17100 for e in events)

def test_no_plain_pii():
    events, _ = build_events(read_sales("data/sample_sales.csv"))
    assert "example.com" not in str(events)

def test_argentine_phone_variants():
    assert len(phone_hashes("+5493510000001")) == 2
    assert phone_hashes("") == []
