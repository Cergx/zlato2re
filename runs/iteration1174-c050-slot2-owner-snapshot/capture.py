from __future__ import annotations

import ast
import ctypes as C
import ctypes.wintypes as W
import datetime as dt
import hashlib
import importlib.util
import json
import struct
import sys
import time
from pathlib import Path
REPO_HINT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_HINT))

from automation.disposable import WORK
from automation.goldenctl import inspect, process_rows
from automation.host_paths import assert_writable_target, immutable_input_roots, resolve_host_path
from automation.lifecycle import norm
from replay.save_reader import load_hero, load_info_fields, load_vars, load_world

ROOT = resolve_host_path("project_root", must_exist=True).resolve()
RUN_ID = "iteration1174-c050-slot2-owner-snapshot"
RUN = assert_writable_target(ROOT / "runs" / RUN_ID)
PROTECTED = tuple(path.resolve() for path in immutable_input_roots().values())
if RUN.resolve() != (ROOT / "runs" / RUN_ID).resolve():
    raise RuntimeError(f"unexpected run target: {RUN}")
if not RUN.resolve().is_relative_to(ROOT) or any(RUN.resolve().is_relative_to(p) for p in PROTECTED):
    raise RuntimeError("run target is outside project_root or overlaps protected input")
if RUN.exists() and any(path != RUN / "capture.py" for path in RUN.iterdir()):
    raise FileExistsError(f"refusing to overwrite existing run contents: {RUN}")
RUN.mkdir(parents=True, exist_ok=True)

save_path = resolve_host_path("authoritative_zlato2", must_exist=True) / "Saves" / "slot2.sav"
save_bytes = save_path.read_bytes()
save_sha256 = hashlib.sha256(save_bytes).hexdigest()
if save_sha256 != "6bec4c76178a8183d38299bd714fb46d0a80787d86ca13490a25957fb6003b23":
    raise RuntimeError(f"configured slot2 save digest changed: {save_sha256}")
_, world_bytes = load_world(save_bytes)
user_name, area_key = load_info_fields(world_bytes)
hero_chunk_length, hero_body = load_hero(world_bytes)
vars_count, vars_rows = load_vars(world_bytes)
vars_by_name = {name: value for name, value, _flags in vars_rows}
static_input = {
    "save_path": str(save_path), "sha256": save_sha256,
    "user_name": user_name.decode("cp1251"), "area_key": area_key,
    "bt_hero_declared_length": hero_chunk_length,
    "bt_hero_body_length": len(hero_body),
    "bt_vars_count": vars_count,
    "entry_variables": {name: vars_by_name.get(name) for name in (
        "LastPhrase", "LastAnswer", "L23_IvlisHome_HelpIvlis", "L23_zevfira_povtor")},
    "source_entry_candidate": {"phrase_key": 14316, "reply_keys": [13015],
                                "money_node": 1260, "arguments": ["Hero", "MON_1_0_1"]},
}
(RUN / "static-slot2-input.json").write_text(json.dumps(static_input, ensure_ascii=False, indent=2), encoding="utf-8")

# Reuse the proven read-only Server actor/current-owner snapshot functions without
# importing the old runner's top-level interaction and output side effects.
owner_source_path = ROOT / "runs" / "iteration885-kotar-owner-bracket" / "observe.py"
owner_tree = ast.parse(owner_source_path.read_text(encoding="utf-8"), filename=str(owner_source_path))
needed_functions = {"read_exact", "u32", "direct_bitmap_slots", "slots", "runtime_modules", "memory_snapshot"}
functions = [node for node in owner_tree.body if isinstance(node, ast.FunctionDef) and node.name in needed_functions]
if {node.name for node in functions} != needed_functions:
    raise RuntimeError("existing owner snapshot helper set is incomplete")
K = C.WinDLL("kernel32", use_last_error=True)
K.OpenProcess.argtypes = [W.DWORD, W.BOOL, W.DWORD]
K.OpenProcess.restype = W.HANDLE
K.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
K.ReadProcessMemory.restype = W.BOOL
K.CloseHandle.argtypes = [W.HANDLE]
K.CloseHandle.restype = W.BOOL
memory_globals = {
    "C": C, "W": W, "hashlib": hashlib, "json": json, "struct": struct,
    "time": time, "Path": Path, "K": K, "inspect": inspect,
    "process_rows": process_rows, "norm": norm, "WORK": WORK.resolve(),
    "GAME": (WORK / "game" / "GoldenLand.exe").resolve(),
    "CLIENT_DLL": (WORK / "game" / "Client.dll").resolve(),
    "SERVER_DLL": (WORK / "game" / "Server.dll").resolve(),
    "PROJECT": ROOT, "SERVER_SHA256": "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837",
    "SERVER_BASE": 0x14000000, "SERVER_IMAGE_SIZE": 638976,
    "SERVER_WORLD_GLOBAL": 0x14088DC4, "SERVER_MANAGER_GLOBAL": 0x14088DF8,
    "SERVER_TYPE2_VTABLE": 0x1408E4A8, "CLIENT_OWNER_GLOBAL": 0x12110F28,
    "CLIENT_TYPE2_VTABLE": 0x12125B28, "SLOT_PROBES": [], "MEMORY_PARTIAL": {},
}
exec(compile(ast.fix_missing_locations(ast.Module(body=functions, type_ignores=[])), str(owner_source_path), "exec"), memory_globals)

