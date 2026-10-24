"""Reproduce the bounded Iteration1171 D143 source/handler contract.

Reads only configured authoritative archives and prior pinned evidence. Writes
one analysis JSON next to this script; it does not launch or attach to the game.
"""
import hashlib
import json
import os
from collections import Counter
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[2]
RUN = Path(__file__).resolve().parent
if RUN.parent != REPO / "runs":
    raise SystemExit(f"unsafe run directory: {RUN}")
os.chdir(REPO)
sys.path.insert(0, os.fspath(REPO / "replay"))
sys.path.insert(0, os.fspath(REPO))

from automation.host_paths import resolve_host_path
from cs_reader import read_cs
from dialogue_entry import ZEMFIRA_DIALOGUE_KEY
from dialogue_key import DialogueResolver, self_check
from pak_reader import Pak

DIALOGUE_SHA256 = "2e624fc8e4b337e8325c7db4d5a3423e46eb4d970f0c86d881c65ba07fdbbccd"
SERVER_SHA256 = "418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837"
EXPECTED_MEMBER = (
    r"scripts\dialogs\zlato_czen_1\l2_1.p143_zemfira.d143.age.cs"
)


def link(nodes, index, offset):
    value = nodes[index].dword.get(offset)
    if isinstance(value, tuple) and len(value) == 2 and value[0] == "node":
        return value[1]
    return None


def text_arg(nodes, index):
    node = nodes[index]
    if node.tag != 22 or not isinstance(node.s, bytes):
        raise AssertionError(f"node {index} is not a string argument")
    return node.s.decode("ascii")


def decode_archive(data_dir, archive_name):
    pak = Pak(os.fspath(data_dir / archive_name))
    member, how = DialogueResolver(pak).resolve(ZEMFIRA_DIALOGUE_KEY)
    assert how == "path", (archive_name, member, how)
    assert member == EXPECTED_MEMBER, (archive_name, member)
    raw = pak.read(member)
    parsed = read_cs(raw)
    assert parsed.get("tier") == "A", archive_name
    assert parsed.get("end") == len(raw), (archive_name, parsed.get("end"), len(raw))
    assert not parsed.get("out_of_range_links"), archive_name
    assert hashlib.sha256(raw).hexdigest() == DIALOGUE_SHA256, archive_name
    return raw, parsed


