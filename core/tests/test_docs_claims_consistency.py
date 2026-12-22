"""Consistency gate: stale marketing figures must not return to docs/Modelfile.

Synced 2026-12-18 from Shadow313-Nexus cleaned state (one project, several
names). Honest figures are computed from COVERAGE_MAP: 40/50 detected or
blocked (80%), 49/50 detected or monitored (98%).
"""
from pathlib import Path

def _resolve_layout():
    """Support both layouts this suite runs in.

    Repository checkout: <root>/core/tests/... with docs at <root>/docs and
    the package under <root>/core/shadow313.
    Container image (deploy/Dockerfile copies core/ to /app): /app/tests/...
    with docs at /app/docs and the package under /app/shadow313.
    The previous parents[2] assumption resolved to "/" in the image, so the
    coverage and compliance tests failed on missing paths even though the
    code and docs were correct.
    """
    here = Path(__file__).resolve()
    # Two passes: in a repo checkout, <root>/core also contains
    # shadow313/api/server.py, so the core/ layout must win over the
    # bare-package layout or ROOT would wrongly resolve to <root>/core
    # (where docs/ does not exist).
    for candidate in here.parents:
        if (candidate / "core" / "shadow313" / "api" / "server.py").exists():
            return candidate, candidate / "core"
    for candidate in here.parents:
        if (candidate / "shadow313" / "api" / "server.py").exists():
            return candidate, candidate
    return here.parents[2], here.parents[1]


ROOT, CORE = _resolve_layout()
BANNED = [
    "51.4", "136/265", "2084", "278+", "29 active detectors",
    "29 detectors", "100+ techniques", "$299", "LIVE DATA",
    "post-quantum secured", "zero data exfiltration",
    # Docs honesty sync 2026-12-18 (Shadow313-Nexus #263): unqualified
    # FedRAMP/PQC/compliance claims withdrawn from SSP/FedRAMP/SOC 2/
    # CMMC/blog docs must not return.
    "exceeds High", "FedRAMP Moderate Ready",
    "FIPS 203/204/205 fully deployed", "3PAO-verifiable",
    "2,071", "closes this gap permanently",
    "already exceeds FedRAMP",
]


def _targets():
    yield from sorted((ROOT / "docs").glob("*.html"))
    yield from sorted((ROOT / "docs").glob("*.md"))
    yield CORE / "ollama" / "Modelfile"
    yield ROOT / "README.md"
    yield CORE / "shadow313" / "api" / "server.py"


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
    server = (CORE / "shadow313" / "api" / "server.py").read_text(
        encoding="utf-8", errors="ignore")
    assert "coverage_summary()" in server


def test_compliance_docs_carry_ir8547_honesty_sync():
    # Shadow313-Nexus #263, adapted to the docs OmniSec carries
    # (no blog/ or local_bundle/ in this repo).
    for relative in ("docs/S313-SSP-2026-001.md",
                     "docs/FEDRAMP_HIGH_ROADMAP.md",
                     "docs/S313-GAP-ANALYSIS-2026-001.md",
                     "docs/cmmc_wave1/CA-Readiness-S313.md",
                     "docs/S313-SOC2-Type2-Readiness-Plan-2026.md",
                     "docs/S313-SSP-Dashboard.html",
                     "docs/compliance.html"):
        text = (ROOT / relative).read_text(encoding="utf-8", errors="ignore")
        for needle in ("IR 8547", "2035", "DW-2"):
            assert needle in text, f"{relative}: missing {needle}"
