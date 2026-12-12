import pytest
from fastapi.testclient import TestClient

from platform_governance.config import Settings
from platform_governance.main import create_app


@pytest.fixture
def make_client():
    def _make(key: str = "test-key", **overrides) -> TestClient:
        base = {"api_keys": frozenset({key}), "max_blob_bytes": 1000, "max_request_bytes": 5000,
                "rate_limit_per_minute": 0}
        return TestClient(create_app(Settings(**{**base, **overrides})))
    return _make