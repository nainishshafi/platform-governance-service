"""API-first: generated OpenAPI must match specs/contract.json exactly."""
import json
from pathlib import Path


def test_openapi_matches_contract(make_client):
    expected = json.loads((Path(__file__).resolve().parent.parent / "specs" / "contract.json").read_text())
    paths = make_client().app.openapi()["paths"]
    actual = {p: sorted(m for m in ops) for p, ops in paths.items()}
    assert actual == {p: sorted(m) for p, m in expected.items()}