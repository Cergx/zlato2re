from __future__ import annotations

import ctypes as C
import ctypes.wintypes as W
import datetime as dt
import hashlib
import json
import struct
import sys
import time
from pathlib import Path

RUN = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.disposable import WORK
from automation.goldenctl import _api, _modules, process_rows
from automation.host_paths import assert_writable_target
from tools.pe_map import load

# Reuse the project-validated ReadProcessMemory helper; its __main__ input path
# is deliberately not executed, so this script cannot launch or drive a game.
reader_source = ROOT / "runs" / "movement-slot1-fields" / "observe.py"
reader_ns = {"__name__": "iteration1259_clock_reader", "__file__": str(RUN / "clock_sample.py")}
exec(compile(reader_source.read_text(encoding="utf-8"), str(reader_source), "exec"), reader_ns)
base = reader_ns["base"]
read = reader_ns["read"]
u32 = reader_ns["u32"]

PID = 19504  # screenshot-gated L1_3 session PID
HWND = 6818202  # same validated GX-Class HWND
SERVER_SHA256 = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
SERVER_IMAGE_BASE = 0x14000000
CLOCK_GLOBAL_VA = 0x14088E14
EXPECTED_VISIBLE_DATE = (1124, 5, 11)
PHASE = sys.argv[1] if len(sys.argv) == 2 else ""
if PHASE not in {"before", "candidate", "after"}:
    raise SystemExit("usage: clock_sample.py before|candidate|after")
OUT = RUN / f"clock-samples-{PHASE}.json"
if OUT.exists():
    raise RuntimeError(f"refusing to overwrite existing clock evidence: {OUT}")

kernel = C.WinDLL("kernel32", use_last_error=True)
kernel.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
kernel.ReadProcessMemory.restype = W.BOOL
kernel.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
kernel.OpenProcess.restype = W.HANDLE
kernel.CloseHandle.argtypes = [W.HANDLE]
winmm = C.WinDLL("winmm", use_last_error=True)
winmm.timeGetTime.argtypes = []
winmm.timeGetTime.restype = W.DWORD


def identity():
    game_path = base.norm(str(Path(WORK) / "game" / "GoldenLand.exe"))
    games = [row for row in process_rows()
             if row.get("name", "").casefold() == "goldenland.exe"
             and row.get("executable_path")
             and base.norm(row["executable_path"]) == game_path
             and int(row["pid"]) == PID]
    if len(games) != 1:
        raise RuntimeError(f"expected one exact disposable game PID {PID}, found {len(games)}")
    modules = [row for row in _modules(_api(), PID) if row["name"].casefold() == "server.dll"]
    if len(modules) != 1:
        raise RuntimeError(f"expected one loaded Server.dll, found {len(modules)}")
    module = modules[0]
    server_path = Path(module["path"]).resolve()
    if not server_path.is_relative_to(Path(WORK).resolve()):
        raise RuntimeError(f"loaded Server.dll is outside disposable work: {server_path}")
    digest = hashlib.sha256(server_path.read_bytes()).hexdigest()
    if digest != SERVER_SHA256:
        raise RuntimeError(f"Server.dll hash mismatch: {digest}")
    image = load(server_path)
    if image.image_base != SERVER_IMAGE_BASE:
        raise RuntimeError(f"Server.dll image base mismatch: {image.image_base:#x}")
    module_base = int(module["base"], 0)
    module_size = int(module["image_size"])
    global_rva = CLOCK_GLOBAL_VA - SERVER_IMAGE_BASE
    if not 0 <= global_rva < module_size:
        raise RuntimeError(f"clock global RVA outside loaded Server.dll: {global_rva:#x}")
    return server_path, digest, module_base, module_size, module_base + global_rva


