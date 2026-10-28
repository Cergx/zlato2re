from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from automation.host_paths import assert_writable_target, resolve_host_path

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
RUN = Path(__file__).resolve().parent.resolve()
EXPECTED_RUN = (PROJECT / "runs" / "iteration1364-c082-item-transfer").resolve()
PROTECTED = tuple(resolve_host_path(key, must_exist=True).resolve() for key in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if RUN != EXPECTED_RUN or not RUN.is_relative_to(PROJECT) or any(RUN.is_relative_to(root) for root in PROTECTED):
    raise RuntimeError(f"unexpected or protected run target: {RUN}")
assert_writable_target(RUN, label="iteration 1364 evidence directory")

BASE = PROJECT / "runs" / "iteration1363-rl5-owner-capture" / "observe.py"
if not BASE.is_file():
    raise FileNotFoundError(BASE)
text = BASE.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global text
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one builder anchor, found {count}")
    text = text.replace(old, new, 1)

old_run = "iteration1363-rl5-owner-capture"
if text.count(old_run) != 2:
    raise RuntimeError(f"expected two previous run-path anchors, found {text.count(old_run)}")
text = text.replace(old_run, "iteration1364-c082-item-transfer")
if text.count("'iteration\": 1363,") != 0:
    raise RuntimeError("unexpected malformed iteration anchor")
if text.count("\"iteration\": 1363,") != 2:
    raise RuntimeError(f"expected two manifest iteration anchors, found {text.count(chr(34) + 'iteration' + chr(34) + ': 1363,')}")
text = text.replace("\"iteration\": 1363,", "\"iteration\": 1364,")
replace_once('patches.append("iteration_id:1363")', 'patches.append("iteration_id:1364")', "iteration patch label")
replace_once('patches.append("named_contract:owner_capture")', 'patches.append("named_contract:owned_item_action")', "contract patch label")
replace_once('"purpose:owner_inventory"', '"purpose:owner_item_action"', "purpose patch label")
replace_once('"input_scope:foreground_gated_no_item_action"', '"input_scope:guarded_exact_item_action"', "input patch label")
replace_once('"interpretation_limit:raw_owner_only"', '"interpretation_limit:exact_item_action_probe"', "interpretation patch label")
replace_once(
    '"purpose": "Join configured RL_5 slot1 selected party, same-session Server actor, and live raw owner/item records; open only the inventory HUD; perform no item activation or save.",',
    '"purpose": "Load slot1 RL_5, join selected party ID1 to same-session Server Hero/key1 and raw owner/item records, then probe one exact kind0/ref548/amount1 owner2 row with guarded right-click; double-click only if rows and the visible surface stay unchanged; reverse only after exact gear hover; no save.",',
    "manifest purpose",
)

replace_once(
    'new_contract = "screenshot-gated slot1 RL_5: selected-party Client ID → same-session Server actor → live owner containers; ordinary inventory-panel open only; no item activation or save"',
    'new_contract = "screenshot-gated slot1 RL_5: selected-party ID1 → same-session Server Hero/key1 and raw owners; exact live kind0/ref548/amount1 row; guarded right-click and a conditional double-click only after unchanged rows and surface; reverse only from exact gear-surface hover; no save"',
    "named contract",
)
replace_once(
    '\'"purpose": "load configured slot1 RL_5; join selected party ID1 to its same-session Server actor and raw owner/item records; open inventory HUD only; no item activation or save",\'',
    "'" + '"purpose": "load configured slot1 RL_5; join selected party ID1 to same-session Server Hero/key1 and live raw owner/item records; exact-hover one owned kind0/ref548 item; one guarded right-click and a conditional double-click only if owner/item rows and visible pixels are unchanged; reverse only from exact destination hover; no save",' + "'",
    "purpose",
)
replace_once(
    '\'"input_scope": "three screenshot-content-gated slot1 menu drags and one HUD inventory-open drag after foreground HWND/PID/TID/title/class checks; no world target, item activation, or save",\'',
    "'" + '"input_scope": "three screenshot-content-gated slot1 menu drags and one HUD inventory-open drag; one exact kind0/ref548/owner2/amount1 right-click and a conditional guarded double-click only if owner/item rows and visible pixels are unchanged; reverse only from exact gear-surface hover; no save",' + "'",
    "input scope",
)
replace_once(
    '\'"interpretation_limit": "Same-session selected-party ID to Server actor key and raw owner/item records only. Owner-container roles, item eligibility, and transfer semantics remain unproven; no item activation or save."}\'',
    "'" + '"interpretation_limit": "Same-session actor and raw owner/item records plus one bounded exact-row action probe; do not infer equipment success without a raw membership change and matching gear-surface hover."}' + "'",
    "interpretation limit",
)
replace_once(
    '        OBSERVATION["native_owner_capture_complete"] = True\n        save_observation()',
    '        OBSERVATION["native_owner_capture_complete"] = True\n'
    '        save_observation()\n'
    '        action_spec = importlib.util.spec_from_file_location("iteration1364_item_action", RUN / "action.py")\n'
    '        if action_spec is None or action_spec.loader is None:\n'
    '            raise RuntimeError("could not load the bounded item-action observer")\n'
    '        action_module = importlib.util.module_from_spec(action_spec)\n'
    '        action_spec.loader.exec_module(action_module)\n'
    '        action_module.run(cap, owner_capture_controller, hwnd)\n'
    '        OBSERVATION["item_transfer_action_complete"] = True\n'
    '        save_observation()',
    "exact-row action hook",
)
replace_once(
    '"semantic_limit": "Raw container membership only; no carried/equipped role or equip eligibility inferred."',
    '"semantic_limit": "This pre-action capture is raw container membership only; action observations are recorded separately."',
    "pre-action semantic limit",
)
replace_once(
    'raise RuntimeError("Iteration1363 forbids gameplay-target hovers and item actions")',
    'raise RuntimeError("Iteration1364 permits item hovers only through the exact-row action module")',
    "fail-closed menu hover",
)
replace_once(
    '"instrumentation": "ReadProcessMemory only; no debugger, process write, item activation, or save",',
    '"instrumentation": "ReadProcessMemory only; no debugger or process-memory write. One ordinary item action is allowed only after exact live-row admission; no save.",',
    "manifest instrumentation",
)
replace_once(
    '"input_contract": "Three screenshot-gated slot1 menu drags plus ordinary HUD inventory-open drag; foreground HWND/PID/TID/title/GX-Class rechecked before every pointer event and immediately before button down.",',
    '"input_contract": "Three screenshot-gated slot1 menu drags and HUD inventory-open drag; one exact-row right-click, a conditional double-click only when all owner/item rows and the visible surface remain unchanged, and a reverse only after exact gear hover; foreground HWND/PID/TID/title/GX-Class rechecked before every pointer event and each button transition; no save.",',
    "manifest input contract",
)

# Add the action patch receipt after the retained owner-capture integration.
replace_once(
    'replace_once("original_hover = menu._hover", owner_setup, "read_only_capture_and_foreground_gate")',
    'replace_once("original_hover = menu._hover", owner_setup, "read_only_capture_and_foreground_gate")\npatches.append("bounded_exact_row_item_action_and_conditional_roundtrip")',
    "patch receipt",
)

# Build the retained observer and manifest but remove its runtime exec for a separate review gate.
tree = ast.parse(text)
prepare_nodes = [
    node for node in tree.body
    if isinstance(node, ast.If) and "--prepare-only" in ast.unparse(node.test)
]
if len(prepare_nodes) != 1:
    raise RuntimeError(f"expected one prepare-only branch, found {len(prepare_nodes)}")
exec_nodes = [
    node for node in tree.body
    if isinstance(node, ast.Expr)
    and isinstance(node.value, ast.Call)
    and isinstance(node.value.func, ast.Name)
    and node.value.func.id == "exec"
    and node.value.args
    and isinstance(node.value.args[0], ast.Name)
    and node.value.args[0].id == "compiled"
]
if len(exec_nodes) != 1:
    raise RuntimeError(f"expected one final runtime exec, found {len(exec_nodes)}")
tree.body = [node for node in tree.body if node not in prepare_nodes and node not in exec_nodes]
namespace = {"__file__": str(Path(__file__).resolve()), "__name__": "__main__"}
exec(compile(ast.fix_missing_locations(tree), str(BASE), "exec"), namespace)
manifest_path = assert_writable_target(RUN / "probe-manifest.json")
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
prepared_path = assert_writable_target(RUN / "prepared-observer.py")
actual_sha = __import__("hashlib").sha256(prepared_path.read_bytes()).hexdigest()
manifest["patched_observer_sha256"] = actual_sha
manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps({
    "status": "PREPARED",
    "run": RUN.relative_to(PROJECT).as_posix(),
    "prepared_observer_sha256": __import__("hashlib").sha256(prepared_path.read_bytes()).hexdigest(),
    "patches": manifest["patches"],
    "runtime_started": False,
}, ensure_ascii=False, indent=2))
