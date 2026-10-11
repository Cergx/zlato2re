"""Boundaries for Process Monitor event scope and operation classification."""
import csv
import datetime as dt
import tempfile
import io
import json
import uuid
import unittest
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
from unittest.mock import MagicMock
from contextlib import redirect_stdout

from automation import monitored_run


class MonitoredRunTests(unittest.TestCase):
    def test_analysis_includes_only_recorded_owned_pids(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT)) as directory:
            path = Path(directory) / "events.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail"])
                writer.writerow(["12:00:00", "GoldenLand.exe", "123", "WriteFile", "game.sav", "SUCCESS", "Length: 4"])
                writer.writerow(["12:00:00", "GoldenLand.exe", "123", "CreateFile", r"C:\Windows\System32\kernel32.dll",
                                 "SUCCESS", "Desired Access: Read Attributes, Disposition: Open, ShareMode: Read, Write"])
                writer.writerow(["12:00:01", "other.exe", "999", "RegSetValue", r"HKCU\Software\Test", "SUCCESS", "Data: x"])
            analysis = monitored_run._analyze_csv(path, {"owned_processes": [{"pid": 123}]})

        self.assertTrue(analysis["scope_verified"])
        self.assertEqual(analysis["owned_pids"], [123])
        self.assertEqual(analysis["classified_event_count"], 1)
        self.assertEqual(analysis["read_event_count_ignored"], 1)
        self.assertEqual(analysis["targets"][0]["target"], "game.sav")
        self.assertEqual(analysis["targets"][0]["category"], "WRITE")

    def test_mutating_operation_categories(self):
        self.assertEqual(monitored_run._category("RegSetValue", ""), "REGISTRY_SET")
        self.assertEqual(monitored_run._category("RegCreateKey", ""), "REGISTRY_CREATE_OPEN")
        self.assertEqual(monitored_run._category("RegCreateKey", "Disposition: REG_OPENED_EXISTING_KEY"), "READ")
        self.assertEqual(monitored_run._category("RegCreateKey", "Disposition: REG_CREATED_NEW_KEY"), "REGISTRY_CREATE")
        self.assertEqual(monitored_run._category("RegDeleteKey", ""), "REGISTRY_DELETE")
        self.assertEqual(monitored_run._category("DeleteFile", ""), "DELETE")
        self.assertEqual(monitored_run._category("SetRenameInformationFile", ""), "RENAME")
        self.assertEqual(monitored_run._category("CreateFile", "Disposition: Create"), "CREATE")
        self.assertEqual(monitored_run._category("CreateFile", "Disposition: OpenIf, OpenResult: Created"), "CREATE")
        self.assertEqual(monitored_run._category("CreateFile", "Disposition: OpenIf, OpenResult: Opened"), "READ")
        self.assertEqual(monitored_run._category("CreateFile", "Disposition: OpenIf"), "CREATE_OPEN")
        self.assertEqual(monitored_run._category("CreateFile", "Disposition: Overwrite"), "WRITE")

    def test_registry_key_presence_does_not_prove_value_presence(self):
        winreg = SimpleNamespace(
            HKEY_CURRENT_USER=1, HKEY_LOCAL_MACHINE=2, HKEY_USERS=3,
            HKEY_CLASSES_ROOT=4, HKEY_CURRENT_CONFIG=5, KEY_READ=0x20019,
            OpenKey=MagicMock(return_value=MagicMock()),
            QueryValueEx=MagicMock(side_effect=FileNotFoundError))
        with patch("automation.monitored_run.os.name", "nt"), \
                patch.dict("sys.modules", {"winreg": winreg}):
            state = monitored_run._state_at_analysis(
                r"HKCU\Software\App\Value", "REGISTRY_SET", "RegSetValue")
        self.assertEqual(state, "unknown")
        self.assertEqual(winreg.OpenKey.call_count, 2)

    def test_configured_immutable_roots_are_protected(self):
        for root in monitored_run.PROTECTED_ROOTS:
            self.assertTrue(monitored_run._protected_target(str(root)))
            self.assertTrue(monitored_run._protected_target(str(Path(root).parent)))
            self.assertTrue(monitored_run._protected_target(str(Path(root) / "new-file")))
        self.assertFalse(monitored_run._protected_target(str(monitored_run.ROOT / "runs/new-file")))

    def test_protection_follows_configured_inputs_not_local_directory_name(self):
        local = monitored_run.ROOT / "local"
        # Both supported host layouts retain protection of the input itself,
        # its descendants and ancestors; similarly named siblings stay writable.
        for source in (local / "native-input", monitored_run.ROOT.parent / "native-input"):
            with self.subTest(source=source), patch.object(
                    monitored_run, "PROTECTED_ROOTS", (str(source),)):
                self.assertTrue(monitored_run._protected_target(str(source)))
                self.assertTrue(monitored_run._protected_target(str(source / "Data/file")))
                self.assertTrue(monitored_run._protected_target(str(source.parent)))
                self.assertFalse(monitored_run._protected_target(
                    str(source.with_name(source.name + "-output"))))
                self.assertEqual(monitored_run._protected_target(str(local)),
                                 source.parent == local)

    def test_scope_uses_run_local_runtime_redirects_before_project_root(self):
        run_local = monitored_run.ROOT / "runs/run-id/runtime-environment"
        isolated = {
            "TEMP": str(run_local / "temp"),
            "APPDATA_LOCAL": str(run_local / "appdata-local"),
        }
        self.assertEqual(monitored_run._scope(str(run_local / "temp/cache.bin"), isolated), "TEMP")
        self.assertEqual(monitored_run._scope(
            str(run_local / "appdata-local/settings.ini"), isolated), "APPDATA_LOCAL")
    def test_ntfs_journal_targets_are_not_counted_as_application_file_writes(self):
        self.assertEqual(monitored_run._scope(r"\Device\HarddiskVolume9\$LogFile"),
                         "FILESYSTEM_METADATA")
        self.assertEqual(monitored_run._scope(r"\Device\HarddiskVolume9\ws\zlato2re\file.bin"),
                         "OTHER")

    def test_preflight_accepts_static_expected_pml_from_recorded_launcher(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT / "runs")) as directory:
            run_dir = Path(directory)
            procmon_dir = run_dir / "procmon"
            procmon_dir.mkdir()
            pml = procmon_dir / "capture.pml"
            pml.touch()
            created = dt.datetime.now(dt.timezone.utc)
            record_path = procmon_dir / "launcher.json"
            record_path.write_text(json.dumps({
                "pid": 123, "launched_utc": (created + dt.timedelta(seconds=1)).isoformat(),
                "executable": str(monitored_run.PROCMON), "backing_pml": str(pml),
            }), encoding="ascii")
            manifest = {"created_utc": created.isoformat(), "procmon": {
                "baseline_processes": [], "launch_record": str(record_path)}}
            inventory = [(123, "Procmon64.exe", 1)]
            with patch.object(monitored_run, "_procmon_processes",
                              return_value=[(123, str(monitored_run.PROCMON))]), \
                    patch("automation.lifecycle._api", return_value=object()), \
                    patch("automation.lifecycle._processes", return_value=inventory), \
                    patch("automation.lifecycle._image_path",
                          return_value=str(monitored_run.PROCMON)), \
                    patch("automation.lifecycle.time.sleep"):
                proof = monitored_run._capture_preflight(run_dir, pml, manifest)
                self.assertEqual(pml.stat().st_size, 0)
        self.assertTrue(proof["pml_exists"])
        self.assertTrue(proof["alive_after_startup_interval"])
        self.assertEqual(proof["pid"], 123)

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


    def test_canary_has_unique_path_and_action_timestamps(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT / "runs")) as directory:
            run_dir = Path(directory)
            (run_dir / "procmon").mkdir()
            first = monitored_run._emit_canary(run_dir)
            second = monitored_run._emit_canary(run_dir)
            self.assertTrue(first["emitted"])
            self.assertTrue(second["emitted"])
            self.assertNotEqual(first["path"], second["path"])
            self.assertEqual(first["expected_actions"], ["create", "write", "delete"])
            for action in first["actions"]:
                self.assertIn("utc_start", action)
                self.assertIn("utc_end", action)
                self.assertLessEqual(action["monotonic_start_ns"], action["monotonic_end_ns"])
                self.assertTrue(dt.datetime.fromisoformat(action["utc_start"]).tzinfo)
            self.assertFalse(Path(first["path"]).exists())

    def test_canary_does_not_delete_preexisting_uuid_path(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT / "runs")) as directory:
            run_dir = Path(directory)
            (run_dir / "procmon").mkdir()
            token = uuid.UUID(int=1)
            path = run_dir / "procmon" / f"canary-{token.hex}.txt"
            path.write_text("keep", encoding="ascii")
            with patch.object(monitored_run.uuid, "uuid4", return_value=token):
                canary = monitored_run._emit_canary(run_dir)
            self.assertFalse(canary["emitted"])
            self.assertEqual(path.read_text(encoding="ascii"), "keep")

    def test_final_export_canary_validation_requires_only_successful_create_and_write(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT / "runs")) as directory:
            run_dir = Path(directory)
            (run_dir / "procmon").mkdir()
            canary = monitored_run._emit_canary(run_dir)
            csv_path = run_dir / "procmon/events.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail"])
                for action in canary["actions"]:
                    if action["name"] not in {"create", "write"}:
                        continue
                    start = dt.datetime.fromisoformat(action["local_start"])
                    time_of_day = start.strftime("%H:%M:%S,") + f"{start.microsecond:06d}0"
                    operation, detail = (("CreateFile", "Disposition: Create") if action["name"] == "create"
                                         else ("WriteFile", "Offset: 0, Length: 40"))
                    writer.writerow([time_of_day, canary["process"], canary["pid"],
                                     operation, canary["path"], "SUCCESS", detail])
            result = monitored_run._validate_canary(csv_path, canary)
        self.assertTrue(result["valid"])
        self.assertEqual(result["missing"], [])
        self.assertFalse(result["final_file_exists"])
        self.assertEqual(result["observed"]["delete_related"], [])


    def test_canary_open_existing_event_does_not_prove_creation(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT / "runs")) as directory:
            run_dir = Path(directory)
            (run_dir / "procmon").mkdir()
            canary = monitored_run._emit_canary(run_dir)
            csv_path = run_dir / "procmon/events.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail"])
                for action in canary["actions"]:
                    if action["name"] not in {"create", "write"}:
                        continue
                    start = dt.datetime.fromisoformat(action["local_start"])
                    operation, detail = (
                        ("CreateFile", "Disposition: Open, OpenResult: Opened")
                        if action["name"] == "create" else ("WriteFile", "Offset: 0, Length: 40"))
                    writer.writerow([start.strftime("%H:%M:%S,") + f"{start.microsecond:06d}",
                                     canary["process"], canary["pid"], operation, canary["path"],
                                     "SUCCESS", detail])
            result = monitored_run._validate_canary(csv_path, canary)
        self.assertFalse(result["valid"])
        self.assertEqual(result["missing"], ["create"])
    def test_procmon_timestamp_precision_and_midnight_window(self):
        parsed = monitored_run._parse_procmon_time("9:56:10,8937621")
        self.assertEqual(parsed, dt.time(9, 56, 10, 893762))
        action = {"local_start": "2026-12-31T23:59:59.900000+00:00",
                  "local_end": "2026-12-31T23:59:59.999999+00:00"}
        self.assertTrue(monitored_run._event_in_action_window("0:00:00,0300000", action))

    def test_delete_related_procmon_event_shapes(self):
        self.assertTrue(monitored_run._delete_related_event(
            {"Operation": "SetDispositionInformationFileEx", "Detail": "Delete: True"}))
        self.assertTrue(monitored_run._delete_related_event(
            {"Operation": "CloseFile", "Detail": "Delete: True"}))

    def test_canary_still_present_after_create_and_write_fails(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT / "runs")) as directory:
            run_dir = Path(directory)
            (run_dir / "procmon").mkdir()
            canary = monitored_run._emit_canary(run_dir)
            Path(canary["path"]).write_text("unexpected", encoding="ascii")
            csv_path = run_dir / "procmon/events.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail"])
                for action, operation in zip(canary["actions"][:2], ("CreateFile", "WriteFile")):
                    start = dt.datetime.fromisoformat(action["local_start"])
                    writer.writerow([start.strftime("%H:%M:%S,") + f"{start.microsecond:06d}",
                                     canary["process"], canary["pid"], operation, canary["path"],
                                     "SUCCESS", ""])
            result = monitored_run._validate_canary(csv_path, canary)
        self.assertFalse(result["valid"])
        self.assertTrue(result["final_file_exists"])
        self.assertIn("still exists", result["reason"])

    def test_final_export_without_canary_events_fails_validation(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT / "runs")) as directory:
            run_dir = Path(directory)
            (run_dir / "procmon").mkdir()
            canary = monitored_run._emit_canary(run_dir)
            csv_path = run_dir / "procmon/events.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as stream:
                csv.writer(stream).writerow(
                    ["Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail"])
            result = monitored_run._validate_canary(csv_path, canary)
        self.assertFalse(result["valid"])
        self.assertEqual(result["missing"], ["create", "write"])

    def test_failed_canary_preserves_lifecycle_output_and_suppresses_census(self):
        with tempfile.TemporaryDirectory(dir=str(monitored_run.ROOT / "runs")) as directory:
            run_dir = Path(directory)
            procmon_dir = run_dir / "procmon"
            procmon_dir.mkdir()
            pml = procmon_dir / "capture.pml"
            pml.touch()
            manifest = {"run_id": run_dir.name, "status": "partial_render_unverified",
                        "procmon_capture": {"pid": 123},
                        "lifecycle_result": {"status": "partial_render_unverified"},
                        "goldenland_window_candidates": [{"hwnd": 99, "screenshot_path": "runs/x.png"}],
                        "canary": {"emitted": True}}
            (run_dir / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            failed = {"valid": False, "reason": "missing write event"}
            with patch.object(monitored_run, "_stop_capture", return_value={"status": "stopped"}), \
                    patch.object(monitored_run, "_export_csv", return_value={
                        "csv": str(procmon_dir / "events.csv"), "returncode": 0,
                        "pml_bytes": 1, "csv_bytes": 1}), \
                    patch.object(monitored_run, "_validate_canary", return_value=failed), \
                    patch.object(monitored_run, "reset") as reset:
                result = monitored_run._finish_capture(run_dir, monitored_run.PROCMON, pml)
        self.assertFalse(result["monitoring_validated"])
        self.assertTrue(result["write_monitor_invalid"])
        self.assertEqual(result["status"], "write_monitor_invalid")
        self.assertEqual(result["lifecycle_result"]["status"], "partial_render_unverified")
        self.assertEqual(result["goldenland_window_candidates"][0]["hwnd"], 99)
        self.assertFalse(result["external_writes_observed"]["census_performed"])
        reset.assert_called_once()

if __name__ == "__main__":
    unittest.main()
