from __future__ import annotations

import importlib.util
import os
import sys
import time
from pathlib import Path
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "runs" / "iteration789-slot5-load-03"
RUN.mkdir(parents=True, exist_ok=False)
(RUN / "screenshots").mkdir()
(RUN / "diagnostics").mkdir()
sys.path.insert(0, str(ROOT))
os.environ["ZLATO2RE_RUN_DIR"] = str(RUN)
CONTROLLER_PATH = ROOT / "runs" / "20261009T141408.749362Z-input-object-7c9a13f2" / "controller.py"
spec = importlib.util.spec_from_file_location("iteration789_controller_auto", CONTROLLER_PATH)
controller = importlib.util.module_from_spec(spec)
spec.loader.exec_module(controller)
controller.STEPS = [
    ("menu", "load_menu", 770, 235),
    ("load_menu", "slot5_selected", 210, 560),
    ("slot5_selected", "loaded_candidate", 618, 693),
]
controller.STAGE_GATES.update({
    "load_menu": {"min_colors": 1800, "min_content": 0.70, "reference": None},
    "slot5_selected": {"min_colors": 1800, "min_content": 0.70, "reference": None},
    "loaded_candidate": {"min_colors": 1200, "min_content": 0.70, "reference": None},
})

LOAD_REF = ROOT / "runs" / "iteration789-slot5-load-02" / "screenshots" / "step-001-load_menu.png"


def approve(stage, proof):
    manifest = controller.load()
    if manifest.get("last_stage") != stage:
        raise RuntimeError(f"expected stage {stage}, got {manifest.get('last_stage')}")
    record = manifest["screenshots"][-1]
    if record.get("stage") != stage or record.get("gate") != "PASS":
        raise RuntimeError(f"screenshot gate did not pass at {stage}: {record}")
    manifest["stage_visually_confirmed"] = True
    manifest["visual_confirmation"] = {
        "stage": stage,
        "confirmed_utc": controller.utc(),
        "method": "predeclared image gate calibrated against saved positive/negative controls",
        "proof": proof,
    }
    controller.save(manifest)


def green_border_count(image, y):
    pixels = [image.getpixel((x, y)) for x in range(60, 367)]
    return sum(1 for red, green, blue in pixels
               if green > red * 1.15 and green > blue * 1.10 and green > 80)


try:
    controller.start()
    approve("menu", {"main_menu_distinct_color_gate": ">=1800", "observed_screenshot": "step-000-menu.png"})

    controller.step(1)
    manifest = controller.load()
    load_path = ROOT / manifest["steps"][-1]["post_screenshot"]
    load_image = Image.open(load_path).convert("RGB")
    load_reference = Image.open(LOAD_REF).convert("RGB")
    gray_mad = controller.gray_mad(load_image, LOAD_REF)
    proof = {"reference": LOAD_REF.relative_to(ROOT).as_posix(), "gray_mad": gray_mad,
             "max_gray_mad": 20.0, "image_size": list(load_image.size)}
    if gray_mad is None or gray_mad > 20.0:
        raise RuntimeError(f"load-menu visual reference gate failed: {proof}")
    approve("load_menu", proof)

    controller.step(2)
    manifest = controller.load()
    selected_path = ROOT / manifest["steps"][-1]["post_screenshot"]
    selected_image = Image.open(selected_path).convert("RGB")
    target_green = green_border_count(selected_image, 610)
    prior_row_green = green_border_count(selected_image, 170)
    target_text_dark = sum(1 for red, green, blue in
                           selected_image.crop((60, 539, 367, 617)).getdata()
                           if max(red, green, blue) < 80)
    proof = {
        "positive_control": "prior step-002 screenshot visually shows slot5 green outline",
        "negative_control": "prior step-001 screenshot shows selected slot0 green outline",
        "target_slot5_bottom_border_y610_green_pixels": target_green,
        "wrong_slot0_bottom_border_y170_green_pixels": prior_row_green,
        "slot5_text_band_dark_pixels": target_text_dark,
        "required": {"slot5_green_pixels_min": 250, "slot0_green_pixels_max": 50,
                     "slot5_text_band_dark_pixels_min": 100},
        "selected_frame": selected_path.relative_to(ROOT).as_posix(),
    }
    if target_green < 250 or prior_row_green > 50 or target_text_dark < 100:
        raise RuntimeError(f"slot5 selection visual gate failed: {proof}")
    approve("slot5_selected", proof)

    controller.step(3)
    manifest = controller.load()
    window = controller.current_window(manifest)
    hwnd = int(window["hwnd"])
    load_menu_image = Image.open(selected_path).convert("RGB")
    frames = []
    deadline = time.monotonic() + 24.0
    index = 0
    while time.monotonic() < deadline:
        time.sleep(2.0)
        image = controller.driver._grab(hwnd).convert("RGB")
        screenshot = RUN / "screenshots" / f"post-load-observe-{index:02d}.png"
        image.save(screenshot)
        difference = ImageChops.difference(
            load_menu_image.resize((64, 48)).convert("L"),
            image.resize((64, 48)).convert("L"))
        gray_mad_to_menu = sum(level * count for level, count in enumerate(difference.histogram())) / (64 * 48)
        stats = controller.image_stats(image)
        frames.append({"path": screenshot.relative_to(ROOT).as_posix(),
                       "sha256": controller.sha256(screenshot),
                       "elapsed_after_activation_s": round((index + 1) * 2.0, 2),
                       "gray_mad_to_selected_menu": round(gray_mad_to_menu, 3),
                       "stats": stats})
        if stats["distinct_colors"] >= 1200 and gray_mad_to_menu > 20:
            # Preserve several follow-up frames so a transition/fade is not mistaken for the settled scene.
            if len(frames) >= 3:
                break
        index += 1
    manifest = controller.load()
    manifest["post_load_observation"] = {
        "frames": frames,
        "stop_rule": "at least three sampled frames after activation with <=24s upper bound",
        "input_after_activation": False,
        "native_scene_identity": "pending independent visual review",
    }
    controller.save(manifest)
finally:
    if (RUN / "manifest.json").is_file():
        controller.cleanup()
