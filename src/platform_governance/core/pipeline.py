# Implements: REQ-004
"""Renders reusable GitLab CI/CD templates with embedded quality and security gates."""
from __future__ import annotations

from typing import Literal

Language = Literal["python", "java", "dotnet", "node"]

BUILD_TEST: dict[str, tuple[str, str, str]] = {
    "python": ("python:3.12", "pip install -e '.[dev]'", "pytest -q"),
    "java": ("maven:3.9-eclipse-temurin-21", "mvn -B -DskipTests package", "mvn -B verify"),
    "dotnet": ("mcr.microsoft.com/dotnet/sdk:8.0", "dotnet build -c Release", "dotnet test -c Release"),
    "node": ("node:20", "npm ci", "npm test"),
}

# Security jobs fail closed: they exit non-zero when their CI/CD variables are not configured.
SECURITY_JOBS = """\
secret-scan:
  stage: security
  image:
    name: zricethezav/gitleaks:v8.18.4
    entrypoint: [""]
  script:
    - gitleaks detect --source . --redact --verbose

dependency-scan:
  stage: security
  image: eclipse-temurin:21-jre
  script:
    - test -n "$IQ_SERVER_URL" && test -f "$IQ_CLI_JAR"
    - java -jar "$IQ_CLI_JAR" -s "$IQ_SERVER_URL" -a "$IQ_AUTH" -i "$CI_PROJECT_NAME" -t build .

sast-quality:
  stage: security
  image:
    name: sonarsource/sonar-scanner-cli:5.0.1
    entrypoint: [""]
  script:
    - test -n "$SONAR_HOST_URL"
    - sonar-scanner -Dsonar.projectKey="$CI_PROJECT_NAME" -Dsonar.host.url="$SONAR_HOST_URL" -Dsonar.qualitygate.wait=true"""


def render_gitlab_ci(language: Language, deploy_environments: list[str]) -> str:
    image, build, test = BUILD_TEST[language]
    out = [
        "stages: [build, test, security, deploy]",
        "",
        f"default:\n  image: {image}",
        "",
        f"build:\n  stage: build\n  script:\n    - {build}",
        "",
        f"unit-test:\n  stage: test\n  script:\n    - {test}",
        "",
        SECURITY_JOBS,
    ]
    for env in deploy_environments:
        rule = "$CI_COMMIT_BRANCH == $CI_DEFAULT_BRANCH" if env != "prod" else "$CI_COMMIT_TAG"
        manual = "\n  when: manual" if env == "prod" else ""
        out += ["", f"deploy-{env}:\n  stage: deploy\n  environment: {env}\n"
                    f"  script:\n    - echo \"deploy to {env} via GitOps\"\n  rules:\n    - if: '{rule}'{manual}"]
    return "\n".join(out) + "\n"