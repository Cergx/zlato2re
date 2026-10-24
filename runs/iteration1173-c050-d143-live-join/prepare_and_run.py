from __future__ import annotations
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path
from automation.goldenctl import process_rows

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
RUN = assert_writable_target(PROJECT / "runs" / "iteration1173-c050-d143-live-join" / "attempt-03").resolve()
WORK = resolve_host_path("runtime_work", must_exist=True).resolve()
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if RUN != (PROJECT / "runs" / "iteration1173-c050-d143-live-join" / "attempt-03").resolve():
    raise RuntimeError(f"unexpected run target: {RUN}")
if not RUN.is_relative_to(PROJECT) or any(RUN.is_relative_to(p) for p in PROTECTED):
    raise RuntimeError("run target is outside project_root or overlaps protected input")
if WORK != (PROJECT / "runtime" / "disposable" / "work").resolve():
    raise RuntimeError(f"unexpected writable runtime: {WORK}")
state = (PROJECT / "AUTONOMOUS_RE_STATE.md").read_text(encoding="utf-8")
stop = PROJECT / "runs" / "opencode-control" / "STOP"
if "USER_AWAY_RUNTIME_ALLOWED" not in state or stop.exists():
    raise RuntimeError("runtime authorization gate failed; no run launched")
GAME = WORK / "game" / "GoldenLand.exe"
DXWND = WORK / "dxwnd" / "dxwnd.exe"
for path in (GAME, DXWND, WORK / "game" / "Client.dll", WORK / "game" / "Server.dll"):
    if not path.is_file() or not path.resolve().is_relative_to(WORK):
        raise RuntimeError(f"missing or unsafe disposable runtime input: {path}")
conflicts = [r for r in process_rows() if r.get("name", "").casefold() in ("goldenland.exe", "dxwnd.exe")]
if conflicts:
    raise RuntimeError(f"refusing launch while GoldenLand/DXWnd rows exist: {conflicts}")
if any((RUN / name).exists() for name in ("prepared-observer.py", "execution-manifest.json", "route-observation.json", "outer.stdout.log")):
    raise FileExistsError("refusing to overwrite Iteration1173 capture artifacts")
RUN.mkdir(parents=True, exist_ok=True)

TEMPLATE = PROJECT / "runs" / "iteration1049-zemfira-initial-page" / "prepared-observer.py"
source = TEMPLATE.read_text(encoding="utf-8")
source = source.replace("iteration1049-zemfira-initial-page", "iteration1173-c050-d143-live-join/attempt-03")
root_marker = "ROOT = Path(__file__).resolve().parents[2]"
if source.count(root_marker) != 1:
    raise RuntimeError("expected template root anchor missing")
source = source.replace(root_marker, "ROOT = Path(__file__).resolve().parents[3]")
source = source.replace("refusing to overwrite Iteration897 evidence",
                        "refusing to overwrite Iteration1173 evidence")
replaced_markers = 0
for old, new in (('"iteration": 1049', '"iteration": 1173'),
                 ('"iteration":1049', '"iteration":1173')):
    replaced_markers += source.count(old)
    source = source.replace(old, new)
if not replaced_markers:
    raise RuntimeError("expected iteration marker missing")
source = source.replace("DRAG@770:235,DRAG@210:232,DRAG@618:693,HOVER@0:0",
                        "DRAG@770:235,DRAG@210:322,DRAG@618:693,HOVER@0:0")
source = source.replace("((770,235), \"menu\", None), ((210,232), \"load\", \"slot1\"),\n              ((618,693), \"slot1\", \"gameplay\"))",
                        "((770,235), \"menu\", None), ((210,322), \"load\", \"slot2\"),\n              ((618,693), \"slot2\", \"gameplay\"))")
source = source.replace("load the existing slot1 RL_5 save", "load the existing slot2 candidate save")
source = source.replace("fresh unique Client ID2/Server key3", "fresh unique Client ID2/Server key2")
source = source.replace("ID2/Server key3", "ID2/Server key2")

