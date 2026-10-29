from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
import sys
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
BASE = PROJECT / "runs" / "iteration1380-c083-joined-case" / "observe.py"
RUN = PROJECT / "runs" / "iteration1380-c083-target-admission"
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if not BASE.is_file():
    raise FileNotFoundError(BASE)
if RUN.exists():
    raise FileExistsError(f"refusing to overwrite target-admission run: {RUN}")
RUN = assert_writable_target(RUN).resolve()
if not RUN.is_relative_to(PROJECT) or any(RUN.is_relative_to(p) for p in PROTECTED):
    raise RuntimeError(f"unsafe target run path: {RUN}")
RUN.mkdir(parents=True, exist_ok=False)

text = BASE.read_text(encoding="utf-8")
patches = []

def sub(old: str, new: str, count: int = 1) -> None:
    global text
    actual = text.count(old)
    if actual != count:
        raise RuntimeError(f"patch anchor count {actual}, expected {count}: {old!r}")
    text = text.replace(old, new)
    patches.append({"old": old, "new": new, "count": count})

sub('''if RUN.resolve() != (PROJECT / "runs" / "iteration1380-c083-joined-case").resolve():''',
    '''if RUN.resolve() != (PROJECT / "runs" / "iteration1380-c083-target-admission").resolve():''')
sub('''raise FileExistsError("refusing to overwrite Iteration1380 evidence")''',
    '''raise FileExistsError("refusing to overwrite Iteration1380 target-admission evidence")''')
sub('''MENU_ARGV = [str(Path(menu.__file__).resolve()), "--steps",
             "DRAG@770:235,DRAG@210:232,DRAG@618:693",
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--menu-colors", "1800"]''',
    '''MENU_ARGV = [str(Path(menu.__file__).resolve()), "--steps",
             "DRAG@770:235,DRAG@210:232,DRAG@618:693,HOVER@706:407",
             "--wait-seconds", "150", "--settle-seconds", "2.5",
             "--hover-seconds", "0.8", "--menu-colors", "1800"]''')
sub('''"named_contract": "screenshot-gated slot1 RL_5: selected source actor+0x109c and one DAT_14088df8 indexed row/occupancy observation, with raw calculator/action fields; no target hover or gameplay action",''',
    '''"named_contract": "screenshot-gated slot1 RL_5: selected source+row+0x68, one fresh screenshot-grounded pointer hover and native hit/cursor/action observation; no button or gameplay action",''')
sub('''"purpose": "load the existing slot1 RL_5 save; bind the current host-selected party member and its Server actor, capture the actor+0x109c lookup key and only its indexed DAT_14088df8 row or occupancy state, plus current calculator/action fields; no target hover, attack, gameplay action, save, memory write, or debugger",''',
    '''"purpose": "load the existing slot1 RL_5 save; bind selected source+DAT_14088df8 row and raw row+0x68 string input; make one screenshot-grounded pointer-only hover over the rightmost visible actor candidate and capture native hit/selector/action fields; no button, attack, gameplay action, save, memory write, or debugger",''')
sub('''"capture_timing": "one same-session baseline after the gameplay visual gate and an additional 5-second settle",''',
    '''"capture_timing": "same-session baseline after the gameplay visual gate and 5-second settle, then one 0.8-second pointer-only hover and immediate read-only snapshot",''')
sub('''"input_scope": "three screenshot-content-gated menu drags to the existing slot1 save; no gameplay target hover, button event, keyboard input, action, or save",''',
    '''"input_scope": "three screenshot-content-gated menu drags to the existing slot1 save; one client-relative pointer hover at (706,407) on a fresh gameplay-gated screenshot; no button event, keyboard input, action, or save",''')
sub('''"interpretation_limit": "Host-selected party, Client/Server identity, calculator row lookup and action/resource fields are raw observations. No current legal target, hostility, attackability, damage result, or safe bound is inferred; no gameplay target input."}''',
    '''"interpretation_limit": "Hover hit/selector values, source identity, row+0x68 bytes and action fields are raw observations. A point hit does not establish hostility, legal attack admission, damage, or safe bound; no button or gameplay action is sent."}''')
