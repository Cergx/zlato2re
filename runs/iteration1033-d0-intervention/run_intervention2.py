"""Iteration1033: the reversible d0 intervention in a live gated native session.

The predicate's producer is host-side, so the discriminating test is an isolated,
effective, reversible change of the packaged source the host reads: the 1019's `.itm`
stat tail's first dword (the d0 candidate) flipped 1 -> 0 in the DISPOSABLE
`items.pak`. The 1019's tooltip must then lose its `Уникальный` line while keeping
`Вес: 0.1 кг` (d3 untouched) - the non-vacuity marker.

MECHANISM: the harness's own `reset()` installs the disposable WORK tree from the
disposable BASE tree, so putting the verified repack into the BASE tree guarantees
that every reset yields the patched pak, with no text patching of the shared harness
or of the run artifacts. The BASE tree's pak is restored byte-exactly from the
authoritative copy in a `finally` block (so an abort at a confirmation gate still
restores it) and its digest is verified before the run ends. The authoritative
`Data/items.pak` is only ever READ.

The proof that the patched pak was in place at launch is the work tree's digest while
the game runs, which the operator samples during the run; the run's own artifacts
carry the observation.
"""
from __future__ import annotations

import hashlib
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE_PAK = ROOT / 'runtime' / 'disposable' / 'base' / 'game' / 'Data' / 'items.pak'
WORK_PAK = ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Data' / 'items.pak'
REPACK = ROOT / '.tmp' / 'items-1032-d0zero.pak'
AUTHORITATIVE = ROOT.parent / 'zlato2game' / 'Data' / 'items.pak'
PRISTINE_SHA256 = '37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0'
REPACK_SHA256 = hashlib.sha256(REPACK.read_bytes()).hexdigest()
RUN_ID = 'iteration987-native-inventory-attempt10'

os.environ['ITER987_RUN_ID'] = RUN_ID
os.environ.pop('ITER987_ADAPTER_DRY_RUN', None)


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


assert sha256(BASE_PAK) == PRISTINE_SHA256, 'the base tree pak is not pristine'
assert sha256(AUTHORITATIVE) == PRISTINE_SHA256, 'the authoritative pak is not pristine'
assert sha256(REPACK) == REPACK_SHA256

shutil.copy2(REPACK, BASE_PAK)
print('BASE tree pak swapped to the repack: sha256 =', sha256(BASE_PAK), flush=True)

source_path = ROOT / 'runs' / 'iteration987-native-inventory' / 'run_native_inventory.py'
source = source_path.read_text(encoding='utf-8')
# The observer's guard refuses an existing output directory, but its
# save_observation() writes into that directory, so create it right after the
# guard has passed.
guard = ('if (ROOT / "runs" / run_id).exists():\n'
         '    raise SystemExit(f"refusing to reuse existing native-output directory: {run_id}")')
assert source.count(guard) == 1, source.count(guard)
source = source.replace(guard, guard + '\n'
                        'os.makedirs(ROOT / "runs" / run_id, exist_ok=True)', 1)
namespace = {'__name__': '__main__', '__file__': str(source_path)}
try:
    exec(compile(source, str(source_path), 'exec'), namespace)
finally:
    shutil.copy2(AUTHORITATIVE, BASE_PAK)
    restored = sha256(BASE_PAK)
    print('BASE tree pak restored: sha256 =', restored, 'ok =', restored == PRISTINE_SHA256,
          flush=True)
    if restored != PRISTINE_SHA256:
        raise SystemExit('the base tree pak was not restored byte-exactly')