old_score = '''def state_score(image, expected):
    if image.size != (1024, 768):
        return [999.0]
    ref, boxes = REFERENCES[expected]
'''
new_score = '''def slot2_row_metrics(image):
    if image.size != (1024, 768):
        return {"dark_text_fraction": 0.0, "row2_minus_row1_mean": -999.0}
    row1 = image.crop((55, 200, 375, 265)).convert("L")
    row2 = image.crop((55, 290, 375, 355)).convert("L")
    dark = sum(row2.histogram()[:80]) / (row2.width * row2.height)
    delta = ImageStat.Stat(row2).mean[0] - ImageStat.Stat(row1).mean[0]
    return {"dark_text_fraction": dark, "row2_minus_row1_mean": delta}


def state_score(image, expected):
    if image.size != (1024, 768):
        return [999.0]
    if expected == "slot2":
        metrics = slot2_row_metrics(image)
        return [0.0] if metrics["dark_text_fraction"] >= 0.03 and metrics["row2_minus_row1_mean"] > 3 else [999.0]
    ref, boxes = REFERENCES[expected]
'''
if source.count(old_score) != 1:
    raise RuntimeError("could not uniquely patch screenshot score for slot2")
source = source.replace(old_score, new_score)
source = source.replace('threshold = 1.2 if expected in ("load", "slot1") else 18',
                        'threshold = 1.2 if expected in ("load", "slot1", "slot2") else 18')
old_gate_record = '''            OBSERVATION["screenshot_gates"].append({"expected": expected, "score_rgb_mean_by_roi": scores,
                "threshold": threshold, "path": str(path.relative_to(PROJECT)),
                "reference": str(REFERENCES[expected][0].relative_to(PROJECT)),
                "foreground_verified": True})'''
new_gate_record = '''            gate_record = {"expected": expected, "score_rgb_mean_by_roi": scores,
                "threshold": threshold, "path": str(path.relative_to(PROJECT)),
                "reference": ("dynamic slot-row gate: row2 text-presence >= 0.03 and row2 mean > row1 mean + 3"
                              if expected == "slot2" else str(REFERENCES[expected][0].relative_to(PROJECT))),
                "foreground_verified": True}
            if expected == "slot2":
                gate_record.update(slot2_row_metrics(image))
            OBSERVATION["screenshot_gates"].append(gate_record)'''
if source.count(old_gate_record) != 1:
    raise RuntimeError("could not uniquely patch screenshot gate record")
source = source.replace(old_gate_record, new_gate_record)

