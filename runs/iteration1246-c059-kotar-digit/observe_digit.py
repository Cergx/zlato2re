from __future__ import annotations

import ast
import ctypes as C
import ctypes.wintypes as W
import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
from automation.goldenctl import process_rows
from PIL import Image, ImageChops, ImageStat
from tools import _native_menu_input as menu

RUN_ID = "iteration1246-c059-kotar-digit"
PROJECT = resolve_host_path("project_root", must_exist=True)
OUT = (PROJECT / "runs" / RUN_ID).resolve()
assert OUT == PROJECT.resolve() / "runs" / RUN_ID
OUT.mkdir(parents=True, exist_ok=True)
assert_writable_target(OUT / "observe_digit.py")
BASE = PROJECT / "runs" / "iteration934-initial-inputs" / "observe.py"
BASE_SHA256 = "1ac2ff88c87cd2d0cac916c32e13ff2e4b58afe5b2bbb234a7bca8f450bf93d1"
if hashlib.sha256(BASE.read_bytes()).hexdigest() != BASE_SHA256:
    raise RuntimeError("verified Iteration934 startup observer changed; refusing to derive")

U = C.WinDLL("user32", use_last_error=True)
U.GetForegroundWindow.restype = W.HWND
U.IsWindow.argtypes = [W.HWND]
U.IsWindow.restype = W.BOOL
CURRENT_HWND = 0
RAW_GRAB = menu._grab
RAW_SEND_SCAN = menu._send_scan


def diagnostic_grab(hwnd):
    global CURRENT_HWND
    CURRENT_HWND = int(hwnd)
    try:
        return RAW_GRAB(hwnd)
    except BaseException as exc:
        report = {
            "hwnd": hex(int(hwnd)),
            "is_window": bool(U.IsWindow(hwnd)),
            "foreground_hwnd": hex(int(U.GetForegroundWindow() or 0)),
            "game_or_dxwnd_processes": [
                row for row in process_rows()
                if row.get("name", "").casefold() in {"goldenland.exe", "dxwnd.exe"}
            ],
            "error": f"{type(exc).__name__}: {exc}",
        }
        if "OUT" in globals():
            (OUT / "invalid-window-diagnostic.json").write_text(
                json.dumps(report, indent=2), encoding="utf-8"
            )
        raise


def _state_values(snapshot):
    variables = snapshot["initial_numeric_inputs"]["variables"]
    return {
        name: {
            "double": variables[name]["double"],
            "raw": variables[name]["raw"],
            "type_word": variables[name]["type_word"],
            "stable": variables[name]["stable"],
        }
        for name in ("LastPhrase", "LastAnswer", "Kotar_povtor")
    }


def _row_mad(image, reference):
    region = (230, 563, 390, 592)
    diff = ImageChops.difference(
        image.crop(region).convert("L"), reference.crop(region).convert("L")
    )
    return ImageStat.Stat(diff).mean[0]


def _text_mad(left, right):
    region = (230, 520, 800, 610)
    diff = ImageChops.difference(
        left.crop(region).convert("L"), right.crop(region).convert("L")
    )
    return ImageStat.Stat(diff).mean[0]


def _capture(label, hwnd):
    path = assert_writable_target(OUT / f"{label}.png")
    image = menu._grab(hwnd).convert("RGB")
    image.save(path)
    baseline(label, path)
    return image, obs["snapshots"][-1], path


def _same_kotar_identity(snapshot):
    client = [
        row for row in snapshot["client_entities"]
        if row.get("entity_id") == 2
        and "Котар" in row.get("name_region_cp1251", "")
    ]
    server = snapshot["server_type2_positions"].get("2")
    counts = snapshot["server_type2_actor_count_by_key"]
    return (
        len(client) == 1
        and counts.get("2") == 1
        and server is not None
        and server.get("actor_key") == 2
        and server.get("name_region_cp1251") == "L1_3.P1_Kotar"
    ), {
        "client_id2_matches": client,
        "server_key2": server,
        "server_key2_count": counts.get("2"),
    }


