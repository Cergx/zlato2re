"""User-assisted, run-scoped Procmon lifecycle for the disposable game copies."""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

from automation.disposable import ROOT, WORK, reset
from automation.goldenctl import _api, _image_path, _processes

PROCMON = ROOT / ".vendor/sysinternals-procmon/Procmon64.exe"
RUN_ID = re.compile(r"^\d{8}T\d{6}\.\d{6}Z-[0-9a-f]{8}$")
PROTECTED_ROOTS = tuple(os.path.normcase(os.path.abspath(p)) for p in (
    r"G:\ws\zlato2", r"E:\Games\zlato2", r"E:\Games\zlato22"))


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _write_manifest(path, manifest):
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def _read_manifest(run_dir):
    path = run_dir / "manifest.json"
    return path, json.loads(path.read_text(encoding="utf-8"))


def _procmon_processes():
    k = _api()
    return [(pid, _image_path(k, pid)) for pid, name, _ in _processes(k)
            if name.casefold() in {"procmon64.exe", "procmon.exe", "procmon64a.exe"}]


def _ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def _elevated_helper(path, executable, arguments, label):
    # Paths are fixed project-local paths without spaces; keep the batch command
    # transparent so the user can inspect the exact executable and arguments.
    command = ("try { $p=Start-Process -FilePath " + _ps_quote(executable) +
               " -ArgumentList " + _ps_quote(arguments) +
               " -Verb RunAs -PassThru -ErrorAction Stop; "
               "Write-Host (" + _ps_quote(label + " PID: ") + " + $p.Id) } "
               "catch { Write-Error $_; exit 1 }")
    path.write_text("@echo off\nsetlocal\npowershell.exe -NoProfile -NonInteractive -Command \"" +
                    command + "\"\nexit /b %errorlevel%\n", encoding="utf-8")


def prepare():
    if os.name != "nt":
        raise RuntimeError("monitored runtime requires Windows")
    if PROCMON.is_symlink():
        raise RuntimeError("project-local Procmon path must not be a symlink")
    procmon = PROCMON.resolve(strict=True)
    existing = _procmon_processes()
    if existing:
        raise RuntimeError(f"refusing ambiguous Procmon start; existing Procmon process(es): {existing}")
    if any(ch.isspace() for ch in str(procmon)):
        raise RuntimeError("project path contains whitespace; refusing an ambiguous elevated-helper command")

    run_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + os.urandom(4).hex()
    run_dir = ROOT / "runs" / run_id
    procmon_dir = run_dir / "procmon"
    procmon_dir.mkdir(parents=True, exist_ok=False)
    pml = procmon_dir / "capture.pml"
    start_helper = procmon_dir / "start-procmon-elevated.cmd"
    stop_helper = procmon_dir / "stop-procmon-elevated.cmd"
    start_arguments = f"-accepteula -backingfile {pml} -quiet -minimized /Runtime 1800"
    _elevated_helper(start_helper, procmon, start_arguments, "Procmon")
    _elevated_helper(stop_helper, procmon, "-terminate -quiet", "Procmon stop")
    manifest = {
        "run_id": run_id,
        "status": "awaiting_procmon_uac",
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "procmon": {"executable": str(procmon), "sha256": _sha256(procmon),
                    "expected_pml": str(pml), "baseline_processes": [],
                    "start_arguments": start_arguments},
        "scope": {"launcher": str(WORK / "dxwnd/dxwnd.exe"),
                  "game": str(WORK / "game/GoldenLand.exe"),
                  "protected_roots": list(PROTECTED_ROOTS)},
        "owned_processes": [],
        "cleanup": "not_started",
    }
    _write_manifest(run_dir / "manifest.json", manifest)
    print(json.dumps({"status": manifest["status"], "run_id": run_id,
                      "run_dir": str(run_dir), "helper_to_launch": str(start_helper),
                      "expected_procmon": str(procmon), "expected_pml": str(pml)}, indent=2))
    return run_id


def _run_dir(run_id):
    if not RUN_ID.fullmatch(run_id):
        raise RuntimeError("invalid run id")
    root = (ROOT / "runs").resolve(strict=True)
    candidate = root / run_id
    if candidate.is_symlink():
        raise RuntimeError("run directory must not be a symlink")
    run_dir = candidate.resolve(strict=True)
    if run_dir.parent != root or run_dir.name != run_id:
        raise RuntimeError("run directory must be a direct child of project runs/")
    return run_dir


