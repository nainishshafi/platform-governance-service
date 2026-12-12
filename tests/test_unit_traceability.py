from platform_governance.core import traceability


def test_trace_math():
    r = traceability.trace("REQ-001 REQ-002", {"t": "REQ-001"}, {"s": "REQ-001 REQ-002"})
    assert r["coverage_pct"] == 50.0