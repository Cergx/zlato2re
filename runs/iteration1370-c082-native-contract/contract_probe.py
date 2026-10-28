from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "replay"))

from automation.host_paths import assert_writable_target, resolve_host_path
from host_data import pak_data_dir
from inventory import technical_item_references
from inv_reader import parse_inv
from item_catalog import parse_tag4_item_record
from pak_reader import Pak
from capstone import CS_ARCH_X86, CS_MODE_32, Cs
from capstone.x86_const import X86_OP_MEM, X86_REG_INVALID
from tools.fn_bounds import bounds as function_bounds
from tools.pe_map import load as load_pe

OUT = assert_writable_target(ROOT / "runs" / "iteration1370-c082-native-contract")
DATA = Path(pak_data_dir())

# Reconcile the exact Hero inventory source across configured script archives,
# including the update archive, and scan every parseable .inv member for ref548.
sdb_archives = []
for name in ("sdb.pak", "sdb.update.3.pak"):
    path = DATA / name
    if path.is_file():
        pak = Pak(path)
        key = r"sdb\items\tech_names.sdb"
        if key in pak:
            refs = technical_item_references(pak.read(key))
            sdb_archives.append({"archive": name, "references": refs})
if not sdb_archives:
    raise SystemExit("no configured SDB archive contains the exact technical-name member")

# The base archive is the current RL_5 Python source contract. A known row is the
# positive control for archive extraction, CP1251 decoding, and INV parsing.
base_names = sdb_archives[0]["references"]
assert base_names.get("MON_1_0_1") == 812, "technical-name positive control failed"
script_archives = []
all_inv_candidate_hits = []
all_inv_parse_failures = []
hero_member = r"scripts\inventory\hero_items.inv"
hero_sources = []
for name in ("scripts.pak", "scripts.update.3.pak"):
    path = DATA / name
    if not path.is_file():
        script_archives.append({"archive": name, "present": False})
        continue
    pak = Pak(path)
    inv_names = sorted(e.name for e in pak.entries if e.name.lower().endswith(".inv"))
    archive_result = {
        "archive": name,
        "present": True,
        "entry_count": len(pak),
        "inv_entry_count": len(inv_names),
        "parsed_inv_count": 0,
        "parse_failures": [],
        "candidate_rows": [],
        "hero_items_member_present": hero_member in pak,
    }
    for inv_name in inv_names:
        try:
            payload = pak.read(inv_name)
            text = payload.decode("cp1251")
            if text.encode("cp1251") != payload:
                raise ValueError("CP1251 round trip mismatch")
            parsed = parse_inv(payload)
            archive_result["parsed_inv_count"] += 1
            if inv_name == hero_member:
                hero_sources.append({
                    "archive": name,
                    "sha256": hashlib.sha256(payload).hexdigest(),
                    "length": len(payload),
                    "header": parsed["header"],
                    "rows": [
                        {"technical_name": row["id"],
                         "references_by_sdb_archive": {
                             source["archive"]: source["references"].get(row["id"])
                             for source in sdb_archives},
                         "numbers": row["nums"]}
                        for row in parsed["items"]
                    ],
                })
            for row in parsed["items"]:
                references_by_archive = {
                    source["archive"]: source["references"].get(row["id"])
                    for source in sdb_archives
                }
                if 548 in references_by_archive.values() or row["id"] == "SWR_1_06_2":
                    hit = {
                        "archive": name,
                        "member": inv_name,
                        "technical_name": row["id"],
                        "references_by_sdb_archive": references_by_archive,
                        "numbers": row["nums"],
                    }
                    archive_result["candidate_rows"].append(hit)
                    all_inv_candidate_hits.append(hit)
        except Exception as exc:
            failure = {"archive": name, "member": inv_name,
                       "error_type": type(exc).__name__, "error": str(exc)}
            archive_result["parse_failures"].append(failure)
            all_inv_parse_failures.append(failure)
    script_archives.append(archive_result)

base_hero = next((x for x in hero_sources if x["archive"] == "scripts.pak"), None)
if base_hero is None:
    raise SystemExit("positive-control scripts.pak hero_items.inv is absent or failed to parse")