slot2b_path = ROOT / "runs" / "iteration703-slot2b" / "slot2b.py"
spec = importlib.util.spec_from_file_location("iteration1174_slot2b", slot2b_path)
if spec is None or spec.loader is None:
    raise RuntimeError("could not load retained slot2b runner")
slot2b = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = slot2b
spec.loader.exec_module(slot2b)
slot2b.OUT = RUN
slot2b.RUN_ID = RUN_ID

def live_mode_gate():
    state = (ROOT / "AUTONOMOUS_RE_STATE.md").read_text(encoding="utf-8")
    if "Mode: `USER_AWAY_RUNTIME_ALLOWED`" not in state:
        raise RuntimeError("USER_AWAY_RUNTIME_ALLOWED mode is not active")
    if (ROOT / "runs" / "opencode-control" / "STOP").exists():
        raise RuntimeError("operator STOP marker exists; refusing runtime launch")

slot2b.check_live_mode = live_mode_gate
before = slot2b.input_roots_snapshot()
(RUN / "input-before.json").write_text(json.dumps(before, ensure_ascii=False, indent=2), encoding="utf-8")

# The retained slot2 loader's optional ground-click survey is replaced with a
# read-only post-load memory snapshot; no gameplay target input is sent.
def capture_owner_sample(hwnd, shots, run, manifest, save_manifest):
    image = slot2b.menu._grab(hwnd).convert("RGB")
    screenshot = shots / "post-load-owner-snapshot.png"
    image.save(screenshot)
    sample = memory_globals["memory_snapshot"]("post-load-slot2-before-world-input", screenshot)
    wallet_rows = [row for row in sample["current_item_records"]["item_records"]
                   if row.get("item_reference_u32_at_0xA8") == 812]
    sample_record = {
        "schema": "zlato2re.iteration1174.slot2-owner-snapshot.v1",
        "iteration": 1174, "run_id": RUN_ID,
        "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "static_slot2_input": static_input,
        "screenshot": str(screenshot.relative_to(ROOT)),
        "server_client_memory_sample": sample,
        "reference_812_current_owner_rows": wallet_rows,
        "native_d143_money_execution_observed": False,
        "input_after_load": "none; optional ground click removed from this bounded capture",
        "limits": [
            "This proves a live Hero actor/current-owner/reference-812 sample only if the exact-name and unique owner/registry gates in the reused reader pass.",
            "It does not prove D143's money command executed in this session or that the source-selected page was rendered.",
        ],
    }
    (run / "identity-sample.json").write_text(json.dumps(sample_record, ensure_ascii=False, indent=2), encoding="utf-8")
    manifest["owner_snapshot"] = {
        "path": str((run / "identity-sample.json").relative_to(ROOT)),
        "hero_key": sample["current_item_records"]["hero_server_actor_key"],
        "current_owner_key": sample["current_item_records"]["server_owner_key_from_hero_actor_plus_0x10"],
        "reference_812_rows": len(wallet_rows),
        "amounts": [row.get("amount_signed_i32_at_0xB0") for row in wallet_rows],
        "d143_money_execution_observed": False,
    }
    save_manifest()

# Patch only the retained runner's iteration metadata and optional world-input
# block in memory; the retained script remains unchanged on disk.
slot_tree = ast.parse(slot2b_path.read_text(encoding="utf-8"), filename=str(slot2b_path))
main_node = next(node for node in slot_tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
manifest_index = next(i for i, node in enumerate(main_node.body)
                      if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "manifest" for target in node.targets))
main_node.body[manifest_index + 1:manifest_index + 1] = ast.parse("manifest['iteration'] = 1174\nmanifest['run_id'] = RUN_ID")
input_block = next(node for node in ast.walk(main_node)
                   if isinstance(node, ast.If) and isinstance(node.test, ast.Constant) and node.test.value is True
                   and any(isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute)
                           and child.func.attr == "_move_and_click"
                           and len(child.args) >= 3 and isinstance(child.args[1], ast.Constant)
                           and child.args[1].value == 512 and isinstance(child.args[2], ast.Constant)
                           and child.args[2].value == 350 for child in ast.walk(node)))
input_block.body = ast.parse("capture_owner_sample(hwnd, shots, run, manifest, save)")
input_block.orelse = []
exec(compile(ast.fix_missing_locations(ast.Module(body=[main_node], type_ignores=[])), str(slot2b_path), "exec"), slot2b.__dict__)
slot2b.capture_owner_sample = capture_owner_sample
slot2b.memory_snapshot = memory_globals["memory_snapshot"]

return_code = slot2b.main()
manifest_path = RUN / "runtime-observation.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
identity_path = RUN / "identity-sample.json"
summary = {
    "schema": "zlato2re.iteration1174.slot2-owner-attempt.v1",
    "iteration": 1174, "run_id": RUN_ID,
    "return_code": return_code, "status": manifest.get("status"),
    "error": manifest.get("error"),
    "selection_gate": manifest.get("selection_gate"),
    "identity_sample_exists": identity_path.is_file(),
    "cleanup": manifest.get("cleanup"),
    "input_integrity": manifest.get("input_integrity"),
    "static_slot2_input": static_input,
    "native_d143_money_execution_observed": False,
}
(RUN / "capture-attempt-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=2))
if return_code != 0 or manifest.get("cleanup", {}).get("ok") is not True or not identity_path.is_file():
    raise SystemExit(1)
