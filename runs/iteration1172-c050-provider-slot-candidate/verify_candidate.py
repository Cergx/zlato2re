from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "replay"))

from automation.host_paths import assert_writable_target, resolve_host_path
from save_reader import load_hero_wallet, load_vars, load_world

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
RUN = assert_writable_target(PROJECT / "runs" / "iteration1172-c050-provider-slot-candidate").resolve()
if RUN != (PROJECT / "runs" / "iteration1172-c050-provider-slot-candidate").resolve():
    raise RuntimeError(f"unexpected run target: {RUN}")
PROTECTED = tuple(resolve_host_path(name, must_exist=True).resolve() for name in
                  ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if not RUN.is_relative_to(PROJECT) or any(RUN.is_relative_to(root) for root in PROTECTED):
    raise RuntimeError("run target is outside project_root or overlaps protected inputs")
RUN.mkdir(parents=True, exist_ok=True)

mapping_path = PROJECT / "runs" / "iteration866-currency-provider" / "verification.json"
mapping = json.loads(mapping_path.read_text(encoding="utf-8"))
assert mapping["status"] == "PASS"
assert mapping["full_mapping_equal"] is True
assert mapping["currency_reference"] == {"key": "MON_1_0_1", "id": 812, "slot0_saved_count": 1000}
assert mapping["positive_control"] == {"key": "QST_1_0_51", "id": 1019}
assert mapping["native_dialogue_branch_executed"] is False

entry_path = PROJECT / "runs" / "iteration1049-zemfira-d143-entry" / "entry-analysis.json"
entry = json.loads(entry_path.read_text(encoding="utf-8"))
scenarios = [row for row in entry["scenarios"]
             if row.get("slot") == "slot2.sav" and row.get("entry") == "fresh-dialogue-entry"]
assert len(scenarios) == 1, f"expected one exact slot2 fresh-entry scenario, got {len(scenarios)}"
scenario = scenarios[0]
assert scenario["status"] == "graph-end"
assert scenario["phrase_key"] == 14316
assert scenario["reply_keys"] == [13015]
call_sites = [row for row in scenario["commands"]
              if row.get("node") == 1260 and row.get("id") == 0x05000002]
assert len(call_sites) == 1 and call_sites[0]["arguments"] == ["Hero", "MON_1_0_1"]

zlato = Path(resolve_host_path("authoritative_zlato2", must_exist=True)).resolve()
save_path = zlato / "Saves" / "slot2.sav"
save_bytes = save_path.read_bytes()
world = load_world(save_bytes)[1]
wallet = load_hero_wallet(world)
var_count, var_rows = load_vars(world)
variables = {name: value for name, value, _flags in var_rows}
required_vars = ("LastPhrase", "L23_IvlisHome_HelpIvlis", "L23_zevfira_povtor")
assert all(name in variables for name in required_vars)
assert variables["L23_IvlisHome_HelpIvlis"] == 1.0
assert variables["L23_zevfira_povtor"] == 1.0
reference_count = wallet.count_reference(812)
assert reference_count == 19964

result = {
    "schema": 1,
    "iteration": 1172,
    "cycle": "RE-C050 r1/G2",
    "outcome": "partial",
    "status": "STATIC_CANDIDATE_ONLY",
    "started_utc": "2026-10-24T05:49:18.836676+00:00",
    "correction": {
        "supersedes_iteration": 1171,
        "superseded_claim": "The synthesis that MON_1_0_1 had no provider-reference mapping.",
        "reason": "Existing Iteration866 verification already proves exact full-map equality and MON_1_0_1 -> reference 812; this was omitted from Iteration1171.",
        "historical_report_modified": False
    },
    "provider_mapping": {
        "status": "PROVEN_STATIC_REUSED",
        "source_evidence": "evidence/product-iteration-866.json",
        "source_verification": "runs/iteration866-currency-provider/verification.json",
        "verification_status": mapping["status"],
        "all_1848_entries_equal": mapping["full_mapping_equal"],
        "currency_reference": mapping["currency_reference"],
        "independent_positive_control": mapping["positive_control"],
        "historical_native_dialogue_branch_executed": mapping["native_dialogue_branch_executed"]
    },
    "static_slot2_candidate": {
        "source": "configured authoritative slot2.sav; read-only",
        "save_sha256": hashlib.sha256(save_bytes).hexdigest(),
        "bt_vars_count": var_count,
        "saved_entry_variables": {name: variables[name] for name in required_vars},
        "saved_hero_wallet_reference_812_count": reference_count,
        "source_scenario": {
            "file": "runs/iteration1049-zemfira-d143-entry/entry-analysis.json",
            "slot": "slot2.sav",
            "entry": "fresh-dialogue-entry",
            "status": scenario["status"],
            "phrase_key": scenario["phrase_key"],
            "reply_keys": scenario["reply_keys"],
            "money_call": call_sites[0]
        }
    },
    "unresolved": {
        "same_session_native_d143_observation": True,
        "same_session_hero_actor_current_owner_join": True,
        "native_execution_of_d143_money_call": True,
        "consumer_integration": True
    },
    "interpretation": "Reference 812 is known and slot2 is a static candidate only. Offline save/source artifacts do not join the live D143 actor to the current Hero owner, nor prove the call executed in that session. No native value, admission, or integration is claimed."
}
out = assert_writable_target(RUN / "candidate-analysis.json")
out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