def _send_digit1(count):
    if count != 1:
        raise RuntimeError("C059 permits exactly one DIK_1 press")
    hwnd = CURRENT_HWND
    if not hwnd or not U.IsWindow(hwnd) or U.GetForegroundWindow() != hwnd:
        raise RuntimeError("DIK_1 refused: live foreground GX-Class HWND gate failed")
    before_image, before, before_path = _capture("digit1-before", hwnd)
    ref = Image.open(
        PROJECT / "runs" / "iteration581-startup-row-repro" / "screenshots" / "row-plus-0.0s.png"
    ).convert("RGB")
    negative = Image.open(OUT / "setup.png").convert("RGB")
    row_mad = _row_mad(before_image, ref)
    negative_mad = _row_mad(negative, ref)
    identity_ok, identity = _same_kotar_identity(before)
    values_before = _state_values(before)
    initial_ok = all(values_before[name]["double"] == 0.0 for name in ("LastPhrase", "LastAnswer"))
    if row_mad >= 5.0 or negative_mad <= 5.0 or not identity_ok or not initial_ok:
        raise RuntimeError(
            "DIK_1 refused: initial Kotar-row gate failed; "
            + json.dumps({"row_mad": row_mad, "negative_mad": negative_mad,
                          "identity_ok": identity_ok, "initial_values": values_before},
                         ensure_ascii=False)
        )
    owners_before = {
        key: before["inventory_name_region"][key]
        for key in ("equipment_owner_key_raw_plus_0x0c", "current_owner_key_raw_plus_0x10")
    }
    sent = RAW_SEND_SCAN("DIK_1", 1, hold=0.15)
    time.sleep(1.0)
    after_image, after, after_path = _capture("digit1-after", hwnd)
    values_after = _state_values(after)
    identity_after_ok, identity_after = _same_kotar_identity(after)
    owners_after = {
        key: after["inventory_name_region"][key]
        for key in ("equipment_owner_key_raw_plus_0x0c", "current_owner_key_raw_plus_0x10")
    }
    result = {
        "input": sent,
        "scan_code": "0x02 (configured DIK_1)",
        "press_release_hold_seconds": 0.15,
        "screenshot_gate": {
            "reference": "runs/iteration581-startup-row-repro/screenshots/row-plus-0.0s.png",
            "row_region": [230, 563, 390, 592],
            "positive_mad": row_mad,
            "negative_setup_mad": negative_mad,
            "passed": True,
        },
        "before": {
            "screenshot": str(before_path.relative_to(PROJECT)),
            "sha256": hashlib.sha256(before_path.read_bytes()).hexdigest(),
            "named_values": values_before,
            "identity": identity,
            "hero_owner_keys": owners_before,
        },
        "after": {
            "screenshot": str(after_path.relative_to(PROJECT)),
            "sha256": hashlib.sha256(after_path.read_bytes()).hexdigest(),
            "named_values": values_after,
            "identity": identity_after,
            "hero_owner_keys": owners_after,
        },
        "text_region_mad_before_vs_after": _text_mad(before_image, after_image),
        "named_values_changed": values_before != values_after,
        "hero_owner_keys_stable": owners_before == owners_after,
        "kotar_identity_stable": identity_ok and identity_after_ok,
        "same_session_pid": before.get("pid") == after.get("pid"),
    }
    result["key2_ready"] = {
        "screenshot": result["after"]["screenshot"],
        "screenshot_sha256": result["after"]["sha256"],
        "named_values": values_after,
        "text_region_mad": result["text_region_mad_before_vs_after"],
        "manual_two_choice_review_required": True,
    }
    obs["digit_probe"] = {"key1": result}
    save()
    return sent


def _send_digit2(count):
    if count != 1:
        raise RuntimeError("C059 permits at most one DIK_2 press")
    probe = obs.get("digit_probe", {}).get("key1")
    if not probe:
        raise RuntimeError("DIK_2 refused: no completed DIK_1 bracket")
    approval_path = OUT / "key2-approval.json"
    deadline = time.monotonic() + 120.0
    while not approval_path.is_file() and time.monotonic() < deadline:
        time.sleep(0.25)
    if not approval_path.is_file():
        obs["digit_probe"]["key2"] = {
            "status": "NOT_SENT",
            "reason": "no screenshot-bound decision within the bounded 120s gate",
        }
        save()
        return {"key": "DIK_2", "scan_code": "0x03", "events": 0, "skipped": True}
    approval = json.loads(approval_path.read_text(encoding="utf-8"))
    if approval.get("decision") == "skip":
        obs["digit_probe"]["key2"] = {
            "status": "NOT_SENT",
            "reason": approval.get("reason"),
            "approval": approval,
        }
        save()
        return {"key": "DIK_2", "scan_code": "0x03", "events": 0, "skipped": True}
    if (
        approval.get("decision") != "select_key2"
        or approval.get("screenshot_sha256") != probe["key2_ready"]["screenshot_sha256"]
        or approval.get("visible_choice_count") != 2
        or not approval.get("choice_1_text")
        or not approval.get("choice_2_text")
    ):
        raise RuntimeError("DIK_2 refused: screenshot-bound two-choice approval is invalid")
    hwnd = CURRENT_HWND
    if not hwnd or not U.IsWindow(hwnd) or U.GetForegroundWindow() != hwnd:
        raise RuntimeError("DIK_2 refused: live foreground GX-Class HWND gate failed")
    before_image, before, before_path = _capture("digit2-before", hwnd)
    approved = Image.open(PROJECT / probe["key2_ready"]["screenshot"]).convert("RGB")
    values_before = _state_values(before)
    if (
        _text_mad(approved, before_image) >= 2.0
        or values_before != probe["key2_ready"]["named_values"]
        or not _same_kotar_identity(before)[0]
    ):
        raise RuntimeError("DIK_2 refused: current dialogue page or same-session state changed after approval")
    sent = RAW_SEND_SCAN("DIK_2", 1, hold=0.15)
    time.sleep(1.0)
    after_image, after, after_path = _capture("digit2-after", hwnd)
    values_after = _state_values(after)
    obs["digit_probe"]["key2"] = {
        "status": "SENT",
        "approval": approval,
        "input": sent,
        "scan_code": "0x03 (configured DIK_2)",
        "press_release_hold_seconds": 0.15,
        "before": {"screenshot": str(before_path.relative_to(PROJECT)),
                   "named_values": values_before},
        "after": {"screenshot": str(after_path.relative_to(PROJECT)),
                  "named_values": values_after},
        "text_region_mad_before_vs_after": _text_mad(before_image, after_image),
        "named_values_changed": values_before != values_after,
        "same_session_pid": before.get("pid") == after.get("pid"),
    }
    save()
    return sent


