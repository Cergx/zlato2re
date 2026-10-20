from __future__ import annotations

import hashlib
import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# --- Iteration1033 intervention -------------------------------------------------
# The predicate's producer is host-side, so the discriminating test is an
# isolated, effective, reversible change of the packaged source the host reads:
# the 1019's `.itm` stat tail's first dword flipped 1 -> 0 in the DISPOSABLE work
# tree's items.pak. The swap is injected into the harness template's launcher
# line, so it runs AFTER the harness reset() and immediately before the game is
# started; a marker file records the digests, so an attempt that did not really
# intervene is self-evidently void.
WORK_PAK = ROOT / "runtime" / "disposable" / "work" / "game" / "Data" / "items.pak"
REPACK_PAK = ROOT / ".tmp" / "items-1032-d0zero.pak"
PRISTINE_SHA256 = "37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0"
REPACK_SHA256 = hashlib.sha256(REPACK_PAK.read_bytes()).hexdigest()
MARKER = (ROOT / "runs" /
          os.environ.get("ITER987_RUN_ID", "iteration1033-d0-intervention-attempt1") /
          "INTERVENTION-SWAPPED.txt")


def _iter1033_swap():
    """Install the patched pak in the work tree and prove it at launch time."""
    before = hashlib.sha256(WORK_PAK.read_bytes()).hexdigest()
    shutil.copy2(REPACK_PAK, WORK_PAK)
    at_launch = hashlib.sha256(WORK_PAK.read_bytes()).hexdigest()
    MARKER.parent.mkdir(parents=True, exist_ok=True)
    MARKER.write_text(
        "pristine_sha256_before_swap=%s\npatched_sha256_at_launch=%s\n"
        "expected_repack_sha256=%s\nmember=items\\data\\1019.itm\n"
        "tail_first_dword=1->0\nweight_dword=1 (untouched)\n"
        % (before, at_launch, REPACK_SHA256), encoding="utf-8")
    print("INTERVENTION patched pak sha256 at launch =", at_launch,
          "(pristine before =", before, ")", flush=True)
    assert at_launch == REPACK_SHA256, "the pak in place at launch is not the repack"
    assert before == PRISTINE_SHA256, "the work pak was not pristine before the swap"
# ------------------------------------------------------------------------------

BASE = ROOT / "runs" / "iteration986-kotar-journal" / "run_native_journal.py"
source = BASE.read_text(encoding="utf-8")

def replace_once(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"expected one adapter anchor, got {count}: {old!r}")
    source = source.replace(old, new, 1)
confirm_old = r'''    sys.__stdout__.write("WAITING_FOR_NATIVE_CONFIRM " + json.dumps(prompt, ensure_ascii=False) + "\n")
    sys.__stdout__.flush()
    answer = sys.stdin.readline().strip()
    if answer != "CONFIRM":'''
confirm_new = r'''    gate_file = RUN / ("human-confirm-" + label.replace(":", "-") + ".txt")
    prompt["confirm_file"] = str(gate_file)
    sys.__stdout__.write("WAITING_FOR_NATIVE_CONFIRM " + json.dumps(prompt, ensure_ascii=False) + "\n")
    sys.__stdout__.flush()
    deadline = time.monotonic() + 300.0
    while not gate_file.exists() and time.monotonic() < deadline:
        time.sleep(0.2)
    answer = gate_file.read_text(encoding="ascii").strip() if gate_file.exists() else ""
    if answer != "CONFIRM":'''
replace_once(
    'source = TEMPLATE.read_text(encoding="utf-8")',
    'source = TEMPLATE.read_text(encoding="utf-8")\n'
    f'if source.count({confirm_old!r}) != 1:\n'
    '    raise RuntimeError("base screenshot-gate anchor mismatch")\n'
    f'source = source.replace({confirm_old!r}, {confirm_new!r}, 1)\n'
    'source = source.replace(\n'
    '    "launcher = subprocess.Popen(",\n'
    '    "_iter1033_swap()\\n"\n'
    '    "        launcher = subprocess.Popen(")\n'
)

