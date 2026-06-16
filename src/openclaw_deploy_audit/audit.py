from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Finding:
    rule: str
    status: str
    detail: str

    def to_dict(self) -> dict[str, str]:
        return {"rule": self.rule, "status": self.status, "detail": self.detail}


@dataclass(frozen=True)
class AuditReport:
    deployment_id: str
    score: int
    status: str
    findings: list[Finding]

    def to_dict(self) -> dict[str, Any]:
        return {
            "deployment_id": self.deployment_id,
            "score": self.score,
            "status": self.status,
            "findings": [finding.to_dict() for finding in self.findings],
        }


def audit_plan(plan: dict[str, Any]) -> AuditReport:
    findings = [
        _runtime_check(plan),
        _config_check(plan),
        _memory_check(plan),
        _isolation_check(plan),
        _integration_check(plan),
        _pipeline_check(plan),
        _handoff_check(plan),
    ]
    score = max(0, 100 - sum(25 if f.status == "fail" else 8 if f.status == "warn" else 0 for f in findings))
    status = "pass" if score >= 85 and all(f.status != "fail" for f in findings) else "review"
    return AuditReport(str(plan.get("deployment_id", "unknown-deployment")), score, status, findings)


def _runtime_check(plan: dict[str, Any]) -> Finding:
    runtime = plan.get("runtime", {})
    if not runtime.get("local_model"):
        return Finding("runtime", "fail", "local_model is missing")
    if int(runtime.get("threads", 0)) < 1:
        return Finding("runtime", "fail", "at least one runtime thread is required")
    return Finding("runtime", "pass", "local model and runtime threads are defined")


def _config_check(plan: dict[str, Any]) -> Finding:
    files = set(plan.get("config_files", []))
    required = {"identification.md", "sole.md"}
    missing = sorted(required - files)
    if missing:
        return Finding("config_files", "fail", f"missing required config files: {', '.join(missing)}")
    return Finding("config_files", "pass", "required persona/config files are present")


def _memory_check(plan: dict[str, Any]) -> Finding:
    hardware = plan.get("hardware", {})
    runtime = plan.get("runtime", {})
    total = int(hardware.get("memory_gb", 0))
    threads = int(runtime.get("threads", 0))
    per_thread = int(runtime.get("memory_per_thread_gb", 0))
    reserve = int(runtime.get("host_reserve_gb", 8))
    if total <= 0 or threads <= 0 or per_thread <= 0:
        return Finding("memory_budget", "fail", "memory_gb, threads, and memory_per_thread_gb must be positive")
    required = threads * per_thread + reserve
    if required > total:
        return Finding("memory_budget", "fail", f"planned memory {required}GB exceeds available {total}GB")
    if total - required < 4:
        return Finding("memory_budget", "warn", "memory headroom is under 4GB")
    return Finding("memory_budget", "pass", f"planned memory {required}GB fits within {total}GB")


def _isolation_check(plan: dict[str, Any]) -> Finding:
    runtime = plan.get("runtime", {})
    if runtime.get("containerized") is not True:
        return Finding("isolation", "warn", "containerized execution is not enabled")
    if runtime.get("separate_workdirs") is not True:
        return Finding("isolation", "warn", "separate workdirs are not enabled for each thread")
    return Finding("isolation", "pass", "containerized execution and separate workdirs are enabled")


def _integration_check(plan: dict[str, Any]) -> Finding:
    integrations = plan.get("integrations", [])
    unsafe = []
    for integration in integrations:
        scopes = set(integration.get("scopes", []))
        if integration.get("client_secret_present") is True:
            unsafe.append(f"{integration.get('name')} uses client secret")
        if integration.get("name", "").lower() in {"sharepoint", "microsoft graph"} and "Sites.Selected" not in scopes:
            unsafe.append(f"{integration.get('name')} missing Sites.Selected")
    if unsafe:
        return Finding("integrations", "fail", "; ".join(unsafe))
    return Finding("integrations", "pass", "external integrations use restricted public-safe settings")


def _pipeline_check(plan: dict[str, Any]) -> Finding:
    pipeline = plan.get("document_pipeline", {})
    required = {"pull", "parse", "stage", "review_queue"}
    missing = sorted(required - set(pipeline.get("steps", [])))
    if missing:
        return Finding("document_pipeline", "warn", f"pipeline missing steps: {', '.join(missing)}")
    return Finding("document_pipeline", "pass", "document pull, parse, staging, and review queue are planned")


def _handoff_check(plan: dict[str, Any]) -> Finding:
    docs = set(plan.get("handoff_docs", []))
    required = {"setup.md", "runbook.md", "troubleshooting.md"}
    missing = sorted(required - docs)
    if missing:
        return Finding("handoff", "warn", f"handoff documentation missing: {', '.join(missing)}")
    return Finding("handoff", "pass", "setup, runbook, and troubleshooting docs are planned")
