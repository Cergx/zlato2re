from __future__ import annotations

import ast
import json
import struct
import time
from pathlib import Path
from PIL import Image, ImageChops

from automation.host_paths import assert_writable_target, resolve_host_path

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
TARGET_KIND = 0
TARGET_REFERENCE = 548
TARGET_AMOUNT = 1
EXPECTED_SOURCE_OWNER = 2
BOTTOM_ICON_POINTS = tuple((x, 727) for x in (164, 220, 276, 332, 388, 444, 500, 556, 612, 668, 724, 780, 836))
GEAR_AREA_PROBE_POINTS = ((48, 499), (256, 499))


def _target_rows(snapshot):
    return [
        (int(owner_key), item)
        for owner_key, owner in snapshot["owners"].items()
        for item in owner.get("items", [])
        if item["kind"] == TARGET_KIND and item["reference"] == TARGET_REFERENCE
    ]


def _signature(snapshot):
    return sorted(
        (
            int(owner_key), item["slot"], item["index"], item["kind"], item["reference"],
            item["amount"], item["flags"], item["sha256"],
        )
        for owner_key, owner in snapshot["owners"].items()
        for item in owner.get("items", [])
    )

def _screenshots_equal(controller, before_label, after_label):
    before_path = controller.RUN / "screenshots" / f"{before_label}.png"
    after_path = controller.RUN / "screenshots" / f"{after_label}.png"
    with Image.open(before_path) as before_image, Image.open(after_path) as after_image:
        before = before_image.convert("RGB")
        after = after_image.convert("RGB")
        return before.size == after.size and ImageChops.difference(before, after).getbbox() is None


def _hover_record(cap, controller, hwnd, snapshot):
    controller.focus(hwnd)
    controller.check_process(snapshot["pid"], controller.GAME)
    if cap.U.GetForegroundWindow() != hwnd:
        raise RuntimeError("foreground identity changed before hover-record read")
    handle = cap.K.OpenProcess(0x410, False, snapshot["pid"])
    if not handle:
        raise cap.C.WinError(cap.C.get_last_error())
    try:
        ui = cap.u32(handle, 0x121109A8)
        active = cap.u32(handle, ui + 0x1D8)
        index = cap.u32(handle, ui + 0x1DC)
        result = {
            "active": active,
            "index": index,
            "ui_words_1d8_to_1f0": [cap.u32(handle, ui + offset) for offset in range(0x1D8, 0x1F4, 4)],
            "global_input_gate": cap.u32(handle, cap.u32(handle, 0x12110924)),
        }
        if active:
            manager = cap.u32(handle, 0x12110EDC)
            count = cap.u32(handle, manager + 0x18)
            table = cap.u32(handle, manager + 0x14)
            bitmap = cap.u32(handle, manager + 0x1C)
            if count > 65536 or index >= count or not cap.read_exact(handle, bitmap + index // 8, 1)[0] & (1 << (index % 8)):
                raise RuntimeError({"active_item_index_invalid": index, "count": count})
            item_pointer = cap.u32(handle, table + 4 * index)
            raw = cap.read_exact(handle, item_pointer, 0xC0)
            result.update(
                kind=struct.unpack_from("<I", raw, 8)[0],
                reference=struct.unpack_from("<I", raw, 0xA8)[0],
                owner=struct.unpack_from("<I", raw, 0xAC)[0],
                amount=struct.unpack_from("<I", raw, 0xB0)[0],
                raw=raw.hex(),
            )
        return result
    finally:
        cap.K.CloseHandle(handle)


def _checked_right_click(controller, hwnd, point):
    source_path = controller.RUN / "prepared-observer.py"
    tree = ast.parse(source_path.read_text(encoding="utf-8"))
    matches = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "checked_move_and_click"]
    if len(matches) != 1:
        raise RuntimeError(f"expected one checked click helper, found {len(matches)}")
    function = matches[0]
    function.name = "checked_right_click"
    counts = {2: 0, 4: 0}
    for node in ast.walk(function):
        if isinstance(node, ast.Constant) and type(node.value) is int and node.value in counts:
            old_value = node.value
            counts[old_value] += 1
            node.value = {2: 8, 4: 16}[old_value]
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            node.value = node.value.replace("left_down", "right_down").replace("left_up", "right_up")
            if node.value == "CLICK":
                node.value = "RIGHT"
    if counts != {2: 1, 4: 1}:
        raise RuntimeError(f"unexpected checked click button constants: {counts}")
    scope = controller.driver._move_and_click.__globals__
    exec(compile(ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[])), "checked_right_click", "exec"), scope)
    controller.focus(hwnd)
    return scope["checked_right_click"](hwnd, *point, hold=0.35, steps=6)