# Reuse the exact previously successful C021 route and gate implementation,
# but extend its final world/HUD stage with the known inventory control.
run_id = os.environ.get("ITER987_RUN_ID", "iteration1033-d0-intervention-attempt1")
if not re.fullmatch(r"iteration1033-d0-intervention-attempt[0-9]+", run_id):
    raise SystemExit("ITER987_RUN_ID must be a fresh numbered Iteration1033 attempt")
if (ROOT / "runs" / run_id).exists():
    raise SystemExit(f"refusing to reuse existing native-output directory: {run_id}")
os.makedirs(ROOT / "runs" / run_id, exist_ok=True)
if source.count('"iteration986-kotar-journal-attempt1"') != 2:
    raise RuntimeError("expected the known run ID and dry-run references")
source = source.replace('"iteration986-kotar-journal-attempt1"', '"' + run_id + '"')
replace_once('((902, 648), "journal-open")', '((35, 650), "inventory-open")')
source = source.replace('source = source.replace("iteration984", "iteration986")',
                        'source = source.replace("iteration984", "iteration987")')
source = source.replace('source = source.replace("iter984", "iter986")',
                        'source = source.replace("iter984", "iter987")')
source = source.replace('dict_field(node, "iteration", 984)', 'dict_field(node, "iteration", 987)')
source = source.replace('dict_field(node, "iteration", 986)', 'dict_field(node, "iteration", 987)')
source = source.replace('dict_field(node, "cycle_id", "RE-C021")',
                        'dict_field(node, "cycle_id", "RE-C022")')
source = source.replace('C021_journal', 'C022_inventory')
source = source.replace('"iteration986-c021-journal-direct-click-gates"',
                        '"iteration987-c022-inventory-hover-gates"')
source = source.replace('ITER986_ADAPTER_DRY_RUN', 'ITER987_ADAPTER_DRY_RUN')
source = source.replace('route_has_journal_step', 'route_has_inventory_step')

