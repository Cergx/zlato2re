"""Project-local, read-only GoldenLand process inspection and run capture."""
from __future__ import annotations

import argparse
import ctypes as C
import ctypes.wintypes as W
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import uuid

ROOT = Path(__file__).resolve().parents[1]
INVALID_HANDLE_VALUE = C.c_void_p(-1).value


class PROCESSENTRY32W(C.Structure):
    _fields_ = [("dwSize", W.DWORD), ("cntUsage", W.DWORD), ("th32ProcessID", W.DWORD),
                ("th32DefaultHeapID", C.c_size_t), ("th32ModuleID", W.DWORD), ("cntThreads", W.DWORD),
                ("th32ParentProcessID", W.DWORD), ("pcPriClassBase", W.LONG), ("dwFlags", W.DWORD),
                ("szExeFile", W.WCHAR * 260)]


class MODULEENTRY32W(C.Structure):
    _fields_ = [("dwSize", W.DWORD), ("th32ModuleID", W.DWORD), ("th32ProcessID", W.DWORD),
                ("GlblcntUsage", W.DWORD), ("ProccntUsage", W.DWORD), ("modBaseAddr", C.c_void_p),
                ("modBaseSize", W.DWORD), ("hModule", C.c_void_p), ("szModule", W.WCHAR * 256),
                ("szExePath", W.WCHAR * 260)]


def _api():
    if os.name != "nt":
        raise RuntimeError("goldenctl process inspection requires Windows")
    k = C.WinDLL("kernel32", use_last_error=True)
    k.CreateToolhelp32Snapshot.argtypes = [W.DWORD, W.DWORD]; k.CreateToolhelp32Snapshot.restype = W.HANDLE
    k.Process32FirstW.argtypes = [W.HANDLE, C.POINTER(PROCESSENTRY32W)]
    k.Process32NextW.argtypes = [W.HANDLE, C.POINTER(PROCESSENTRY32W)]
    k.Module32FirstW.argtypes = [W.HANDLE, C.POINTER(MODULEENTRY32W)]
    k.Module32NextW.argtypes = [W.HANDLE, C.POINTER(MODULEENTRY32W)]
    k.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]; k.OpenProcess.restype = W.HANDLE
    k.QueryFullProcessImageNameW.argtypes = [W.HANDLE, W.DWORD, W.LPWSTR, C.POINTER(W.DWORD)]
    k.CloseHandle.argtypes = [W.HANDLE]
    return k


def _processes(k):
    snap = k.CreateToolhelp32Snapshot(0x2, 0)
    if snap == INVALID_HANDLE_VALUE:
        raise C.WinError(C.get_last_error())
    try:
        row = PROCESSENTRY32W(); row.dwSize = C.sizeof(row)
        ok = k.Process32FirstW(snap, C.byref(row))
        while ok:
            yield row.th32ProcessID, row.szExeFile, row.th32ParentProcessID
            ok = k.Process32NextW(snap, C.byref(row))
    finally:
        k.CloseHandle(snap)


def _image_path(k, pid):
    ph = k.OpenProcess(0x1000, False, pid)
    if not ph:
        return None
    try:
        buf = C.create_unicode_buffer(32768); size = W.DWORD(len(buf))
        return buf.value if k.QueryFullProcessImageNameW(ph, 0, buf, C.byref(size)) else None
    finally:
        k.CloseHandle(ph)


def _modules(k, pid):
    snap = k.CreateToolhelp32Snapshot(0x8 | 0x10, pid)
    if snap == INVALID_HANDLE_VALUE:
        raise C.WinError(C.get_last_error())
    rows = []
    try:
        row = MODULEENTRY32W(); row.dwSize = C.sizeof(row)
        ok = k.Module32FirstW(snap, C.byref(row))
        while ok:
            path = row.szExePath
            item = {"name": row.szModule, "path": path, "base": hex(row.modBaseAddr or 0),
                    "image_size": row.modBaseSize}
            if row.szModule.casefold() in {"goldenland.exe", "client.dll"}:
                try:
                    h = hashlib.sha256()
                    with open(path, "rb") as f:
                        for block in iter(lambda: f.read(1024 * 1024), b""):
                            h.update(block)
                    item["file_sha256"] = h.hexdigest()
                except OSError as exc:
                    item["hash_error"] = str(exc)
            rows.append(item)
            ok = k.Module32NextW(snap, C.byref(row))
    finally:
        k.CloseHandle(snap)
    return rows


def process_rows():
    k = _api()
    return [{"pid": pid, "name": name, "parent_pid": parent_pid,
             "executable_path": _image_path(k, pid)}
            for pid, name, parent_pid in _processes(k)]


def inspect(exe_name):
    k = _api(); found = []
    for pid, name, parent_pid in _processes(k):
        if name.casefold() == exe_name.casefold():
            found.append({"pid": pid, "name": name, "parent_pid": parent_pid,
                          "executable_path": _image_path(k, pid), "modules": _modules(k, pid)})
    return found


def main():
    parser = argparse.ArgumentParser(prog="goldenctl")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("inspect", help="read-only process/module inventory and run evidence")
    p.add_argument("--exe", default="GoldenLand.exe")
    monitored = sub.add_parser("monitored-run", help="user-assisted, Procmon-backed disposable runtime")
    actions = monitored.add_subparsers(dest="action", required=True)
    actions.add_parser("prepare", help="create run-scoped files and a normal UAC launcher")
    resume = actions.add_parser("continue", help="validate capture, run lifecycle, stop/export/analyze")
    resume.add_argument("run_id")
    resume.add_argument("--timeout", type=int, default=90)
    args = parser.parse_args()
    if args.command == "monitored-run":
        from automation.monitored_run import continue_run, prepare
        if args.action == "prepare":
            prepare()
        else:
            continue_run(args.run_id, args.timeout)
        return
    started = dt.datetime.now(dt.timezone.utc).isoformat(); tick = time.perf_counter_ns()
    run = ROOT / "runs" / (dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid.uuid4().hex[:8])
    (run / "screenshots").mkdir(parents=True); (run / "probe").mkdir()
    processes = inspect(args.exe)
    result = {"status": "found" if processes else "no_match", "processes": processes}
    manifest = {"command": sys.argv, "started_utc": started,
                "ended_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "elapsed_monotonic_ns": time.perf_counter_ns() - tick,
                "source_runtime_hashes": json.loads((ROOT / "runtime/inventory.json").read_text(encoding="utf-8"))["dxwnd"]["files"],
                "instrumentation_backend": "read-only Toolhelp32 / QueryFullProcessImageName",
                "owned_processes": [], "cleanup": "not_applicable_read_only"}
    payload = {"run": str(run.relative_to(ROOT)), **result}; stdout = json.dumps(payload, indent=2)
    (run / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (run / "process.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (run / "events.jsonl").write_text("", encoding="utf-8")
    (run / "stdout.log").write_text(stdout + "\n", encoding="utf-8")
    (run / "result.json").write_text(json.dumps({"status": result["status"], "process_count": len(processes)}, indent=2), encoding="utf-8")
    print(stdout)


if __name__ == "__main__":
    main()
