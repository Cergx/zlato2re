from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path

parser = argparse.ArgumentParser()
parser.add_argument(
    "--project-name",
    choices=("srv_p3", "host_action_full", "host_dialogue", "cli_p"),
    default="srv_p3",
)
parser.add_argument(
    "--script-name",
    choices=("DispatchDump.java", "FuncAt.java", "CoreFieldRefs.java", "VtableSlotDump.java", "ServerCallbackProviderRefs.java", "GlobalDataRefs.java", "MaskSlotCallers.java", "CallersOf.java", "CreateAndDump.java", "ListingAt.java", "FindVirtCall.java", "FindVtableSlots.java", "FindCmpPair.java", "XrefDump.java"),
    default="DispatchDump.java",
)
parser.add_argument("--run-id", default="iteration862-tooling-recovery")
parser.add_argument("--address", default="0x14031B64")
parser.add_argument("--additional-address", action="append", default=[], help="Run the same script at another VA in the same headless session; repeat up to seven times")
parser.add_argument("--offline-verify-original-logs", action="store_true")
parser.add_argument("--finalize-existing", action="store_true")
args = parser.parse_args()
if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", args.run_id):
    raise SystemExit("unsafe run id")
raw_addresses = [args.address, *args.additional_address]
if len(raw_addresses) > 8 or any(not re.fullmatch(r"0x[0-9A-Fa-f]{8,16}", address) for address in raw_addresses):
    raise SystemExit("supply at most eight bounded hexadecimal VAs")
addresses = [f"0x{int(address, 16):08x}" for address in raw_addresses]
if len(set(addresses)) != len(addresses):
    raise SystemExit("duplicate VAs are not permitted")

PROJECT_NAME = args.project_name
PROGRAM_NAME = {
    "srv_p3": "Server.dll",
    "host_action_full": "GoldenLand.exe",
    "host_dialogue": "GoldenLand.exe",
    "cli_p": "Client.dll",
}[PROJECT_NAME]
QUERY_ADDRESS = addresses[0]
TIMEOUT_SECONDS = 180
MAX_OUTPUT_BYTES = 2 * 1024 * 1024
RUN_DIR = ROOT / "runs" / args.run_id
MANIFEST_PATH = RUN_DIR / "run-manifest.json"


def positive_control_matches(
    address: str, logs: list[Path], script_name: str = "DispatchDump.java"
) -> list[str]:
    hex_token = f"{int(address, 16):x}"
    if script_name == "FuncAt.java":
        marker = f"=== query for {hex_token}"
    elif script_name == "VtableSlotDump.java":
        marker = f"### VTABLE QUERY {hex_token}"
    elif script_name == "ServerCallbackProviderRefs.java":
        marker = f"### CALLBACK DATA QUERY {hex_token}"
    elif script_name == "GlobalDataRefs.java":
        marker = f"### GLOBAL DATA REFS {hex_token}"
    elif script_name == "MaskSlotCallers.java":
        marker = f"### HOST MASK SLOT SCAN {hex_token}"
    elif script_name == "CallersOf.java":
        marker = f"### CALLERS OF {hex_token}"
    elif script_name == "ListingAt.java":
        marker = f"target={hex_token}"
    else:
        marker = f"### FUNCTION {hex_token}"
    pattern = re.compile(re.escape(marker) + r"(?![0-9A-Fa-f])", re.IGNORECASE)
    return [
        path.name for path in logs
        if path.is_file()
        and pattern.search(path.read_text(encoding="utf-8", errors="replace"))
    ]


def project_hashes(root: Path, project_name: str) -> dict[str, str]:
    gpr = root / f"{project_name}.gpr"
    rep = root / f"{project_name}.rep"
    files = [gpr, *sorted(rep.rglob("*"))]
    result: dict[str, str] = {}
    for path in files:
        if path.is_file():
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            result[path.relative_to(root).as_posix()] = digest.hexdigest()
    return result


