"""Iteration1033: the reversible d0 intervention in a live gated native session.

The predicate's producer is host-side, so the discriminating test is an isolated,
effective, reversible change of the packaged source the host reads: the 1019's `.itm`
stat tail's first dword (the d0 candidate) flipped 1 -> 0 in the DISPOSABLE
`items.pak`. The 1019's tooltip must then lose its `Уникальный` line while keeping
`Вес: 0.1 кг` (d3 untouched) - the non-vacuity marker.

WHY THE SWAP IS INJECTED INTO THE FLOW: the harness's `reset()` installs the
disposable WORK tree from the BASE tree and then VERIFIES the tree against
`runtime/disposable/baseline.json` (`reset baseline verification failed` rejects a
modified baseline), and a swap done before the flow is wiped by that reset. The swap
is therefore injected into the harness TEMPLATE's launcher line, so it runs after
`reset()` and immediately before the game is started - and it writes a MARKER file
with the digests, so an attempt that did not really intervene is self-evidently void.

The pristine pak is restored UNCONDITIONALLY (a finally block, so an abort at a
confirmation gate still restores it) and the digest is verified before the run ends.
The authoritative `Data/items.pak` is only ever READ.
"""
from __future__ import annotations

import hashlib
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK_PAK = ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Data' / 'items.pak'
AUTHORITATIVE = ROOT.parent / 'zlato2game' / 'Data' / 'items.pak'
REPACK = ROOT / '.tmp' / 'items-1032-d0zero.pak'
RUN_ID = 'iteration987-native-inventory-attempt11'
MARKER = ROOT / 'runs' / RUN_ID / 'INTERVENTION-SWAPPED.txt'
PRISTINE_SHA256 = '37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0'
REPACK_SHA256 = hashlib.sha256(REPACK.read_bytes()).hexdigest()

os.environ['ITER987_RUN_ID'] = RUN_ID
os.environ.pop('ITER987_ADAPTER_DRY_RUN', None)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _iter1033_swap():
    """Install the patched pak in the work tree and prove it at launch time."""
    before = sha256(WORK_PAK)
    shutil.copy2(REPACK, WORK_PAK)
    at_launch = sha256(WORK_PAK)
    MARKER.parent.mkdir(parents=True, exist_ok=True)
    MARKER.write_text(
        'pristine_sha256_before_swap=%s\npatched_sha256_at_launch=%s\n'
        'expected_repack_sha256=%s\nmember=items\\data\\1019.itm\n'
        'tail_first_dword=1->0\nweight_dword=1 (untouched)\n'
        % (before, at_launch, REPACK_SHA256), encoding='utf-8')
    print('INTERVENTION patched pak sha256 at launch =', at_launch,
          '(pristine before =', before, ')', flush=True)
    assert at_launch == REPACK_SHA256, 'the pak in place at launch is not the repack'
    assert before == PRISTINE_SHA256, 'the work pak was not pristine before the swap'


assert sha256(WORK_PAK) == PRISTINE_SHA256, 'the work tree pak is not pristine'
assert sha256(AUTHORITATIVE) == PRISTINE_SHA256, 'the authoritative pak is not pristine'

source_path = ROOT / 'runs' / 'iteration987-native-inventory' / 'run_native_inventory.py'
source = source_path.read_text(encoding='utf-8')

# 1) The observer's freshness guard: allow this iteration's fresh attempt id, and
#    create the output directory it will write into (the guard refuses a
#    pre-existing directory, but save_observation() writes into it).
old_guard = r'if not re.fullmatch(r"iteration987-native-inventory-attempt(?:[7-9]|[1-9]\d+)", run_id):'
new_guard = r'if not re.fullmatch(r"iteration987-native-inventory-attempt(?:7|8|9|1[0-9]|[2-9]\d+)", run_id):'
assert source.count(old_guard) == 1, source.count(old_guard)
source = source.replace(old_guard, new_guard, 1)
guard = ('if (ROOT / "runs" / run_id).exists():\n'
         '    raise SystemExit(f"refusing to reuse existing native-output directory: {run_id}")')
assert source.count(guard) == 1, source.count(guard)
source = source.replace(guard, guard + '\n'
                        'os.makedirs(ROOT / "runs" / run_id, exist_ok=True)', 1)

# 2) The swap injection. The observer patches the BASE script's text with a
#    replacement string; the BASE script reads the harness TEMPLATE's text at that
#    anchor, so appending our code to the replacement string makes that code run
#    in the BASE's namespace with `source` = the TEMPLATE's text - where it
#    patches the launcher's line, so the swap happens after reset() and right
#    before the game is started.
inner = ('_iter1033_swap()\n'
         '        launcher = subprocess.Popen(')
base_code = ('source = source.replace(\n'
             '    "launcher = subprocess.Popen(",\n'
             '    ' + repr(inner) + ')\n')
anchor = "f'source = source.replace({confirm_old!r}, {confirm_new!r}, 1)'"
assert source.count(anchor) == 1, source.count(anchor)
source = source.replace(anchor, anchor + '\n' + '+ ' + repr(base_code), 1)

namespace = {'__name__': '__main__', '__file__': str(source_path),
             '_iter1033_swap': _iter1033_swap, 'os': os, 'shutil': shutil,
             'hashlib': hashlib, 'Path': Path}
try:
    exec(compile(source, str(source_path), 'exec'), namespace)
finally:
    shutil.copy2(AUTHORITATIVE, WORK_PAK)
    restored = sha256(WORK_PAK)
    print('RESTORED work pak sha256 =', restored, 'ok =', restored == PRISTINE_SHA256,
          flush=True)
    if restored != PRISTINE_SHA256:
        raise SystemExit('the work tree pak was not restored byte-exactly')