def _verify_expected(manifest, run_dir):
    procmon_path = Path(manifest["procmon"]["executable"])
    expected_procmon = PROCMON
    pml_path = Path(manifest["procmon"]["expected_pml"])
    expected_pml = run_dir / "procmon/capture.pml"
    if expected_procmon.is_symlink() or procmon_path.absolute() != expected_procmon.absolute():
        raise RuntimeError("manifest Procmon executable is not the project-local approved binary")
    if pml_path.absolute() != expected_pml.absolute() or expected_pml.is_symlink():
        raise RuntimeError("manifest PML is not this run's exact, non-symlink capture path")
    procmon = expected_procmon.resolve(strict=True)
    pml = expected_pml.resolve(strict=True)
    if pml.parent != (run_dir / "procmon").resolve(strict=True):
        raise RuntimeError("PML resolved outside this run's Procmon directory")
    if _sha256(procmon) != manifest["procmon"]["sha256"]:
        raise RuntimeError("Procmon binary hash changed since prepare")
    return procmon, pml


def _capture_preflight(run_dir, pml):
    matches = _procmon_processes()
    expected = os.path.normcase(os.path.abspath(PROCMON))
    if len(matches) != 1 or matches[0][1] is None or os.path.normcase(os.path.abspath(matches[0][1])) != expected:
        raise RuntimeError(f"expected exactly one matching project-local Procmon process, found {matches}")
    from automation.lifecycle import active_procmon_capture
    proof = active_procmon_capture(run_dir, pml)
    if proof["pid"] != matches[0][0]:
        raise RuntimeError("active PML proof and Procmon process inventory disagree")
    return proof


def _manifest_process_ids(manifest):
    records = list(manifest.get("owned_processes", [])) + list(manifest.get("owned_process_tree", []))
    return sorted({int(row["pid"]) for row in records if row.get("pid")})