assert any(row["technical_name"] == "MON_1_0_1"
           and row["references_by_sdb_archive"].get("sdb.pak") == 812
           for row in base_hero["rows"]), "Hero inventory row positive control failed"
assert base_hero["sha256"] == "049a33352aa565aea1da593fc8f7d25258ec482a0ccbc144fb2ebe74504d3d8e", \
    "scripts.pak hero_items.inv changed from retained evidence"

item_archives = []
for name in ("items.pak", "items.update.3.pak"):
    path = DATA / name
    if not path.is_file():
        item_archives.append({"archive": name, "present": False})
        continue
    pak = Pak(path)
    member = r"items\data\548.itm"
    present = member in pak
    result = {"archive": name, "present": True, "entry_count": len(pak),
              "candidate_member_present": present}
    if present:
        payload = pak.read(member)
        template = parse_tag4_item_record(payload)
        result.update({
            "member_sha256": hashlib.sha256(payload).hexdigest(),
            "member_length": len(payload),
            "template_id": template["template_id"],
            "tag": template["tag"],
            "unresolved_header": template["unresolved_header"],
            "weight_units": template["weight_units"],
            "quest_or_equip_semantics": "UNKNOWN; parser leaves header/tail semantics unresolved",
        })
        if name == "items.pak":
            assert result["member_sha256"] == "cdb4b4ab504ff23c6206faa005e51eba6cf958a5c3ef651aa336e2137d2e2bf5", \
                "items.pak candidate record changed from retained evidence"
    item_archives.append(result)

# Decode the Client.dll predicate target with PE section mapping and a correct
# 32-bit VA. The direct Ghidra vtable/caller evidence is retained separately.
client_path = resolve_host_path("authoritative_zlato2", must_exist=True) / "Client.dll"
image = load_pe(client_path)
if image.image_base != 0x12000000:
    raise SystemExit(f"unexpected Client.dll image base {image.image_base:#x}")
md = Cs(CS_ARCH_X86, CS_MODE_32)
md.detail = True
predicate_va = 0x120B2FB8
predicate_body, predicate_terminated = image.decode_terminated(
    predicate_va, md, max_bytes=0x2000, max_insns=4000)
predicate_bounds = function_bounds(image, predicate_va)
control_bounds = function_bounds(image, 0x120A38E8)
control_snap = (0x120A38E8 - control_bounds["begin"]) if control_bounds else None
boundary_control = {
    "target_va": "0x120a38e8",
    "result": control_bounds,
    "snap_bytes": control_snap,
    "validated": bool(control_bounds and control_snap == 0 and control_bounds["bad"] == 0),
    "note": "fn_bounds standard-prologue heuristic; prior Ghidra DispatchDump defines this function at 0x120a38e8; mismatch is checker scope, not target/product evidence",
}
predicate_result = {
    "module": "Client.dll",
    "module_sha256": hashlib.sha256(client_path.read_bytes()).hexdigest(),
    "image_base": image.image_base,
    "target_va": predicate_va,
    "previous_ret_padding_gate": image.prev_insn_end_ok(predicate_va),
    "first_ret_slice_terminated": predicate_terminated,
    "first_ret_slice_instruction_count": len(predicate_body),
    "first_ret_slice": [
        {"address": f"0x{ins.address:08x}", "mnemonic": ins.mnemonic,
         "operands": ins.op_str}
        for ins in predicate_body
    ],
    "function_bounds": predicate_bounds,
    "boundary_positive_control": boundary_control,
    "function_boundary_status": "unvalidated: direct VA decode only; prior Ghidra did not define the target as a function",
    "classification": "decode only; no candidate gate result or item semantics inferred",
}

# A complete .text linear decode looks for direct absolute references to the
# exact request-object global missed by the prior 256-reference Ghidra cap. This
# is a lead scan, not a negative proof for computed aliases or undecoded bytes.
text_section = next((s for s in image.sections if s[0] == ".text"), None)
if text_section is None:
    raise SystemExit("Client.dll .text section is absent")
