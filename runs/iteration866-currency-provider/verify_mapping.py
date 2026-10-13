import hashlib
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for item in (ROOT, ROOT / "replay", ROOT / "tools"):
    sys.path.insert(0, str(item))
from automation.host_paths import assert_writable_target, resolve_host_path
from pak_reader import Pak
from save_reader import load_hero_wallet, load_world

RUN = Path(__file__).resolve().parent
OUTPUT = assert_writable_target(RUN / "verification.json")
archive = resolve_host_path("pak_data_dir", must_exist=True) / "sdb.pak"
archive_sha256 = hashlib.sha256(archive.read_bytes()).hexdigest()
raw = Pak(archive).read(r"sdb\items\tech_names.sdb")
member_sha256 = hashlib.sha256(raw).hexdigest()
offset = 4 if raw[:4] == b"SDB " else 0
static = {}
while offset < len(raw):
    key, length = struct.unpack_from("<II", raw, offset)
    offset += 8
    if offset + length > len(raw):
        raise ValueError("technical-name record exceeds member bounds")
    encoded = raw[offset:offset + length]
    offset += length
    name = bytes(value ^ 0xAA for value in encoded).decode("ascii")
    if name in static:
        raise ValueError("duplicate technical name: %s" % name)
    static[name.encode("ascii")] = key
if offset != len(raw) or len(static) != 1848:
    raise ValueError("technical-name member did not close at 1848 entries")

snapshot = json.loads((RUN / "snapshot.json").read_text(encoding="utf-8"))
provider = snapshot["target_key_search"]["metadata_provider"]
if not provider["complete_table_walk"] or provider["visited_entry_count"] != 1848:
    raise ValueError("native metadata provider walk is not complete")
native = {bytes.fromhex(row["key_hex"]): row["value"]
          for row in provider["records"]}
if static != native:
    raise ValueError("static and native maps differ")
for key, expected in ((b"MON_1_0_1", 812), (b"QST_1_0_51", 1019)):
    if static.get(key) != expected:
        raise ValueError("unexpected control mapping for %r" % key)
other = snapshot["target_key_search"]["quest_item_key_provider"]
if not other["complete_table_walk"] or other["visited_entry_count"] != 555 or other["matches"]:
    raise ValueError("alternate-provider negative control failed")

save = resolve_host_path("authoritative_zlato2", must_exist=True) / "Saves" / "slot0.sav"
save_bytes = save.read_bytes()
save_sha256 = hashlib.sha256(save_bytes).hexdigest()
world = load_world(save_bytes)[1]
wallet = load_hero_wallet(world)
observed = [(item.kind, item.item_reference, item.amount) for item in wallet.items]
expected = [(0x12, 812, 1000), (0x19, 1019, 1)]
if observed != expected or wallet.count_reference(static[b"MON_1_0_1"]) != 1000:
    raise ValueError("slot0 saved owned-item reference join failed")
result = {
    "status": "PASS",
    "inputs": {
        "sdb_archive_sha256": archive_sha256,
        "technical_names_member_sha256": member_sha256,
        "native_server_sha256": snapshot["source_server_sha256"],
        "saved_slot0_sha256": save_sha256,
    },
    "static_technical_names": len(static),
    "native_metadata_entries": len(native),
    "full_mapping_equal": static == native,
    "currency_reference": {"key": "MON_1_0_1", "id": static[b"MON_1_0_1"],
                            "slot0_saved_count": wallet.count_reference(static[b"MON_1_0_1"])},
    "positive_control": {"key": "QST_1_0_51", "id": static[b"QST_1_0_51"]},
    "alternate_provider_entries": other["visited_entry_count"],
    "alternate_provider_exact_keys": other["matches"],
    "slot0_saved_items": [list(row) for row in observed],
    "saved_count_is_over_499": wallet.count_reference(static[b"MON_1_0_1"]) > 499,
    "native_dialogue_branch_executed": False,
}
OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2))