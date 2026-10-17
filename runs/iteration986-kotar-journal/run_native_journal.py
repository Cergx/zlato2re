from __future__ import annotations
import hashlib
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE = ROOT / "runs" / "iteration984-kotar-early-farewell" / "run_native_route6.py"
source = TEMPLATE.read_text(encoding="utf-8")

def replace_once(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"expected one template anchor, got {count}: {old!r}")
    source = source.replace(old, new, 1)

replace_once("iteration984-kotar-early-farewell-attempt6", "iteration986-kotar-journal-attempt1")
replace_once('((330, 700), "kotar-terminal-0x3583"),\n]',
             '((330, 700), "kotar-terminal-0x3583"),\n    ((902, 648), "journal-open"),\n]')
replace_once('(0x3B2F, 0x3AAD, "terminal_reply_0x3583", "0x3583")',
             '(0x52, 0x3AAD, "terminal_reply_0x3583", "0x3583")')
replace_once('((330, 700), "kotar-terminal-0x3583")',
             '((330, 650), "kotar-terminal-0x3583")')
source = source.replace("iteration984", "iteration986")
source = source.replace("iter984", "iter986")
source = source.replace('dict_field(node, "iteration", 984)', 'dict_field(node, "iteration", 986)')
source = source.replace('"iteration984-c021-observed-state-gates"', '"iteration986-c021-journal-direct-click-gates"')
source = source.replace(
    '"Native ordinary Kotar route: verify phrase52 reply3AAD from its actual reply-page screenshot/state, then observe terminal3583 only if its actual page is reached; passive named/context/current-owner samples around each gated input."',
    '"Reuse the native screenshot/state-gated Kotar 31B4 to phrase52/3AAD to farewell route, then after closed-dialogue state open the known game-owned Journal control by the previously validated ordinary click; inspect actual native dated page without claiming branch causality."')
source = source.replace(
    '"After native 31B4 selection, determine whether the visually mapped phrase52 reply3AAD leads to terminal3583 and measure named/current-owner effects; no item grant assumed."',
    '"After the known native Kotar route and terminal close, manually verify the same HUD/control layout, click the prior validated Journal point once, and inspect the actual native date/page; no inferred row causality."')
source = source.replace(
    '"Gate LastPhrase 0x31A7 / answer 0x31AD before visible31B4; after selection gate LastPhrase 0x31B3 / answer 0x31B4 and phrase52 row reply 0x3AAD; terminal3583 only if LastPhrase 0x3B2F / answer 0x3AAD is observed. Same-context named/unique Kotar/Hero current-owner stable no-input brackets and exact manual screenshot confirmation before every target click."',
    '"Reuse the Iter984 LastPhrase/LastAnswer and unique Kotar/Hero/current-owner gates for ordinary replies. After terminal close, require stable same-session LastPhrase3B2F/LastAnswer3583, MainQuest1/GetWeapon0, unique actor/owner and foreground; manually inspect the same HUD/control layout as Iteration874 and confirm the proven client point 902,648 before one ordinary click. Inspect the resulting Journal screenshot and settled state; no tooltip or date is pre-assumed."')

