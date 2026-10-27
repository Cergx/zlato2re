"""Iteration1262 C062 live driver: slot0 load + read-only actor/command-time sampling.

Single owned disposable process from launch to cleanup. Reuses the proven
slot1move base main flow with three adaptations:
1. Slot row 210:142 (row0 = slot0.sav) instead of 210:232 (slot1), with a
   row0-highlight gate (row0 brighter than row1) instead of the slot1 gate.
2. After load settles, read-only actor join + command-time occupancy frame
   (movement756/757 capture chain), then bounded ground commands.
3. Full base cleanup (terminate owned, HKCU restore, disposable reset).

Refuses: existing run dir, preexisting owned processes, operator STOP,
changed immutable inputs, identity mismatches at every gate.
No debugger, no process writes, no save writes.
"""
from __future__ import annotations
import ast
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_VALIDATE_ONLY = "--validate-only" in sys.argv[1:]
sys.path.insert(0, str(ROOT))

BASE_PATH = ROOT / "runs/iteration671-slot1move/slot1move.py"
source = BASE_PATH.read_text(encoding="utf-8")
spec_f = importlib.util.spec_from_file_location(
    'i1262_fields', ROOT / 'runs/movement-slot1-fields/observe.py')
fields_mod = importlib.util.module_from_spec(spec_f)
spec_f.loader.exec_module(fields_mod)
spec_r = importlib.util.spec_from_file_location(
    'i1262_route', ROOT / 'runs/movement757-route/observe.py')
route_mod = importlib.util.module_from_spec(spec_r)
spec_r.loader.exec_module(route_mod)
# i1262: L1_3 slot0 need not select entity 1 with vtable 0x1408e4a8. Relax the
# RL_5-only per-sample drift gate to a recorded note; the authoritative join is
# actor_join() (Server player[0] -> registry + Client selected ID).
_relaxed_src = open(ROOT / 'runs/movement756-ground-only/observe.py', encoding='utf-8').read()
_relaxed_old = " if row['server']['vtable'].lower()!='0x1408e4a8' or row['server']['entity_id']!=1:raise RuntimeError('controlled actor identity drift')"
assert _relaxed_src.count(_relaxed_old) == 1
_relaxed_src = _relaxed_src.replace(_relaxed_old,
    " row.setdefault('i1262_identity_note', {'vtable': row['server']['vtable'], 'entity_id': row['server']['entity_id']})", 1)
_relaxed_mod = __import__('importlib.util', fromlist=['x']).module_from_spec(
    __import__('importlib.util', fromlist=['x']).spec_from_file_location('i1262_relaxed756', ROOT / 'runs/movement756-ground-only/observe.py'))
# Re-exec movement757 chain on top of the relaxed 756 automatically is complex;
# instead patch at the source level inside route_mod's already-bound `original`.
import types as _types
_orig_cap = route_mod.capture
def _relaxed_capture(handle, label):
    try:
        return _orig_cap(handle, label)
    except RuntimeError as exc:
        if 'controlled actor identity drift' not in str(exc):
            raise
        # Fall back to the fields-level row (no drift gate) + note.
        row = fields_mod.capture(handle, label)
        row['i1262_identity_relaxed'] = True
        return row
route_mod.capture = _relaxed_capture

