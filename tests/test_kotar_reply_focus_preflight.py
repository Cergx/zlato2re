from __future__ import annotations

import ast
import contextlib
import io
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import kotar_reply_focus_preflight as focus


class KotarReplyFocusPreflightTests(unittest.TestCase):
    def test_entrypoint_has_no_native_launch_capture_or_input_binding(self):
        source_path = ROOT / "tools" / "kotar_reply_focus_preflight.py"
        tree = ast.parse(source_path.read_text(encoding="utf-8"))
        forbidden_imports = {"ctypes", "subprocess", "win32api", "win32gui", "PIL.ImageGrab"}
        imports = set()
        forbidden_calls = {"WinDLL", "Popen", "CreateProcess", "SendInput", "ImageGrab", "grab"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.add(node.module or "")
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                self.assertNotIn(node.func.attr, forbidden_calls)
        self.assertFalse(imports & forbidden_imports)
        self.assertIn("--offline-controls", source_path.read_text(encoding="utf-8"))
        self.assertFalse(any("live" in line.casefold() and "mode" in line.casefold()
                             for line in source_path.read_text(encoding="utf-8").splitlines()
                             if line.strip().startswith("parser.add_argument")))

    def test_source_chain_is_pinned_before_offline_execution(self):
        provenance = focus.source_provenance()
        self.assertEqual(len(provenance["files"]), len(focus.SOURCE_HASHES))
        self.assertTrue(all(row["sha256"] == focus.SOURCE_HASHES[row["path"]]
                            for row in provenance["files"]))
        self.assertTrue(provenance["focus_binding"]["not_a_new_or_proven_fix"])
        self.assertIn("iteration885_focus_target", provenance["effective_consumer_chain"][-2])

    def test_offline_controls_are_discriminating_and_fail_closed(self):
        summary = focus.run_offline_controls()
        self.assertEqual(summary["status"], "PASS")
        self.assertEqual(summary["cycle_id"], "RE-C007")
        self.assertEqual(summary["scope"]["native_launch"], False)
        self.assertEqual(summary["scope"]["live_focus"], False)
        self.assertEqual(summary["scope"]["screenshot_capture"], False)
        self.assertEqual(summary["scope"]["input"], False)
        self.assertGreaterEqual(len(summary["controls"]), 20)
        self.assertTrue(all(record["input_sent"] is False for record in summary["records"]))
        self.assertTrue(all(record["screenshot_captured"] is False for record in summary["records"]))
        by_name = {row["control"]: row for row in summary["controls"]}
        self.assertEqual(by_name["already-focused"]["attempt_count"], 0)
        self.assertEqual(by_name["bounded-acquisition-success"]["attempt_count"], 2)
        self.assertEqual(by_name["budget-exhaustion"]["attempt_count"], focus.MAX_ATTEMPTS)
        self.assertFalse(by_name["attachment-failure"]["capture_may_continue"])
        self.assertFalse(by_name["foreground-lost-after-focus"]["capture_may_continue"])
        self.assertEqual(by_name["suppressed-identity-guard-negative-control"]["negative_control_conclusion"],
                         "DETECTED_UNSAFE_ADMISSION_WHEN_IDENTITY_GUARD_SUPPRESSED")
        reply = summary["retained_reply_gate_controls"]
        self.assertEqual(reply["status"], "PASS")
        self.assertEqual(reply["negative_control_count"], 29)
        self.assertTrue(reply["saved_pair"]["row_identical"])
        self.assertFalse(reply["saved_pair"]["full_frame_identical"])

    def test_record_persisted_before_caller_can_classify_failure(self):
        expected = focus._fixture_expected()
        observation = focus._observation(expected)
        observation["window"]["pid"] += 1
        persisted = []
        api = focus.FixtureApi([observation])
        record = focus.run_preflight(expected, api, persisted.append)
        self.assertEqual(record["terminal_status"], "REJECTED_INITIAL_TARGET_OR_WINDOW")
        self.assertEqual(persisted, [record])
        self.assertFalse(record["terminal_predicate"]["capture_may_continue_to_separate_content_gate"])
        self.assertIn("target_hwnd_owner_pid_mismatch", record["initial_identity_errors"])


    def test_after_focus_identity_error_is_terminal_despite_later_recovery(self):
        expected = focus._fixture_expected()

        def observations():
            before = focus._observation(expected)
            after_show = focus._observation(expected)
            changed_after_focus = focus._observation(expected, "0xA1234", expected["pid"])
            changed_after_focus["window"]["thread_id"] = 903
            recovered_after_detach = focus._observation(expected, "0xA1234", expected["pid"])
            return [before, after_show, changed_after_focus, recovered_after_detach]

        outcomes = [{
            "attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
            "set_foreground_window": {"return": True}, "detach_thread_input": {"return": True},
        }]
        persisted = []
        api = focus.FixtureApi(observations(), outcomes)
        record = focus.run_preflight(expected, api, persisted.append)
        downstream = []
        if record["terminal_predicate"]["capture_may_continue_to_separate_content_gate"]:
            downstream.append("capture/navigation/input")

        self.assertEqual(record["terminal_status"], "REJECTED_TARGET_CHANGED_AFTER_FOCUS")
        self.assertEqual(record["terminal_observation_stage"], "attempt-1-after-focus-apis")
        self.assertIn("target_thread_id_changed", record["attempts"][0]["identity_errors_after_focus"])
        self.assertTrue(record["attempts"][0]["identity_error_recovered_after_detach"])
        self.assertFalse(record["terminal_predicate"]["capture_may_continue_to_separate_content_gate"])
        self.assertFalse(record["terminal_predicate"]["target_identity_and_window_checks_passed"])
        self.assertFalse(record["input_sent"])
        self.assertFalse(record["screenshot_captured"])
        self.assertEqual(persisted, [record])
        self.assertEqual(downstream, [])

        # Deliberately remove the transient after-focus observation check; the
        # nominal after-detach sample then demonstrates the unsafe admission.
        original = focus._identity_errors

        def suppress_transient(observation, expected_identity, pinned_hwnd):
            if observation.get("window", {}).get("thread_id") == 903:
                return []
            return original(observation, expected_identity, pinned_hwnd)

        from unittest.mock import patch
        with patch.object(focus, "_identity_errors", side_effect=suppress_transient):
            mutant = focus.run_preflight(expected, focus.FixtureApi(observations(), outcomes), lambda _: None)
        self.assertEqual(mutant["terminal_status"], "FOCUS_CONFIRMED_AFTER_TARGET_ONLY_ACQUISITION")
        self.assertTrue(mutant["terminal_predicate"]["capture_may_continue_to_separate_content_gate"])

    def test_show_window_false_is_previous_visibility_not_api_failure(self):
        expected = focus._fixture_expected()
        no_focus = focus._observation(expected)
        focused = focus._observation(expected, "0xA1234", expected["pid"])
        api = focus.FixtureApi([no_focus, no_focus, focused, focused], [{
            "show_window": {"return": False}, "attach_thread_input": {"return": True},
            "bring_window_to_top": {"return": True}, "set_foreground_window": {"return": True},
            "detach_thread_input": {"return": True},
        }])
        record = focus.run_preflight(expected, api, lambda _: None)
        self.assertEqual(record["terminal_status"], "FOCUS_CONFIRMED_AFTER_TARGET_ONLY_ACQUISITION")
        self.assertEqual(record["attempts"][0]["show_window"]["return_semantics"],
                         "previous_visibility; FALSE is not an API failure")

    def test_unflagged_cli_refuses_to_start_any_mode(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as raised:
            focus.main([])
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("--offline-controls is required", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