def main():
    root = resolve_host_path("project_root", must_exist=True)
    assert root == REPO.resolve(), (root, REPO)
    data_dir = resolve_host_path("pak_data_dir", must_exist=True)

    # Three known resolver control pairs must pass before trusting this lookup.
    self_check()

    archive_results = {}
    graph = None
    for archive in ("scripts.pak", "scripts.update.3.pak"):
        raw, parsed = decode_archive(data_dir, archive)
        archive_results[archive] = {
            "member": EXPECTED_MEMBER,
            "resolution": "path",
            "member_bytes": len(raw),
            "member_sha256": hashlib.sha256(raw).hexdigest(),
            "tier": parsed["tier"],
            "exact_end": parsed["end"],
            "node_count": len(parsed["nodes"]),
            "out_of_range_links": 0,
        }
        if graph is None:
            graph = parsed["nodes"]
        else:
            assert len(graph) == len(parsed["nodes"])

    nodes = graph
    money_nodes = [
        index for index, node in enumerate(nodes)
        if node.tag == 23 and getattr(node, "s", None) == b"money"
    ]
    assert len(money_nodes) == 11, money_nodes
    assert all(nodes[index].dword.get(0x48) == 6 for index in money_nodes)

    callers = []
    comparisons = []
    incoming = {index: [] for index in money_nodes}
    for index, node in enumerate(nodes):
        for offset in node.dword:
            child = link(nodes, index, offset)
            if child in incoming:
                incoming[child].append((index, offset))

    for index, node in enumerate(nodes):
        if node.tag == 50 and link(nodes, index, 0x10) in money_nodes:
            result_node = link(nodes, index, 0x10)
            command_index = link(nodes, index, 0x14)
            assert command_index is not None and nodes[command_index].tag == 48
            command = nodes[command_index]
            assert command.f64 == 0x05000002
            actor_index, item_index = link(nodes, command_index, 0x18), link(nodes, command_index, 0x1C)
            assert actor_index is not None and item_index is not None
            args = [text_arg(nodes, actor_index), text_arg(nodes, item_index)]
            assert args == ["Hero", "MON_1_0_1"], (index, args)
            callers.append({
                "wrapper_node": index,
                "local_node": result_node,
                "command_node": command_index,
                "command_tag": command.tag,
                "command_code": "0x05000002",
                "arguments": args,
            })
        if node.tag == 10:
            left_index, right_index = link(nodes, index, 0x10), link(nodes, index, 0x14)
            if left_index in money_nodes:
                assert right_index is not None and nodes[right_index].tag == 24
                comparisons.append({
                    "node": index,
                    "operator_tag": 10,
                    "left_node": left_index,
                    "left_name": "money",
                    "right_node": right_index,
                    "threshold": nodes[right_index].f64,
                })

    assert len(callers) == 5, callers
    assert len(comparisons) == 6, comparisons
    assert Counter(row["threshold"] for row in comparisons) == Counter({249.0: 2, 4.0: 4})
    for index in money_nodes:
        assert len(incoming[index]) == 1, (index, incoming[index])
        parent, offset = incoming[index][0]
        assert offset == 0x10
        assert nodes[parent].tag in (10, 50)

    evidence865 = json.loads((REPO / "evidence" / "product-iteration-865.json").read_text(encoding="utf-8"))
    server = resolve_host_path("authoritative_zlato2", must_exist=True) / "Server.dll"
    server_sha = hashlib.sha256(server.read_bytes()).hexdigest()
    assert server_sha == SERVER_SHA256
    native = evidence865["recovered_contracts"]
    assert evidence865["verification"]["server_sha256"] == server_sha
    assert native["registered_handler"]["code"] == "0x05000002"
    assert native["registered_handler"]["function"] == "0x14040d40"
    assert native["actor_name_resolution"]["function"] == "0x1402914c"
    assert native["reference_count"]["function"] == "0x1404c574"
    assert "actor+0x10" in native["registered_handler"]["path"]
    assert "provider+0x2c" in native["reference_count"]["contract"].casefold()
    assert "item+0xa8" in native["reference_count"]["contract"]
    assert "item+0xb0" in native["reference_count"]["contract"]
    assert any("Tag10 is ordered left > right" in item for item in evidence865["uncertainty_reduced"])
    assert any("MON_1_0_1 and MONEY exact provider-reference values are not captured" in item
               for item in evidence865["remaining_limits"])

    output = {
        "schema": 1,
        "iteration": 1171,
        "method": "Existing DialogueResolver + exact-closure Tier-A CScript parse; same Server.dll SHA as prior native handler evidence.",
        "dialogue_key": ZEMFIRA_DIALOGUE_KEY,
        "archives": archive_results,
        "money_local": {
            "name": "money",
            "tag": 23,
            "local_name_reference_dword_0x48": 6,
            "reference_node_count": len(money_nodes),
            "tag50_command_assignments": callers,
        },
        "comparisons": {
            "tag10_native_operator": "strict left > right",
            "comparison_nodes": comparisons,
            "threshold_counts": {"249.0": 2, "4.0": 4},
            "native_operator_source": "evidence/product-iteration-865.json; Server FUN_1403A010 tag10 control is also pinned by runs/iteration903-tag2-consumer/query-console.log",
        },
        "native_producer": {
            "command": "RS_GetItemCountI",
            "code": "0x05000002",
            "handler": native["registered_handler"],
            "actor_name_resolution": native["actor_name_resolution"],
            "reference_value": native["reference_count"],
            "server_sha256": server_sha,
            "source_evidence": "evidence/product-iteration-865.json",
            "provider_reference_mapping": "UNKNOWN; retained Iteration865 evidence explicitly leaves MON_1_0_1/MONEY mapping unresolved.",
        },
        "session_binding": {
            "status": "UNKNOWN",
            "reason": "The retained D143 run joins the visible Zemfira target to Server key2 but does not capture the named Hero actor's current owner or join that owner to this configured save/BT_HERO. Iteration864/865 Hero-owner data comes from a different native session. No cross-session join or numeric value is admitted.",
            "numeric_money_input": "UNKNOWN",
            "integration": False,
        },
        "controls": {
            "dialogue_resolver_self_check": "PASS",
            "tier_a_and_exact_closure": True,
            "both_configured_script_archives_same_sha": True,
            "positive_native_handler_control": "PASS; Server SHA and FUN_14040d40/FUN_1402914c/FUN_1404c574 match Iteration865 evidence",
        },
        "runtime_or_product_changes": {
            "runtime_started": False,
            "input_sent": False,
            "production_code_changed": False,
            "tests_changed": False,
        },
    }
    out_path = RUN / "analysis.json"
    out_path.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(out_path), "money_nodes": money_nodes,
                      "callers": callers, "comparisons": comparisons,
                      "server_sha256": server_sha}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
