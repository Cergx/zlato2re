"""Provider-independent OMP specialist role dispatch verification."""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools import omp_specialist_bridge as bridge


class TestStrategistContext(unittest.TestCase):
    def test_scoped_discovery_preserves_review_and_named_skills(self):
        opts = bridge.skill_options(
            "re-strategist",
            "Read skill://journey-map and skill://journey-map before review. "
            "Check skill://other_case and skill://*.")
        self.assertEqual(opts[0], "--skills")
        names = opts[1].split(",")
        self.assertIn("zlato2re-in-cycle-plan-revision", names)
        self.assertIn("zlato2re-cycle-close-gates", names)
        self.assertIn("zlato2re-workflow-gate-ordering", names)
        self.assertEqual(names.count("journey-map"), 1)
        self.assertIn("other_case", names)
        self.assertNotIn("*", opts[1])

    def test_full_catalog_is_available_and_reporter_is_unmodified(self):
        self.assertEqual(bridge.skill_options("re-strategist", "", True), [])
        self.assertEqual(bridge.skill_options("re-results-reporter", ""), [])
        self.assertEqual(bridge.skill_options("re-strategist", ""),
                         ["--skills", ",".join(bridge.REVIEW_SKILLS)])


class TestSpecialistRoleVerification(unittest.TestCase):
    def events(self, provider, model):
        return [
            {
                "type": "message",
                "message": {
                    "role": "assistant",
                    "provider": provider,
                    "model": model,
                    "stopReason": "stop",
                    "content": [{"type": "text", "text": "Verified specialist result."}],
                },
            },
            {"type": "session_exit", "data": {"kind": "normal"}},
        ]

    def test_role_routes_may_change_without_a_model_allowlist(self):
        for role in ("@slow", "@task"):
            key = role[1:]
            for configured_route in ("route-before-change", "route-after-change"):
                self.assertEqual(
                    bridge.configured_role_route({key: configured_route}, role),
                    configured_route,
                )

    def test_changed_usage_metadata_is_accepted_for_slow_and_task(self):
        agents = {"@slow": "re-strategist", "@task": "re-results-reporter"}
        for role, agent in agents.items():
            for index in range(2):
                result = bridge.analyze_execution(
                    agent,
                    role,
                    ["omp", "-p", "--model", role],
                    f".omp/agents/{agent}.md",
                    agent,
                    f"definition-hash-{agent}",
                    0,
                    self.events(f"provider-{index}", f"model-{index}"),
                )
                self.assertTrue(result["role_verified"])
                self.assertTrue(result["agent_identity_verified"])
                self.assertTrue(result["execution_succeeded"])
                self.assertTrue(result["usage_verified"])
                self.assertTrue(result["result_verified"])
                self.assertTrue(result["execution_verified"])

    def test_current_task_route_is_accepted_without_model_equality_checks(self):
        route = "opencode-go/longcat-2.5-preview-free:auto"
        self.assertEqual(
            bridge.configured_role_route({"task": route}, "@task"),
            route,
        )
        result = bridge.analyze_execution(
            "re-results-reporter",
            "@task",
            ["omp", "-p", "--model", "@task"],
            ".omp/agents/re-results-reporter.md",
            "re-results-reporter",
            "definition-hash",
            0,
            self.events("opencode-go", "longcat-2.5-preview-free"),
        )
        self.assertTrue(result["role_verified"])
        self.assertTrue(result["usage_verified"])
        self.assertTrue(result["execution_verified"])

    def test_wrong_role_invocation_is_rejected(self):
        result = bridge.analyze_execution(
            "re-results-reporter",
            "@task",
            ["omp", "-p", "--model", "@slow"],
            ".omp/agents/re-results-reporter.md",
            "re-results-reporter",
            "definition-hash",
            0,
            self.events("provider", "model"),
        )
        self.assertFalse(result["role_verified"])
        self.assertFalse(result["execution_verified"])

    def test_wrong_definition_identity_is_rejected(self):
        result = bridge.analyze_execution(
            "re-results-reporter",
            "@task",
            ["omp", "-p", "--model", "@task"],
            ".omp/agents/re-strategist.md",
            "re-strategist",
            "definition-hash",
            0,
            self.events("provider", "model"),
        )
        self.assertFalse(result["agent_identity_verified"])
        self.assertFalse(result["execution_verified"])

    def test_missing_usage_or_final_result_keeps_execution_unverified(self):
        events = [{
            "type": "message",
            "message": {"role": "assistant", "stopReason": "stop", "content": []},
        }]
        result = bridge.analyze_execution(
            "re-results-reporter",
            "@task",
            ["omp", "-p", "--model", "@task"],
            ".omp/agents/re-results-reporter.md",
            "re-results-reporter",
            "definition-hash",
            0,
            events,
        )
        self.assertFalse(result["usage_verified"])
        self.assertFalse(result["result_verified"])
        self.assertFalse(result["execution_verified"])


if __name__ == "__main__":
    unittest.main()
