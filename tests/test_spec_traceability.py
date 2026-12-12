"""Gate: every REQ has >=1 scenario and >=1 implementing tag, and no scenario tag is orphaned."""
from pathlib import Path

from platform_governance.core.traceability import REQ_ID, trace

ROOT = Path(__file__).resolve().parent.parent


def _read(base: str, glob: str) -> dict[str, str]:
    return {str(p.relative_to(ROOT)): p.read_text(encoding="utf-8") for p in (ROOT / base).rglob(glob)}


def test_every_requirement_has_scenario_and_implementation():
    spec = (ROOT / "specs" / "spec.md").read_text(encoding="utf-8")
    features = _read("specs/features", "*.feature")
    r = trace(spec, features, _read("src", "*.py"))
    assert len(r["requirements"]) == 9
    assert r["untested"] == [] and r["unimplemented"] == []
    orphans = {i for text in features.values() for i in REQ_ID.findall(text)} - set(r["requirements"])
    assert not orphans, f"scenario tags without a spec requirement: {orphans}"


def test_no_blanket_requirement_claims():
    """Each `Implements:` tag line (file- or function-level) may claim at most three requirements."""
    for path, text in _read("src", "*.py").items():
        for line in (ln for ln in text.splitlines() if "Implements:" in ln):
            claimed = REQ_ID.findall(line)
            assert len(claimed) <= 3, f"{path}: blanket claim {claimed}"