def store_manifest(path: Path, data: dict[str, Any]) -> None:
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def stable_logs(logs: list[Path], timeout_seconds: float = 8.0) -> bool:
    deadline = time.monotonic() + timeout_seconds
    previous: tuple[tuple[int, int], ...] | None = None
    stable_samples = 0
    while time.monotonic() < deadline:
        current = tuple(
            (path.stat().st_size, path.stat().st_mtime_ns) if path.exists() else (0, 0)
            for path in logs
        )
        total = sum(size for size, _ in current)
        if total > MAX_OUTPUT_BYTES:
            return False
        if current == previous:
            stable_samples += 1
            if stable_samples >= 3:
                return True
        else:
            stable_samples = 0
        previous = current
        time.sleep(0.25)
    return False


def process_rows_for_copy(project_path: Path) -> list[dict[str, Any]]:
    powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"
    if not powershell.is_file():
        raise RuntimeError("PowerShell process verification is unavailable")
    script = (
        "$root=$env:GHIDRA_COPY_PROJECT; "
        "Get-CimInstance Win32_Process | Where-Object { "
        "($_.Name -in @('java.exe','javaw.exe','cmd.exe')) -and "
        "($_.CommandLine -like ('*'+$root+'*')) } | "
        "Select-Object ProcessId,ParentProcessId,Name,CommandLine | ConvertTo-Json -Compress"
    )
    env = os.environ.copy()
    env["GHIDRA_COPY_PROJECT"] = str(project_path)
    result = subprocess.run(
        [str(powershell), "-NoProfile", "-Command", script],
        cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        timeout=15, check=True, shell=False, text=True, errors="replace",
    )
    output = result.stdout.strip()
    if not output:
        return []
    parsed = json.loads(output)
    return parsed if isinstance(parsed, list) else [parsed]


def terminate_owned_rows(rows: list[dict[str, Any]]) -> None:
    taskkill = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "taskkill.exe"
    if not taskkill.is_file():
        raise RuntimeError("owned process remains and taskkill is unavailable")
    for row in rows:
        pid = int(row["ProcessId"])
        command_line = str(row.get("CommandLine", ""))
        if str(copy_root).casefold() not in command_line.casefold():
            raise RuntimeError(f"refusing to terminate PID {pid}: project-copy ownership not verified")
        subprocess.run(
            [str(taskkill), "/PID", str(pid), "/T", "/F"],
            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            timeout=15, check=False, shell=False,
        )


def reject_path(path: Path) -> None:
    rendered = str(path)
    if len(rendered) > 240 or not path.is_absolute() or ".." in path.parts:
        raise RuntimeError(f"unsafe path rejected: {rendered}")
    if re.search(r"(?i)(?:ghidra_proj[\\/]){2,}", rendered):
        raise RuntimeError(f"repeated ghidra_proj segment rejected: {rendered}")

if args.offline_verify_original_logs:
    paths = [
        RUN_DIR / "query-console.log",
        RUN_DIR / "query-ghidra.log",
        RUN_DIR / "query-script.log",
    ]
    manifest_path = RUN_DIR / "run-manifest.json"
    if not manifest_path.is_file():
        manifest_path = RUN_DIR / "disposable-run-manifest.json"
    requested_addresses = addresses
    request_source = "explicit"
    cli_addresses_ignored = False
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        saved_script = Path(manifest.get("script", "DispatchDump.java")).name
        if saved_script != args.script_name:
            raise SystemExit(f"saved run used {saved_script}; repeat --script-name {saved_script}")
        saved = manifest.get("query_addresses") or [manifest.get("query_address", QUERY_ADDRESS)]
        requested_addresses = [f"0x{int(str(address), 16):08x}" for address in saved if address]
        request_source = "saved"
        cli_addresses_ignored = addresses != requested_addresses
    matches_by_address = {
        address: positive_control_matches(address, paths, args.script_name)
        for address in requested_addresses
    }
    all_positive_controls = all(matches_by_address.values())
    print(json.dumps({"positive_control_found": all_positive_controls,
                      "matched_logs": matches_by_address[requested_addresses[0]],
                      "positive_controls_by_address": matches_by_address,
                      "request_source": request_source,
                      "cli_addresses_ignored": cli_addresses_ignored,
                      "verification_scope": "marker-only"}, sort_keys=True))
    raise SystemExit(0 if all_positive_controls else 1)