def _checked_double_click(controller, hwnd, point):
    scope = controller.driver._move_and_click.__globals__
    C, W, U, menu = (scope[name] for name in ("C", "W", "U", "menu"))
    foreground_identity = scope["foreground_identity"]
    from automation.render_capture import _MOUSEINPUT

    x, y = point
    rect = W.RECT()
    if not U.GetClientRect(hwnd, C.byref(rect)) or not (0 <= x < rect.right and 0 <= y < rect.bottom):
        raise RuntimeError(f"double-click target is outside the live client rect: {point} / {(rect.right, rect.bottom)}")
    origin = W.POINT(0, 0)
    if not U.ClientToScreen(hwnd, C.byref(origin)):
        raise C.WinError(C.get_last_error())
    start = W.POINT(origin.x + 8, origin.y + 8)
    end = W.POINT(origin.x + x, origin.y + y)

    def event(dx, dy, flags):
        item = menu._INPUT()
        item.type = 0
        item.mi = _MOUSEINPUT(dx, dy, 0, flags, 0, 0)
        return item

    foreground_identity(hwnd, "before_double_click_initial_pointer_move")
    if not U.SetCursorPos(start.x, start.y):
        raise C.WinError(C.get_last_error())
    time.sleep(0.2)
    moved = 0
    for _ in range(6):
        foreground_identity(hwnd, "before_double_click_relative_pointer_move")
        dx, dy = (end.x - start.x) // 6, (end.y - start.y) // 6
        sent = U.SendInput(1, C.pointer(event(dx, dy, 0x0001)), C.sizeof(menu._INPUT))
        if sent != 1:
            raise RuntimeError(f"double-click pointer move inserted {sent}/1 events")
        moved += sent
        time.sleep(0.08)
    foreground_identity(hwnd, "before_double_click_exact_target_move")
    if not U.SetCursorPos(end.x, end.y):
        raise C.WinError(C.get_last_error())
    time.sleep(0.25)
    U.GetDoubleClickTime.restype = W.UINT
    interval_ms = int(U.GetDoubleClickTime())
    gap = min(0.10, max(0.02, interval_ms / 4000.0))
    counts = []
    button_down = False
    try:
        for phase, flags, delay in (
            ("first_down", 0x0002, 0.04),
            ("first_up", 0x0004, gap),
            ("second_down", 0x0002, 0.04),
            ("second_up", 0x0004, 0.0),
        ):
            foreground_identity(hwnd, f"before_double_click_{phase}")
            sent = U.SendInput(1, C.pointer(event(0, 0, flags)), C.sizeof(menu._INPUT))
            counts.append(sent)
            if sent != 1:
                raise RuntimeError(f"double-click {phase} inserted {sent}/1 events")
            button_down = flags == 0x0002
            if delay:
                time.sleep(delay)
    finally:
        if button_down:
            try:
                foreground_identity(hwnd, "before_double_click_recovery_up")
            except Exception as exc:
                scope["OBSERVATION"].setdefault("foreground_release_warnings", []).append(repr(exc))
            released = U.SendInput(1, C.pointer(event(0, 0, 0x0004)), C.sizeof(menu._INPUT))
            if released != 1:
                raise RuntimeError(f"double-click recovery up inserted {released}/1 events")
            button_down = False
    if counts != [1, 1, 1, 1]:
        raise RuntimeError(f"incomplete double-click sequence: {counts}")
    return {
        "key": "DOUBLE",
        "screen_point": [end.x, end.y],
        "client_point": [x, y],
        "move_events": moved,
        "button_events": counts,
        "double_click_time_ms": interval_ms,
        "click_down_interval_ms": round((0.04 + gap) * 1000, 1),
        "foreground_identity_checked_before_each_pointer_event": True,
    }


