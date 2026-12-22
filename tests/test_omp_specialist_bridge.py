"""Provider-independent OMP specialist role dispatch verification."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools import omp_specialist_bridge as bridge


class TestOperatorRoles(unittest.TestCase):
    def test_read_only_current_roles_without_profile_requirements(self):
        responses = [
            {"modelRoles": {"value": {"slow": "local/a"}}},
            {"modelRoles": {"value": {"slow": "other/b"}},
             "retry.maxRetries": {"value": 4}, "compaction.enabled": {"value": False}},
        ]
        with mock.patch.object(bridge.subprocess, "run", side_effect=[
                mock.Mock(stdout=json.dumps(s)) for s in responses]) as check:
            for settings in responses:
                self.assertEqual(bridge.checked_routes([]), settings["modelRoles"]["value"])
            self.assertEqual(check.call_count, 2)
            self.assertEqual(check.call_args.args[0], ["omp", "config", "list", "--json"])
            self.assertEqual(check.call_args.kwargs["cwd"], bridge.ROOT)

    def test_review_includes_transition_only_for_strategist(self):
        for name, (role, _) in bridge.AGENTS.items():
            prompt = bridge.specialist_prompt(name, role, Path("brief.md"), "body")
            self.assertIn("brief.md", prompt)
            self.assertTrue(prompt.endswith("body"))
            self.assertEqual("in this single dispatch" in prompt,
                             name == "re-strategist")

    def test_both_specialists_launch_with_the_checked_overlays(self):
        routes = {"slow": "openai-codex/example", "task": "local/other"}
        for name, (role, _) in bridge.AGENTS.items():
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                definition = Path(".omp", "agents", name + ".md")
                (root / definition.parent).mkdir(parents=True)
                (root / definition).write_bytes((Path(ROOT) / definition).read_bytes())
                brief = root / "brief.md"
                brief.write_text("Check acceptance.", encoding="utf-8")
                argv = ["bridge", "--agent", name, "--assignment-file", str(brief)]
                with mock.patch.object(bridge, "ROOT", root), \
                        mock.patch.object(bridge, "assert_writable_target",
                                          side_effect=lambda path, **kw: path), \
                        mock.patch.object(bridge, "checked_routes", return_value=routes) as check, \
                        mock.patch.object(sys, "argv", argv), mock.patch("builtins.print"), \
                        mock.patch.object(bridge.subprocess, "Popen") as launch:
                    child = launch.return_value
                    child.pid, child.returncode = 123, 0
                    events = TestSpecialistRoleVerification().events(*routes[role[1:]].split("/"))
                    child.communicate.return_value = ("\n".join(map(json.dumps, events)), "")
                    self.assertEqual(bridge.main(), 0)
                command = launch.call_args.args[0]
                self.assertEqual(bridge.invoked_role(command), role)
                self.assertNotIn("--offline", command)
                self.assertIn("--tools", command)
                self.assertEqual("discriminating native measurement" in
                                 (root / command[-1][1:]).read_text(encoding="utf-8"),
                                 name == "re-strategist")
                self.assertEqual(command.count("--config"), 1)
                start = command.index("--config")
                self.assertEqual(command[start:start+2], check.call_args.args[0])
                receipt, = (root / "runs/opencode-migration").glob("*.json")
                record = json.loads(receipt.read_text(encoding="utf-8"))
                self.assertTrue(record["execution_verified"])
                self.assertEqual(record["configured_role_route"], routes[role[1:]])


class TestStrategistContext(unittest.TestCase):
    def test_usage_uses_only_numeric_assistant_counters(self):
        events = [{"message": {"role": role, "usage": usage}} for role, usage in [
            ("assistant", {"input": 10, "cacheRead": 17, "output": 2}),
            ("toolResult", {"input": 100}),
            ("assistant", {"input": 3, "output": None, "cacheWrite": "unknown"})]]
        self.assertEqual(bridge.session_usage(events), {"input": 13, "output": 2, "cacheRead": 17})
        self.assertEqual(bridge.session_usage([]), {})

    def test_ranges_follow_current_headings_and_role(self):
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(bridge, "ROOT", Path(folder)):
            (bridge.ROOT / "docs").mkdir()
            (bridge.ROOT / "AUTONOMOUS_RE_STATE.md").write_text(
                "mode\nIteration: 1\n- Current NEXT: run\nhistory\n")
            (bridge.ROOT / "docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md").write_text(
                "intro\n## Strategic transition\nplan\n## Results reporting\nwrite\n")
            review = bridge.reading_guide("re-strategist")
            report = bridge.reading_guide("re-results-reporter")
            self.assertIn("STATE.md:1-3", review)
            self.assertIn("WORKFLOW.md:2-3", review)
            self.assertNotIn("STATE.md", report)
            self.assertIn("WORKFLOW.md:4-5", report)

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

    def test_night_session_is_only_selected_explicitly(self):
        skill = "zlato2re-offline-night-session"
        for brief, requested in (("Plan a live observation", False),
                                 ("Recover skill://" + skill, True)):
            selection = bridge.skill_options("re-strategist", brief)
            self.assertEqual(skill in selection[1].split(","), requested)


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
