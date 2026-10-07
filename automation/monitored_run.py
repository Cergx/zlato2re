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
import sys
import time
import uuid

from automation.disposable import ROOT, WORK, reset
from automation.host_paths import immutable_input_roots, paths_overlap
from automation.goldenctl import _api, _image_path, _processes

PROCMON = ROOT / ".vendor/sysinternals-procmon/Procmon64.exe"

# --- capture guardrails -------------------------------------------------
# A full-system Procmon capture grows ~445 MB/min. On a 56 GB volume that is a
# real disk-exhaustion risk, and a capture that fills the disk can take the host
# down mid-experiment. Refuse to start below the floor, and always stop the
# capture on failure paths.
EXPORT_TIMEOUT_SECONDS = 900   # a full-system PML can take many minutes to convert
MIN_FREE_BYTES = 15 * 1024 ** 3          # 15 GB, per the overnight instruction


def _free_bytes(path):
    """Free space on the volume holding `path`, or None if unavailable.

    Uses an ABSOLUTE path: `shutil.disk_usage` raises on a relative path on
    Windows, which previously made this return None and turned the guardrail
    into a silent no-op.
    """
    try:
        import shutil
        # Walk UP to the first existing ancestor. A fresh run dir does not exist
        # yet, and a single `.parent` step from `runs/<id>/procmon` still lands
        # on a non-existent path -- which made disk_usage raise and the
        # fail-closed guardrail refuse EVERY capture.
        probe = Path(path).resolve()
        while not probe.exists() and probe.parent != probe:
            probe = probe.parent
        if not probe.exists():
            return {"error": f"no existing ancestor for {path}"}
        return int(shutil.disk_usage(str(probe)).free)
    except Exception as exc:
        return {"error": f"{type(exc).__name__}: {exc}"}