def sample(handle):
    server_path, digest, module_base, module_size, global_address = identity()
    pointer_before = u32(handle, global_address)
    if pointer_before < 0x10000 or pointer_before & 3:
        raise RuntimeError(f"invalid GameClock pointer: {pointer_before:#x}")
    blob = read(handle, pointer_before, 0x30)
    pointer_after = u32(handle, global_address)
    if pointer_after != pointer_before:
        raise RuntimeError("GameClock global changed during sample")
    vtable, active_word = struct.unpack_from("<II", blob, 0)
    multiplier = struct.unpack_from("<f", blob, 8)[0]
    words = struct.unpack_from("<8I", blob, 0x10)
    year, month0, day0, weekday, hour, minute, second, millisecond = words
    if not (module_base <= vtable < module_base + module_size):
        raise RuntimeError(f"GameClock vtable outside loaded Server.dll: {vtable:#x}")
    if not (1 <= year <= 9999 and month0 < 12 and day0 < 31
            and hour < 24 and minute < 60 and second < 60 and millisecond < 1000):
        raise RuntimeError(f"implausible live GameClock fields: {words!r}")
    return {
        "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "monotonic_s": time.perf_counter(),
        "timeGetTime_ms": int(winmm.timeGetTime()),
        "pid": PID,
        "hwnd": HWND,
        "server_path": str(server_path),
        "server_sha256": digest,
        "server_module_base": hex(module_base),
        "server_image_size": module_size,
        "clock_global_static_va": hex(CLOCK_GLOBAL_VA),
        "clock_global_runtime_va": hex(global_address),
        "clock_object": hex(pointer_before),
        "clock_vtable": hex(vtable),
        "active_word": active_word,
        "multiplier": multiplier,
        "raw_words": list(words),
        "calendar": {
            "year": year, "month": month0 + 1, "day": day0 + 1,
            "weekday": weekday, "hour": hour, "minute": minute,
            "second": second, "millisecond": millisecond,
        },
    }


report = {
    "schema": "zlato2re.iteration1259-live-clock-samples.v1",
    "phase": PHASE,
    "method": "exact read-only ReadProcessMemory of hash-pinned Server.dll GameClock global/object; same disposable PID/HWND; no debugger or process writes",
    "static_contract_source": "evidence/product-iteration-926.json",
    "sample_interval_seconds": 2.0,
    "samples": [],
    "errors": [],
}
handle = None
try:
    handle = kernel.OpenProcess(0x0410, False, PID)  # PROCESS_QUERY_INFORMATION | PROCESS_VM_READ
    if not handle:
        raise C.WinError(C.get_last_error())
    for index in range(3):
        report["samples"].append(sample(handle))
        if index != 2:
            time.sleep(2.0)
    values = [item["calendar"] for item in report["samples"]]
    identities = {(item["pid"], item["server_module_base"], item["clock_object"], item["clock_vtable"])
                  for item in report["samples"]}
    report["same_instance"] = len(identities) == 1
    report["same_visible_date"] = all(
        (item["year"], item["month"], item["day"]) == EXPECTED_VISIBLE_DATE for item in values)
    report["clock_active_all_samples"] = all(item["active_word"] != 0 for item in report["samples"])
    report["time_advanced"] = len({tuple(item.values()) for item in values}) > 1
    common_identity = report["same_instance"] and report["same_visible_date"]
    if PHASE == "before":
        report["status"] = ("BASELINE_ADVANCES" if common_identity
                            and report["clock_active_all_samples"] and report["time_advanced"]
                            else "BASELINE_NOT_PROVEN")
    elif PHASE == "candidate":
        report["status"] = ("CANDIDATE_SAMPLES_CAPTURED" if common_identity
                            else "CANDIDATE_IDENTITY_NOT_PROVEN")
    else:
        report["status"] = ("CLOCK_RESUMED" if common_identity
                            and report["clock_active_all_samples"] and report["time_advanced"]
                            else "CLOCK_RESUMPTION_NOT_PROVEN")
except Exception as exc:
    report["status"] = "BLOCKED"
    report["errors"].append(repr(exc))
finally:
    if handle:
        kernel.CloseHandle(handle)

assert_writable_target(OUT).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
print(json.dumps(report, indent=2))
if report["status"] not in {"BASELINE_ADVANCES", "CANDIDATE_SAMPLES_CAPTURED", "CLOCK_RESUMED"}:
    raise SystemExit(1)