def run(cap, controller, hwnd):
    project = resolve_host_path("project_root", must_exist=True).resolve()
    run_dir = assert_writable_target(controller.RUN, label="iteration 1364 run")
    protected = tuple(resolve_host_path(key, must_exist=True).resolve() for key in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
    if project != PROJECT or not run_dir.is_relative_to(project) or any(run_dir.is_relative_to(root) for root in protected):
        raise RuntimeError(f"unsafe action evidence destination: {run_dir}")
    output = assert_writable_target(run_dir / "item-transfer-action.json")
    if output.exists():
        raise FileExistsError(output)
    report = {
        "status": "PREPARED",
        "scope": "Hover-only mapping of live kind0/ref548/amount1 owner2 bytes to visible item-icon points; no item activation while eligibility/action semantics are unresolved.",
        "target": {"kind": TARGET_KIND, "reference": TARGET_REFERENCE, "amount": TARGET_AMOUNT, "expected_source_owner": EXPECTED_SOURCE_OWNER},
        "bottom_icon_probe_points": [list(point) for point in BOTTOM_ICON_POINTS],
        "gear_area_probe_points": [list(point) for point in GEAR_AREA_PROBE_POINTS],
        "inputs": [],
        "hover_observations": [],
        "snapshots": [],
        "save_write": False,
    }

    def save():
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    def snapshot(label):
        controller.focus(hwnd)
        value = cap.snapshot(controller, hwnd, label)
        report["snapshots"].append({
            "phase": label,
            "selected_party_id": value["selected_party_id"],
            "server_actor_pointer": value["server_actor_pointer"],
            "actor_owner_plus_0c": value["actor_owner_plus_0c"],
            "actor_owner_plus_10": value["actor_owner_plus_10"],
            "owner_signature": _signature(value),
        })
        save()
        return value

    def owner_record_matches(record, prior):
        if record.get("active") != 1:
            return []
        return [
            {"owner": int(owner_key), "slot": item["slot"], "index": item["index"],
             "sha256": item["sha256"]}
            for owner_key, owner in prior["owners"].items()
            for item in owner.get("items", [])
            if int(owner_key) == record.get("owner")
            and item["index"] == record.get("index")
            and item["kind"] == record.get("kind")
            and item["reference"] == record.get("reference")
            and item["amount"] == record.get("amount")
        ]

    def hover(point, label, prior):
        controller.focus(hwnd)
        result = controller.driver._hover(hwnd, *point, seconds=1.25)
        time.sleep(0.25)
        record = _hover_record(cap, controller, hwnd, prior)
        row = {"phase": label, "point": list(point), "input": result, "record": record,
               "matching_owner_rows": owner_record_matches(record, prior)}
        report["hover_observations"].append(row)
        save()
        return record

    def capture_positive(label):
        controller.focus(hwnd)
        path = assert_writable_target(run_dir / "screenshots" / f"{label}.png")
        controller.driver._grab(hwnd).save(path)
        return path.relative_to(project).as_posix()

    def exact_hover(record, prior, owner, item):
        matches = owner_record_matches(record, prior)
        return (
            record.get("active") == 1
            and record.get("kind") == item["kind"]
            and record.get("reference") == item["reference"]
            and record.get("owner") == owner
            and record.get("index") == item["index"]
            and record.get("amount") == item["amount"]
            and len(matches) == 1
            and matches[0]["owner"] == owner
            and matches[0]["index"] == item["index"]
            and matches[0]["sha256"] == item["sha256"]
        )

    def find_target(points, label, prior, owner, item):
        for point in points:
            record = hover(point, label, prior)
            if exact_hover(record, prior, owner, item):
                return point, record
        return None, None

    try:
        before = snapshot("item-transfer-before")
        matches = _target_rows(before)
        if len(matches) != 1 or matches[0][0] != EXPECTED_SOURCE_OWNER or matches[0][1]["amount"] != TARGET_AMOUNT:
            report.update(status="TARGET_NOT_UNIQUE_IN_EXPECTED_OWNER", owner_rows=len(matches))
            save()
            return
        source_owner, item = matches[0]
        if (
            before["selected_party_id"] != 1
            or before["server_name"] != "Hero"
            or before["actor_owner_plus_10"] != source_owner
        ):
            report.update(status="SAME_SESSION_SOURCE_IDENTITY_MISMATCH", observed={
                "selected_party_id": before["selected_party_id"],
                "server_name": before["server_name"],
                "actor_owner_plus_10": before["actor_owner_plus_10"],
                "source_owner": source_owner,
            })
            save()
            return
        report["admitted_target"] = {
            "owner": source_owner,
            "slot": item["slot"],
            "index": item["index"],
            "kind": item["kind"],
            "reference": item["reference"],
            "amount": item["amount"],
            "flags": item["flags"],
            "raw_sha256": item["sha256"],
            "selected_party_id": before["selected_party_id"],
            "server_name": before["server_name"],
            "inventory_ui_fields": before["inventory_ui_fields"],
        }
        owner, index = source_owner, item["index"]
        for gear_point in GEAR_AREA_PROBE_POINTS:
            hover(gear_point, "visible-gear-area-readback-probe", before)
        report["gear_area_probe_observations"] = report["hover_observations"][-len(GEAR_AREA_PROBE_POINTS):]
        point, row = find_target(
            BOTTOM_ICON_POINTS, "find-exact-live-item-in-bottom-icon-slots", before,
            owner, item)
        if point is None:
            report.update(status="TARGET_ROW_NOT_HOVER_ASSOCIATED", reason="No visible bottom icon point yielded a unique owner/index/kind/reference/amount match; no item activation input was sent.")
            save()
            return
        report["admitted_target"]["client_point"] = list(point)
        report["admitted_target"]["hover_record"] = row
        report["admitted_target"]["row_identity_method"] = "unique owner row with matching UI pointer-table index, kind, reference and amount; this observation's full 0xC0 records differ at non-key offsets whose semantics are unresolved, so full-byte equality is not used"
        report["admitted_target"]["screenshot"] = capture_positive("exact-live-item-row-before-action")
        report.update(
            status="EXACT_LIVE_ROW_MAPPED_ELIGIBILITY_UNPROVEN_NO_ACTION",
            reason="The retained item-template parser leaves the tag-4 eligibility header unresolved and no independent native eligibility/action contract is established for this live kind0/ref548 row; the item was hovered only and no activation input was sent.",
        )
        save()
        return
        before_action = snapshot("item-action-before")
        if _signature(before_action) != _signature(before) or len(_target_rows(before_action)) != 1:
            report.update(status="OWNER_STATE_CHANGED_BEFORE_INPUT", reason="Owner/item rows changed between exact hover admission and input; no action sent.")
            save()
            return

        gestures = []
        controller.focus(hwnd)
        result = _checked_right_click(controller, hwnd, point)
        gestures.append({"gesture": "RIGHT", "client_point": list(point), "result": result})
        report["inputs"] = gestures
        save()
        time.sleep(1.0)
        after = snapshot("item-after-right-click")
        after_rows = _target_rows(after)
        action_signature_changed = _signature(after) != _signature(before_action)
        report["right_click_observation"] = {
            "owner_signature_changed": action_signature_changed,
            "target_rows": [{"owner": owner_key, **{key: row[key] for key in ("slot", "index", "kind", "reference", "amount", "flags", "sha256")}} for owner_key, row in after_rows],
        }
        surface_unchanged = _screenshots_equal(controller, "item-action-before", "item-after-right-click")
        report["right_click_observation"]["surface_pixels_unchanged"] = surface_unchanged
        if not action_signature_changed:
            if not surface_unchanged:
                report.update(
                    status="RIGHT_CLICK_SURFACE_CHANGED_NO_DOUBLE",
                    reason="Owner/item rows stayed equal but the visible surface changed; no second click sent.",
                )
                save()
                return
            if exact_hover(repeated, after, owner, item):
                controller.focus(hwnd)
                result = _checked_double_click(controller, hwnd, point)
                gestures.append({"gesture": "DOUBLE", "client_point": list(point), "result": result})
                report["inputs"] = gestures
                save()
                time.sleep(1.0)
                after = snapshot("item-after-double-click")
            else:
                report.update(status="SOURCE_HOVER_CHANGED_AFTER_RIGHT_CLICK", reason="No owner/item mutation, but the exact target was no longer under the pointer; no alternative click sent.")
                save()
                return

        target_rows = _target_rows(after)
        if len(target_rows) != 1:
            report.update(status="TARGET_ROW_MISSING_OR_DUPLICATED_AFTER_ACTION", observed_target_rows=len(target_rows))
            save()
            return
        target_owner, target_item = target_rows[0]
        target_position_changed = target_owner != source_owner or target_item["slot"] != item["slot"]
        report["post_action"] = {
            "target_owner": target_owner,
            "target_slot": target_item["slot"],
            "target_index": target_item["index"],
            "target_flags": target_item["flags"],
            "target_raw_sha256": target_item["sha256"],
            "target_position_changed": target_position_changed,
            "owner_signature_changed": _signature(after) != _signature(before_action),
            "same_item_index": target_item["index"] == index,
        }
        if not target_position_changed:
            report["status"] = "NO_VERIFIED_OWNER_OR_SLOT_TRANSFER"
            save()
            return
        gear_point, gear_record = find_target(GEAR_AREA_PROBE_POINTS, "find-exact-live-item-in-gear-area", after, target_owner, target_item)
        report["post_action"].update({
            "gear_surface_point": list(gear_point) if gear_point else None,
            "gear_surface_hover": gear_record,
        })
        if gear_point is None:
            report["status"] = "NO_VERIFIED_GEAR_SURFACE_TRANSFER"
            save()
            return
        report["post_action"]["gear_surface_screenshot"] = capture_positive("exact-sword-gear-surface-after-action")
        if not gestures:
            report.update(status="NO_ACTION_GESTURE_RECORDED")
            save()
            return

        gesture = gestures[-1]["gesture"]
        if gesture == "RIGHT":
            controller.focus(hwnd)
            reverse = _checked_right_click(controller, hwnd, gear_point)
        else:
            controller.focus(hwnd)
            reverse = _checked_double_click(controller, hwnd, gear_point)
        report["inputs"].append({"gesture": gesture, "purpose": "reverse same exact item from gear surface", "client_point": list(gear_point), "result": reverse})
        save()
        time.sleep(1.0)
        final = snapshot("item-transfer-roundtrip-final")
        final_rows = _target_rows(final)
        final_point = None
        if len(final_rows) == 1:
            final_owner, final_item = final_rows[0]
            if final_owner == source_owner and final_item["amount"] == TARGET_AMOUNT:
                final_point, final_hover = find_target(BOTTOM_ICON_POINTS, "verify-same-item-returned-to-source-row", final, source_owner, final_item)
            else:
                final_hover = None
        else:
            final_hover = None
        report["roundtrip"] = {
            "target_rows": [{"owner": owner_key, **{key: row[key] for key in ("slot", "index", "kind", "reference", "amount", "flags", "sha256")}} for owner_key, row in final_rows],
            "source_row_point": list(final_point) if final_point else None,
            "source_row_hover": final_hover,
            "owner_signature_restored": _signature(final) == _signature(before_action),
            "selected_party_id_restored": final["selected_party_id"] == before_action["selected_party_id"],
        }
        report["status"] = "ROUNDTRIP_CAPTURED" if final_point and report["roundtrip"]["owner_signature_restored"] else "ROUNDTRIP_NOT_VERIFIED"
        save()
    except BaseException as exc:
        report.update(status="FAILED", error=f"{type(exc).__name__}: {exc}")
        save()
        raise