sub('''                                row_header = read_exact(handle, row_pointer, 12)
                                row_vtable, row_type = struct.unpack_from("<II", row_header, 0)[0], struct.unpack_from("<I", row_header, 8)[0]
                                calculator_row_lookup.update({''',
    '''                                row_header = read_exact(handle, row_pointer, 12)
                                row_vtable, row_type = struct.unpack_from("<II", row_header, 0)[0], struct.unpack_from("<I", row_header, 8)[0]
                                row_string_pointer = u32(handle, row_pointer + 0x68)
                                row_string_source = row_string_pointer or (SERVER_BASE + 0x9224C)
                                row_string_bytes = bytearray()
                                row_string_terminated = False
                                row_string_read_error = None
                                try:
                                    for string_offset in range(0x104):
                                        string_byte = read_exact(handle, row_string_source + string_offset, 1)[0]
                                        if string_byte == 0:
                                            row_string_terminated = True
                                            break
                                        row_string_bytes.append(string_byte)
                                except (OSError, ValueError, RuntimeError) as exc:
                                    row_string_read_error = f"{type(exc).__name__}: {exc}"
                                calculator_row_lookup.update({''')
sub('''                                    "selected_row_header_12_bytes": row_header.hex(),
                                    "selected_row_vtable_raw": hex(row_vtable),''',
    '''                                    "selected_row_header_12_bytes": row_header.hex(),
                                    "selected_row_string_pointer_plus_0x68_raw": hex(row_string_pointer),
                                    "selected_row_string_source_raw": hex(row_string_source),
                                    "selected_row_string_source_kind": "row+0x68" if row_string_pointer else "DAT_1409224c",
                                    "selected_row_string_raw_until_nul_hex": bytes(row_string_bytes).hex(),
                                    "selected_row_string_decoded_cp1251_for_inspection": bytes(row_string_bytes).decode("cp1251", errors="replace"),
                                    "selected_row_string_nul_within_0x104": row_string_terminated,
                                    "selected_row_string_read_error": row_string_read_error,
                                    "normalizer_config_DAT_14088f14_raw": hex(u32(handle, 0x14088F14)),
                                    "selected_row_vtable_raw": hex(row_vtable),''')
sub('''HOVERS = iter([])''',
    '''HOVERS = iter([((706,407), "rightmost armored sprite candidate from 1024x768 screenshot; identity unknown")])''')
sub('''    snap["visible_target_hypothesis"] = label
    OBSERVATION["snapshots"][-1]["visible_target_hypothesis"] = label
    OBSERVATION["target_action_attempted"] = False''',
    '''    snap["visible_target_hypothesis"] = label
    snap["hover_input"] = action
    OBSERVATION["snapshots"][-1]["visible_target_hypothesis"] = label
    OBSERVATION["snapshots"][-1]["hover_input"] = action
    OBSERVATION["target_hover_performed"] = True
    OBSERVATION["target_action_attempted"] = False''')
sub('''"stdout_log": "runs/iteration1380-c083-joined-case/harness-stdout.log"''',
    '''"stdout_log": "runs/iteration1380-c083-target-admission/harness-stdout.log"''')

output = assert_writable_target(RUN / "observe.py")
output.write_text(text, encoding="utf-8")
ast.parse(text, filename=str(output))
manifest = {
    "iteration": 1380,
    "base_script": str(BASE.relative_to(PROJECT)),
    "base_sha256": hashlib.sha256(BASE.read_bytes()).hexdigest(),
    "built_script": str(output.relative_to(PROJECT)),
    "built_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    "patches": patches,
    "compile_check": "ast.parse passed",
    "input_scope": "three screenshot-gated menu drags and exactly one screenshot-grounded pointer hover; no mouse button or gameplay action",
}
assert_writable_target(RUN / "build-manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"built": str(output), "sha256": manifest["built_sha256"],
                  "patch_count": len(patches), "compile_check": manifest["compile_check"],
                  "target": str(RUN)}, indent=2))
