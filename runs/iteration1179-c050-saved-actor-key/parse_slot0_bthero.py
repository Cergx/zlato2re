from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from automation.host_paths import assert_writable_target, resolve_host_path
from replay.save_reader import load_hero, load_info_fields, load_world

EXPECTED_SLOT0_SHA256 = "6c838fdb6a63f10bf54a4e6843a382313a9a9554a0a0df50c4502d96b41d3438"
EXPECTED_SLOT0_SIZE = 159522
EXPECTED_BTHERO_LENGTH = 2404

save_path = resolve_host_path("authoritative_zlato2", must_exist=True) / "Saves" / "slot0.sav"
raw = save_path.read_bytes()
sha256 = hashlib.sha256(raw).hexdigest()
assert save_path.is_file() and len(raw) == EXPECTED_SLOT0_SIZE
assert sha256 == EXPECTED_SLOT0_SHA256

magic, world = load_world(raw)
user_name, area_key = load_info_fields(world)

chunks = []
off = 0
while off < len(world):
    if off + 12 > len(world):
        raise ValueError(f"truncated top-level chunk header at {off}")
    tag = world[off : off + 8]
    length = struct.unpack_from("<I", world, off + 8)[0]
    end = off + 12 + length
    if end > len(world):
        raise ValueError(f"top-level chunk {tag!r} overruns world")
    chunks.append({"tag": tag.decode("ascii", errors="backslashreplace"), "offset": off, "length": length, "end": end})
    off = end
assert off == len(world)
hero_chunks = [chunk for chunk in chunks if chunk["tag"] == "BT_HERO "]
assert len(hero_chunks) == 1
assert chunks[-1] == hero_chunks[0]
hero_length, body = load_hero(world)
assert hero_length == EXPECTED_BTHERO_LENGTH == len(body)

pos = 0
reads = []

def read_i32(label: str) -> int:
    global pos
    if pos + 4 > len(body):
        raise ValueError(f"{label}: truncated dword at body offset {pos}")
    offset = pos
    value = struct.unpack_from("<i", body, pos)[0]
    pos += 4
    reads.append({"field": label, "offset": offset, "size": 4, "signed_value": value})
    return value


def skip_exact(label: str, length: int) -> None:
    global pos
    if length < 0 or pos + length > len(body):
        raise ValueError(f"{label}: requested {length} bytes at {pos}, body length {len(body)}")
    reads.append({"field": label, "offset": pos, "size": length})
    pos += length


root_scalars_a = [read_i32(f"FUN_1401e424 initial scalar {index}") for index in range(3)]
skip_exact("FUN_1401e424 fixed actor block +0xff0, 0x11c bytes", 0x11C)
root_scalars_b = [read_i32(f"FUN_1401e424 scalar {index} after 0x11c block") for index in range(3)]
skip_exact("FUN_1401e424 fixed actor block +0x1510, 0x600 bytes", 0x600)
lookup_ids = []
lookup_payloads = []
for index in range(3):
    object_id = read_i32(f"FUN_1405ca18 lookup id {index}")
    lookup_ids.append(object_id)
    payload = {"object_id": object_id, "entry_count": None, "entries": []}
    if object_id != 0:
        entry_count = read_i32(f"FUN_1404c890 entry count for lookup {index}")
        payload["entry_count"] = entry_count
        if entry_count > 0:
            if entry_count > (len(body) - pos) // 0xC4:
                raise ValueError("FUN_1404c890 entry count exceeds remaining BT_HERO body")
            for entry_index in range(entry_count):
                skip_exact(f"FUN_1404c890 entry {index}:{entry_index} fixed 0xc0 bytes", 0xC0)
                nested_count = read_i32(f"FUN_1404c890 entry {index}:{entry_index} nested count")
                if nested_count < 0:
                    raise ValueError("FUN_1404c890 has a negative nonzero nested count")
                if nested_count > (len(body) - pos) // 0x14:
                    raise ValueError("FUN_1404c890 nested count exceeds remaining BT_HERO body")
                if nested_count:
                    skip_exact(
                        f"FUN_1404c890 entry {index}:{entry_index} nested records",
                        nested_count * 0x14,
                    )
                payload["entries"].append({"index": entry_index, "nested_count": nested_count})
    lookup_payloads.append(payload)
root_scalars_c = [read_i32(f"FUN_1401e424 trailing scalar {index}") for index in range(2)]
for index in range(4):
    skip_exact(f"FUN_1401d8bc fixed block {index}, 0x20 bytes", 0x20)
root_vector_count = read_i32("FUN_1401d8bc vector count")
if root_vector_count > 0:
    if root_vector_count > (len(body) - pos) // 0x14:
        raise ValueError("FUN_1401d8bc count exceeds remaining BT_HERO body")
    skip_exact("FUN_1401d8bc counted records", root_vector_count * 0x14)
root_end = pos
extra_actor_count_offset = pos
extra_actor_count = read_i32("FUN_1403210c extra type-2 actor count")
remaining_after_count = len(body) - pos

result = {
    "schema": 1,
    "input": {
        "relative_path": "Saves/slot0.sav",
        "size_bytes": len(raw),
        "sha256": sha256,
        "world_magic_hex": magic.hex(),
        "user_name_cp1251_hex": user_name.hex(),
        "area_key": area_key,
    },
    "top_level_chunks": chunks,
    "bt_hero": {
        "chunk_offset": hero_chunks[0]["offset"],
        "declared_length": hero_length,
        "body_length": len(body),
        "final_chunk_and_exact_world_closure": True,
    },
    "native_root_reader": {
        "function": "FUN_1401e424",
        "fixed_read_trace": reads,
        "initial_scalars": root_scalars_a,
        "post_0x11c_scalars": root_scalars_b,
        "FUN_1405ca18_lookup_ids": lookup_ids,
        "FUN_1404c890_nested_payloads": lookup_payloads,
        "trailing_scalars": root_scalars_c,
        "FUN_1401d8bc_signed_vector_count": root_vector_count,
        "root_end_offset": root_end,
        "root_end_exactly_bounded_by_disassembly": True,
    },
    "native_extra_actor_loop": {
        "caller": "FUN_1403210c",
        "count_offset": extra_actor_count_offset,
        "signed_count": extra_actor_count,
        "records_are_iterated_only_when_count_gt_zero": True,
        "bytes_remaining_after_count": remaining_after_count,
        "record_reader_invoked": (extra_actor_count > 0),
        "exact_chunk_payload_closure_after_loop": (extra_actor_count <= 0 and remaining_after_count == 0),
    },
    "population_scope": "the single retained configured slot0.sav only; no other saves scanned",
}

out_path = Path(__file__).with_name("slot0-bthero-reader-offsets.json")
assert_writable_target(out_path)
out_path.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps({
    "status": "parsed",
    "relative_path": "Saves/slot0.sav",
    "sha256": sha256,
    "area_key": area_key,
    "bt_hero_body_length": len(body),
    "root_end_offset": root_end,
    "root_vector_count": root_vector_count,
    "extra_actor_count_offset": extra_actor_count_offset,
    "extra_actor_count": extra_actor_count,
    "remaining_after_count": remaining_after_count,
    "exact_chunk_payload_closure_after_loop": result["native_extra_actor_loop"]["exact_chunk_payload_closure_after_loop"],
    "output": "runs/iteration1179-c050-saved-actor-key/slot0-bthero-reader-offsets.json",
}, sort_keys=True))