def _stop_capture(procmon, pid):
    active = _procmon_processes()
    same = [(p, path) for p, path in active if p == pid and path and
            os.path.normcase(os.path.abspath(path)) == os.path.normcase(str(procmon))]
    if not same:
        if any(p == pid for p, _ in active):
            raise RuntimeError("recorded Procmon PID now names a different image")
        return {"status": "already_stopped", "verified_absent": True}
    try:
        result = subprocess.run([str(procmon), "-terminate", "-quiet"], cwd=ROOT,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        return {"status": "stop_failed", "error": f"{type(exc).__name__}: {exc}"}
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        if all(p != pid for p, _ in _procmon_processes()):
            return {"status": "stopped", "returncode": result.returncode,
                    "stdout": result.stdout, "stderr": result.stderr}
        time.sleep(0.25)
    return {"status": "stop_failed", "returncode": result.returncode,
            "stdout": result.stdout, "stderr": result.stderr}


def _stop_preflight_capture(procmon):
    active = _procmon_processes()
    if not active:
        return {"status": "already_stopped", "verified_absent": True, "process_inventory": []}
    expected = os.path.normcase(os.path.abspath(procmon))
    owned = [(pid, path) for pid, path in active if path and
             os.path.normcase(os.path.abspath(path)) == expected]
    if len(active) != 1 or len(owned) != 1:
        return {"status": "not_stopped", "process_inventory": active,
                "matching_project_pids": [pid for pid, _ in owned]}
    result = _stop_capture(procmon, owned[0][0])
    result["process_inventory_before_stop"] = active
    if result["status"] == "stop_failed":
        result["process_inventory_after_stop"] = _procmon_processes()
    return result


def _stable_pml(pml):
    first = pml.stat().st_size
    time.sleep(1)
    second = pml.stat().st_size
    if first <= 0 or second != first:
        raise RuntimeError(f"PML is not stable after Procmon stop: {first} -> {second} bytes")
    return second


def _category(operation, detail):
    op = operation.casefold()
    detail = detail.casefold()
    if op.startswith("reg"):
        if op in {"regsetvalue", "regcreatekey", "regdeletevalue", "regdeletekey",
                  "regrenamekey", "regsetkeysecurity"}:
            return "REGISTRY_WRITE"
        if op.startswith(("regquery", "regopen", "regenum")):
            return "READ"
        return None
    if op in {"setdispositioninformationfile", "setdispositioninformationfileex", "deletefile"}:
        return "DELETE"
    if op in {"setrenameinformationfile", "setrenameinformationfileex"}:
        return "RENAME"
    if op in {"writefile", "setendoffileinformationfile", "setallocationinformationfile",
              "setbasicinformationfile", "flushbuffersfile"}:
        return "WRITE"
    if op == "createfile":
        if any(x in detail for x in ("disposition: create", "disposition: openif",
                                     "disposition: overwrite", "disposition: supersede")):
            return "CREATE"
        if "write" in detail or "delete" in detail:
            return "WRITE"
        return "READ"
    if op in {"readfile", "querydirectory", "queryinformationfile", "querybasicinformationfile",
              "querynetworkopeninformationfile", "queryeaFile".casefold(), "querysecurityfile"}:
        return "READ"
    return None


def _persistence(category, target):

    if category == "READ":
        return "read_only"
    if category == "REGISTRY_WRITE":
        return "persistent_registry_candidate"
    value = os.path.normcase(os.path.abspath(target)) if ":\\" in target else target.casefold()
    if any(value == root or value.startswith(root + os.sep) for root in PROTECTED_ROOTS):
        return "protected_authoritative_target"
    project_root = os.path.normcase(os.path.abspath(ROOT))
    if ":\\" in target and (value == project_root or value.startswith(project_root + os.sep)):
        return "project_workspace"
    temp_roots = [os.path.normcase(os.path.abspath(os.environ.get(k, "")))
                  for k in ("TEMP", "TMP") if os.environ.get(k)]
    if ":\\" in target and any(value == root or value.startswith(root + os.sep) for root in temp_roots):
        return "temporary_path_candidate"
    if "\\appdata\\local\\temp\\" in target.casefold():
        return "temporary_path_candidate"
    return "persistent_external_candidate"


def _analyze_csv(csv_path, manifest):
    pids = set(_manifest_process_ids(manifest))
    groups = {}
    row_count = 0
    with csv_path.open("r", encoding="utf-8-sig", newline="", errors="replace") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not {"PID", "Operation", "Path", "Result"}.issubset(reader.fieldnames):
            raise RuntimeError(f"unexpected Procmon CSV columns: {reader.fieldnames}")
        for row in reader:
            try:
                pid = int(row.get("PID", ""))
            except (TypeError, ValueError):
                continue
            if pid not in pids:
                continue
            operation = row.get("Operation", "")
            detail = row.get("Detail", "") or ""
            category = _category(operation, detail)
            if not category:
                continue
            row_count += 1
            process = row.get("Process Name", "")
            target = row.get("Path", "")
            result = row.get("Result", "")
            persistence = _persistence(category, target)
            key = (category, operation, pid, process, target, result, persistence)
            item = groups.get(key)
            timestamp = row.get("Time of Day", "")
            if item is None:
                item = groups[key] = {"category": category, "operation": operation, "pid": pid,
                                      "process": process, "target": target, "result": result,
                                      "persistence": persistence, "count": 0,
                                      "first_time": timestamp, "last_time": timestamp,
                                      "details": detail}
            item["count"] += 1
            item["last_time"] = timestamp
    return {"owned_pids": sorted(pids), "scope_verified": bool(pids),
            "classified_event_count": row_count, "targets": list(groups.values()),
            "analysis_limit": "Only recorded DXWnd/GoldenLand process-tree PIDs are included; unrelated Procmon events are excluded.",
            "persistent_registry_candidate_note": "PML records observed mutations, not prior registry values; do not roll back without a separately verified pre-run value."}


def _export_and_analyze(run_dir, procmon, pml, manifest):
    csv_path = run_dir / "procmon/events.csv"
    result = subprocess.run([str(procmon), "-openlog", str(pml), "-saveas", str(csv_path), "-quiet"],
                            cwd=run_dir, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, text=True, timeout=180, check=False)
    if result.returncode != 0 or not csv_path.is_file() or csv_path.stat().st_size == 0:
        raise RuntimeError(f"Procmon CSV export failed (exit={result.returncode}): {result.stderr or result.stdout}")
    analysis = _analyze_csv(csv_path, manifest)
    (run_dir / "procmon/analysis.json").write_text(json.dumps(analysis, indent=2) + "\n", encoding="utf-8")
    manifest["procmon_export"] = {"csv": str(csv_path), "returncode": result.returncode,
                                  "pml_bytes": pml.stat().st_size, "csv_bytes": csv_path.stat().st_size}
    manifest["external_writes_observed"] = analysis
    manifest["completed_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    manifest["status"] = "analysis_complete"
    _write_manifest(run_dir / "manifest.json", manifest)
    print(json.dumps({"status": manifest["status"], "run_id": manifest["run_id"],
                      "pml": str(pml), "csv": str(csv_path),
                      "analysis": str(run_dir / "procmon/analysis.json"),
                      "classified_event_count": analysis["classified_event_count"]}, indent=2))
    return analysis


def continue_run(run_id, timeout=90):
    run_dir = _run_dir(run_id)
    manifest_path, manifest = _read_manifest(run_dir)
    if manifest.get("run_id") != run_id:
        raise RuntimeError("run ID does not match manifest")
    procmon, pml = _verify_expected(manifest, run_dir)
    status = manifest.get("status")

    if status == "awaiting_procmon_uac":
        try:
            proof = _capture_preflight(run_dir, pml)
        except BaseException as exc:
            manifest["status"] = "capture_preflight_failed"
            manifest["capture_preflight_error"] = f"{type(exc).__name__}: {exc}"
            stop = _stop_preflight_capture(procmon)
            manifest["procmon_stop"] = stop
            if stop["status"] in {"not_stopped", "stop_failed"}:
                manifest["status"] = "capture_preflight_stop_unresolved"
                inventory = stop.get("process_inventory")
                if inventory is None:
                    inventory = stop.get("process_inventory_after_stop",
                                          stop.get("process_inventory_before_stop", []))
                _write_manifest(manifest_path, manifest)
                print(json.dumps({"status": manifest["status"], "run_id": run_id,
                                  "expected_pml": str(pml), "process_inventory": inventory,
                                  "matching_project_pids": stop.get("matching_project_pids"),
                                  "next": ("Do not run the all-instance stop helper. Inspect each Procmon UI's "
                                           "backing-file path; close only an instance whose path exactly matches "
                                           "this expected PML. If the mapping is uncertain, leave all instances "
                                           "running and report the inventory.")}, indent=2))
                return
            _write_manifest(manifest_path, manifest)
            raise RuntimeError(f"capture preflight failed; game launch refused: {exc}") from exc
        manifest["procmon_capture"] = proof
        manifest["status"] = "capture_verified"
        manifest["capture_verified_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        _write_manifest(manifest_path, manifest)
        lifecycle_attempted = False
        lifecycle_returned = False
        try:
            reset()
            from automation.lifecycle import run
            lifecycle_attempted = True
            run(timeout=timeout, run_dir=run_dir, procmon_pml=pml)
            lifecycle_returned = True
        except BaseException as exc:
            manifest_path, manifest = _read_manifest(run_dir)
            manifest["lifecycle_error"] = f"{type(exc).__name__}: {exc}"
        manifest_path, manifest = _read_manifest(run_dir)
        manifest["lifecycle_execution"] = {
            "attempted": lifecycle_attempted,
            "returned": lifecycle_returned,
            "runner_status": manifest.get("status"),
        }
        manifest["lifecycle_completed_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        proof = manifest.get("procmon_capture", proof)
        manifest["procmon_capture"] = proof
        manifest["status"] = "lifecycle_complete"
        _write_manifest(manifest_path, manifest)
        stop = _stop_capture(procmon, int(proof["pid"]))
        manifest["procmon_stop"] = stop
        if stop["status"] == "stop_failed":
            manifest["status"] = "awaiting_elevated_stop"
            _write_manifest(manifest_path, manifest)
            print(json.dumps({"status": manifest["status"], "run_id": run_id,
                              "helper_to_launch": manifest["procmon"]["stop_helper"],
                              "next": "Run the helper, confirm UAC, then reply готово."}, indent=2))
            return
        manifest["status"] = "procmon_stopped"
        _write_manifest(manifest_path, manifest)
    elif status == "awaiting_elevated_stop":
        active = _procmon_processes()
        if any(pid == int(manifest["procmon_capture"]["pid"]) for pid, _ in active):
            raise RuntimeError("Procmon is still active; run the prepared elevated stop helper first")
        manifest["procmon_stop"] = {"status": "stopped_by_user_helper", "verified_absent": True}
        manifest["status"] = "procmon_stopped"
        _write_manifest(manifest_path, manifest)
    elif status != "procmon_stopped":
        raise RuntimeError(f"run cannot continue from status {status!r}")

    try:
        _stable_pml(pml)
        analysis = _export_and_analyze(run_dir, procmon, pml, manifest)
    except BaseException as exc:
        manifest_path, manifest = _read_manifest(run_dir)
        manifest["postprocess_error"] = f"{type(exc).__name__}: {exc}"
        try:
            reset()
            manifest["disposable_reset_after_capture"] = "verified"
        except BaseException as reset_exc:
            manifest["reset_error"] = f"{type(reset_exc).__name__}: {reset_exc}"
        _write_manifest(manifest_path, manifest)
        raise
    try:
        reset()
    except BaseException as exc:
        manifest_path, manifest = _read_manifest(run_dir)
        manifest["status"] = "reset_failed"
        manifest["reset_error"] = f"{type(exc).__name__}: {exc}"
        _write_manifest(manifest_path, manifest)
        raise
    manifest_path, manifest = _read_manifest(run_dir)
    manifest["status"] = "complete"
    manifest["disposable_reset_after_capture"] = "verified"
    _write_manifest(manifest_path, manifest)
    print(json.dumps({"status": manifest["status"], "run_id": run_id,
                      "disposable_reset_after_capture": "verified",
                      "classified_event_count": analysis["classified_event_count"]}, indent=2))