section_name, virtual_size, section_rva, raw_size, raw_offset = text_section
text_va = image.image_base + section_rva
text_bytes = image.data[image.va2off(text_va, raw_size):
                        image.va2off(text_va, raw_size) + raw_size]
request_global = 0x12110EDC
scan_instructions = list(md.disasm(text_bytes, text_va))
refs = []
for ins in scan_instructions:
    for op in ins.operands:
        if (op.type == X86_OP_MEM and op.mem.base == X86_REG_INVALID
                and op.mem.index == X86_REG_INVALID
                and (op.mem.disp & 0xFFFFFFFF) == request_global):
            refs.append({"address": f"0x{ins.address:08x}",
                         "mnemonic": ins.mnemonic, "operands": ins.op_str})
known_ref_control = any(hit["address"] == "0x1205debe" for hit in refs)
scan_control_status = ("validated by retained positive control" if known_ref_control
                       else "INCONCLUSIVE: retained positive control missed; checker failure")
request_global_scan = {
    "target_va": f"0x{request_global:08x}",
    "section": section_name,
    "section_va": f"0x{text_va:08x}",
    "section_raw_bytes": raw_size,
    "decoded_instruction_count": len(scan_instructions),
    "decoded_byte_count": sum(ins.size for ins in scan_instructions),
    "known_ghidra_reference_control": "0x1205debe",
    "known_control_found": known_ref_control,
    "scan_control_status": scan_control_status,
    "direct_absolute_reference_count": len(refs),
    "direct_absolute_references": refs,
    "scope_limit": "positive lead scan only; linear decoding may skip embedded data and computed aliases",
}

result = {
    "iteration": 1370,
    "cycle": "RE-C082 r2",
    "scope": "one grouped candidate/source/request-contract stage; no runtime input or product mutation",
    "script_archive_sources": script_archives,
    "hero_items_inv_versions": hero_sources,
    "parsed_inv_candidate548_rows": all_inv_candidate_hits,
    "inv_parse_failures": all_inv_parse_failures,
    "sdb_technical_name_archives": [
        {"archive": x["archive"], "candidate548_names": [
            name for name, ref in x["references"].items() if ref == 548],
         "positive_control_MON_1_0_1": x["references"].get("MON_1_0_1")}
        for x in sdb_archives
    ],
    "candidate_item_archives": item_archives,
    "candidate_eligibility_decode": predicate_result,
    "request_object_direct_reference_scan": request_global_scan,
    "archive_precedence": "not inferred; each exact archive member reported independently",
    "product_result": "no C082 transition or regression established; original acceptance unchanged",
}
output = OUT / "contract-probe.json"
if output.exists():
    raise SystemExit(f"refusing to overwrite existing output: {output}")
output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                  encoding="utf-8")
print(json.dumps({
    "output": str(output.relative_to(ROOT)),
    "scripts_archives": [{"archive": x["archive"], "inv_entry_count": x.get("inv_entry_count"),
                          "parsed_inv_count": x.get("parsed_inv_count"),
                          "parse_failures": len(x.get("parse_failures", [])),
                          "candidate_rows": len(x.get("candidate_rows", []))}
                         for x in script_archives],
    "hero_items_inv_versions": hero_sources,
    "candidate_item_archives": item_archives,
    "predicate_entry_gate": predicate_result["previous_ret_padding_gate"],
    "predicate_terminated": predicate_terminated,
    "predicate_bounds": predicate_bounds,
    "predicate_instructions": [f"{x.address:08x}: {x.mnemonic} {x.op_str}" for x in predicate_body],
    "request_global_scan": {
        "decoded_instruction_count": request_global_scan["decoded_instruction_count"],
        "decoded_byte_count": request_global_scan["decoded_byte_count"],
        "known_control_found": known_ref_control,
        "direct_absolute_reference_count": len(refs),
        "later_direct_refs": [x for x in refs if int(x["address"], 16) > 0x1205DEBE],
    },
}, ensure_ascii=False, indent=2))
