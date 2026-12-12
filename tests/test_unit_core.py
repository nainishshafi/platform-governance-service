import pytest

from platform_governance.core.audit_log import AuditLog
from platform_governance.core.config_audit import audit_environments
from platform_governance.core.rate_limit import RateLimiter
from platform_governance.core.secret_scanner import scan_text


def test_secret_scanner_multiple_secrets_same_line():
    aws_key = "AKIA" + "ABCDEFGHIJKLMNOP"
    line = f"AWS_KEY={aws_key} API_TOKEN=k3Jd9xQ2vLm8Zp0W"
    findings = scan_text("app.env", line)
    rules = [f.rule for f in findings]
    assert rules == ["aws-access-key-id", "generic-credential"]


def test_secret_scanner_placeholder_then_real_secret_same_line():
    line = "password=changeme123; api_key=k3Jd9xQ2vLm8Zp0W"
    findings = scan_text("app.env", line)
    assert len(findings) == 1
    assert findings[0].rule == "generic-credential"


def test_secret_scanner_no_duplicate_on_aws_key_assignment():
    aws_key = "AKIA" + "ABCDEFGHIJKLMNOP"
    line = f"AWS = '{aws_key}'"
    findings = scan_text("a.py", line)
    assert [f.rule for f in findings] == ["aws-access-key-id"]


def test_config_audit_url_and_debug_edge_cases():
    findings = audit_environments({
        "prod": {
            "DEBUG": "  true ",
            "BAD_UPPER": "HTTP://svc.internal",
            "BAD_SPOOF": "http://localhost.evil.com/api",
            "GOOD_LOCAL": "http://127.0.0.1:8080/health",
        }
    })
    by_key = {f.key: f.code for f in findings}
    assert by_key["DEBUG"] == "PROD_DEBUG_ENABLED"
    assert by_key["BAD_UPPER"] == "PROD_INSECURE_URL"
    assert by_key["BAD_SPOOF"] == "PROD_INSECURE_URL"
    assert "GOOD_LOCAL" not in by_key


def test_audit_log_recent_non_positive_and_validation():
    log = AuditLog(max_entries=5)
    log.record("key-1", "test", "summary")
    assert log.recent(0) == []
    assert log.recent(-3) == []
    with pytest.raises(ValueError):
        AuditLog(max_entries=0)


def test_rate_limiter_validation_and_eviction_order():
    with pytest.raises(ValueError):
        RateLimiter(1, window=0)
    with pytest.raises(ValueError):
        RateLimiter(1, max_keys=0)

    now = [0.0]
    limiter = RateLimiter(limit_per_window=1, window=10.0, clock=lambda: now[0], max_keys=2)
    assert limiter.allow("a") is True
    assert limiter.allow("b") is True
    now[0] = 11.0  # both expired; reset "a" so "b" is pruned on next insert
    assert limiter.allow("a") is True
    assert limiter.allow("c") is True
    assert limiter.allow("a") is False  # "a" was not evicted


def test_extra_fields_rejected_and_chunked_body_limited(make_client):
    client = make_client(max_request_bytes=100)
    resp = client.post("/pipeline/render", json={"language": "python", "unexpected": 1}, headers={"X-API-Key": "test-key"})
    assert resp.status_code == 422

    def chunks():
        yield b'{"files": {"a": "'
        yield b"x" * 200
        yield b'"}}'

    resp = client.post("/scan/secrets", content=chunks(), headers={"X-API-Key": "test-key", "Content-Type": "application/json"})
    assert resp.status_code == 413


def test_trace_spec_checks_all_blobs_even_with_spec_key(make_client):
    client = make_client(max_blob_bytes=20, max_request_bytes=5000)
    resp = client.post(
        "/spec/trace",
        json={"spec": "REQ-001", "tests": {}, "code": {"spec": "x" * 25}},
        headers={"X-API-Key": "test-key"},
    )
    assert resp.status_code == 413
