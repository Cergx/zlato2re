"""Bounded offline check for P551 dialogue invocation inputs.

Reads only the configured authoritative PAK and save inputs. Does not execute
CScript, launch GoldenLand/Ghidra, or mutate any game data.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "replay"))

from automation.host_paths import (  # noqa: E402
    assert_writable_target,
    project_relative,
    resolve_host_path,
)
from cs_reader import read_cs  # noqa: E402
from dialogue_key import DialogueResolver  # noqa: E402
from pak_reader import Pak  # noqa: E402
from save_browser import configured_save_slots, dialogue_checkpoints  # noqa: E402

OUT = assert_writable_target(Path(__file__).resolve().parent,
                             label="Iteration867 evidence output")
DATA = resolve_host_path("pak_data_dir", must_exist=True)
AUTHORITATIVE = resolve_host_path("authoritative_zlato2", must_exist=True)
SAVE_DIR = AUTHORITATIVE / "Saves"
MANIFEST_PATH = OUT / "run-manifest.json"
RESULT_PATH = OUT / "result.json"

level_path = DATA / "levels.pak"
scripts_path = DATA / "scripts.pak"
manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
assert manifest["working_directory"].lower() == str(ROOT.resolve()).lower()
assert manifest["shell"] is False
assert manifest["timeout_seconds"] == 120

slots = configured_save_slots()
assert slots, "configured authoritative save browser found no slots"
slot_paths = [SAVE_DIR / slot.file_name for slot in slots]
input_paths = [level_path, scripts_path, *slot_paths]

def digest(path: Path) -> dict:
    return {
        "path": project_relative(path),
        "resolved": str(path.resolve()),
        "bytes": path.stat().st_size,
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }

before = [digest(path) for path in input_paths]
expected_archives = {
    str(row["path"]).lower(): str(row["sha256"]).lower()
    for row in manifest["pre_query_inputs"]
}
for row in before[:2]:
    assert row["sha256"].lower() == expected_archives[row["resolved"].lower()], \
        "configured PAK hash differs from pre-query manifest"

levelpak = Pak(str(level_path))
scripts_pak = Pak(str(scripts_path))
script_entries = [entry.name for entry in levelpak.entries
                  if entry.name.lower().endswith(".scr")]
assert len(script_entries) == 570, \
    "level .scr population differs from the established archive scope"

# Positive control for archive extraction and exact script selection.
control_path = r"levels\single\l1_3\scripts\core.scr"
control = levelpak.read(control_path)
assert control.count(b"RS_StartDialog") == 1
assert b"L1_3.P1_Kotar" in control

# The target names are anchored in the exact installed dialogue/person assets.
target_key = r"l10_1\l10.p551_debted_woman.d551.age"
expected_dialogue_path = (
    r"scripts\dialogs\l10_1\l10.p551_debted_woman.d551.age.cs"
)
resolver = DialogueResolver(scripts_pak)
resolved_path, resolution_kind = resolver.resolve(target_key)
assert resolved_path is not None
assert resolved_path.lower() == expected_dialogue_path.lower()
dialogue_bytes = scripts_pak.read(resolved_path)
dialogue = read_cs(dialogue_bytes)
assert dialogue["tier"] == "A" and len(dialogue["nodes"]) == 659
person_path = r"scripts\persons\l10.p551_debted_woman.scr"
person_bytes = scripts_pak.read(person_path)
person_text = person_bytes.decode("cp1251")

# Search all level-owned script payloads for this exact actor/key family.
# ASCII bytes are case-folded; every .scr is extracted through Pak.read().
target_matches = []
for name in script_entries:
    data = levelpak.read(name)
    folded = data.lower()
    p551_count = folded.count(b"p551")
    person_count = folded.count(b"debted_woman")
    if p551_count or person_count:
        target_matches.append({
            "path": name,
            "p551_occurrences": p551_count,
            "debted_woman_occurrences": person_count,
        })

checkpoints = dialogue_checkpoints()
assert len(slots) == len(checkpoints)
slot_summaries = []
for slot, checkpoint, file_hash in zip(slots, checkpoints, before[2:]):
    assert slot.number == checkpoint.number
    slot_summaries.append({
        "slot": slot.number,
        "file": slot.file_name,
        "area_key": slot.saved_area_key,
        "LastPhrase": checkpoint.last_phrase,
        "LastAnswer": checkpoint.last_answer,
        "Kotar_povtor": checkpoint.kotar_povtor,
        "sha256": file_hash["sha256"],
    })

after = [digest(path) for path in input_paths]
unchanged = [row["sha256"] for row in before] == [
    row["sha256"] for row in after
]
assert unchanged, "a configured input's content hash changed during read-only scan"

result = {
    "iteration": 867,
    "classification": "PROVEN_STATIC",
    "scope": {
        "archive": project_relative(level_path),
        "archive_sha256": before[0]["sha256"],
        "entry_count": len(levelpak),
        "level_script_count": len(script_entries),
        "all_script_payloads_extracted": True,
        "search": ["p551", "debted_woman"],
        "search_case": "ASCII case-insensitive",
        "positive_control": {
            "path": control_path,
            "RS_StartDialog_count": control.count(b"RS_StartDialog"),
            "contains_known_entity": b"L1_3.P1_Kotar" in control,
        },
    },
    "target_assets": {
        "dialogue_key": target_key,
        "resolver_path": resolved_path,
        "resolver_method": resolution_kind,
        "dialogue_sha256": hashlib.sha256(dialogue_bytes).hexdigest(),
        "dialogue_bytes": len(dialogue_bytes),
        "decoded_tier": dialogue["tier"],
        "decoded_nodes": len(dialogue["nodes"]),
        "person_script_path": person_path,
        "person_script_sha256": hashlib.sha256(person_bytes).hexdigest(),
        "person_script_bytes": len(person_bytes),
        "person_script_contains_dialogue_key": target_key.lower() in person_text.lower(),
        "person_script_contains_RS_StartDialog": "rs_startdialog" in person_text.lower(),
    },
    "level_script_target_matches": target_matches,
    "configured_save_slots": slot_summaries,
    "all_inputs_sha256_unchanged": unchanged,
    "input_hashes_before": before,
    "input_hashes_after": after,
    "interpretation": {
        "measured": "No configured level .scr payload names P551 or debted_woman; none of the ten configured save BT_INFO area keys is L10_1.",
        "not_established": "This does not exclude a native actor-interaction path, a different runtime entity name, or an unsaved/other checkpoint. It does not prove that this .cs graph is reached in gameplay.",
        "entry_state": "The compiled graph starts at parser node index 0 in the port, but the native invocation's entry node and LastPhrase/LastAnswer values remain UNKNOWN.",
        "next": "Obtain an actual L10_1 native dialogue invocation through the proven disposable startup/input path, or trace the generic actor-interaction dispatcher that supplies it. Do not substitute LastPhrase=0 or stem association as native evidence.",
    },
}
RESULT_PATH.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                       encoding="utf-8")
print(json.dumps({
    "iteration": 867,
    "level_scripts": len(script_entries),
    "positive_control": result["scope"]["positive_control"],
    "target_matches": len(target_matches),
    "slot_areas": [row["area_key"] for row in slot_summaries],
    "l10_1_slot_count": sum(row["area_key"].lower() == "l10_1"
                             for row in slot_summaries),
    "input_hashes_unchanged": unchanged,
    "result": project_relative(RESULT_PATH),
}, ensure_ascii=False))