hero_helper = '''def hero_owner_snapshot(handle, client_by_id):
    world = u32(handle, SERVER_WORLD_GLOBAL)
    if not world:
        return {"status": "UNRESOLVED", "reason": "server world is null"}
    hero_rows = []
    actor_entries = slots(handle, world, 0x2564, 0x256C, 0x2568, "server actor table")
    for entry in actor_entries:
        ptr = entry["pointer"]
        if not ptr:
            continue
        header = struct.unpack("<6I", read_exact(handle, ptr, 0x18))
        if header[0] != SERVER_TYPE2_VTABLE or header[5] & 0x3E != 2:
            continue
        try:
            raw_name = read_exact(handle, ptr + 0x4C, 0x110)
            name = raw_name.split(b"\\0", 1)[0].decode("cp1251", errors="replace")
        except OSError:
            continue
        if name == "Hero":
            hero_rows.append({"slot": entry["slot"], "pointer": ptr,
                              "header": header, "name": name})
    if len(hero_rows) != 1:
        return {"status": "UNRESOLVED", "reason": "unique Server type2 Hero actor not established",
                "candidate_count": len(hero_rows)}
    hero = hero_rows[0]
    actor_key = hero["header"][1]
    owner_key = hero["header"][4]
    if not owner_key:
        return {"status": "UNRESOLVED", "reason": "Hero actor owner key is zero",
                "actor_key": actor_key}
    client_matches = [obj for obj in client_by_id.values()
                      if obj.get("entity_id") == actor_key and obj.get("name_region_cp1251") == "Hero"]
    manager = u32(handle, 0x14088DF8)
    if not manager:
        return {"status": "UNRESOLVED", "reason": "item manager is null",
                "actor_key": actor_key, "owner_key": owner_key}
    map_count = u32(handle, manager + 0x0C)
    map_ptr = u32(handle, manager + 0x10)
    if map_count > 65536 or (map_count and not map_ptr):
        return {"status": "UNRESOLVED", "reason": "invalid current-owner map",
                "actor_key": actor_key, "owner_key": owner_key, "map_count": map_count}
    pairs = list(struct.iter_unpack("<II", read_exact(handle, map_ptr, map_count * 8))) if map_count else []
    owners = [ptr for key, ptr in pairs if key == owner_key]
    if len(owners) != 1 or not owners[0]:
        return {"status": "UNRESOLVED", "reason": "Hero owner key does not map uniquely",
                "actor_key": actor_key, "owner_key": owner_key, "owner_matches": len(owners)}
    owner = owners[0]
    owner_entries = slots(handle, owner, 0x0C, 0x10, 0x14, "Hero owner item slots")
    item_entries = slots(handle, manager, 0x18, 0x1C, 0x20, "item manager slots")
    item_ptrs = {entry["slot"]: entry["pointer"] for entry in item_entries}
    reference812 = []
    for entry in owner_entries:
        ptr = item_ptrs.get(entry["pointer"])
        if not ptr:
            continue
        raw = read_exact(handle, ptr, 0xC0)
        reference = struct.unpack_from("<I", raw, 0xA8)[0]
        amount = struct.unpack_from("<i", raw, 0xB0)[0]
        if reference == 812:
            reference812.append({"owner_slot": entry["slot"], "item_key": entry["pointer"],
                                 "item_pointer": hex(ptr), "reference_0xa8": reference,
                                 "signed_amount_0xb0": amount})
    total = sum(row["signed_amount_0xb0"] for row in reference812) & 0xFFFFFFFF
    if total & 0x80000000:
        total -= 0x100000000
    return {"status": "CAPTURED", "actor_key": actor_key, "actor_pointer": hex(hero["pointer"]),
            "actor_name": hero["name"], "owner_key_actor_plus_0x10": owner_key,
            "owner_pointer": hex(owner), "client_hero_identity_matches": len(client_matches) == 1,
            "client_hero_match_count": len(client_matches),
            "reference812_items": reference812, "reference812_signed_count": total,
            "reference_source": "live item record +0xa8 reference and signed +0xb0 amount; full occupied Hero owner list"}


'''
marker = "def memory_snapshot(point, screenshot_path):\n"
if source.count(marker) != 1:
    raise RuntimeError("could not uniquely locate memory snapshot insertion point")
source = source.replace(marker, hero_helper + marker)
source = source.replace('''        hit_pointer = u32(handle, owner + 0x418)
''', '''        try:
            hero_owner = hero_owner_snapshot(handle, client_by_id)
        except Exception as exc:
            hero_owner = {"status": "UNRESOLVED", "error": f"{type(exc).__name__}: {exc}"}
        hit_pointer = u32(handle, owner + 0x418)
''')
source = source.replace('''            "owner_action_dwords_raw_plus_0x424": list(struct.unpack("<4I",read_exact(handle,owner+0x424,16))),
            "screenshot": str(screenshot_path.relative_to(PROJECT)),''', '''            "owner_action_dwords_raw_plus_0x424": list(struct.unpack("<4I",read_exact(handle,owner+0x424,16))),
            "hero_owner_reference812": hero_owner,
            "screenshot": str(screenshot_path.relative_to(PROJECT)),''')

old_target = '''    if len(target_clients) != 1:
        raise RuntimeError(f"baseline Client ID2 is not unique: {len(target_clients)}")
    target_ptr = int(target_clients[0]["pointer"], 16)'''
