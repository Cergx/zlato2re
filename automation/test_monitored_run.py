"""Boundaries for Process Monitor event scope and operation classification."""
import csv
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from automation import monitored_run
from automation.lifecycle import pml_activity


class MonitoredRunTests(unittest.TestCase):
    def test_analysis_includes_only_recorded_owned_pids(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT)) as directory:
            path = Path(directory) / "events.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail"])
                writer.writerow(["12:00:00", "GoldenLand.exe", "123", "WriteFile", "game.sav", "SUCCESS", "Length: 4"])
                writer.writerow(["12:00:01", "other.exe", "999", "RegSetValue", r"HKCU\Software\Test", "SUCCESS", "Data: x"])
            analysis = monitored_run._analyze_csv(path, {"owned_processes": [{"pid": 123}]})

        self.assertTrue(analysis["scope_verified"])
        self.assertEqual(analysis["owned_pids"], [123])
        self.assertEqual(analysis["classified_event_count"], 1)
        self.assertEqual(analysis["targets"][0]["target"], "game.sav")
        self.assertEqual(analysis["targets"][0]["category"], "WRITE")

    def test_mutating_operation_categories(self):
        self.assertEqual(monitored_run._category("RegSetValue", ""), "REGISTRY_WRITE")
        self.assertEqual(monitored_run._category("SetDispositionInformationFile", ""), "DELETE")
        self.assertEqual(monitored_run._category("SetRenameInformationFile", ""), "RENAME")
        self.assertEqual(monitored_run._category("CreateFile", "Disposition: Create"), "CREATE")

    def test_preallocated_pml_activity_uses_last_write_time(self):
        before = SimpleNamespace(st_size=0x70000000, st_mtime_ns=100)
        after = SimpleNamespace(st_size=0x70000000, st_mtime_ns=200)
        self.assertTrue(pml_activity(before, after)["capture_activity_verified"])
        self.assertFalse(pml_activity(before, before)["capture_activity_verified"])

    def test_ambiguous_procmon_inventory_never_stops_instances(self):
        inventory = [(11, str(monitored_run.PROCMON)), (22, r"C:\Tools\Procmon64.exe")]
        with patch.object(monitored_run, "_procmon_processes", return_value=inventory), \
                patch.object(monitored_run, "_stop_capture") as stop:
            result = monitored_run._stop_preflight_capture(monitored_run.PROCMON)
        self.assertEqual(result["status"], "not_stopped")
        self.assertEqual(result["process_inventory"], inventory)
        stop.assert_not_called()


if __name__ == "__main__":
    unittest.main()