def assert_capture_headroom(path, min_free=MIN_FREE_BYTES):
    """Refuse a capture that could fill the disk. Returns the free bytes.

    FAILS CLOSED: if the free space cannot be determined the capture is
    refused. A guardrail that silently allows when it cannot measure is worse
    than no guardrail at all.
    """
    free = _free_bytes(path)
    if isinstance(free, dict):
        raise SystemExit(
            'REFUSING CAPTURE: free space could not be determined (%s). A guardrail '
            'that cannot measure must not allow a capture.' % free["error"])
    if free < min_free:
        raise SystemExit(
            'REFUSING CAPTURE: free space %.1f GB is below the %d GB floor at %s. '
            'Clean up runs/ first; do not start a capture that cannot finish.'
            % (free / 1024 ** 3, min_free // 1024 ** 3, path))
    return free


RUN_ID = re.compile(r"^\d{8}T\d{6}\.\d{6}Z-[0-9a-f]{8}$")
PROTECTED_ROOTS = tuple(str(path) for path in immutable_input_roots().values())


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _write_manifest(path, manifest):
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")



def _stage(manifest, stage, detail=None):
    """Record which stage the runner reached, so a failure names it.

    Previously a failure surfaced only as a bare `lifecycle_failed`, which cost a
    full investigation to attribute (it was actually an ImportError upstream).
    This stamps an explicit stage trail on every terminal transition.
    """
    trail = manifest.setdefault("stage_trail", [])
    entry = {"stage": stage, "utc": dt.datetime.now(dt.timezone.utc).isoformat()}
    if detail:
        entry["detail"] = str(detail)[:400]
    trail.append(entry)
    manifest["last_stage"] = stage
    return manifest


def _read_manifest(run_dir):
    path = run_dir / "manifest.json"
    return path, json.loads(path.read_text(encoding="utf-8"))


def _procmon_processes():
    k = _api()
    return [(pid, _image_path(k, pid)) for pid, name, _ in _processes(k)
            if name.casefold() in {"procmon64.exe", "procmon.exe", "procmon64a.exe"}]


def _ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def _elevated_helper(path, executable, arguments, label, launch_record=None, backing_pml=None):
    command = ("try { $p=Start-Process -FilePath " + _ps_quote(executable) +
               " -ArgumentList " + _ps_quote(arguments) +
               " -Verb RunAs -PassThru -ErrorAction Stop; ")
    if launch_record:
        record = ("$r=@{pid=$p.Id; launched_utc=[DateTime]::UtcNow.ToString('o'); executable=" +
                  _ps_quote(executable) + "; backing_pml=" + _ps_quote(backing_pml) + "}; " +
                  "$r | ConvertTo-Json -Compress | Set-Content -LiteralPath " +
                  _ps_quote(launch_record) + " -Encoding ASCII -NoNewline; ")
        command += record
    command += ("Write-Host (" + _ps_quote(label + " PID: ") + " + $p.Id) } "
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
    launch_record = procmon_dir / "launcher.json"
    start_arguments = f"-accepteula -backingfile {pml} -quiet -minimized /Runtime 1800"
    _elevated_helper(start_helper, procmon, start_arguments, "Procmon",
                     launch_record=launch_record, backing_pml=pml)
    _elevated_helper(stop_helper, procmon, "-terminate -quiet", "Procmon stop")
    manifest = {
        "run_id": run_id,
        "status": "awaiting_procmon_uac",
        "created_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "procmon": {"executable": str(procmon), "sha256": _sha256(procmon),
                    "expected_pml": str(pml), "launch_record": str(launch_record),
                    "baseline_processes": [], "start_arguments": start_arguments},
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
    procmon_dir = (run_dir / "procmon").resolve(strict=True)
    if expected_pml.exists():
        pml = expected_pml.resolve(strict=True)
        if pml.parent != procmon_dir:
            raise RuntimeError("PML resolved outside this run's Procmon directory")
    else:
        pml = expected_pml
    if _sha256(procmon) != manifest["procmon"]["sha256"]:
        raise RuntimeError("Procmon binary hash changed since prepare")
    return procmon, pml
def _verify_saved_capture(run_dir, manifest):
    procmon, pml = _verify_expected(manifest, run_dir)
    procmon_meta = manifest.get("procmon", {})
    capture = manifest.get("procmon_capture", {})
    capture_after = capture.get("post_cleanup", {})
    stop = manifest.get("procmon_stop", {})
    export = manifest.get("procmon_export", {})
    expected_pml = run_dir / "procmon/capture.pml"
    csv_path = run_dir / "procmon/events.csv"
    launcher_path = run_dir / "procmon/launcher.json"
    if (Path(procmon_meta.get("launch_record", "")).absolute() != launcher_path.absolute()
            or launcher_path.is_symlink() or not launcher_path.is_file()):
        raise RuntimeError("missing or unexpected run-local Procmon launcher record")
    launch = json.loads(launcher_path.read_text(encoding="ascii"))
    expected_image = os.path.normcase(os.path.abspath(procmon))
    expected_pml_name = os.path.normcase(os.path.abspath(expected_pml))
    if (int(launch.get("pid", -1)) != int(capture.get("pid", -2))
            or os.path.normcase(os.path.abspath(launch.get("executable", ""))) != expected_image
            or os.path.normcase(os.path.abspath(launch.get("backing_pml", ""))) != expected_pml_name):
        raise RuntimeError("launcher record does not bind the expected Procmon PID and PML")
    launched = dt.datetime.fromisoformat(launch["launched_utc"].replace("Z", "+00:00"))
    created = dt.datetime.fromisoformat(manifest["created_utc"])
    capture_verified = dt.datetime.fromisoformat(manifest["capture_verified_utc"])
    if not created <= launched <= capture_verified:
        raise RuntimeError("Procmon launch record falls outside this run's preflight interval")
    if (not capture.get("alive_after_startup_interval") or not capture.get("pml_exists")
            or not capture_after.get("alive_after_startup_interval") or not capture_after.get("pml_exists")
            or os.path.normcase(os.path.abspath(capture.get("pml", ""))) != expected_pml_name
            or os.path.normcase(os.path.abspath(capture.get("process_path", ""))) != expected_image
            or int(capture_after.get("pid", -1)) != int(capture.get("pid", -2))
            or os.path.normcase(os.path.abspath(capture_after.get("pml", ""))) != expected_pml_name):
        raise RuntimeError("saved active-capture evidence does not match this run's Procmon/PML")
    if stop.get("status") != "stopped" or stop.get("returncode") != 0 or stop.get("other_procmon_instances") != []:
        raise RuntimeError("saved Procmon stop evidence is not a clean, unambiguous stop")
    if (export.get("returncode") != 0
            or os.path.normcase(os.path.abspath(export.get("csv", ""))) !=
            os.path.normcase(os.path.abspath(csv_path))):
        raise RuntimeError("saved CSV export metadata does not bind to this run")
    if (pml.is_symlink() or csv_path.is_symlink() or not pml.is_file() or not csv_path.is_file()
            or pml.stat().st_size <= 0 or csv_path.stat().st_size <= 0
            or export.get("pml_bytes") != pml.stat().st_size
            or export.get("csv_bytes") != csv_path.stat().st_size):
        raise RuntimeError("saved PML/CSV files do not match their final export metadata")
    return {"valid": True, "procmon_pid": capture["pid"], "procmon": str(procmon),
            "pml": str(pml), "csv": str(csv_path), "pml_bytes": pml.stat().st_size,
            "csv_bytes": csv_path.stat().st_size}




def _capture_preflight(run_dir, pml, manifest):
    matches = _procmon_processes()
    expected = os.path.normcase(os.path.abspath(PROCMON))
    if len(matches) != 1 or matches[0][1] is None or os.path.normcase(os.path.abspath(matches[0][1])) != expected:
        raise RuntimeError(f"expected exactly one matching project-local Procmon process, found {matches}")
    if manifest["procmon"].get("baseline_processes") != []:
        raise RuntimeError("Procmon was present in the pre-launch baseline")
    record_path = run_dir / "procmon/launcher.json"
    if (Path(manifest["procmon"].get("launch_record", "")).absolute() != record_path.absolute()
            or record_path.is_symlink() or not record_path.is_file()):
        raise RuntimeError("missing or unexpected run-local Procmon launcher record")
    record = json.loads(record_path.read_text(encoding="ascii"))
    pid, image = matches[0]
    if int(record.get("pid", -1)) != pid:
        raise RuntimeError(f"Procmon PID does not match launcher record: {pid} != {record.get('pid')}")
    if (os.path.normcase(os.path.abspath(record.get("executable", ""))) != expected or
            os.path.normcase(os.path.abspath(record.get("backing_pml", ""))) !=
            os.path.normcase(os.path.abspath(pml))):
        raise RuntimeError("launcher record names a different Procmon image or PML")
    created = dt.datetime.fromisoformat(manifest["created_utc"])
    launched = dt.datetime.fromisoformat(record["launched_utc"])
    if launched < created:
        raise RuntimeError("recorded Procmon launch predates this run")
    from automation.lifecycle import active_procmon_capture
    proof = active_procmon_capture(run_dir, pml, expected_pid=pid)
    if proof["pid"] != pid:
        raise RuntimeError("active PML proof and Procmon process inventory disagree")
    proof["launcher_record"] = str(record_path)
    proof["launched_utc"] = record["launched_utc"]
    return proof


def _manifest_process_ids(manifest):
    records = list(manifest.get("owned_processes", [])) + list(manifest.get("owned_process_tree", []))
    return sorted({int(row["pid"]) for row in records if row.get("pid")})


def _stop_capture(procmon, pid):
    active = _procmon_processes()
    matching_pid = [(p, path) for p, path in active if p == pid]
    if not matching_pid:
        return {"status": "already_stopped", "verified_absent": True,
                "process_inventory": active}
    expected = os.path.normcase(os.path.abspath(procmon))
    if (len(active) != 1 or len(matching_pid) != 1 or not matching_pid[0][1] or
            os.path.normcase(os.path.abspath(matching_pid[0][1])) != expected):
        return {"status": "stop_failed", "reason": "refusing all-instance termination with ambiguous Procmon inventory",
                "process_inventory": active}
    # Procmon runs ELEVATED (the harness launches it via -Verb RunAs), so an
    # unelevated `-terminate` silently fails to stop it and the PML keeps
    # growing. Verified on this host: elevated `taskkill /PID <pid> /F` works,
    # the unelevated `-terminate` does not. Escalate rather than leaving a
    # capture running between experiments.
    result = None
    escalate = ""
    try:
        result = subprocess.run([str(procmon), "-terminate", "-quiet"], cwd=ROOT,
                                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, timeout=30, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        result = None
        escalate = f"unelevated terminate raised {type(exc).__name__}: {exc}"

    if result is not None:
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline:
            if all(p != pid for p, _ in _procmon_processes()):
                return {"status": "stopped", "returncode": result.returncode,
                        "stdout": result.stdout, "stderr": result.stderr,
                        "method": "unelevated_terminate",
                        "other_procmon_instances": _procmon_processes()}
            time.sleep(0.25)

    # escalate: elevated taskkill, verified to work on this host
    try:
        tk = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             f"Start-Process taskkill.exe -ArgumentList '/PID {pid} /F' -Verb RunAs "
             f"-Wait -ErrorAction SilentlyContinue"],
            cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE, text=True, timeout=60, check=False)
        escalate += f" | elevated taskkill rc={tk.returncode}"
    except (OSError, subprocess.SubprocessError) as exc:
        escalate += f" | elevated taskkill raised {type(exc).__name__}: {exc}"
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        remaining = _procmon_processes()
        if all(p != pid for p, _ in remaining):
            return {"status": "stopped", "method": "elevated_taskkill",
                    "escalation": escalate, "other_procmon_instances": remaining}
        time.sleep(0.25)
    return {"status": "stop_failed", "escalation": escalate,
            "returncode": result.returncode if result else None,
            "stdout": result.stdout if result else None,
            "stderr": result.stderr if result else None,
            "process_inventory": _procmon_processes()}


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


def _category(operation, detail):
    op = operation.casefold()
    detail = detail.casefold()
    if op == "regcreatekey":
        if "reg_opened_existing_key" in detail:
            return "READ"
        if "reg_created_new_key" in detail:
            return "REGISTRY_CREATE"
        return "REGISTRY_CREATE_OPEN"
    if op in {"regdeletevalue", "regdeletekey"}:
        return "REGISTRY_DELETE"
    if op == "regsetvalue":
        return "REGISTRY_SET"
    if op == "regrenamekey":
        return "REGISTRY_RENAME"
    if op == "regsetkeysecurity":
        return "REGISTRY_SECURITY"
    if op.startswith("reg"):
        if op.startswith(("regquery", "regopen", "regenum")):
            return "READ"
        return None
    if op in {"setdispositioninformationfile", "setdispositioninformationfileex"}:
        return "DISPOSITION"
    if op.startswith("delete"):
        return "DELETE"
    if op in {"setrenameinformationfile", "setrenameinformationfileex"}:
        return "RENAME"
    if op in {"writefile", "setendoffileinformationfile", "setallocationinformationfile",
              "setbasicinformationfile", "flushbuffersfile"}:
        return "WRITE"
    if op == "createfile":
        disposition = re.search(r"disposition:\s*([^,]+)", detail)
        open_result = re.search(r"openresult:\s*([^,]+)", detail)
        disposition = disposition.group(1).strip() if disposition else ""
        open_result = open_result.group(1).strip() if open_result else ""
        if disposition == "create":
            return "CREATE"
        if disposition == "openif":
            if open_result == "created":
                return "CREATE"
            return "READ" if open_result == "opened" else "CREATE_OPEN"
        if disposition in {"overwrite", "supersede"}:
            return "CREATE" if open_result == "created" else "WRITE"
        return "READ"
    if op in {"readfile", "querydirectory", "queryinformationfile", "querybasicinformationfile",
              "querynetworkopeninformationfile", "queryeafile", "querysecurityfile"}:
        return "READ"
    return None


def _under(path, root):
    if not path or not root:
        return False
    target = os.path.normcase(os.path.abspath(path))
    base = os.path.normcase(os.path.abspath(root))
    return target == base or target.startswith(base + os.sep)


def _scope(target, isolated_paths=None):
    value = target.replace("/", "\\").casefold()
    if value.rsplit("\\", 1)[-1] in {"$logfile", "$mft", "$bitmap", "$boot", "$secure",
                                     "$extend", "$usnjrnl"}:
        return "FILESYSTEM_METADATA"
    for prefixes, category in (
        (("hkcu\\", "hkey_current_user\\", "\\registry\\user\\"), "HKCU"),
        (("hklm\\", "hkey_local_machine\\", "\\registry\\machine\\"), "HKLM"),
        (("hku\\", "hkey_users\\"), "HKU"),
        (("hkcr\\", "hkey_classes_root\\"), "HKCR"),
        (("hkcc\\", "hkey_current_config\\"), "HKCC"),
    ):
        if value.startswith(prefixes):
            return category
    for category, root in (isolated_paths or {}).items():
        if _under(target, root):
            return category
    if _under(target, WORK):
        return "DISPOSABLE_TREE"
    if _under(target, ROOT):
        return "PROJECT_LOCAL"
    for key in ("TEMP", "TMP"):
        if os.environ.get(key) and _under(target, os.environ[key]):
            return "TEMP"
    if "\\appdata\\local\\temp\\" in value:
        return "TEMP"
    if os.environ.get("LOCALAPPDATA") and _under(target, os.environ["LOCALAPPDATA"]):
        return "APPDATA_LOCAL"
    if os.environ.get("APPDATA") and _under(target, os.environ["APPDATA"]):
        return "APPDATA_ROAMING"
    if "\\appdata\\roaming\\" in value:
        return "APPDATA_ROAMING"
    if os.environ.get("PROGRAMDATA") and _under(target, os.environ["PROGRAMDATA"]):
        return "PROGRAMDATA"
    return "OTHER"


def _protected_target(target):
    return any(paths_overlap(target, root) for root in PROTECTED_ROOTS)


def _timed_action(name, action):
    started_utc = dt.datetime.now(dt.timezone.utc)
    started_local = dt.datetime.now().astimezone()
    started_ns = time.perf_counter_ns()
    try:
        result = action()
    except Exception as exc:
        ended_ns = time.perf_counter_ns()
        ended_local = dt.datetime.now().astimezone()
        ended_utc = dt.datetime.now(dt.timezone.utc)
        return {"name": name, "success": False, "error": f"{type(exc).__name__}: {exc}",
                "utc_start": started_utc.isoformat(), "utc_end": ended_utc.isoformat(),
                "local_start": started_local.isoformat(), "local_end": ended_local.isoformat(),
                "monotonic_start_ns": started_ns, "monotonic_end_ns": ended_ns}, None
    ended_ns = time.perf_counter_ns()
    ended_local = dt.datetime.now().astimezone()
    ended_utc = dt.datetime.now(dt.timezone.utc)
    return {"name": name, "success": True,
            "utc_start": started_utc.isoformat(), "utc_end": ended_utc.isoformat(),
            "local_start": started_local.isoformat(), "local_end": ended_local.isoformat(),
            "monotonic_start_ns": started_ns, "monotonic_end_ns": ended_ns}, result


def _emit_canary(run_dir):
    procmon_dir = run_dir / "procmon"
    token = uuid.uuid4().hex
    path = procmon_dir / f"canary-{token}.txt"
    marker = f"zlato2re-procmon-canary:{token}\n".encode("ascii")
    actions = []
    descriptor = None
    created = False
    error = None

    def record(name, action):
        nonlocal error
        item, result = _timed_action(name, action)
        actions.append(item)
        if not item["success"]:
            error = item["error"]
        return result if item["success"] else None

    try:
        descriptor = record("create", lambda: os.open(
            path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0), 0o600))
        created = descriptor is not None
        if created:
            written = record("write", lambda: os.write(descriptor, marker))
            if written != len(marker):
                error = f"short canary write: {written} of {len(marker)} bytes"
            record("close", lambda: os.close(descriptor))
            if actions[-1]["success"]:
                descriptor = None
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    finally:
        if descriptor is not None:
            record("cleanup_close", lambda: os.close(descriptor))
            descriptor = None
        if created and path.exists():
            record("delete", path.unlink)

    successful = {item["name"] for item in actions if item["success"]}
    emitted = created and not path.exists() and error is None and {"create", "write", "delete"} <= successful
    return {"path": str(path), "token": token, "marker_sha256": hashlib.sha256(marker).hexdigest(),
            "process": Path(sys.executable).name, "pid": os.getpid(), "emitted": emitted,
            "error": error, "expected_actions": ["create", "write", "delete"],
            "actions": actions}


def _parse_procmon_time(value):
    value = (value or "").strip()
    if "," in value:
        clock, fraction = value.rsplit(",", 1)
    elif "." in value:
        clock, fraction = value.rsplit(".", 1)
    else:
        clock, fraction = value, ""
    clock = clock.strip()
    try:
        parsed = dt.datetime.strptime(clock, "%H:%M:%S")
    except ValueError:
        parsed = dt.datetime.strptime(clock, "%I:%M:%S %p")
    if fraction and not fraction.isdigit():
        raise ValueError(f"invalid Procmon fractional time: {value!r}")
    microsecond = int((fraction + "000000")[:6]) if fraction else 0
    return parsed.time().replace(microsecond=microsecond)


def _event_in_action_window(value, action):
    try:
        event_time = _parse_procmon_time(value)
        start = dt.datetime.fromisoformat(action["local_start"])
        end = dt.datetime.fromisoformat(action["local_end"])
    except (KeyError, TypeError, ValueError):
        return False
    event = dt.datetime.combine(start.date(), event_time, tzinfo=start.tzinfo)
    if event < start - dt.timedelta(hours=12):
        event += dt.timedelta(days=1)
    elif event > end + dt.timedelta(hours=12):
        event -= dt.timedelta(days=1)
    tolerance = dt.timedelta(milliseconds=50)
    return start - tolerance <= event <= end + tolerance


def _delete_related_event(row):
    operation = row.get("Operation", "").casefold()
    detail = (row.get("Detail") or "").casefold()
    return (
        operation.startswith("delete")
        or operation in {"setdispositioninformationfile", "setdispositioninformationfileex"}
        or operation in {"cleanup", "closefile"} and "delete" in detail
    )


def _validate_canary(csv_path, canary):
    canary_path = Path(canary.get("path", ""))
    required = {"Time of Day", "Process Name", "PID", "Operation", "Path", "Result", "Detail"}
    observed = {"create": [], "write": [], "delete_related": []}
    base = {"valid": False, "path": canary.get("path"), "pid": canary.get("pid"),
            "process": canary.get("process"), "observed": observed,
            "missing": ["create", "write"], "final_file_exists": canary_path.exists()}
    if not _under(str(canary_path), str(Path(csv_path).parent)):
        return {**base, "reason": "canary path is outside the exported Procmon directory"}
    if not canary.get("emitted"):
        return {**base, "reason": "canary create/write/delete stimulus was not completed"}
    if base["final_file_exists"]:
        return {**base, "reason": "canary path still exists after the stimulus"}
    actions = {item["name"]: item for item in canary.get("actions", []) if item.get("success")}
    expected_path = os.path.normcase(os.path.abspath(canary["path"]))
    try:
        with csv_path.open("r", encoding="utf-8-sig", newline="", errors="replace") as stream:
            reader = csv.DictReader(stream)
            if not reader.fieldnames or not required.issubset(reader.fieldnames):
                return {**base, "reason": f"unexpected Procmon CSV columns: {reader.fieldnames}"}
            for row in reader:
                try:
                    if int(row.get("PID", "")) != int(canary["pid"]):
                        continue
                except (TypeError, ValueError):
                    continue
                if (row.get("Process Name", "").casefold() != canary["process"].casefold() or
                        os.path.normcase(os.path.abspath(row.get("Path", ""))) != expected_path or
                        row.get("Result", "").casefold() != "success"):
                    continue
                operation = row.get("Operation", "").casefold()
                event_name = ("create" if operation == "createfile" and
                              _category(row.get("Operation", ""), row.get("Detail", "")) == "CREATE" else
                              "write" if operation == "writefile" else
                              "delete_related" if _delete_related_event(row) else None)
                action_name = "delete" if event_name == "delete_related" else event_name
                if (event_name in observed and action_name in actions and
                        _event_in_action_window(row.get("Time of Day", ""), actions[action_name])):
                    observed[event_name].append({"time": row.get("Time of Day"),
                                                 "operation": row.get("Operation"),
                                                 "path": row.get("Path"),
                                                 "result": row.get("Result"),
                                                 "detail": row.get("Detail")})
    except OSError as exc:
        return {**base, "reason": f"{type(exc).__name__}: {exc}"}
    missing = [name for name in ("create", "write") if not observed[name]]
    return {**base, "valid": not missing, "observed": observed, "missing": missing,
            "reason": None if not missing else "successful canary create/open or write event absent"}




def _state_at_analysis(target, category, operation):
    if category.startswith("REGISTRY_"):
        if os.name != "nt":
            return "unknown"
        import winreg
        value = target.replace("/", "\\")
        aliases = {
            "HKCU": winreg.HKEY_CURRENT_USER, "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
            "HKLM": winreg.HKEY_LOCAL_MACHINE, "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
            "HKU": winreg.HKEY_USERS, "HKEY_USERS": winreg.HKEY_USERS,
            "HKCR": winreg.HKEY_CLASSES_ROOT, "HKEY_CLASSES_ROOT": winreg.HKEY_CLASSES_ROOT,
            "HKCC": winreg.HKEY_CURRENT_CONFIG, "HKEY_CURRENT_CONFIG": winreg.HKEY_CURRENT_CONFIG,
        }
        hive, separator, subkey = value.partition("\\")
        root = aliases.get(hive.upper())
        if root is None and value.casefold().startswith("\\registry\\machine\\"):
            root, subkey, separator = winreg.HKEY_LOCAL_MACHINE, value[len("\\Registry\\Machine\\"):], "\\"
        elif root is None and value.casefold().startswith("\\registry\\user\\"):
            root, subkey, separator = winreg.HKEY_USERS, value[len("\\Registry\\User\\"):], "\\"
        if root is None:
            return "unknown"

        def missing(exc):
            return isinstance(exc, FileNotFoundError) or getattr(exc, "winerror", None) in {2, 3}

        if operation.casefold() in {"regsetvalue", "regdeletevalue"}:
            if "\\deviceinstances\\" in subkey.casefold() or "\\device\\" in subkey.casefold():
                return "unknown"
            key_path, _, value_name = subkey.rpartition("\\")
            try:
                with winreg.OpenKey(root, key_path, 0, winreg.KEY_READ) as key:
                    winreg.QueryValueEx(key, value_name)
                    return "present"
            except OSError as exc:
                if not missing(exc):
                    return "unknown"
                try:
                    with winreg.OpenKey(root, subkey, 0, winreg.KEY_READ):
                        return "unknown"
                except OSError as key_exc:
                    return "absent" if missing(key_exc) else "unknown"
        try:
            with winreg.OpenKey(root, subkey if separator else "", 0, winreg.KEY_READ):
                return "present"
        except OSError as exc:
            return "absent" if missing(exc) else "unknown"
    if _scope(target) == "FILESYSTEM_METADATA":
        return "unknown"
    if not Path(target).is_absolute() or target.casefold().startswith(("\\device\\", "\\??\\")):
        return "unknown"
    try:
        return "present" if Path(target).exists() else "absent"
    except OSError:
        return "unknown"


def _analyze_csv(csv_path, manifest):
    pids = set(_manifest_process_ids(manifest))
    groups = {}
    scope_counts = {name: 0 for name in ("DISPOSABLE_TREE", "PROJECT_LOCAL", "TEMP",
                                         "APPDATA_LOCAL", "APPDATA_ROAMING", "PROGRAMDATA",
                                         "HKCU", "HKLM", "HKU", "HKCR", "HKCC",
                                         "FILESYSTEM_METADATA", "OTHER")}
    mutation_count = read_count = 0
    category_counts = {}
    with csv_path.open("r", encoding="utf-8-sig", newline="", errors="replace") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or not {"PID", "Operation", "Path", "Result"}.issubset(reader.fieldnames):
            raise RuntimeError(f"unexpected Procmon CSV columns: {reader.fieldnames}")
        for row in reader:
            try:
                pid = int(row.get("PID", ""))
            except (TypeError, ValueError):
                continue
            if pid not in pids or row.get("Result", "").casefold() != "success":
                continue
            operation = row.get("Operation", "")
            detail = row.get("Detail", "") or ""
            category = _category(operation, detail)
            if category == "READ":
                read_count += 1
                continue
            if category not in {"CREATE", "CREATE_OPEN", "WRITE", "DELETE", "RENAME",
                                "DISPOSITION", "REGISTRY_CREATE", "REGISTRY_CREATE_OPEN",
                                "REGISTRY_SET", "REGISTRY_DELETE", "REGISTRY_RENAME", "REGISTRY_SECURITY"}:
                continue
            process = row.get("Process Name", "")
            target = row.get("Path", "")
            isolated = manifest.get("runtime_environment", {}).get("isolated_paths", {})
            scope = _scope(target, isolated)
            protected = _protected_target(target)
            key = (category, scope, operation, pid, process, target, protected)
            timestamp = row.get("Time of Day", "")
            item = groups.get(key)
            if item is None:
                item = groups[key] = {"category": category, "scope": scope,
                                      "operation": operation, "pid": pid, "process": process,
                                      "target": target, "result": row.get("Result"),
                                      "protected_authoritative_target": protected, "count": 0,
                                      "first_time": timestamp, "last_time": timestamp,
                                      "details": detail}
            item["count"] += 1
            item["last_time"] = timestamp
            scope_counts[scope] += 1
            category_counts[category] = category_counts.get(category, 0) + 1
            mutation_count += 1
    targets = list(groups.values())
    for item in targets:
        item["state_at_analysis"] = _state_at_analysis(
            item["target"], item["category"], item["operation"])
    return {"census_performed": True, "owned_pids": sorted(pids), "scope_verified": bool(pids),
            "classified_event_count": mutation_count, "category_counts": category_counts,
            "read_event_count_ignored": read_count, "scope_counts": scope_counts, "targets": targets,
            "analysis_limit": ("Successful mutating events only, limited to recorded DXWnd/GoldenLand process-tree PIDs. "
                               "Target states are checks at analysis time, not a pre-reset or pre-run baseline; file "
                               "state was checked after disposable reset. Registry presence is reported only when "
                               "the event path identifies a value or key unambiguously; volume metadata remains unknown.")}


def _export_csv(run_dir, procmon, pml):
    csv_path = run_dir / "procmon/events.csv"
    if csv_path.exists():
        raise RuntimeError(f"refusing to overwrite existing Procmon export: {csv_path}")
    # `-openlog` starts a Procmon GUI process that does NOT reliably exit when the
    # export finishes. Observed twice: a completed-but-slow export left an
    # elevated Procmon still capturing. So the spawned process is tracked and
    # stopped in a finally block, whatever happens.
    spawned_before = {pid for pid, _ in _procmon_processes()}
    result = None
    try:
        result = subprocess.run([str(procmon), "-openlog", str(pml), "-saveas", str(csv_path),
                                 "-accepteula", "-quiet"],
                                cwd=run_dir, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True, timeout=EXPORT_TIMEOUT_SECONDS,
                                check=False)
    finally:
        spawned_after = [(pid, path) for pid, path in _procmon_processes()
                         if pid not in spawned_before]
        cleanup = []
        for pid, _ in spawned_after:
            cleanup.append({"pid": pid, **_stop_capture(procmon, pid)})
        manifest = run_dir / "manifest.json"
        if cleanup and manifest.is_file():
            data = json.loads(manifest.read_text(encoding="utf-8"))
            data["procmon_export_cleanup"] = cleanup
            manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    if result is None:
        raise RuntimeError("Procmon CSV export timed out or was interrupted")
    if result.returncode != 0 or not csv_path.is_file() or csv_path.stat().st_size == 0:
        raise RuntimeError(f"Procmon CSV export failed (exit={result.returncode}): {result.stderr or result.stdout}")
    return {"csv": str(csv_path), "returncode": result.returncode,
            "timeout_seconds": EXPORT_TIMEOUT_SECONDS,
            "pml_bytes": pml.stat().st_size, "csv_bytes": csv_path.stat().st_size}


def _finish_capture(run_dir, procmon, pml):
    manifest_path, manifest = _read_manifest(run_dir)
    proof = manifest.get("procmon_capture", {})
    stop = _stop_capture(procmon, int(proof.get("pid", 0)))
    manifest["procmon_stop"] = stop
    analysis = None
    analyze_after_reset = False
    if stop["status"] not in {"stopped", "already_stopped"}:
        manifest["postprocess_error"] = stop.get("reason", "Procmon did not stop cleanly")
        manifest["monitoring_validated"] = False
        manifest["write_monitor_invalid"] = True
        manifest["external_writes_observed"] = {
            "census_performed": False, "reason": "capture could not be safely stopped"}
    else:
        manifest["status"] = "procmon_stopped"
        _stage(manifest, "procmon_stopped")
        _write_manifest(manifest_path, manifest)
        try:
            exported = _export_csv(run_dir, procmon, pml)
            manifest["procmon_export"] = exported
            binding = _verify_saved_capture(run_dir, manifest)
            manifest["procmon_saved_capture_binding"] = binding
            validation = _validate_canary(Path(exported["csv"]), manifest.get("canary", {}))
            manifest["canary_validation"] = validation
            manifest["monitoring_validated"] = bool(validation["valid"])
            manifest["write_monitor_invalid"] = not bool(validation["valid"])
            analyze_after_reset = bool(validation["valid"])
            if not validation["valid"]:
                manifest["external_writes_observed"] = {
                    "census_performed": False, "reason": validation["reason"]}
        except Exception as exc:
            manifest["monitoring_validated"] = False
            manifest["write_monitor_invalid"] = True
            manifest["postprocess_error"] = f"{type(exc).__name__}: {exc}"
            manifest["external_writes_observed"] = {
                "census_performed": False, "reason": manifest["postprocess_error"]}

    try:
        reset()
        manifest["disposable_reset_after_capture"] = "verified"
    except Exception as exc:
        manifest["disposable_reset_after_capture"] = "failed"
        manifest["reset_error"] = f"{type(exc).__name__}: {exc}"
    if analyze_after_reset:
        try:
            analysis = _analyze_csv(Path(manifest["procmon_export"]["csv"]), manifest)
            analysis["state_checked_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
            (run_dir / "procmon/analysis.json").write_text(
                json.dumps(analysis, indent=2) + "\n", encoding="utf-8")
            manifest["external_writes_observed"] = analysis
        except Exception as exc:
            manifest["census_error"] = f"{type(exc).__name__}: {exc}"
            manifest["external_writes_observed"] = {
                "census_performed": False, "reason": manifest["census_error"]}
    lifecycle = manifest.get("lifecycle_result", {})
    if manifest.get("reset_error"):
        manifest["status"] = "reset_failed"
    elif not manifest.get("monitoring_validated"):
        manifest["status"] = "write_monitor_invalid"
    elif lifecycle.get("status") == "failed":
        manifest["status"] = "lifecycle_failed"
        _stage(manifest, "lifecycle_failed")
    elif lifecycle.get("status") == "partial_render_unverified":
        manifest["status"] = "partial_render_unverified"
        _stage(manifest, "partial_render_unverified")
    elif lifecycle.get("status") == "not_started":
        manifest["status"] = "lifecycle_not_started"
        _stage(manifest, "lifecycle_not_started")
    elif lifecycle.get("status") == "complete":
        manifest["status"] = "complete"
        _stage(manifest, "complete")
    else:
        manifest["status"] = "lifecycle_failed"
    manifest["completed_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    _write_manifest(manifest_path, manifest)
    print(json.dumps({"status": manifest["status"], "run_id": manifest["run_id"],
                      "lifecycle_status": lifecycle.get("status"),
                      "monitoring_validated": manifest.get("monitoring_validated"),
                      "write_monitor_invalid": manifest.get("write_monitor_invalid"),
                      "disposable_reset_after_capture": manifest.get("disposable_reset_after_capture"),
                      "classified_event_count": (analysis or {}).get("classified_event_count")}, indent=2))
    return manifest


def reanalyze_retained_run(run_id):
    run_dir = _run_dir(run_id)
    manifest_path, manifest = _read_manifest(run_dir)
    if manifest.get("run_id") != run_id:
        raise RuntimeError("run ID does not match manifest")
    binding = _verify_saved_capture(run_dir, manifest)
    validation = _validate_canary(Path(binding["csv"]), manifest.get("canary", {}))
    if "initial_canary_validation" not in manifest:
        manifest["initial_canary_validation"] = manifest.get("canary_validation")
    manifest["procmon_saved_capture_binding"] = binding
    manifest["canary_validation"] = validation
    manifest["monitoring_validated"] = bool(validation["valid"])
    manifest["write_monitor_invalid"] = not bool(validation["valid"])
    manifest["retained_reanalysis_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
    if validation["valid"]:
        analysis = _analyze_csv(Path(binding["csv"]), manifest)
        analysis["state_checked_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        (run_dir / "procmon/analysis.json").write_text(
            json.dumps(analysis, indent=2) + "\n", encoding="utf-8")
        manifest["external_writes_observed"] = analysis
        lifecycle = manifest.get("lifecycle_result", {}).get("status")
        if manifest.get("disposable_reset_after_capture") == "failed":
            manifest["status"] = "reset_failed"
        elif lifecycle == "partial_render_unverified":
            manifest["status"] = "partial_render_unverified"
        elif lifecycle == "complete":
            manifest["status"] = "complete"
        elif lifecycle == "failed":
            manifest["status"] = "lifecycle_failed"
    else:
        manifest["external_writes_observed"] = {
            "census_performed": False, "reason": validation["reason"]}
        manifest["status"] = "write_monitor_invalid"
    _write_manifest(manifest_path, manifest)
    result = {"run_id": run_id, "status": manifest["status"],
              "monitoring_validated": manifest["monitoring_validated"],
              "canary_validation": validation,
              "classified_event_count": manifest.get("external_writes_observed", {}).get(
                  "classified_event_count")}
    print(json.dumps(result, indent=2))
    return manifest


def continue_run(run_id, timeout=90):
    run_dir = _run_dir(run_id)
    manifest_path, manifest = _read_manifest(run_dir)
    if manifest.get("run_id") != run_id:
        raise RuntimeError("run ID does not match manifest")
    procmon, pml = _verify_expected(manifest, run_dir)
    status = manifest.get("status")

    if status == "awaiting_procmon_uac":
        try:
            proof = _capture_preflight(run_dir, pml, manifest)
        except Exception as exc:
            manifest["status"] = "capture_preflight_failed"
            _stage(manifest, "capture_preflight_failed")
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
                                  "next": "Do not terminate an ambiguous Procmon inventory; inspect the exact backing-file mapping."},
                                 indent=2))
                return
            _write_manifest(manifest_path, manifest)
            raise RuntimeError(f"capture preflight failed; game launch refused: {exc}") from exc
        manifest["procmon_capture"] = proof
        manifest["status"] = "capture_verified"
        _stage(manifest, "capture_verified")
        manifest["capture_verified_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        manifest["canary"] = _emit_canary(run_dir)
        _write_manifest(manifest_path, manifest)
    assert_capture_headroom(run_dir)
    lifecycle_attempted = lifecycle_returned = False
    try:
        reset()
        from automation.lifecycle import run
        lifecycle_attempted = True
        run(timeout=timeout, run_dir=run_dir, procmon_pml=pml)
        lifecycle_returned = True
    except Exception as exc:
        manifest_path, manifest = _read_manifest(run_dir)
        manifest["lifecycle_error"] = f"{type(exc).__name__}: {exc}"
        manifest_path, manifest = _read_manifest(run_dir)
        runner_status = manifest.get("status")
        lifecycle_status = ("failed" if lifecycle_attempted and runner_status == "capture_verified"
                            else "not_started" if not lifecycle_attempted and runner_status == "capture_verified"
                            else runner_status)
        manifest["lifecycle_execution"] = {
            "attempted": lifecycle_attempted, "returned": lifecycle_returned,
            "runner_status": runner_status}
        manifest["lifecycle_result"] = {
            "status": lifecycle_status, "runner_manifest_status": runner_status,
            "error": manifest.get("lifecycle_error")}
        manifest["lifecycle_completed_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        _write_manifest(manifest_path, manifest)
        _finish_capture(run_dir, procmon, pml)
        return

    if status == "awaiting_elevated_stop":
        active = _procmon_processes()
        if any(pid == int(manifest["procmon_capture"]["pid"]) for pid, _ in active):
            raise RuntimeError("Procmon is still active; run the prepared elevated stop helper first")
        manifest["procmon_stop"] = {"status": "stopped_by_user_helper", "verified_absent": True}
        manifest["status"] = "procmon_stopped"
        _write_manifest(manifest_path, manifest)
        _finish_capture(run_dir, procmon, pml)
        return
    raise RuntimeError(f"run cannot continue from status {status!r}")