new_target = '''    if len(target_clients) != 1:
        raise RuntimeError(f"baseline Client ID2 is not unique: {len(target_clients)}")
    if target_clients[0].get("name_region_cp1251") != "Земфира":
        scan = {"target_gate": "CLIENT_ID2_NOT_ZEMFIRA_NO_CLICK", "target_click_sent": False,
                "observed_name": target_clients[0].get("name_region_cp1251")}
        OBSERVATION["screenshot_derived_hover_scan"] = scan
        OBSERVATION["status"] = "CLIENT_ID2_NOT_ZEMFIRA_NO_CLICK"
        save_observation()
        return {"key": "CLIENT_ID2_NOT_ZEMFIRA_NO_CLICK", "target_click_sent": False}
    target_ptr = int(target_clients[0]["pointer"], 16)'''
if source.count(old_target) != 1:
    raise RuntimeError("could not uniquely add same-session Zemfira identity gate")
source = source.replace(old_target, new_target)
source = source.replace('''        fresh.get("hit_target_client_entity_ids") == [2]
        and len(fresh_hits) == len(fresh_server) == len(joined) == 1''', '''        fresh.get("hit_target_client_entity_ids") == [2]
        and len(fresh_hits) == len(fresh_server) == len(joined) == 1
        and fresh_hits[0].get("name_region_cp1251") == "Земфira"''')
# Correct an intentionally explicit Unicode literal without altering the original template.
source = source.replace('"Земфira"', '"Земфира"')

compile(source, str(RUN / "prepared-observer.py"), "exec")
prepared = assert_writable_target(RUN / "prepared-observer.py")
prepared.write_text(source, encoding="utf-8")

MANIFEST = assert_writable_target(RUN / "runner-manifest.json")
STDOUT = assert_writable_target(RUN / "outer.stdout.log")
STDERR = assert_writable_target(RUN / "outer.stderr.log")
manifest = {"iteration": 1173, "method": "bounded slot2 load; screenshot-gated dynamic row2 selection; same-session Client ID2/Zemfira to unique Server key2 pointer join; read-only Hero owner/reference812 capture; at most one target click after fresh identity gate; no reply or save",
            "template": str(TEMPLATE.relative_to(PROJECT)),
            "template_sha256": hashlib.sha256(TEMPLATE.read_bytes()).hexdigest(),
            "prepared_script": str(prepared.relative_to(PROJECT)),
            "resolved_paths": {"project_root": str(PROJECT), "run_target": str(RUN), "runtime_work": str(WORK),
                               "game": str(GAME), "dxwnd": str(DXWND)},
            "preflight": {"stop_absent": True, "mode_gate_passed": True, "owned_game_processes": []},
            "timeout_seconds": 420, "status": "PREPARED_BEFORE_LAUNCH"}
MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
started = time.monotonic()
try:
    with STDOUT.open("wb") as out, STDERR.open("wb") as err:
        result = subprocess.run([sys.executable, str(prepared)], cwd=PROJECT, shell=False,
                                timeout=420, stdout=out, stderr=err, check=False)
    manifest.update(return_code=result.returncode,
                    elapsed_seconds=round(time.monotonic() - started, 3),
                    status="COMPLETED" if result.returncode == 0 else "FAILED")
except subprocess.TimeoutExpired as exc:
    manifest.update(status="TIMEOUT", elapsed_seconds=round(time.monotonic() - started, 3), error=str(exc))
finally:
    manifest["stdout_bytes"] = STDOUT.stat().st_size if STDOUT.exists() else 0
    manifest["stderr_bytes"] = STDERR.stat().st_size if STDERR.exists() else 0
    manifest["observation_exists"] = (RUN / "route-observation.json").is_file()
    MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(manifest, ensure_ascii=False, indent=2))
if manifest["status"] != "COMPLETED":
    raise SystemExit(1)
