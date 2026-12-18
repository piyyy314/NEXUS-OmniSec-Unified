"""Consistency gate: stale marketing figures must not return to docs/Modelfile.

Synced 2026-12-18 from Shadow313-Nexus cleaned state (one project, several
names). Honest figures are computed from COVERAGE_MAP: 40/50 detected or
blocked (80%), 49/50 detected or monitored (98%).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BANNED = [
    "51.4", "136/265", "2084", "278+", "29 active detectors",
    "29 detectors", "100+ techniques", "$299", "LIVE DATA",
    "post-quantum secured", "zero data exfiltration",
]


def _targets():
    yield from sorted((ROOT / "docs").glob("*.html"))
    yield from sorted((ROOT / "docs").glob("*.md"))
    yield ROOT / "core" / "ollama" / "Modelfile"
    yield ROOT / "README.md"
    yield ROOT / "core" / "shadow313" / "api" / "server.py"


def test_no_stale_claims():
    offenders = []
    for path in _targets():
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for needle in BANNED:
            if needle in text:
                offenders.append(f"{path.relative_to(ROOT)}: {needle}")
    assert not offenders, "stale claims found: " + "; ".join(offenders)


def test_coverage_endpoint_is_computed():
    server = (ROOT / "core" / "shadow313" / "api" / "server.py").read_text(
        encoding="utf-8", errors="ignore")
    assert "coverage_summary()" in server
