"""Validate this repository's actual Docker-based NEXUS deployment workflow."""
from pathlib import Path

import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "deploy.yml"
DOCKERFILE_PATH = REPO_ROOT / "deploy" / "Dockerfile"


def test_build_validate_workflow_targets_nexus_container():
    workflow = yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8"))
    validate = workflow["jobs"]["validate"]
    steps = {step.get("name"): step for step in validate["steps"]}

    assert "docker build --file deploy/Dockerfile --target nexus" in steps["Build production NEXUS image"]["run"]
    assert "pytest /app/tests" in steps["Run core test suite in the built image"]["run"]


def test_docker_image_contains_tested_python_workspace():
    dockerfile = DOCKERFILE_PATH.read_text(encoding="utf-8")
    assert "COPY core/ /app/" in dockerfile
    assert "COPY .github/workflows/deploy.yml /app/.github/workflows/deploy.yml" in dockerfile
    assert "COPY deploy/Dockerfile /app/deploy/Dockerfile" in dockerfile
    assert "COPY .gitattributes /app/.gitattributes" in dockerfile
    assert "ENV PYTHONPATH=/app" in dockerfile
    assert (REPO_ROOT / "core" / "requirements.txt").is_file()