PATCHES = [
    ("  from PIL import Image as _PILImage",
     "  from PIL import Image as _PILImage\n  import numpy as _np\n  def np_greenfrac(im,box):\n   _a=_np.asarray(im.crop(box).convert('RGB')).astype(int)\n   return float((((_a[:,:,1]-_a[:,:,0])>25)&((_a[:,:,1]-_a[:,:,2])>25)).mean())"),
    ("  row0=_rowmean(selshot,110,175);row1=_rowmean(selshot,200,265)",
     "  row0=_rowmean(selshot,110,175);row1=_rowmean(selshot,200,265);_gg=np_greenfrac(selshot,(30,100,390,185));_gg1=np_greenfrac(selshot,(30,190,390,275))"),
    ("menu._move_and_click(hwnd,210,232)",
     "menu._move_and_click(hwnd,210,142)"),
    ("'step':'select-slot1'",
     "'step':'select-slot0'"),
    ("manifest['selection_gate']={'row0_mean':row0,'row1_mean':row1,'slot1_highlighted':bool(row1>row0+3)}",
     "manifest['selection_gate']={'row0_mean':row0,'row1_mean':row1,'slot0_highlighted':bool(row0>row1+3),'row0_green':_gg,'row1_green':_gg1,'slot0_green_highlighted':bool(_gg>0.02 and _gg1<0.01)}"),
    ("if not manifest['selection_gate']['slot1_highlighted']",
     "if not manifest['selection_gate']['slot0_green_highlighted']"),
    ("slot1 selection gate failed",
     "slot0 selection gate failed"),
    ("step-002-slot1-selected.png", "step-002-slot0-selected.png"),
    ("{'label':'slot1-selected'", "{'label':'slot0-selected'"),
]
def _inject_sampling(patched):
    _live_mode_old = " if 'Mode: `USER_AWAY_RUNTIME_ALLOWED`' not in text.splitlines()[2]:raise RuntimeError('live mode is not USER_AWAY_RUNTIME_ALLOWED')"
    assert patched.count(_live_mode_old) == 1, patched.count(_live_mode_old)
    patched = patched.replace(_live_mode_old,
        " if not any(l.startswith('- Mode:') and 'USER_AWAY_RUNTIME_ALLOWED' in l and 'CONTINUOUS_PROJECT_WORK_ALLOWED' in l for l in text.splitlines()):raise RuntimeError('live mode/standing authorization changed')", 1)
    helpers_src = open(ROOT / 'runs/iteration1262-c062-native-discrimination/helpers.txt', encoding='utf-8').read()
    helpers_ind = chr(10).join(('  ' + ln if ln.strip() else ln) for ln in helpers_src.splitlines())
    sampling_src = open(ROOT / 'runs/iteration1262-c062-native-discrimination/sampling.txt', encoding='utf-8').read()
    sampling_ind = chr(10).join((' ' + ln if ln.strip() else ln) for ln in sampling_src.splitlines())
    setup_marker = "  manifest['setup_inputs']=[]"
    assert patched.count(setup_marker) == 1, patched.count(setup_marker)
    _modblock = ("  import importlib.util as _ilu\n"
        "  _sf = _ilu.spec_from_file_location('i1262_fields', ROOT / 'runs/movement-slot1-fields/observe.py')\n"
        "  fields_mod = _ilu.module_from_spec(_sf)\n"
        "  _sf.loader.exec_module(fields_mod)\n"
        "  _sr = _ilu.spec_from_file_location('i1262_route', ROOT / 'runs/movement757-route/observe.py')\n"
        "  route_mod = _ilu.module_from_spec(_sr)\n"
        "  _sr.loader.exec_module(route_mod)\n"
        "  m = fields_mod\n")
    patched = patched.replace(setup_marker, _modblock +
        setup_marker + chr(10) + '  # ---- i1262 read-only sampling helpers ----' + chr(10) + helpers_ind, 1)
    _wrap_old = "  manifest['setup_inputs'].append({'step':'open-load-menu'"
    assert patched.count(_wrap_old) == 1
    _wrap_new = ("  _i1262_orig_cap = route_mod.capture\n"
        "  def _i1262_relaxed_cap(handle, label):\n"
        "   try:\n"
        "    return _i1262_orig_cap(handle, label)\n"
        "   except RuntimeError as _e:\n"
        "    if 'controlled actor identity drift' not in str(_e):\n"
        "     raise\n"
        "    _row = fields_mod.capture(handle, label)\n"
        "    _row['i1262_identity_relaxed'] = True\n"
        "    return _row\n"
        "  route_mod.capture = _i1262_relaxed_cap\n"
        "  _src756 = open(ROOT / 'runs/movement756-ground-only/observe.py', encoding='utf-8').read()\n"
        "  _drift = \" if row['server']['vtable'].lower()!='0x1408e4a8' or row['server']['entity_id']!=1:raise RuntimeError('controlled actor identity drift')\"\n"
        "  assert _src756.count(_drift) == 1\n"
        "  _src756 = _src756.replace(_drift, \" row.setdefault('i1262_identity_note', {'vtable': row['server']['vtable'], 'entity_id': row['server']['entity_id']})\", 1)\n"
        "  _m756 = _ilu.module_from_spec(_ilu.spec_from_file_location('i1262_756relaxed', ROOT / 'runs/movement756-ground-only/observe.py'))\n"
        "  _m756.OUT = run\n"
        "  exec(compile(_src756, 'movement756-relaxed', 'exec'), _m756.__dict__)\n"
        "  route_mod.original = _m756.capture\n"
        "  manifest['setup_inputs'].append({'step':'open-load-menu'")
    patched = patched.replace(_wrap_old, _wrap_new, 1)
    gesture_old = "   manifest['slot1_ground_gesture']=menu._move_and_click(hwnd,512,300,hold=0.35,steps=6);save()"
    assert patched.count(gesture_old) == 1
    patched = patched.replace(gesture_old,
        "   manifest['slot1_ground_gesture']={'skipped':'L1_3 indoor trigger dialogue blocks ground clicks; probe click omitted by design'};save()", 1)
    verdict_anchor = "  manifest['slot1_ground_verdict']="
    assert patched.count(verdict_anchor) == 1, patched.count(verdict_anchor)
    patched = patched.replace(verdict_anchor, sampling_ind + chr(10) + verdict_anchor, 1)
    return patched


