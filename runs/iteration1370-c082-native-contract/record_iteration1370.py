from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.evidence_write import get, has, put

PRODUCT = ROOT / "evidence" / "product-iteration-1370.json"
LEDGER = "ITERATION1370_C082_NATIVE_CONTRACT"


def main() -> None:
    product = json.loads(PRODUCT.read_text(encoding="utf-8"))
    assert product["iteration"] == 1370
    assert product["cycle_id"] == "RE-C082" and product["cycle_revision"] == 2
    assert product["outcome"] == "partial" and product["substantive_start_counted"]
    assert product["c081_reconciliation"]["remaining_original_gates"] == []
    assert product["c082_acceptance"]["unchanged"] is True
    assert product["candidate_source_and_identity"]["configured_script_archives"]["scripts.pak"]["parse_failures"] == 0
    assert product["eligibility_predicate"]["live_actor_stat_values_and_candidate_gate_result"] == "UNKNOWN"
    assert product["native_request_trace"]["request_builder"]["downstream_request_consumer"] == "UNKNOWN"

    record = {
        "iteration": 1370,
        "cycle_id": "RE-C082",
        "cycle_revision": 2,
        "status": "PARTIAL",
        "evidence": "evidence/product-iteration-1370.json",
        "report": "runs/iteration1370-c082-native-contract/iteration-report.md",
        "c081": {
            "status": "CLOSED_COMPLETED",
            "original_gates": 8,
            "remaining": [],
            "crosswalk": "runs/iteration1363-rl5-owner-capture/c081-acceptance-crosswalk.md",
            "classification": "No demonstrated product defect; all original gates map to accepted iteration1362 attempt4 evidence."
        },
        "candidate_and_gate_stage": {
            "inventory_archives": {"scripts.pak": [238, 238, 0], "scripts.update.3.pak": [4, 4, 0]},
            "candidate": "SWR_1_06_2/ref548",
            "script_inventory_rows": [
                "inv001_poor_swordsman.inv", "inv001_rich_swordsman.inv",
                "inv001_swordsman.inv", "inv008_weapon_trader.inv",
                "inv015_weapon.inv", "q68.inv"
            ],
            "hero_items_source": "scripts.pak hero_items.inv contains only MON_1_0_1/ref812",
            "candidate_semantics": "quest/equip status UNKNOWN; packaged rows are clues only",
            "static_predicate": "FUN_120b2fb8; seven threshold fields decoded, candidate-specific gate result UNKNOWN",
            "request_builder": "FUN_120a38e8 default modes7/8 queue [index,mode,0,param2,param3,0xffffffff]; param2 must equal selected record+0xac",
            "producer_consumer_and_param3_semantics": "UNKNOWN"
        },
        "classification": {
            "reproduced_c082_product_regressions": [],
            "planned_capability_gap": "RL_5 ordinary Equip/Unequip action and supported candidate source remain absent; not a reproduced regression.",
            "acceptance_changed": False,
            "new_requirement_or_floor": False,
            "runtime_or_input_experiment": False
        },
        "tooling": [
            "find returned OpenRouter HTTP 402; direct search/retained artifacts used.",
            "fn_bounds Client heuristic failed its known-function control; follow-up section-mapped decode and Ghidra pointer-target query passed."
        ],
        "limits": [
            "No candidate-specific eligibility result, physical event producer, or downstream queued-request consumer was established.",
            "No runtime action, save write, product edit, permanent test, or C082 acceptance change occurred."
        ]
    }
    if has(LEDGER):
        assert get(LEDGER) == record, "existing Iteration1370 ledger entry differs"
    else:
        put(LEDGER, record)
    print(json.dumps({"ledger_key": LEDGER, "written_or_identical": True,
                      "iteration": 1370, "status": "PARTIAL"}, indent=2))


if __name__ == "__main__":
    main()