if args.finalize_existing:
    copy_root = RUN_DIR / f"disposable-{PROJECT_NAME}-project"
    copy_rep = copy_root / f"{PROJECT_NAME}.rep"
    manifest_path = RUN_DIR / "run-manifest.json"
    if not manifest_path.is_file():
        manifest_path = RUN_DIR / "disposable-run-manifest.json"
    manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))
    logs = [Path(path) for path in manifest["logs"]]
    console, stderr, ghidra_log, script_log = logs
    address = str(manifest.get("query_address", manifest.get("positive_control_address", QUERY_ADDRESS)))
    requested_addresses = manifest.get("query_addresses", [address])
    before = manifest.get(
        "disposable_project_per_file_sha256_before_query",
        manifest.get("disposable_project_per_file_sha256_before", {}),
    )
    after = project_hashes(copy_root, PROJECT_NAME)
    content_unchanged = bool(before) and before == after
    logs_stable = stable_logs(logs)
    script_name = Path(manifest.get("script", "DispatchDump.java")).name
    matches_by_address = {
        target: positive_control_matches(target, [console, ghidra_log, script_log], script_name)
        for target in requested_addresses
    }
    matches = matches_by_address[address]
    all_positive_controls = all(matches_by_address.values())
    console_text = console.read_text(encoding="utf-8", errors="replace").casefold()
    read_only_log = f"processing read-only project file: /{PROGRAM_NAME}".casefold() in console_text
    copy_locks = [copy_root / f"{PROJECT_NAME}.lock", *copy_rep.rglob("*.lock")]
    processes_before = process_rows_for_copy(copy_root)
    if processes_before:
        terminate_owned_rows(processes_before)
    processes_after = process_rows_for_copy(copy_root)
    cleanup_verified = not processes_after and not any(path.exists() for path in copy_locks)
    output_bytes = sum(path.stat().st_size for path in logs if path.exists())
    return_code = manifest.get("headless_return_code")
    runner_verified = (
        return_code == 0 and logs_stable and all_positive_controls and read_only_log
        and content_unchanged and cleanup_verified
    )
    manifest.update({
        "status": "passed" if runner_verified else "offline_verification_incomplete",
        "read_only_processing_log": read_only_log,
        "logs_stable": logs_stable,
        "output_bytes": output_bytes,
        "positive_control_found": all_positive_controls,
        "positive_controls_by_address": matches_by_address,
        "positive_control_observed_in": matches,
        "disposable_project_per_file_sha256_after_query": after,
        "disposable_project_content_unchanged": content_unchanged,
        "disposable_project_locks_after_query": [str(path) for path in copy_locks if path.exists()],
        "processes_matching_unique_copy_before_cleanup": processes_before,
        "processes_matching_unique_copy_after_cleanup": processes_after,
        "cleanup_verified": cleanup_verified,
        "runner_verification_success": runner_verified,
        "finished_offline_utc": datetime.now(timezone.utc).isoformat(),
    })
    store_manifest(manifest_path, manifest)
    print(json.dumps({
        "runner_verification_success": runner_verified,
        "positive_control_found": all_positive_controls,
        "content_unchanged": content_unchanged,
        "cleanup_verified": cleanup_verified,
        "headless_return_code": return_code,
        "manifest": str(manifest_path),
    }, sort_keys=True))
    raise SystemExit(0 if runner_verified else 1)

assert_writable_target(RUN_DIR)
RUN_DIR.mkdir(parents=True, exist_ok=True)
headless = resolve_host_path("ghidra_headless", must_exist=True)
source_root = (ROOT / "runtime" / "ghidra_proj").resolve(strict=True)
source_gpr = source_root / f"{PROJECT_NAME}.gpr"
source_rep = source_root / f"{PROJECT_NAME}.rep"
script_dir = (ROOT / "tools" / "ghidra").resolve(strict=True)
script_name = args.script_name
script_file = script_dir / script_name
copy_root = RUN_DIR / f"disposable-{PROJECT_NAME}-project"
copy_gpr = copy_root / f"{PROJECT_NAME}.gpr"
copy_rep = copy_root / f"{PROJECT_NAME}.rep"
assert_writable_target(copy_root)
if not headless.is_file() or not source_gpr.is_file() or not source_rep.is_dir() or not script_file.is_file():
    raise SystemExit("resolved executable, source project, or query script is missing")