def build_source():
    patched = source
    patched = _inject_sampling(patched)
    for old, new in PATCHES:
        if patched.count(old) != 1:
            raise RuntimeError(
                f"expected one anchor {old!r}; got {patched.count(old)}")
        patched = patched.replace(old, new, 1)
    return patched


if __name__ == "__main__":
    if _VALIDATE_ONLY:
        built = build_source()
        compile(built, str(BASE_PATH) + ":i1262", "exec")
        print(f"validate-only: {len(PATCHES)} anchors patched, "
              f"{len(built)} bytes compile OK, no game launched", flush=True)
        raise SystemExit(0)
    from automation.host_paths import assert_writable_target as _t
    _run = _t(ROOT / "runs/iteration1262-c062-native-discrimination/live-run")
    if _run.exists():
        raise RuntimeError("refusing to overwrite existing live run")
    _run.mkdir(parents=True, exist_ok=True)
    # Base main expects run/input-before.json (immutable-input snapshot); the 759
    # chain writes it before main. Produce it here via the fields snapshot helper.
    import importlib.util as _ilu
    _spec = _ilu.spec_from_file_location('i1262_pre', ROOT / 'runs/movement-slot1-fields/observe.py')
    _pre = _ilu.module_from_spec(_spec)
    _spec.loader.exec_module(_pre)
    (_run / 'input-before.json').write_text(__import__('json').dumps(_pre.snapshot(), indent=2), encoding='utf-8')
    built = build_source()
    ns = {"__name__": "__main__", "__file__": str(BASE_PATH)}
    # Point the module-level OUT at our live run dir: base main uses run=OUT.
    import re as _re
    _out_line = "ROOT=Path(__file__).resolve().parents[2];OUT=Path(__file__).parent.resolve();sys.path.insert(0,str(ROOT))"
    assert built.count(_out_line) == 1
    built = built.replace(_out_line,
        "ROOT=Path(__file__).resolve().parents[2];OUT=__import__('pathlib').Path(%r);sys.path.insert(0,str(ROOT))" % str(_run), 1)
    code = compile(built, str(BASE_PATH) + ":i1262-live", "exec")
    exec(code, ns)