journal_gate = r'''    if label == "journal-open":
        item = {"status": "GATE_CHECKING", "target_client_point": [x, y],
                "scope": "After native farewell, verify the known HUD/control layout and stable state, make one ordinary click at the previously validated Journal point, and inspect actual native page; no game-state writes."}
        OBSERVATION.setdefault("C021_journal", {})["open_after_early_farewell"] = item
        def _journal_state_gate(state):
            return (state["identity_gate"] and state["foreground_gate"]
                    and _state_value(state, "LastPhrase") == 0x3B2F
                    and _state_value(state, "LastAnswer") == 0x3583
                    and _state_value(state, "L1_Svetlograd_s1_MainQuest") == 1
                    and _state_value(state, "L1_Svetlograd_n1_GetWeapon") == 0)
        time.sleep(1.0)
        _, state0 = _read_sample(hwnd, "iter986-journal-hud-before")
        time.sleep(1.5)
        _, state1 = _read_sample(hwnd, "iter986-journal-hud-no-input")
        item["hud_before_click"] = state0
        item["hud_no_input_control"] = state1
        item["stable_context"] = state0["native"]["context"] == state1["native"]["context"]
        item["stable_named"] = state0["native"]["named"] == state1["native"]["named"]
        item["stable_owner"] = state0["native"]["hero_owners_and_items"] == state1["native"]["hero_owners_and_items"]
        item["post_close_state_gate"] = _journal_state_gate(state1)
        item["status"] = "AWAITING_HUD_SCREENSHOT_REVIEW"
        item["visual_required"] = "Confirm the same loaded HUD/control layout as Iteration874 and the known Journal hit point (902,648); if uncertain, ABORT. This gate does not require a tooltip."
        save_observation()
        if not (item["stable_context"] and item["stable_named"] and item["stable_owner"]
                and item["post_close_state_gate"]):
            item["status"] = "STOPPED_PRE_CLICK_GATE"
            item["reason"] = "post-close state, foreground, identity, or no-input stability changed; no Journal click"
            save_observation()
            raise RuntimeError("Journal pre-click state gate failed")
        _pause_for_visual("Iteration986 Journal control: verify same HUD/control and known point 902,648; otherwise ABORT", state1["snapshot"]["screenshot"], state1)
        if U.GetForegroundWindow() != hwnd:
            raise RuntimeError("owned game lost foreground after HUD screenshot review")
        result = original_drag(hwnd, x, y, **kwargs)
        item["click"] = {"client_point": [x, y], "gesture": result,
                         "ordinary_move_then_hold": True,
                         "sent_after_manual_HUD_control_confirmation": True,
                         "prior_native_control_evidence": "runs/iteration874-journal-ui/screenshots/step-016-journal-hover.png; step-017-journal-click.png"}
        item["status"] = "JOURNAL_CLICK_SENT"
        time.sleep(1.0)
        _, opened = _read_sample(hwnd, "iter986-journal-after-open")
        item["after_open"] = opened
        item["journal_open_state_gate"] = _journal_state_gate(opened)
        item["same_context_after_click"] = opened["native"]["context"] == state1["native"]["context"]
        item["same_named_after_click"] = opened["native"]["named"] == state1["native"]["named"]
        item["same_owner_after_click"] = opened["native"]["hero_owners_and_items"] == state1["native"]["hero_owners_and_items"]
        item["status"] = "AWAITING_JOURNAL_SCREENSHOT_REVIEW"
        item["visual_required"] = "Inspect whether the actual native Journal panel opened and record only visibly shown date/row/text; if it did not, ABORT. Do not infer row causality."
        save_observation()
        if not (item["journal_open_state_gate"] and item["same_context_after_click"]
                and item["same_named_after_click"] and item["same_owner_after_click"]):
            raise RuntimeError("Journal post-click state changed; inspect the capture, no further input")
        _pause_for_visual("Iteration986 native Journal panel: inspect actual visible date/row", opened["snapshot"]["screenshot"], opened)
        time.sleep(4.0)
        _, settled = _read_sample(hwnd, "iter986-journal-after-settle")
        item["after_settle"] = settled
        item["settled_without_input"] = (settled["native"]["context"] == opened["native"]["context"]
                                         and settled["native"]["named"] == opened["native"]["named"]
                                         and settled["native"]["hero_owners_and_items"] == opened["native"]["hero_owners_and_items"]
                                         and _journal_state_gate(settled))
        item["status"] = "OBSERVED_JOURNAL_PAGE" if item["settled_without_input"] else "JOURNAL_SETTLE_CHANGED"
        save_observation()
        if not item["settled_without_input"]:
            raise RuntimeError("Journal state changed during no-input settle")
        return result
    if label not in targets:
        return original_drag(hwnd, x, y, **kwargs)'''
replace_once('    if label not in targets:\n        return original_drag(hwnd, x, y, **kwargs)', journal_gate)

compile(source, str(TEMPLATE), "exec")
if os.environ.get("ITER986_ADAPTER_DRY_RUN") == "1":
    print({"status": "syntax-ok", "iteration": 986,
           "template_sha256": hashlib.sha256(TEMPLATE.read_bytes()).hexdigest(),
           "route_has_journal_step": '"journal-open"' in source,
           "direct_click": "menu._hover" not in source and "original_drag(hwnd, x, y" in source,
           "pre_click_screen_gate": "AWAITING_HUD_SCREENSHOT_REVIEW" in source,
           "run_component": "iteration986-kotar-journal-attempt1"})
    raise SystemExit(0)
ns = globals().copy()
ns.update({"__name__": "__main__", "__file__": str(Path(__file__).resolve())})
exec(compile(source, str(TEMPLATE), "exec"), ns)