start = source.index("journal_gate = r'''")
end = source.index("\nreplace_once('    if label not in targets:", start)
inventory_gate = "inventory_gate = r'''\n" + r'''
    if label == "inventory-open":
        item = {"status": "GATE_CHECKING", "target_client_point": [x, y],
                "scope": "After the existing ordinary farewell route, open the validated character/inventory control once. Inventory owner and visual gates are passive; subsequent item actions, if any, are no-button HOVER only."}
        OBSERVATION.setdefault("C022_inventory", {})["open_after_farewell"] = item

        def _expected_live_items(state):
            owner = state["native"]["hero_owners_and_items"]
            current = owner["containers"]["current_owner"]
            rows = current.get("items", [])
            actual = sorted((row.get("kind"), row.get("reference"), row.get("amount_signed"))
                            for row in rows)
            role_matches = (owner["roles"]["current_owner"]
                            == state["snapshot"]["current_item_records"][
                                "server_owner_key_from_hero_actor_plus_0x10"])
            return (current.get("status") == "resolved" and role_matches
                    and actual == [(18, 812, 1000), (25, 1019, 1)]
                    and all(row.get("stable") for row in rows))

        def _inventory_state_gate(state):
            context = state["native"]["context"]
            return (_identity_gate(state) and state["foreground_gate"]
                    and context["active"] == 0 and context["script"] == "0x0"
                    and _state_value(state, "LastPhrase") == 0x3B2F
                    and _state_value(state, "LastAnswer") == 0x3583
                    and _state_value(state, "L1_Svetlograd_s1_MainQuest") == 1
                    and _state_value(state, "L1_Svetlograd_n1_GetWeapon") == 0
                    and _expected_live_items(state))

        time.sleep(1.0)
        _, state0 = _read_sample(hwnd, "iter987-inventory-hud-before")
        time.sleep(1.5)
        _, state1 = _read_sample(hwnd, "iter987-inventory-hud-no-input")
        item["hud_before_open"] = state0
        item["hud_no_input_control"] = state1
        item["stable_context"] = state0["native"]["context"] == state1["native"]["context"]
        item["stable_named"] = state0["native"]["named"] == state1["native"]["named"]
        item["stable_owner"] = state0["native"]["hero_owners_and_items"] == state1["native"]["hero_owners_and_items"]
        item["expected_live_owner_membership"] = _expected_live_items(state1)
        item["farewell_state_gate"] = _inventory_state_gate(state1)
        item["status"] = "AWAITING_HUD_SCREENSHOT_REVIEW"
        item["visual_required"] = "Confirm the same gameplay HUD as the retained native run and the known character/inventory control at client point 35,650. If uncertain, type ABORT; no click is sent."
        save_observation()
        if not (item["stable_context"] and item["stable_named"] and item["stable_owner"]
                and item["expected_live_owner_membership"] and item["farewell_state_gate"]):
            item["status"] = "STOPPED_PRE_CLICK_GATE"
            item["reason"] = "expected LastPhrase/LastAnswer, current-owner812+1019 membership, identity/foreground, or no-input stability failed; no inventory click"
            save_observation()
            raise RuntimeError("inventory pre-click state gate failed")
        _pause_for_visual("Iteration987: verify the same HUD and inventory control at 35,650; otherwise ABORT",
                          state1["snapshot"]["screenshot"], state1)
        time.sleep(0.25)
        _, state_now = _read_sample(hwnd, "iter987-inventory-immediate-pre-input")
        if not (_inventory_state_gate(state_now)
                and state_now["native"]["context"] == state1["native"]["context"]
                and state_now["native"]["named"] == state1["native"]["named"]
                and state_now["native"]["hero_owners_and_items"] == state1["native"]["hero_owners_and_items"]):
            item["status"] = "STOPPED_GATE_CHANGED_DURING_REVIEW"
            item["immediate_pre_input"] = state_now
            save_observation()
            raise RuntimeError("owner/session state changed during HUD review; inventory input withheld")

        click = original_drag(hwnd, x, y, **kwargs)
        item["click"] = {"client_point": [x, y], "gesture": click,
                         "ordinary_move_then_hold": True,
                         "sent_after_manual_HUD_control_confirmation": True,
                         "prior_native_control_evidence": "runs/iteration864-wallet/gate-04-inventory.png; step-004-DRAG.png"}
        item["immediate_pre_input"] = state_now
        item["status"] = "INVENTORY_CLICK_SENT"
        save_observation()
        time.sleep(1.0)
        _, opened = _read_sample(hwnd, "iter987-inventory-after-open")
        item["after_open"] = opened
        item["same_context_after_open"] = opened["native"]["context"] == state_now["native"]["context"]
        item["same_named_after_open"] = opened["native"]["named"] == state_now["native"]["named"]
        item["same_owner_after_open"] = opened["native"]["hero_owners_and_items"] == state_now["native"]["hero_owners_and_items"]
        item["expected_live_owner_after_open"] = _expected_live_items(opened)
        item["status"] = "AWAITING_INVENTORY_SCREENSHOT_REVIEW"
        item["visual_required"] = "Inspect the actual native inventory screenshot. Continue only if the screen is the inventory and the owned-record rows are visually identifiable; otherwise ABORT. Do not infer native label/resource semantics from similarity alone."
        save_observation()
        if not (item["same_context_after_open"] and item["same_named_after_open"]
                and item["same_owner_after_open"] and item["expected_live_owner_after_open"]):
            raise RuntimeError("inventory open changed context/named/owner state; preserve screenshot and stop")
        _pause_for_visual("Iteration987: inspect the open inventory and identify its visible rows; type CONFIRM only if safe read-only hover is possible, else ABORT",
                          opened["snapshot"]["screenshot"], opened)

        from tools._native_menu_input import _hover
        control_before = opened
        control_point = (151, 729)
        item["control_812_hover"] = {"status": "GATE_CHECKING", "target_client_point": list(control_point),
                                      "known_control": "runs/iteration864-wallet/money-tooltip.png; item812/1000 tooltip screenshot"}
        if not (U.GetForegroundWindow() == hwnd and _inventory_state_gate(control_before)):
            item["control_812_hover"]["status"] = "STOPPED_PRE_HOVER_GATE"
            save_observation()
            raise RuntimeError("current inventory/owner gate failed before read-only 812 hover")
        item["control_812_hover"]["hover"] = _hover(hwnd, *control_point, seconds=8.0)
        _, control_after = _read_sample(hwnd, "iter987-inventory-hover-812-control")
        item["control_812_hover"]["after"] = control_after
        item["control_812_hover"]["owner_unchanged"] = control_after["native"]["hero_owners_and_items"] == control_before["native"]["hero_owners_and_items"]
        item["control_812_hover"]["named_unchanged"] = control_after["native"]["named"] == control_before["native"]["named"]
        item["control_812_hover"]["context_unchanged"] = control_after["native"]["context"] == control_before["native"]["context"]
        item["control_812_hover"]["status"] = "HOVER_OBSERVED" if (item["control_812_hover"]["owner_unchanged"]
                and item["control_812_hover"]["named_unchanged"]
                and item["control_812_hover"]["context_unchanged"]
                and _inventory_state_gate(control_after)) else "HOVER_CHANGED_STATE"
        save_observation()
        if item["control_812_hover"]["status"] != "HOVER_OBSERVED":
            raise RuntimeError("812 hover changed owner/session state; do not continue to candidate hover")
        _pause_for_visual("Iteration987: confirm that hover at 151,729 shows the retained native812 money tooltip; otherwise ABORT before candidate hover",
                          control_after["snapshot"]["screenshot"], control_after)

        choice_file = RUN / "item1019-hover-choice.txt"
        prompt = {"gate": "earned current-owner1019 read-only hover",
                  "choice_file": str(choice_file),
                  "inventory_screenshot": opened["snapshot"]["screenshot"],
                  "812_control_tooltip_screenshot": control_after["snapshot"]["screenshot"],
                  "native_owner_membership": control_after["native"]["hero_owners_and_items"]["containers"]["current_owner"]["items"],
                  "instruction": "After visual review, write ITEM1019@x:y only for the visibly identified second current-owner row; this authorizes no-button HOVER only. Otherwise write ABORT."}
        sys.__stdout__.write("WAITING_FOR_NATIVE_ITEM1019_HOVER " + json.dumps(prompt, ensure_ascii=False) + "\n")
        sys.__stdout__.flush()
        deadline = time.monotonic() + 300.0
        while not choice_file.exists() and time.monotonic() < deadline:
            time.sleep(0.2)
        answer = choice_file.read_text(encoding="ascii").strip() if choice_file.exists() else ""
        if not answer.startswith("ITEM1019@"):
            item["status"] = "ITEM1019_HOVER_ABORTED"
            item["item1019_hover_answer"] = answer
            save_observation()
            raise RuntimeError("no evidence-gated item1019 hover was authorized")
        try:
            coordinates = answer[len("ITEM1019@"):].split(":")
            if len(coordinates) != 2:
                raise ValueError("expected x:y")
            hx, hy = (int(value) for value in coordinates)
        except Exception as exc:
            raise RuntimeError(f"invalid item1019 hover target: {answer!r}") from exc
        if not (112 <= hx <= 870 and 700 <= hy <= 760):
            raise RuntimeError("item1019 hover must remain within the visually reviewed bottom inventory row")
        _, before_item_hover = _read_sample(hwnd, "iter987-inventory-item1019-immediate-pre-hover")
        if not (_inventory_state_gate(before_item_hover)
                and before_item_hover["native"]["context"] == control_after["native"]["context"]
                and before_item_hover["native"]["named"] == control_after["native"]["named"]
                and before_item_hover["native"]["hero_owners_and_items"] == control_after["native"]["hero_owners_and_items"]):
            item["status"] = "STOPPED_ITEM1019_PRE_HOVER_GATE"
            item["item1019_pre_hover_state"] = before_item_hover
            save_observation()
            raise RuntimeError("state changed before candidate hover; no further native input")
        item["item1019_hover"] = {"status": "ONE_NO_BUTTON_HOVER_SENT",
                                   "visually_selected_client_point": [hx, hy],
                                   "gesture": _hover(hwnd, hx, hy, seconds=8.0),
                                   "ordinary_mouse_hover_without_button_events": True,
                                   "basis": "manual review of current native inventory screenshot; candidate association remains observation, not native code proof"}
        _, after_item_hover = _read_sample(hwnd, "iter987-inventory-item1019-after-hover")
        item["item1019_hover"]["after"] = after_item_hover
        item["item1019_hover"]["owner_unchanged"] = after_item_hover["native"]["hero_owners_and_items"] == before_item_hover["native"]["hero_owners_and_items"]
        item["item1019_hover"]["named_unchanged"] = after_item_hover["native"]["named"] == before_item_hover["native"]["named"]
        item["item1019_hover"]["context_unchanged"] = after_item_hover["native"]["context"] == before_item_hover["native"]["context"]
        item["item1019_hover"]["status"] = "HOVER_OBSERVED" if (item["item1019_hover"]["owner_unchanged"]
                and item["item1019_hover"]["named_unchanged"]
                and item["item1019_hover"]["context_unchanged"]
                and _inventory_state_gate(after_item_hover)) else "HOVER_CHANGED_STATE"
        item["item1019_hover"]["visual_result_screenshot"] = after_item_hover["snapshot"]["screenshot"]
        item["status"] = "READ_ONLY_NATIVE_INVENTORY_HOVERS_OBSERVED" if item["item1019_hover"]["status"] == "HOVER_OBSERVED" else "NATIVE_HOVER_STATE_CHANGED"
        save_observation()
        if item["status"] != "READ_ONLY_NATIVE_INVENTORY_HOVERS_OBSERVED":
            raise RuntimeError("candidate hover changed current-owner or dialogue state")
        return click
    if label not in targets:
        return original_drag(hwnd, x, y, **kwargs)''' + "'''\n"