for path in [headless, source_root, source_gpr, source_rep, script_dir, script_file, RUN_DIR, copy_root]:
    reject_path(path)
if copy_root.exists():
    raise SystemExit(f"refusing to replace existing disposable project: {copy_root}")
source_locks = [source_root / f"{PROJECT_NAME}.lock", *source_rep.rglob("*.lock")]
if any(lock.exists() for lock in source_locks):
    raise SystemExit("source project is locked; refusing to copy it")

source_hashes_before = project_hashes(source_root, PROJECT_NAME)
copy_root.mkdir()
shutil.copy2(source_gpr, copy_gpr)
shutil.copytree(source_rep, copy_rep, copy_function=shutil.copy2)
copy_hashes_before = project_hashes(copy_root, PROJECT_NAME)
if source_hashes_before != copy_hashes_before:
    raise SystemExit("project copy does not match source content; refusing query")

console = RUN_DIR / "query-console.log"
stderr = RUN_DIR / "query-stderr.log"
ghidra_log = RUN_DIR / "query-ghidra.log"
script_log = RUN_DIR / "query-script.log"
logs = [console, stderr, ghidra_log, script_log]
argv = [
    str(headless), str(copy_root), PROJECT_NAME,
    "-process", PROGRAM_NAME, "-readOnly", "-noanalysis",
    "-scriptPath", str(script_dir),
    *[part for address in addresses for part in ("-postScript", script_name, address)],
    "-scriptlog", str(script_log), "-log", str(ghidra_log),
]
for argument in argv:
    if len(argument) > 240 or ".." in Path(argument).parts:
        raise SystemExit(f"unsafe command argument rejected: {argument}")
if any(re.search(r"(?i)(?:ghidra_proj[\\/]){2,}", argument) for argument in argv):
    raise SystemExit("repeated ghidra_proj segment in command arguments")

manifest_path = MANIFEST_PATH
manifest: dict[str, Any] = {
    "status": "prepared",
    "prepared_utc": datetime.now(timezone.utc).isoformat(),
    "cwd": str(ROOT),
    "executable": str(headless),
    "source_project_root": str(source_root),
    "disposable_project_root": str(copy_root),
    "project_name": PROJECT_NAME,
    "project_file": str(copy_gpr),
    "program": PROGRAM_NAME,
    "script": str(script_file),
    "script_name": script_name,
    "query_address": QUERY_ADDRESS,
    "query_addresses": addresses,
    "argv": argv,
    "shell": False,
    "project_read_only": True,
    "timeout_seconds": TIMEOUT_SECONDS,
    "max_total_output_bytes": MAX_OUTPUT_BYTES,
    "logs": [str(path) for path in logs],
    "source_project_per_file_sha256_before_copy": source_hashes_before,
    "disposable_project_per_file_sha256_before_query": copy_hashes_before,
    "source_locks_before_copy": [str(lock) for lock in source_locks if lock.exists()],
}
store_manifest(manifest_path, manifest)

status = "failed"
reason = ""
started = time.monotonic()
proc: subprocess.Popen[bytes] | None = None
try:
    with console.open("wb") as stdout_stream, stderr.open("wb") as stderr_stream:
        proc = subprocess.Popen(
            argv, cwd=ROOT, stdout=stdout_stream, stderr=stderr_stream,
            shell=False, close_fds=True,
        )
        manifest.update({"status": "running", "owned_root_pid": proc.pid,
                         "started_utc": datetime.now(timezone.utc).isoformat()})
        store_manifest(manifest_path, manifest)
        while proc.poll() is None:
            current_total = sum(path.stat().st_size for path in logs if path.exists())
            if current_total > MAX_OUTPUT_BYTES:
                reason = f"output cap exceeded ({current_total} bytes)"
                proc.kill()
                proc.wait(timeout=10)
                status = "aborted_output_cap"
                break
            if time.monotonic() - started > TIMEOUT_SECONDS:
                reason = "timeout"
                proc.kill()
                proc.wait(timeout=10)
                status = "aborted_timeout"
                break
            time.sleep(0.25)
        if not reason:
            status = "completed"
