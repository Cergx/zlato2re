"""Boundaries for Process Monitor event scope and operation classification."""
import csv
import tempfile
import io
import json
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from contextlib import redirect_stdout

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

    def test_unresolved_preflight_handoff_reports_inventory_and_expected_pml(self):
        run_id = "20260925T135207.811590Z-083096db"
        inventory = [(11, str(monitored_run.PROCMON)), (22, r"C:\Tools\Procmon64.exe")]
        manifest = {"run_id": run_id, "status": "awaiting_procmon_uac", "procmon": {}}
        manifest_path = Path("manifest.json")
        run_dir = Path("run")
        pml = Path("expected/capture.pml")
        output = io.StringIO()
        with patch.object(monitored_run, "_run_dir", return_value=run_dir), \
                patch.object(monitored_run, "_read_manifest", return_value=(manifest_path, manifest)), \
                patch.object(monitored_run, "_verify_expected", return_value=(monitored_run.PROCMON, pml)), \
                patch.object(monitored_run, "_capture_preflight", side_effect=RuntimeError("ambiguous")), \
                patch.object(monitored_run, "_stop_preflight_capture", return_value={
                    "status": "not_stopped", "process_inventory": inventory,
                    "matching_project_pids": [11]}), \
                patch.object(monitored_run, "_write_manifest") as write_manifest, \
                redirect_stdout(output):
            monitored_run.continue_run(run_id)
        handoff = json.loads(output.getvalue())
        self.assertEqual(manifest["status"], "capture_preflight_stop_unresolved")
        write_manifest.assert_called_once()
        self.assertEqual(handoff["process_inventory"], [list(item) for item in inventory])
        self.assertEqual(handoff["expected_pml"], str(pml))
        self.assertIn("If the mapping is uncertain", handoff["next"])


if __name__ == "__main__":
    unittest.main()
