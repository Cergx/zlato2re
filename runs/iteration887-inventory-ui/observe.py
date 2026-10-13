from __future__ import annotations

import hashlib
import io
import json
import sys
import time
from contextlib import redirect_stdout
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
from tools import _native_menu_input as menu

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
RUN = assert_writable_target(PROJECT / "runs" / "iteration887-inventory-ui").resolve()
PROTECTED = tuple(resolve_host_path(name, must_exist=True).resolve() for name in
                  ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if RUN != (PROJECT / "runs" / "iteration887-inventory-ui").resolve():
    raise RuntimeError(f"unexpected run destination: {RUN}")
if any(RUN.is_relative_to(path) for path in PROTECTED):
    raise RuntimeError("run destination overlaps a protected input")
if len(str(RUN)) > 240 or "ghidra_proj\\..\\" in str(RUN).casefold():
    raise RuntimeError(f"unexpectedly long or malformed run path: {RUN}")
for name in ("execution-manifest.json", "inventory-observation.json", "harness-stdout.log",
             "farewell-open.png", "reward-notification.png", "inventory-tooltip.png",
             "inventory-panel-after-click.png"):
    if (RUN / name).exists():
        raise FileExistsError(f"refusing to overwrite existing iteration887 evidence: {name}")

RUN.mkdir(parents=True, exist_ok=True)
SCREEN_DIR = assert_writable_target(RUN / "screenshots")
SCREEN_DIR.mkdir(parents=True, exist_ok=True)
FAREWELL_REFERENCE = PROJECT / "runs" / "iteration874-journal-ui" / "screenshots" / "step-014-choice.png"
NOTIFICATION_REFERENCE = PROJECT / "runs" / "iteration881-kotar-farewell-bracket" / "farewell-closed-after-reply.png"
NOTIFICATION_BLANK = PROJECT / "runs" / "iteration881-kotar-farewell-bracket" / "farewell-closed-after-wait.png"
INVENTORY_TOOLTIP_REFERENCE = PROJECT / "runs" / "20261009T225547.473855Z-input-1726d454" / "screenshots" / "step-003-HOVER.png"
REFERENCE_HASHES = {
    "farewell-open": "5893e9c1cdb8a88989d8e03a9bb9dc07133869aa338090297eb57d61603df7a9",
    "reward-notification": "0b9be3e3ab05bf4aa4978df3942236d6ec055419b5f510a43cc20ef52ca67b3a",
    "notification-blank": "d58edbb987ccbe62307f3192b47649618aab6d2b8f29fb559ef47c7f481de32d",
    "inventory-tooltip": "f8db322bd31d781af22aee187875d98e788826ee86407991ee395ca76bbd1fef",
}
REFERENCES = {
    "farewell-open": FAREWELL_REFERENCE,
    "reward-notification": NOTIFICATION_REFERENCE,
    "notification-blank": NOTIFICATION_BLANK,
    "inventory-tooltip": INVENTORY_TOOLTIP_REFERENCE,
}
for label, path in REFERENCES.items():
    if not path.is_file():
        raise FileNotFoundError(f"missing screenshot gate reference {label}: {path}")
    actual_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual_hash != REFERENCE_HASHES[label]:
        raise RuntimeError(f"screenshot gate reference changed for {label}: {actual_hash}")

INPUTS = [
    "DRAG@768:147", "DRAG@847:724", "DRAG@255:573", "DRAG@255:695",
    "DRAG@753:700", "DRAG@753:700", "DRAG@753:700", "DRAG@255:695",
    "DRAG@300:685", "DRAG@300:635", "DRAG@753:700", "DRAG@753:700",
    "DRAG@753:700", "DRAG@300:685", "DRAG@300:553",
]
INVENTORY_CONTROL = (35, 650)
MENU_ARGS = [str(Path(menu.__file__).resolve()), "--steps", ",".join(INPUTS),
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]
OBSERVATION = {
    "iteration": 887,
    "status": "PREPARED_BEFORE_LAUNCH",
    "question": "Does the already-observed current-item owner delta appear on a real native inventory surface, and what visible slot/name/icon is shown?",
    "route": INPUTS,
    "new_control_probe": {
        "input": "move-and-hold click",
        "client_point": list(INVENTORY_CONTROL),
        "grounding": "An earlier screenshot-content-gated hover at client (35,650) visibly produced the native HUD tooltip 'Инвентарь [I]'; this run clicks that exact HUD control once, not the previously tested I key.",
        "item_delta_reference": "Iteration885 same-session owner delta kind25/ref1019/amount1; reply-interval observation is not persistence.",
    },
    "screenshots": [],
    "gates": [],
    "cleanup": "The proven menu-input harness owns the disposable DXWnd/game process tree, HKCU snapshot/restore, runtime reset, and cleanup.",
}

def save_json(path: Path, data: dict) -> None:
    assert_writable_target(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_snapshot(hwnd, label: str):
    if menu._window_alive(hwnd) is False:
        raise RuntimeError(f"owned game window closed before {label}")
    image = menu._grab(hwnd).convert("RGB")
    path = assert_writable_target(SCREEN_DIR / f"{label}.png")
    image.save(path)
    row = {"label": label, "path": str(path.relative_to(PROJECT)),
           "sha256": hash_file(path), "size": list(image.size)}
    OBSERVATION["screenshots"].append(row)
    save_json(RUN / "inventory-observation.json", OBSERVATION)
    return image, row


def region_error(image: Image.Image, reference_path: Path, region: tuple[int, int, int, int]) -> float:
    reference = Image.open(reference_path).convert("RGB")
    if image.size != (1024, 768) or reference.size != image.size:
        raise RuntimeError(f"screenshot/reference dimension mismatch: {image.size}, {reference.size}")
    current = image.crop(region).convert("L")
    reference_crop = reference.crop(region).convert("L")
    return float(ImageStat.Stat(ImageChops.difference(current, reference_crop)).mean[0])


def dialogue_gone(image: Image.Image) -> bool:
    crop = image.crop((190, 500, 825, 705)).convert("L")
    histogram = crop.histogram()
    total = sum(histogram)
    return sum(histogram[130:]) / total < 0.08


def farewell_open_gate(image: Image.Image) -> dict:
    region = (230, 520, 700, 575)
    error = region_error(image, FAREWELL_REFERENCE, region)
    return {"expected": "Kotar farewell phrase and visible '1. Прощайте.' reply row",
            "region": list(region), "dialogue_open": not dialogue_gone(image),
            "mean_abs_luma": error, "accepted": (not dialogue_gone(image) and error < 2.0)}


def reward_gate(image: Image.Image) -> dict:
    region = (200, 700, 500, 717)
    positive = region_error(image, NOTIFICATION_REFERENCE, region)
    blank = region_error(image, NOTIFICATION_BLANK, region)
    return {"expected_visible_text": "Получен предмет: Браслет Алдана",
            "region": list(region), "positive_error": positive, "blank_error": blank,
            "accepted": (positive < 2.0 and blank > positive + 5.0)}


def inventory_tooltip_gate(image: Image.Image, no_tooltip_image: Image.Image) -> dict:
    region = (0, 570, 195, 630)
    positive = region_error(image, INVENTORY_TOOLTIP_REFERENCE, region)
    difference = ImageChops.difference(image.crop(region).convert("L"),
                                       no_tooltip_image.crop(region).convert("L"))
    blank = float(ImageStat.Stat(difference).mean[0])
    return {"expected_visible_text": "Инвентарь [I]",
            "region": list(region), "tooltip_reference_error": positive,
            "pre-hover_no-tooltip_error": blank,
            "accepted": (positive < 2.0 and blank > positive + 5.0)}


original_drag = menu._move_and_click
route_index = 0

def controlled_drag(hwnd, x, y, **kwargs):
    global route_index
    if route_index >= len(INPUTS):
        raise RuntimeError(f"unexpected additional route drag at {(x, y)}")
    expected = INPUTS[route_index].split("@", 1)[1]
    expected_point = tuple(int(part) for part in expected.split(":"))
    if (x, y) != expected_point:
        raise RuntimeError(f"route changed at index {route_index}: got {(x, y)}, expected {expected_point}")
    is_final_reply = route_index == len(INPUTS) - 1
    route_index += 1
    if not is_final_reply:
        return original_drag(hwnd, x, y, **kwargs)

    time.sleep(1.0)
    open_image, _ = save_snapshot(hwnd, "farewell-open-before-reply")
    open_result = farewell_open_gate(open_image)
    OBSERVATION["gates"].append({"name": "farewell-open", **open_result})
    save_json(RUN / "inventory-observation.json", OBSERVATION)
    if not open_result["accepted"]:
        raise RuntimeError(f"refusing terminal reply because farewell screenshot gate failed: {open_result}")

    reply_result = original_drag(hwnd, x, y, **kwargs)
    time.sleep(1.0)
    reward_image, _ = save_snapshot(hwnd, "reward-notification-after-reply")
    reward_result = reward_gate(reward_image)
    OBSERVATION["gates"].append({"name": "reward-notification", **reward_result})
    save_json(RUN / "inventory-observation.json", OBSERVATION)
    if not reward_result["accepted"]:
        raise RuntimeError(f"refusing inventory probe because item-notification screenshot gate failed: {reward_result}")

    hover_result = menu._hover(hwnd, *INVENTORY_CONTROL, 1.0)
    time.sleep(0.25)
    tooltip_image, _ = save_snapshot(hwnd, "inventory-tooltip-before-click")
    no_tooltip_image = reward_image
    tooltip_result = inventory_tooltip_gate(tooltip_image, no_tooltip_image)
    OBSERVATION["gates"].append({"name": "inventory-tooltip", **tooltip_result})
    OBSERVATION["hover_input"] = {"control": "HUD inventory", "client_point": list(INVENTORY_CONTROL),
                                   "harness_result": hover_result}
    if not tooltip_result["accepted"]:
        raise RuntimeError(f"refusing HUD click because inventory tooltip screenshot gate failed: {tooltip_result}")
    user32 = menu.C.WinDLL("user32", use_last_error=True)
    user32.GetForegroundWindow.restype = menu.W.HWND
    if user32.GetForegroundWindow() != hwnd:
        raise RuntimeError("refusing inventory click because owned game lost foreground")
    inventory_click_result = original_drag(hwnd, *INVENTORY_CONTROL, **kwargs)
    OBSERVATION["inventory_control_click"] = {"client_point": list(INVENTORY_CONTROL),
                                              "harness_result": inventory_click_result,
                                              "sent_after_reward_and_tooltip_screenshot_gates": True}
    time.sleep(1.5)
    panel_image, panel_row = save_snapshot(hwnd, "inventory-panel-after-click")
    panel_stats = menu._stats(panel_image)
    OBSERVATION["inventory_panel_capture"] = {
        "screenshot": panel_row,
        "visual_review_required": True,
        "classification": "not inferred from pixel delta or harness content statistics",
        "stats": panel_stats,
        "question": "Record whether a native inventory panel is visible and the exact item slot/name/icon shown.",
    }
    save_json(RUN / "inventory-observation.json", OBSERVATION)
    return {"key": "DRAG", "client_point": list(INVENTORY_CONTROL),
            "composed_inputs": [reply_result, inventory_click_result],
            "meaning": "the expected terminal reply and screenshot-gated native inventory HUD click"}


# Validate every output path and record the exact planned invocation before native execution.
manifest = {
    "iteration": 887,
    "purpose": "one screenshot-gated native UI-consumption probe after the established Kotar item-reward route",
    "outer_execution": {"executable": str(Path(sys.executable).resolve()),
                        "script": str(Path(__file__).resolve()),
                        "cwd": str(PROJECT),
                        "launcher": "functions.bash invokes this project-local Python script; the established harness launches DxWnd with shell=False",
                        "timeout_seconds": 600, "output_cap_bytes": 1048576},
    "project_root": str(PROJECT),
    "run_output": str(RUN),
    "protected_roots_read_only": [str(path) for path in PROTECTED],
    "runtime_work": str(resolve_host_path("runtime_work", must_exist=True).resolve()),
    "runtime_baseline": str(resolve_host_path("runtime_base", must_exist=True).resolve()),
    "harness_argv": MENU_ARGS,
    "harness_cwd": str(PROJECT),
    "harness_shell": False,
    "harness_process_launch": "tools._native_menu_input.main() invokes the existing proven DxWnd subprocess with shell=False and exact validated runtime-work executable path",
    "input_sequence": INPUTS + ["HOVER@35:650 after the screenshot-confirmed reward", "DRAG@35:650 after the screenshot-confirmed inventory tooltip"],
    "state_gate": "Before each new input, require screenshot content to match the established open farewell, exact Aldan bracelet reward notification, and exact prior inventory HUD tooltip regions.",
    "reference_hashes": REFERENCE_HASHES,
    "scope": "No keyboard input, no save, no code instrumentation; one inventory HUD click only after the identical item-reward route.",
}
save_json(RUN / "execution-manifest.json", manifest)
OBSERVATION["execution_manifest"] = str((RUN / "execution-manifest.json").relative_to(PROJECT))
OBSERVATION["status"] = "PREPARED_BEFORE_LAUNCH"
save_json(RUN / "inventory-observation.json", OBSERVATION)
menu._move_and_click = controlled_drag
sys.argv = MENU_ARGS
stdout = io.StringIO()
try:
    with redirect_stdout(stdout):
        harness_code = menu.main()
    harness_text = stdout.getvalue()
    if len(harness_text.encode("utf-8")) > 1_048_576:
        raise RuntimeError("harness stdout exceeded the 1 MiB diagnostic cap")
    assert_writable_target(RUN / "harness-stdout.log").write_text(harness_text, encoding="utf-8")
    OBSERVATION["harness"] = {"return_code": harness_code,
                              "stdout_path": "runs/iteration887-inventory-ui/harness-stdout.log",
                              "route_drags_intercepted": route_index}
    OBSERVATION["status"] = "COMPLETED" if harness_code == 0 else "FAILED"
except BaseException as exc:
    OBSERVATION["status"] = "FAILED"
    OBSERVATION["error"] = f"{type(exc).__name__}: {exc}"
    try:
        assert_writable_target(RUN / "harness-stdout.log").write_text(stdout.getvalue()[-1048576:], encoding="utf-8")
    except Exception:
        pass
finally:
    save_json(RUN / "inventory-observation.json", OBSERVATION)
if OBSERVATION.get("status") != "COMPLETED":
    raise SystemExit(1)