except Exception as exc:
    reason = f"{type(exc).__name__}: {exc}"
    if proc is not None and proc.poll() is None:
        proc.kill()
        proc.wait(timeout=10)
    status = "failed"

# Durably record the headless result before any output inspection or project hashing.
return_code = proc.returncode if proc is not None else None
manifest.update({
    "status": "headless_exited",
    "headless_return_code": return_code,
    "headless_exited_utc": datetime.now(timezone.utc).isoformat(),
    "headless_status_before_verification": status,
    "headless_reason_before_verification": reason,
    "logs": [str(path) for path in logs],
})
store_manifest(manifest_path, manifest)

# Persist query verification independently so a later hash/cleanup failure cannot
# erase the exit code, log paths, or whether the requested function was observed.
logs_stable = stable_logs(logs)
output_bytes = sum(path.stat().st_size for path in logs if path.exists())
matches_by_address = {
    address: positive_control_matches(address, [console, ghidra_log, script_log], script_name)
    for address in addresses
}
positive_matches = matches_by_address[QUERY_ADDRESS]
all_positive_controls = all(matches_by_address.values())
console_text = console.read_text(encoding="utf-8", errors="replace").casefold()
read_only_log = f"processing read-only project file: /{PROGRAM_NAME}".casefold() in console_text
query_verified = (
    status == "completed" and return_code == 0 and logs_stable
    and all_positive_controls and read_only_log
)
manifest.update({
    "query_verifier_success": query_verified,
    "query_verifier_result": {
        "headless_return_code_zero": return_code == 0,
        "logs_stable": logs_stable,
        "positive_control_found": all_positive_controls,
        "positive_controls_by_address": matches_by_address,
        "positive_control_observed_in": positive_matches,
        "read_only_processing_log": read_only_log,
    },
    "output_bytes": output_bytes,
})
store_manifest(manifest_path, manifest)

hashes_after = project_hashes(copy_root, PROJECT_NAME)
content_unchanged = copy_hashes_before == hashes_after
copy_locks = [copy_root / f"{PROJECT_NAME}.lock", *copy_rep.rglob("*.lock")]
process_rows_before_cleanup = process_rows_for_copy(copy_root)
if process_rows_before_cleanup:
    terminate_owned_rows(process_rows_before_cleanup)
process_rows_after_cleanup = process_rows_for_copy(copy_root)
cleanup_verified = not process_rows_after_cleanup and not any(path.exists() for path in copy_locks)

if query_verified and content_unchanged and cleanup_verified:
    status = "passed"
    reason = "read-only query marker found; disposable project per-file hashes unchanged"
else:
    status = "failed"
    if not reason:
        reason = "query, project content, or owned-process cleanup verification failed"
manifest.update({
    "status": status,
    "headless_return_code": return_code,
    "finished_utc": datetime.now(timezone.utc).isoformat(),
    "elapsed_seconds": round(time.monotonic() - started, 3),
    "output_bytes": output_bytes,
    "logs_stable": logs_stable,
    "positive_control_found": all_positive_controls,
    "positive_controls_by_address": matches_by_address,
    "positive_control_observed_in": positive_matches,
    "disposable_project_per_file_sha256_after_query": hashes_after,
    "disposable_project_content_unchanged": content_unchanged,
    "disposable_project_locks_after_query": [str(path) for path in copy_locks if path.exists()],
    "processes_matching_unique_copy_before_cleanup": process_rows_before_cleanup,
    "processes_matching_unique_copy_after_cleanup": process_rows_after_cleanup,
    "cleanup_verified": cleanup_verified,
    "runner_verification_success": query_verified and content_unchanged and cleanup_verified,
    "reason": reason,
})
store_manifest(manifest_path, manifest)
print(json.dumps({
    "status": status,
    "headless_return_code": return_code,
    "query_verifier_success": query_verified,
    "positive_control_found": all_positive_controls,
    "content_unchanged": content_unchanged,
    "cleanup_verified": cleanup_verified,
    "output_bytes": output_bytes,
    "manifest": str(manifest_path),
    "reason": reason,
}, sort_keys=True))
sys.exit(0 if status == "passed" else 1)
