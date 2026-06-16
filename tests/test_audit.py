import json
import unittest
from pathlib import Path

from openclaw_deploy_audit.audit import audit_plan


ROOT = Path(__file__).resolve().parents[1]


class OpenClawAuditTests(unittest.TestCase):
    def test_example_passes(self):
        plan = json.loads((ROOT / "examples" / "deployment_plan.json").read_text())
        report = audit_plan(plan)
        self.assertEqual(report.status, "pass")
        self.assertGreaterEqual(report.score, 85)

    def test_memory_over_budget_fails(self):
        plan = json.loads((ROOT / "examples" / "deployment_plan.json").read_text())
        plan["runtime"]["threads"] = 8
        plan["runtime"]["memory_per_thread_gb"] = 8
        report = audit_plan(plan)
        self.assertEqual(next(f for f in report.findings if f.rule == "memory_budget").status, "fail")


if __name__ == "__main__":
    unittest.main()
