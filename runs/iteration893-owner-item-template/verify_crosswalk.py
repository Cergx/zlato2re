import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for entry in (ROOT, ROOT / "replay", ROOT / "tools"):
    sys.path.insert(0, str(entry))
from automation.host_paths import assert_writable_target, resolve_host_path
from item_catalog import parse_tag4_item_record, resolve_item_icon
from pak_reader import Pak

RUN = Path(__file__).resolve().parent
OUTPUT = assert_writable_target(RUN / "verification.json")
data_root = resolve_host_path("pak_data_dir", must_exist=True)
sdb_path = data_root / "sdb.pak"
items_path = data_root / "items.pak"
sdb_archive = Pak(sdb_path)
items_archive = Pak(items_path)
raw = sdb_archive.read(r"sdb\items\tech_names.sdb")
static = {}
offset = 4 if raw[:4] == b"SDB " else 0
entry_count = 0
while offset < len(raw):
    if len(raw) - offset < 8:
        raise ValueError("technical-name header is truncated")
    item_id, length = struct.unpack_from("<II", raw, offset)
    offset += 8
    if length > len(raw) - offset:
        raise ValueError("technical-name record exceeds member bounds")
    encoded = raw[offset:offset + length]
    offset += length
    name = bytes(value ^ 0xAA for value in encoded).decode("ascii")
    if name in static:
        raise ValueError("duplicate technical name: %s" % name)
    static[name] = item_id
    entry_count += 1
if offset != len(raw) or entry_count != 1848:
    raise ValueError("technical-name member did not close at 1848 records")
if static.get("QST_1_0_51") != 1019:
    raise ValueError("QST_1_0_51 positive control failed")
if static.get("MON_1_0_1") != 812:
    raise ValueError("MON_1_0_1 positive control failed")

numeric_template_members = {}
for name in items_archive.by_name:
    match = re.fullmatch(r"items\\data\\([0-9]+)\.itm", name)
    if match:
        item_id = int(match.group(1))
        if item_id in numeric_template_members:
            raise ValueError("duplicate numeric template member ID %d" % item_id)
        numeric_template_members[item_id] = name

provider_ids = set(static.values())
missing_members = sorted(item_id for item_id in provider_ids
                         if item_id not in numeric_template_members)
header_mismatches = []
icons_resolved = 0
icon_failures = []
for item_id in sorted(provider_ids):
    member = numeric_template_members.get(item_id)
    if member is None:
        continue
    parsed = parse_tag4_item_record(items_archive.read(member))
    if parsed["template_id"] != item_id:
        header_mismatches.append({
            "provider_id": item_id,
            "member": member,
            "embedded_id": parsed["template_id"],
        })
        continue
    try:
        resolve_item_icon(items_archive, item_id)
        icons_resolved += 1
    except (KeyError, ValueError) as exc:
        icon_failures.append({"provider_id": item_id, "error": str(exc)})

result = {
    "status": "PASS" if not missing_members and not header_mismatches else "PARTIAL",
    "inputs": {
        "sdb_archive_sha256": hashlib.sha256(sdb_path.read_bytes()).hexdigest(),
        "tech_names_sha256": hashlib.sha256(raw).hexdigest(),
        "items_archive_sha256": hashlib.sha256(items_path.read_bytes()).hexdigest(),
    },
    "technical_name_record_count": entry_count,
    "technical_name_exact_closure_bytes": len(raw),
    "provider_key_count": len(static),
    "provider_unique_output_ids": len(provider_ids),
    "numeric_item_template_file_count": len(numeric_template_members),
    "provider_ids_missing_template_file_count": len(missing_members),
    "provider_id_template_header_mismatch_count": len(header_mismatches),
    "provider_ids_with_existing_icon_resource_count": icons_resolved,
    "provider_id_icon_failure_count": len(icon_failures),
    "positive_controls": {
        "QST_1_0_51": {
            "provider_id": static["QST_1_0_51"],
            "template_member": numeric_template_members.get(1019),
            "embedded_template_id": parse_tag4_item_record(
                items_archive.read(numeric_template_members[1019]))["template_id"]
                if 1019 in numeric_template_members else None,
        },
        "MON_1_0_1": {
            "provider_id": static["MON_1_0_1"],
            "template_member": numeric_template_members.get(812),
            "embedded_template_id": parse_tag4_item_record(
                items_archive.read(numeric_template_members[812]))["template_id"]
                if 812 in numeric_template_members else None,
        },
    },
    "missing_template_id_sample": missing_members[:32],
    "header_mismatch_sample": header_mismatches[:16],
    "icon_failure_sample": icon_failures[:16],
}
OUTPUT.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result, indent=2))
