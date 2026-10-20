"""Iteration1033 launcher: run the run-local observer copy with the d0 intervention.

The observer copy (runs/iteration1033-d0-intervention/observer_1033.py) injects the
swap into the harness template's launcher line, so the patched pak is installed in
the disposable WORK tree after the harness reset() and immediately before the game
starts. This launcher only sets the fresh run id and guarantees the work tree's pak
is restored byte-exactly afterwards, even if the run aborts at a confirmation gate.
"""
from __future__ import annotations

import hashlib
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK_PAK = ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Data' / 'items.pak'
AUTHORITATIVE = ROOT.parent / 'zlato2game' / 'Data' / 'items.pak'
PRISTINE_SHA256 = '37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0'
RUN_ID = 'iteration1033-d0-intervention-attempt1'

os.environ['ITER987_RUN_ID'] = RUN_ID
os.environ.pop('ITER987_ADAPTER_DRY_RUN', None)

observer = ROOT / 'runs' / 'iteration1033-d0-intervention' / 'observer_1033.py'
source = observer.read_text(encoding='utf-8')

before = hashlib.sha256(WORK_PAK.read_bytes()).hexdigest()
assert before == PRISTINE_SHA256, 'the work tree pak is not pristine before the run'
print('work pak pristine before the run:', before, flush=True)
try:
    exec(compile(source, str(observer), 'exec'),
         {'__name__': '__main__', '__file__': str(observer)})
finally:
    shutil.copy2(AUTHORITATIVE, WORK_PAK)
    restored = hashlib.sha256(WORK_PAK.read_bytes()).hexdigest()
    print('RESTORED work pak sha256 =', restored, 'ok =', restored == PRISTINE_SHA256,
          flush=True)
    if restored != PRISTINE_SHA256:
        raise SystemExit('the work tree pak was not restored byte-exactly')
