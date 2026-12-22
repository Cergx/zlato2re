"""Bounded interactive-window lifetime checks for the native input runner."""
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools._native_menu_input import _wait_for_window_close
from tools import _native_menu_input as runner


class FakeClock:
    def __init__(self):
        self.value = 0.0

    def monotonic(self):
        return self.value

    def sleep(self, seconds):
        self.value += seconds


class InteractiveSessionTest(unittest.TestCase):
    def test_delayed_foreground_is_observed_not_inferred_from_api_success(self):
        pointer = Mock(hwnd=7, owner_pid=42)
        pointer.user32.GetForegroundWindow.side_effect = [8, 8, 7]
        pointer.check.side_effect = [runner.ForegroundRefused(), None]
        manifest = {}
        with patch.object(runner.game_command, "request_game_focus") as request:
            runner._acquire_game_focus(pointer, manifest)
        request.assert_called_once_with(pointer, manifest["focus_attempt"], startup=True)
        self.assertEqual(pointer.check.call_count, 2)
        self.assertTrue(manifest["focus_attempt"]["confirmed"])

    def test_foreground_timeout_does_not_authorize_input(self):
        pointer = Mock(hwnd=7, owner_pid=42)
        pointer.user32.GetForegroundWindow.return_value = 8
        pointer.check.side_effect = runner.ForegroundRefused()
        clock = FakeClock()
        wait = runner.game_command.wait_for_focus
        manifest = {}
        with patch.object(runner.game_command, "wait_for_focus",
                          lambda *a, **kw: wait(*a, **kw, clock=clock.monotonic, wait=clock.sleep)), \
                patch.object(runner.game_command, "request_game_focus") as request:
            with self.assertRaises(runner.ForegroundRefused):
                runner._acquire_game_focus(pointer, manifest)
        self.assertEqual(request.call_count, 10)
        self.assertFalse(manifest["focus_attempt"]["confirmed"])
        self.assertEqual(manifest["focus_attempt"]["foreground_hwnd"], 8)

    def test_replaced_window_is_never_activated(self):
        pointer = Mock(hwnd=7, owner_pid=42)
        pointer.user32.GetForegroundWindow.return_value = 7
        pointer.check.side_effect = runner.ForegroundRefused()
        pointer.user32.GetWindowThreadProcessId.return_value = 0
        manifest = {}
        with self.assertRaisesRegex(RuntimeError, "owner changed"):
            runner._acquire_game_focus(pointer, manifest)
        pointer.user32.SetForegroundWindow.assert_not_called()
        pointer.user32.AllowSetForegroundWindow.assert_not_called()
        self.assertFalse(manifest["focus_attempt"]["confirmed"])

    def test_startup_can_recover_after_command_deadline(self):
        clock = FakeClock()
        pointer = Mock(hwnd=7, owner_pid=42)
        user = pointer.user32
        user.GetForegroundWindow.side_effect = lambda: 8 if clock.value < 14 else 7
        def verify():
            if user.GetForegroundWindow() != 7:
                raise runner.ForegroundRefused()
        def owner(hwnd, out):
            out._obj.value = 42
            return 1
        pointer.check.side_effect = verify
        user.GetWindowThreadProcessId.side_effect = owner
        user.AllowSetForegroundWindow.return_value = False
        user.SetForegroundWindow.return_value = False
        wait = runner.game_command.wait_for_focus
        manifest = {"run_dir": "test"}
        save = Mock()
        with patch.object(runner.time, "monotonic", clock.monotonic), \
                patch.object(runner.game_command, "wait_for_focus",
                             lambda *a, **kw: wait(*a, **kw, clock=clock.monotonic, wait=clock.sleep)), \
                patch.object(runner.game_command, "focus_window", return_value=False), \
                patch("builtins.print") as announce:
            runner._acquire_game_focus(pointer, manifest, timeout=60, save=save)
        user.AllowSetForegroundWindow.assert_called_once_with(42)
        save.assert_called_once()
        announce.assert_called_once()
        self.assertIn("GAME_FOCUS_PENDING", announce.call_args.args[0])
        self.assertEqual(manifest["focus_attempt"]["elapsed_s"], 14)
        self.assertTrue(manifest["focus_attempt"]["confirmed"])

    def test_rediscovery_requires_launcher_ancestry_and_disposable_path(self):
        game = str(runner.WORK / "game" / "GoldenLand.exe")
        rows = [dict(pid=pid, executable_path=path, name="GoldenLand.exe")
                for pid, path in [(11, game), (12, "other.exe"), (13, game)]]
        with patch.object(runner, "_api"), patch.object(runner, "process_rows", return_value=rows), \
                patch.object(runner, "parent_map", return_value={11: 99, 12: 1, 13: 2, 2: 1}):
            self.assertEqual(runner._owned_game(1)["pid"], 13)
            self.assertIsNone(runner._owned_game(3))

    def test_wait_stops_when_owned_window_closes(self):
        clock = FakeClock()
        states = iter((True, True, False))
        result = _wait_for_window_close(lambda: next(states), 5, poll_s=1,
                                        monotonic=clock.monotonic, sleep=clock.sleep)
        self.assertEqual(result, {"window_closed": True, "timed_out": False,
                                  "elapsed_s": 2.0})

    def test_wait_times_out_at_its_bound(self):
        clock = FakeClock()
        result = _wait_for_window_close(lambda: True, 2.5, poll_s=1,
                                        monotonic=clock.monotonic, sleep=clock.sleep)
        self.assertEqual(result, {"window_closed": False, "timed_out": True,
                                  "elapsed_s": 2.5})
        self.assertEqual(clock.value, 2.5)


if __name__ == "__main__":
    unittest.main()
