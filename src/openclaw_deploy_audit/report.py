from __future__ import annotations

from .audit import AuditReport


def render_text(report: AuditReport) -> str:
    lines = [
        "OpenClaw Deploy Audit Kit",
        f"Deployment: {report.deployment_id}",
        f"Score: {report.score}/100",
        f"Status: {report.status}",
        "",
    ]
    for finding in report.findings:
        lines.append(f"{finding.status.upper()} {finding.rule}: {finding.detail}")
    return "\n".join(lines)
