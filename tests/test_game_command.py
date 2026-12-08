import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

from argparse import Namespace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock, patch

from automation import game_command as command
from automation.input_gate import ForegroundRefused


class GameCommandTests(TestCase):
    def test_bad_step_refuses_before_input(self):
        for invalid in ({"action": "click", "x": 1}, {"action": "key", "key": "F11"},
                        {"action": "hover", "x": 1, "y": 1, "seconds": float("nan")}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                command.validated_steps([invalid])

    def test_focus_retries_at_half_second_until_return(self):
        check = Mock(side_effect=[ForegroundRefused("not foreground"), None])
        wait = Mock()
        self.assertTrue(command.wait_for_focus(check, wait=wait, clock=Mock(side_effect=[0, 0])))
        wait.assert_called_once_with(0.5)
        self.assertEqual(check.call_count, 2)

    def test_focus_timeout(self):
        check = Mock(side_effect=ForegroundRefused("not foreground"))
        wait = Mock()
        with self.assertRaises(ForegroundRefused):
            command.wait_for_focus(check, wait=wait, clock=Mock(side_effect=[0, 10]))
        wait.assert_not_called()

    def test_wait_requests_focus_and_checks_outcome_before_returning(self):
        check = Mock(side_effect=[ForegroundRefused("not foreground"), None])
        request = Mock()
        wait = Mock()
        self.assertTrue(command.wait_for_focus(
            check, request_focus=request, wait=wait, clock=Mock(side_effect=[0, 0])))
        request.assert_called_once_with()
        self.assertEqual(check.call_count, 2)
        wait.assert_not_called()

    def test_request_focus_rejects_replaced_window(self):
        pointer = Mock(hwnd=7, owner_pid=42)
        pointer.user32.GetWindowThreadProcessId.return_value = 0
        record = {}
        with self.assertRaisesRegex(RuntimeError, "owner changed"):
            command.request_game_focus(pointer, record)
        pointer.user32.SetForegroundWindow.assert_not_called()
        self.assertEqual(record, {})

    def test_request_focus_uses_recovery_for_verified_window(self):
        pointer = Mock(hwnd=7, owner_pid=42)

        def find_owner(_hwnd, owner):
            owner._obj.value = 42
            return 1

        pointer.user32.GetWindowThreadProcessId.side_effect = find_owner
        pointer.user32.SetForegroundWindow.return_value = 0
        record = {}
        with patch.object(command, "focus_window", return_value=True) as focus:
            command.request_game_focus(pointer, record)
        pointer.user32.SetForegroundWindow.assert_called_once_with(7)
        focus.assert_called_once_with(7)
        self.assertEqual(record, {"focus_requests": [True]})

    def test_interrupted_click_does_not_send_next_step(self):
        args = Namespace(command="run", session="session-a", request_id=None, pid=42,
                         hwnd=7, steps='[{"action":"click","x":50,"y":60},{"action":"key","key":"Space"}]')
        state = {"owner_file_present": True, "owner": "session-a", "owner_status": "active",
                 "owner_environment": "OMP", "stop_marker": False}
        pointer = Mock()
        pointer.place.return_value = {}

        def partial_click(_point, *, record):
            record.update(down_events=1, up_events=1)
            raise ForegroundRefused("lost focus while held")

        pointer.click_settled.side_effect = partial_click
        with TemporaryDirectory() as temp:
            root = Path(temp)
            game = root / "GoldenLand.exe"
            windows = [{"process_path": str(game), "class": "GX-Class", "parent_hwnd": 0,
                        "pid": 42, "hwnd": 7, "minimized": False, "client_area": 100,
                        "onscreen_client_area": 100}]
            with patch.object(command, "ROOT", root), patch.object(command, "resolve_host_path", side_effect=[root, game]), \
                    patch.object(command, "assert_writable_target", side_effect=lambda path: path), \
                    patch.object(command, "read_control_state", return_value=state), \
                    patch.object(command, "enumerate_windows", return_value=windows), \
                    patch.object(command, "NativePointer", return_value=pointer), \
                    patch.object(command, "wait_checked"), patch.object(command, "scan_key") as key:
                result = command.execute(args)
            self.assertTrue((root / result["run"] / "result.json").is_file())
        self.assertEqual(result["status"], "stopped")
        self.assertEqual(result["steps"][0]["down_events"], 1)
        self.assertEqual(result["steps"][0]["up_events"], 1)
        self.assertEqual(len(result["steps"]), 1)
        pointer.click_settled.assert_called_once()
        key.assert_not_called()
    def test_extended_keys_validate(self):
        for key in ("Left", "Up", "Right", "Down", "F5", "F9"):
            steps = command.validated_steps([{"action": "key", "key": key}])
            self.assertEqual(steps[0]["key"], key)


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
