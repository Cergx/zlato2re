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
from tools import omp_loop


class TestAutonomousProfile(unittest.TestCase):
    def settings(self):
        return {
            "modelRoles": {"value": {"default": "opencode-go/example:high",
                                     "slow": "openai-codex/example",
                                     "task": "local/other", "custom": "other/choice"}},
            "retry.maxRetries": {"value": 0},
            **{k: {"value": v} for k, v in omp_loop.COMPACTION.items()},
            **{k: {"value": False} for k in omp_loop.DISABLED},
        }

    def test_check_does_not_launch_a_session(self):
        routes = omp_loop.verify_profile(self.settings())
        with mock.patch.object(omp_loop, "checked_routes", return_value=routes) as check, \
                mock.patch.object(sys, "argv", ["omp_loop.py", "--check"]), \
                mock.patch.object(omp_loop.subprocess, "Popen") as call, \
                mock.patch("builtins.print"):
            self.assertEqual(omp_loop.main(), 0)
            check.assert_called_once_with(["--config", omp_loop.PROFILE])
            call.assert_not_called()

    def test_profile_inherits_operator_roles_including_changes(self):
        overlay = (Path(ROOT) / omp_loop.PROFILE).read_text(encoding="utf-8")
        self.assertNotIn("modelRoles:", overlay)
        self.assertNotIn("advisor:", overlay)
        self.assertNotIn("autolearn:", overlay)
        settings = self.settings()
        roles = settings["modelRoles"]["value"]
        first = omp_loop.verify_profile(settings)
        self.assertEqual(first, roles)
        roles["slow"] = "other/new"
        self.assertEqual(omp_loop.verify_profile(settings), roles)
        self.assertEqual(first["slow"], "openai-codex/example")

    def test_unsafe_retry_settings_fail_before_dispatch(self):
        for key in (*omp_loop.DISABLED, "retry.maxRetries"):
            with self.subTest(key=key), self.assertRaises(RuntimeError):
                settings = self.settings()
                settings[key]["value"] = 1
                omp_loop.verify_profile(settings)

    def test_launcher_opens_interactive_omp_without_starting_loop(self):
        routes = omp_loop.verify_profile(self.settings())
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(omp_loop, "ROOT", Path(tmp)), \
                mock.patch.object(omp_loop, "checked_routes", return_value=routes), \
                mock.patch.object(sys, "argv", ["omp_loop.py"]), \
                mock.patch.object(omp_loop.subprocess, "Popen") as call:
            control = Path(tmp) / omp_loop.CONTROL
            child = call.return_value
            child.pid = 654
            def wait():
                command = call.call_args.args[0]
                sid = command[command.index("--session-id")+1]
                self.assertEqual(call.call_args.kwargs["env"][omp_loop.SESSION_ENV], sid)
                self.assertEqual(omp_loop.read_record(control / "primary.json"),
                                 {"session_id": sid, "pid": 654})
                for override in ("--no-tools", "--tools", "--offline", "--no-extensions"):
                    self.assertNotIn(override, command)
                instructions = command[command.index("--append-system-prompt")+1]
                self.assertNotIn("No external searches", instructions)
                self.assertIn("current task", instructions)
                self.assertNotIn("--model", command)
                with self.assertRaisesRegex(RuntimeError, "reservation"):
                    omp_loop.main()
                return 0
            child.wait.side_effect = wait
            self.assertEqual(omp_loop.main(), 0)
            self.assertFalse((control / "primary.json").exists())
            (control / "owner.json").write_text('{"status":"active"}')
            with self.assertRaises(RuntimeError):
                omp_loop.main()
            call.assert_called_once()

    def test_primary_identity_and_stop(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(
                os.environ, {omp_loop.SESSION_ENV: "current"}):
            root = Path(tmp)
            control = root / omp_loop.CONTROL
            control.mkdir(parents=True)
            binding = dict(pid=42, session_id="current")
            (control / "primary.json").write_text(json.dumps(binding))
            owner = dict(binding, status="active", environment="OMP")
            for change in (dict(pid=43), dict(session_id="previous"), dict(status="released")):
                (control / "owner.json").write_text(json.dumps({**owner, **change}))
                with self.assertRaises(RuntimeError):
                    omp_loop.primary_turn(root)
            (control / "owner.json").write_text(json.dumps(owner))
            self.assertEqual(omp_loop.primary_turn(root).name, "current")
            (control / "STOP").touch()
            with self.assertRaises(RuntimeError):
                omp_loop.primary_turn(root)

    def test_review_includes_transition_only_for_strategist(self):
        for name, (role, _) in bridge.AGENTS.items():
            prompt = bridge.specialist_prompt(name, role, Path("brief.md"), "body")
            self.assertIn("brief.md", prompt)
            self.assertTrue(prompt.endswith("body"))
            self.assertEqual("in this single dispatch" in prompt,
                             name == "re-strategist")

    def test_both_specialists_launch_with_the_checked_overlays(self):
        routes = omp_loop.verify_profile(self.settings())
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
                self.assertEqual(command.count("--config"), 2)
                start = command.index("--config")
                self.assertEqual(command[start:start+4], check.call_args.args[0])
                self.assertEqual(command[start+3], omp_loop.PROFILE)
                receipt, = (root / "runs/opencode-migration").glob("*.json")
                record = json.loads(receipt.read_text(encoding="utf-8"))
                self.assertTrue(record["execution_verified"])
                self.assertEqual(record["configured_role_route"], routes[role[1:]])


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