source = source[:start] + inventory_gate + source[end:]
source = source.replace("journal_gate)", "inventory_gate)")
source = source.replace('"RE-C021"', '"RE-C022"')
source = source.replace('"iteration": 986', '"iteration": 987')
source = source.replace('"iteration": 984', '"iteration": 987')
source = source.replace('Journal control by the previously validated ordinary click; inspect actual native dated page without claiming branch causality.',
                        'native inventory through the validated ordinary control, then record only visual hover results without claiming item semantics.')
source = source.replace('prior validated Journal point once, and inspect the actual native date/page; no inferred row causality.',
                        'known inventory control once, then passively inspect current-owner812 and a visually identified1019 row; no inferred equipment/use semantics.')
source = source.replace('client point 902,648 before one ordinary click. Inspect the resulting Journal screenshot and settled state; no tooltip or date is pre-assumed.',
                        'client point35,650 before one ordinary click. Inspect the inventory screenshot and current owner, HOVER the known812 control then only the visually identified1019 row; preserve unknown details.')

# Dry run validates the patched source without launching/resetting any runtime.
compile(source, str(BASE), "exec")
if os.environ.get("ITER987_ADAPTER_DRY_RUN") == "1":
    print({"status": "syntax-ok", "iteration": 987,
           "template_sha256": hashlib.sha256((ROOT / "runs" / "iteration984-kotar-early-farewell" / "run_native_route6.py").read_bytes()).hexdigest(),
           "route_has_inventory_step": '((35, 650), "inventory-open")' in source,
           "native_hover_is_no_button": "from tools._native_menu_input import _hover" in source,
           "requires_current_owner_812_1019": "actual == [(18, 812, 1000), (25, 1019, 1)]" in source,
           "run_component": run_id})
    raise SystemExit(0)
namespace = {"__name__": "__main__", "__file__": str(Path(__file__).resolve()),
             "_iter1033_swap": _iter1033_swap, "os": os, "shutil": shutil,
             "hashlib": hashlib, "Path": Path}
exec(compile(source, str(BASE), "exec"), namespace)
