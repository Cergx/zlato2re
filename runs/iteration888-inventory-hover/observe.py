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
RUN = assert_writable_target(PROJECT / "runs" / "iteration888-inventory-hover").resolve()
PROTECTED = tuple(resolve_host_path(name, must_exist=True).resolve() for name in
                  ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if RUN != (PROJECT / "runs" / "iteration888-inventory-hover").resolve():
    raise RuntimeError(f"unexpected run destination: {RUN}")
if any(RUN.is_relative_to(path) for path in PROTECTED):
    raise RuntimeError("run destination overlaps a protected input")
if len(str(RUN)) > 240 or "ghidra_proj\\..\\" in str(RUN).casefold():
    raise RuntimeError(f"unexpectedly long or malformed run path: {RUN}")
if RUN.exists():
    unexpected = [path.name for path in RUN.iterdir() if path.name != "observe.py"]
    if unexpected:
        raise FileExistsError(f"refusing to overwrite prior Iteration888 artifacts: {unexpected}")
RUN.mkdir(parents=True, exist_ok=True)
SCREEN_DIR = assert_writable_target(RUN / "screenshots")
SCREEN_DIR.mkdir(parents=True, exist_ok=False)

FAREWELL_REFERENCE = PROJECT / "runs" / "iteration874-journal-ui" / "screenshots" / "step-014-choice.png"
NOTIFICATION_REFERENCE = PROJECT / "runs" / "iteration881-kotar-farewell-bracket" / "farewell-closed-after-reply.png"
NOTIFICATION_BLANK = PROJECT / "runs" / "iteration881-kotar-farewell-bracket" / "farewell-closed-after-wait.png"
HUD_TOOLTIP_REFERENCE = PROJECT / "runs" / "20261009T225547.473855Z-input-1726d454" / "screenshots" / "step-003-HOVER.png"
PANEL_REFERENCE = PROJECT / "runs" / "iteration887-inventory-ui" / "screenshots" / "inventory-panel-after-click.png"
NO_PANEL_REFERENCE = PROJECT / "runs" / "iteration887-inventory-ui" / "screenshots" / "reward-notification-after-reply.png"
REFERENCE_HASHES = {
    "farewell-open": "5893e9c1cdb8a88989d8e03a9bb9dc07133869aa338090297eb57d61603df7a9",
    "reward-notification": "0b9be3e3ab05bf4aa4978df3942236d6ec055419b5f510a43cc20ef52ca67b3a",
    "notification-blank": "d58edbb987ccbe62307f3192b47649618aab6d2b8f29fb559ef47c7f481de32d",
    "hud-inventory-tooltip": "f8db322bd31d781af22aee187875d98e788826ee86407991ee395ca76bbd1fef",
    "inventory-panel": "4d979022b1bc5e124f2a97724b3892e64a452b4e7cfae19f2809a9bebc611544",
    "no-panel-control": "aef03fbe773882037484e50b2749d712fa1a0d1dcf8f4eab4f796dabb6e1acbe",
}
REFERENCES = {
    "farewell-open": FAREWELL_REFERENCE,
    "reward-notification": NOTIFICATION_REFERENCE,
    "notification-blank": NOTIFICATION_BLANK,
    "hud-inventory-tooltip": HUD_TOOLTIP_REFERENCE,
    "inventory-panel": PANEL_REFERENCE,
    "no-panel-control": NO_PANEL_REFERENCE,
}
for label, path in REFERENCES.items():
    if not path.is_file():
        raise FileNotFoundError(f"missing screenshot reference {label}: {path}")
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if actual != REFERENCE_HASHES[label]:
        raise RuntimeError(f"reference hash mismatch for {label}: {actual}")

INPUTS = [
    "DRAG@768:147", "DRAG@847:724", "DRAG@255:573", "DRAG@255:695",
    "DRAG@753:700", "DRAG@753:700", "DRAG@753:700", "DRAG@255:695",
    "DRAG@300:685", "DRAG@300:635", "DRAG@753:700", "DRAG@753:700",
    "DRAG@753:700", "DRAG@300:685", "DRAG@300:553",
]
INVENTORY_CONTROL = (35, 650)
# Visually centered on the gold loop sprite in slot 2 of the saved Iteration887 screenshot.
ITEM_HOVER_POINT = (228, 727)
MENU_ARGS = [str(Path(menu.__file__).resolve()), "--steps", ",".join(INPUTS),
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]
OBSERVATION = {
    "iteration": 888,
    "status": "PREPARED_BEFORE_LAUNCH",
    "question": "Does hovering the visibly observed gold loop icon in the second populated character-sheet item cell expose a native item tooltip/name?",
    "prior_native_reference": "runs/iteration887-inventory-ui/screenshots/inventory-panel-after-click.png",
    "item_target": {
        "client_point": list(ITEM_HOVER_POINT),
        "derivation": "visual center of the gold loop sprite in the second populated lower-strip cell in the 1024x768 Iteration887 screenshot; not computed from a presumed slot pitch",
        "reference_sha256": REFERENCE_HASHES["inventory-panel"],
    },
    "route": INPUTS,
    "screenshots": [],
    "gates": [],
    "instrumentation": "none; cursor hover only after the screenshot-gated sheet is open",
    "save_or_persistence_test": False,
    "cleanup": "the existing native-input harness owns the disposable process tree, HKCU restoration, and runtime reset",
}


def save_json(path: Path, data: dict) -> None:
    assert_writable_target(path).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_snapshot(hwnd, label: str):
    if not menu._window_alive(hwnd):
        raise RuntimeError(f"owned game window closed before {label}")
    image = menu._grab(hwnd).convert("RGB")
    path = assert_writable_target(SCREEN_DIR / f"{label}.png")
    image.save(path)
    row = {"label": label, "path": str(path.relative_to(PROJECT)),
           "sha256": file_hash(path), "dimensions": list(image.size)}
    OBSERVATION["screenshots"].append(row)
    save_json(RUN / "observation.json", OBSERVATION)
    return image, row


def region_error(image: Image.Image, reference_path: Path, region: tuple[int, int, int, int]) -> float:
    reference = Image.open(reference_path).convert("RGB")
    if image.size != (1024, 768) or reference.size != image.size:
        raise RuntimeError(f"screenshot/reference dimensions disagree: {image.size}/{reference.size}")
    current = image.crop(region).convert("L")
    target = reference.crop(region).convert("L")
    return float(ImageStat.Stat(ImageChops.difference(current, target)).mean[0])


def farewell_gate(image: Image.Image) -> dict:
    region = (230, 520, 700, 575)
    error = region_error(image, FAREWELL_REFERENCE, region)
    return {"expected": "Kotar farewell phrase and visible '1. Прощайте.' reply row",
            "region": list(region), "reference_error": error,
            "accepted": error < 2.0}


def reward_gate(image: Image.Image) -> dict:
    region = (200, 700, 500, 717)
    positive = region_error(image, NOTIFICATION_REFERENCE, region)
    blank = region_error(image, NOTIFICATION_BLANK, region)
    return {"expected_visible_text": "Получен предмет: Браслет Алдана",
            "region": list(region), "positive_reference_error": positive,
            "blank_control_error": blank,
            "accepted": positive < 2.0 and blank > positive + 5.0}


def inventory_hud_gate(image: Image.Image, no_tooltip: Image.Image) -> dict:
    region = (0, 570, 195, 630)
    positive = region_error(image, HUD_TOOLTIP_REFERENCE, region)
    blank = float(ImageStat.Stat(ImageChops.difference(
        image.crop(region).convert("L"), no_tooltip.crop(region).convert("L"))).mean[0])
    return {"expected_visible_text": "Инвентарь [I]", "region": list(region),
            "positive_reference_error": positive, "no-tooltip_control_error": blank,
            "accepted": positive < 2.0 and blank > positive + 5.0}


def panel_gate(image: Image.Image) -> dict:
    # Require both the selected page heading and the visible gold-loop cell, with a no-panel control.
    regions = {"character_sheet_heading": (278, 0, 650, 45),
               "second_populated_item_cell": (198, 694, 259, 760)}
    positive = {name: region_error(image, PANEL_REFERENCE, box) for name, box in regions.items()}
    no_panel = Image.open(NO_PANEL_REFERENCE).convert("RGB")
    negative = {
        name: float(ImageStat.Stat(ImageChops.difference(
            image.crop(box).convert("L"), no_panel.crop(box).convert("L"))).mean[0])
        for name, box in regions.items()
    }
    return {"expected": "native ХАРАКТЕРИСТИКИ page and the gold-loop item cell shown in Iteration887",
            "regions": {name: list(box) for name, box in regions.items()},
            "positive_reference_errors": positive,
            "no-panel_control_errors": negative,
            "accepted": all(positive[name] < 2.0 and negative[name] > positive[name] + 5.0
                            for name in regions)}


original_drag = menu._move_and_click
route_index = 0


def controlled_drag(hwnd, x, y, **kwargs):
    global route_index
    if route_index >= len(INPUTS):
        raise RuntimeError(f"unexpected extra route drag: {(x, y)}")
    expected = tuple(int(part) for part in INPUTS[route_index].split("@", 1)[1].split(":"))
    if (x, y) != expected:
        raise RuntimeError(f"route changed at {route_index}: {(x, y)} != {expected}")
    terminal = route_index == len(INPUTS) - 1
    route_index += 1
    if not terminal:
        return original_drag(hwnd, x, y, **kwargs)

    time.sleep(1.0)
    farewell_image, _ = save_snapshot(hwnd, "farewell-open-before-reply")
    gate = farewell_gate(farewell_image)
    OBSERVATION["gates"].append({"name": "farewell-open", **gate})
    save_json(RUN / "observation.json", OBSERVATION)
    if not gate["accepted"]:
        raise RuntimeError(f"refusing reply because the farewell gate failed: {gate}")

    reply_result = original_drag(hwnd, x, y, **kwargs)
    time.sleep(1.0)
    reward_image, _ = save_snapshot(hwnd, "reward-notification-after-reply")
    gate = reward_gate(reward_image)
    OBSERVATION["gates"].append({"name": "reward-notification", **gate})
    save_json(RUN / "observation.json", OBSERVATION)
    if not gate["accepted"]:
        raise RuntimeError(f"refusing inventory test because the reward gate failed: {gate}")

    hud_hover = menu._hover(hwnd, *INVENTORY_CONTROL, 1.0)
    time.sleep(0.25)
    hud_image, _ = save_snapshot(hwnd, "inventory-hud-tooltip-before-click")
    gate = inventory_hud_gate(hud_image, reward_image)
    OBSERVATION["gates"].append({"name": "inventory-HUD-tooltip", **gate})
    OBSERVATION["inventory_hud_hover"] = {"client_point": list(INVENTORY_CONTROL), "result": hud_hover}
    if not gate["accepted"]:
        raise RuntimeError(f"refusing inventory click because the HUD tooltip gate failed: {gate}")

    inventory_click = original_drag(hwnd, *INVENTORY_CONTROL, **kwargs)
    time.sleep(1.5)
    panel_image, panel_row = save_snapshot(hwnd, "character-sheet-before-item-hover")
    gate = panel_gate(panel_image)
    OBSERVATION["gates"].append({"name": "character-sheet-and-item-cell", **gate})
    OBSERVATION["character_sheet"] = {"screenshot": panel_row,
                                       "inventory_click_client_point": list(INVENTORY_CONTROL)}
    save_json(RUN / "observation.json", OBSERVATION)
    if not gate["accepted"]:
        raise RuntimeError(f"refusing item hover because the sheet/cell gate failed: {gate}")

    item_hover = menu._hover(hwnd, *ITEM_HOVER_POINT, 1.5)
    time.sleep(0.2)
    hover_image, hover_row = save_snapshot(hwnd, "character-sheet-after-item-hover")
    OBSERVATION["item_hover"] = {"client_point": list(ITEM_HOVER_POINT),
                                  "result": item_hover,
                                  "screenshot": hover_row,
                                  "post_hover_delta_only_descriptive": float(ImageStat.Stat(
                                      ImageChops.difference(panel_image.convert("L"),
                                                            hover_image.convert("L"))).mean[0]),
                                  "visual_review_required": True}
    save_json(RUN / "observation.json", OBSERVATION)
    return {"key": "DRAG", "client_point": list(INVENTORY_CONTROL),
            "composed_inputs": [reply_result, inventory_click],
            "meaning": "the screenshot-gated farewell reply, inventory panel click, and cursor-only item hover"}


runtime_work = resolve_host_path("runtime_work", must_exist=True).resolve()
runtime_base = resolve_host_path("runtime_base", must_exist=True).resolve()
for path in (runtime_work, runtime_base):
    if not path.is_relative_to(PROJECT):
        raise RuntimeError(f"runtime path is not project-local: {path}")
manifest = {
    "iteration": 888,
    "purpose": "capture a native tooltip/name from the already-visible gold-loop item cell",
    "outer_command_argv": [str(Path(sys.executable).resolve()), str(Path(__file__).resolve())],
    "working_directory": str(PROJECT),
    "runtime_work": str(runtime_work),
    "runtime_base": str(runtime_base),
    "run_output": str(RUN),
    "protected_roots_read_only": [str(path) for path in PROTECTED],
    "timeout_seconds": 600,
    "stdout_cap_bytes": 1048576,
    "harness_argv": MENU_ARGS,
    "harness_shell": False,
    "harness_launch": "tools._native_menu_input.main; existing DXWnd/game process creation uses the proven exact runtime executable path and shell=False",
    "input_sequence": INPUTS + ["cursor-only HOVER@35:650 after reward gate",
                                  "DRAG@35:650 after inventory HUD tooltip gate",
                                  "cursor-only HOVER@228:727 after character-sheet/item-cell gate"],
    "screenshot_gate_references": REFERENCE_HASHES,
    "new_ui_target": {"client_point": list(ITEM_HOVER_POINT),
                       "visual_reference": "runs/iteration887-inventory-ui/screenshots/inventory-panel-after-click.png",
                       "no_click": True},
    "scope": "One prior native route reproduced as setup; one item-cell hover; no keyboard, save, process-memory read, or instrumentation.",
}
assert_writable_target(RUN / "execution-manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
OBSERVATION["execution_manifest"] = str((RUN / "execution-manifest.json").relative_to(PROJECT))
save_json(RUN / "observation.json", OBSERVATION)

menu._move_and_click = controlled_drag
sys.argv = MENU_ARGS
stdout = io.StringIO()
try:
    with redirect_stdout(stdout):
        harness_code = menu.main()
    text = stdout.getvalue()
    if len(text.encode("utf-8")) > 1048576:
        raise RuntimeError("harness stdout exceeded the 1 MiB capture cap")
    assert_writable_target(RUN / "harness-stdout.log").write_text(text, encoding="utf-8")
    OBSERVATION["harness"] = {"return_code": harness_code,
                              "route_drags_intercepted": route_index,
                              "stdout_path": "runs/iteration888-inventory-hover/harness-stdout.log"}
    OBSERVATION["status"] = "COMPLETED" if harness_code == 0 else "FAILED"
except BaseException as exc:
    OBSERVATION["status"] = "FAILED"
    OBSERVATION["error"] = f"{type(exc).__name__}: {exc}"
    try:
        assert_writable_target(RUN / "harness-stdout.log").write_text(
            stdout.getvalue()[-1048576:], encoding="utf-8")
    except Exception:
        pass
finally:
    save_json(RUN / "observation.json", OBSERVATION)
if OBSERVATION["status"] != "COMPLETED":
    raise SystemExit(1)