def c059_send_scan(name, count=1, hold=0.0):
    if name == "DIK_1":
        return _send_digit1(count)
    if name == "DIK_2":
        return _send_digit2(count)
    return RAW_SEND_SCAN(name, count, hold)


# Capture invalid-window diagnostics without replacing the proven screenshot path.
menu._grab = diagnostic_grab
menu.SCANCODE.update({"DIK_1": 0x02, "DIK_2": 0x03})
menu._send_scan = c059_send_scan

source = BASE.read_text(encoding="utf-8")
outer = ast.parse(source, filename=str(BASE))
for node in ast.walk(outer):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        node.value = (
            node.value.replace("runs/iteration934-initial-inputs", f"runs/{RUN_ID}")
            .replace("iteration=934", "iteration=1246")
            .replace(
                "fresh initial Kotar numeric world inputs; no reply or output injection",
                "screenshot/identity-gated top-row digit selection of the current Kotar reply",
            )
            .replace(
                "inherited exact2-step startup and finally cleanup; no reply",
                "inherited fresh-start route and finally cleanup; bounded DIK_1 plus optional screenshot-gated DIK_2",
            )
        )

exec_nodes = [
    i for i, node in enumerate(outer.body)
    if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
    and isinstance(node.value.func, ast.Name) and node.value.func.id == "exec"
]
if len(exec_nodes) != 1:
    raise RuntimeError(f"expected one startup-tree exec, found {len(exec_nodes)}")
patch_code = '''
# C059: append only the current-page top-row digit checks.
assignment.value = ast.parse(
    "dict(" + ast.unparse(assignment.value)
    + ", route=['DRAG@768:147', 'DRAG@847:724', 'SCAN:DIK_1', 'SCAN:DIK_2'])",
    mode='eval').body
snapshot_checks = [node for node in ast.walk(tree)
                   if isinstance(node, ast.Compare)
                   and ast.unparse(node) == "len(obs['snapshots']) == 2"]
if len(snapshot_checks) != 1:
    raise RuntimeError(f'expected one bounded-snapshot count guard, found {len(snapshot_checks)}')
snapshot_checks[0].ops = [ast.GtE()]
'''
patch_nodes = ast.parse(patch_code).body
# Insert after the existing assignment.value rewrite, before final compilation.
assignment_value_index = next(
    i for i, node in enumerate(outer.body)
    if isinstance(node, ast.Assign)
    and any(isinstance(target, ast.Attribute) and ast.unparse(target) == "assignment.value"
            for target in node.targets)
)
outer.body[assignment_value_index + 1:assignment_value_index + 1] = patch_nodes
ast.fix_missing_locations(outer)

assert_writable_target(OUT / "derived-source.sha256").write_text(
    json.dumps({
        "base_observer": str(BASE.relative_to(PROJECT)),
        "base_sha256": BASE_SHA256,
        "derived_observer": str(Path(__file__).resolve().relative_to(PROJECT)),
        "derived_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "One screenshot/identity/foreground-gated DIK_1 press-release; DIK_2 only after visual review of a two-choice page. ReadProcessMemory only; no debugger or writes.",
        "previous_generic_runner_failure": "runs/20261026T034850.382024Z-input-8058ae9c/manifest.json: invalid HWND before any input; work reset and no process remained",
    }, indent=2),
    encoding="utf-8",
)
exec(compile(outer, str(BASE), "exec"), globals())
