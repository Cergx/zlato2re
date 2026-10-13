from __future__ import annotations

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

PROJECT_NAME = "srv_p3"
CONTROL_ADDRESS = "0x14031B64"
TIMEOUT_SECONDS = 180
MAX_OUTPUT_BYTES = 2 * 1024 * 1024
RUN_DIR = ROOT / "runs" / "iteration862-tooling-recovery"


def positive_control_matches(address: str, logs: list[Path]) -> list[str]:
    needle = f"### FUNCTION {address.removeprefix('0x')}".casefold()
    return [
        path.name for path in logs
        if path.is_file()
        and needle in path.read_text(encoding="utf-8", errors="replace").casefold()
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

if "--offline-verify-original-logs" in sys.argv:
    paths = [
        RUN_DIR / "query-console.log",
        RUN_DIR / "query-ghidra.log",
        RUN_DIR / "query-script.log",
    ]
    matches = positive_control_matches(CONTROL_ADDRESS, paths)
    print(json.dumps({"positive_control_found": bool(matches), "matched_logs": matches}, sort_keys=True))
    raise SystemExit(0 if matches else 1)

if "--finalize-existing" in sys.argv:
    copy_root = RUN_DIR / "disposable-server-project"
    copy_rep = copy_root / f"{PROJECT_NAME}.rep"
    manifest_path = RUN_DIR / "disposable-run-manifest.json"
    manifest: dict[str, Any] = json.loads(manifest_path.read_text(encoding="utf-8"))
    logs = [Path(path) for path in manifest["logs"]]
    console, stderr, ghidra_log, script_log = logs
    before = manifest["disposable_project_per_file_sha256_before_query"]
    after = project_hashes(copy_root, PROJECT_NAME)
    content_unchanged = before == after
    logs_stable = stable_logs(logs)
    matches = positive_control_matches(CONTROL_ADDRESS, [console, ghidra_log, script_log])
    console_text = console.read_text(encoding="utf-8", errors="replace").casefold()
    read_only_log = "processing read-only project file: /server.dll" in console_text
    copy_locks = [copy_root / f"{PROJECT_NAME}.lock", *copy_rep.rglob("*.lock")]
    processes_before = process_rows_for_copy(copy_root)
    if processes_before:
        terminate_owned_rows(processes_before)
    processes_after = process_rows_for_copy(copy_root)
    cleanup_verified = not processes_after and not any(path.exists() for path in copy_locks)
    output_bytes = sum(path.stat().st_size for path in logs if path.exists())
    runner_verified = (
        logs_stable and bool(matches) and read_only_log and content_unchanged and cleanup_verified
    )
    manifest.update({
        "status": "verified_output_and_content_integrity_exit_status_unknown" if runner_verified else "offline_verification_incomplete",
        "runner_post_query_exception": "NameError: sha256_files was referenced instead of project_hashes",
        "headless_return_code": None,
        "headless_return_code_status": "not retained; runner failed during offline post-processing after the query returned",
        "read_only_processing_log": read_only_log,
        "logs_stable": logs_stable,
        "output_bytes": output_bytes,
        "positive_control_found": bool(matches),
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
        "positive_control_found": bool(matches),
        "content_unchanged": content_unchanged,
        "cleanup_verified": cleanup_verified,
        "headless_return_code": None,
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
script_file = script_dir / "DispatchDump.java"
copy_root = RUN_DIR / "disposable-server-project"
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

console = RUN_DIR / "disposable-console.log"
stderr = RUN_DIR / "disposable-stderr.log"
ghidra_log = RUN_DIR / "disposable-ghidra.log"
script_log = RUN_DIR / "disposable-script.log"
logs = [console, stderr, ghidra_log, script_log]
argv = [
    str(headless), str(copy_root), PROJECT_NAME,
    "-process", "Server.dll", "-readOnly", "-noanalysis",
    "-scriptPath", str(script_dir),
    "-postScript", "DispatchDump.java", CONTROL_ADDRESS,
    "-scriptlog", str(script_log), "-log", str(ghidra_log),
]
for argument in argv:
    if len(argument) > 240 or ".." in Path(argument).parts:
        raise SystemExit(f"unsafe command argument rejected: {argument}")
if sum(argument.lower().count("ghidra_proj") for argument in argv) != 0:
    raise SystemExit("unexpected original project path in disposable command")

manifest_path = RUN_DIR / "disposable-run-manifest.json"
manifest: dict[str, Any] = {
    "status": "prepared",
    "prepared_utc": datetime.now(timezone.utc).isoformat(),
    "cwd": str(ROOT),
    "executable": str(headless),
    "source_project_root": str(source_root),
    "disposable_project_root": str(copy_root),
    "project_name": PROJECT_NAME,
    "project_file": str(copy_gpr),
    "program": "Server.dll",
    "script": str(script_file),
    "positive_control_address": CONTROL_ADDRESS,
    "argv": argv,
    "shell": False,
    "project_read_only": True,
    "timeout_seconds": TIMEOUT_SECONDS,
    "max_total_output_bytes": MAX_OUTPUT_BYTES,
    "logs": [str(path) for path in logs],
    "source_project_per_file_sha256_before_copy": source_hashes_before,
    "disposable_project_per_file_sha256_before_query": copy_hashes_before,
    "source_locks_before_copy": [],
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

return_code = proc.returncode if proc is not None else None
logs_stable = stable_logs(logs)
output_bytes = sum(path.stat().st_size for path in logs if path.exists())
positive_matches = positive_control_matches(CONTROL_ADDRESS, [console, ghidra_log, script_log])
hashes_after = project_hashes(copy_root, PROJECT_NAME)
content_unchanged = copy_hashes_before == hashes_after
copy_locks = [copy_root / f"{PROJECT_NAME}.lock", *copy_rep.rglob("*.lock")]
process_rows_before_cleanup = process_rows_for_copy(copy_root)
if process_rows_before_cleanup:
    terminate_owned_rows(process_rows_before_cleanup)
process_rows_after_cleanup = process_rows_for_copy(copy_root)
cleanup_verified = not process_rows_after_cleanup

if (status == "completed" and return_code == 0 and logs_stable and positive_matches
        and content_unchanged and cleanup_verified):
    status = "passed"
    reason = "read-only positive control found; disposable project content hashes unchanged"
manifest.update({
    "status": status,
    "headless_return_code": return_code,
    "finished_utc": datetime.now(timezone.utc).isoformat(),
    "elapsed_seconds": round(time.monotonic() - started, 3),
    "output_bytes": output_bytes,
    "logs_stable": logs_stable,
    "positive_control_found": bool(positive_matches),
    "positive_control_observed_in": positive_matches,
    "disposable_project_per_file_sha256_after_query": hashes_after,
    "disposable_project_content_unchanged": content_unchanged,
    "disposable_project_locks_after_query": [str(path) for path in copy_locks if path.exists()],
    "processes_matching_unique_copy_before_cleanup": process_rows_before_cleanup,
    "processes_matching_unique_copy_after_cleanup": process_rows_after_cleanup,
    "cleanup_verified": cleanup_verified,
    "output_bytes": output_bytes,
    "reason": reason,
})
store_manifest(manifest_path, manifest)
print(json.dumps({
    "status": status,
    "headless_return_code": return_code,
    "positive_control_found": bool(positive_matches),
    "content_unchanged": content_unchanged,
    "cleanup_verified": cleanup_verified,
    "output_bytes": output_bytes,
    "manifest": str(manifest_path),
    "reason": reason,
}, sort_keys=True))
sys.exit(0 if status == "passed" else 1)
