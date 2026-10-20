"""Iteration1034 launcher: the reversible d0 intervention, hooked at the real launcher.

Root cause of the Iteration1033 no-op (now fixed): the harness template
`tools/_native_menu_input.py` is IMPORTED as a module
(`from tools import _native_menu_input as menu` in the Iteration885 observer), so
patching its source TEXT could never reach the launcher - and the BASE script's own
template is `runs/iteration984-kotar-early-farewell/run_native_route6.py`, not
`tools/_native_menu_input.py`.

The module contains exactly one `subprocess.Popen` call - the dxwnd launcher at
`tools/_native_menu_input.py:377`, inside `main()`, AFTER the harness `reset()` at
line 367. The Iteration885 observer already patches module attributes the same way
(`menu.focus`, `menu._move_and_click`), so this launcher installs the same kind of
hook: the module's `subprocess` reference is replaced by a proxy whose `Popen`
installs the verified repack into the disposable WORK tree and writes a marker file
with the digests, before the game is started.

The marker is the at-launch proof: an attempt without the marker never intervened
and its readings are void.
"""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK_PAK = ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Data' / 'items.pak'
REPACK_PAK = ROOT / '.tmp' / 'items-1032-d0zero.pak'
PRISTINE_SHA256 = '37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0'
RUN_ID = 'iteration1033-d0-intervention-attempt2'
MARKER = ROOT / 'runs' / RUN_ID / 'INTERVENTION-SWAPPED.txt'
REPACK_SHA256 = hashlib.sha256(REPACK_PAK.read_bytes()).hexdigest()
_state = {'done': False}


def _iter1033_swap():
    """Install the verified repack in the work tree and prove it at launch time."""
    if _state['done']:
        return
    before = hashlib.sha256(WORK_PAK.read_bytes()).hexdigest()
    shutil.copy2(REPACK_PAK, WORK_PAK)
    at_launch = hashlib.sha256(WORK_PAK.read_bytes()).hexdigest()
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
    _state['done'] = True


class _SubprocessProxy:
    """Proxy the module's `subprocess` reference and swap the pak at the launch."""

    def __init__(self, real):
        self._real = real

    def __getattr__(self, name):
        return getattr(self._real, name)

    def Popen(self, *args, **kwargs):
        argv = args[0] if args else kwargs.get('args')
        text = ' '.join(str(a) for a in (argv or []))
        if 'dxwnd.exe' in text and not _state['done']:
            _iter1033_swap()
        return self._real.Popen(*args, **kwargs)


def main() -> None:
    os.environ['ITER987_RUN_ID'] = RUN_ID
    os.environ.pop('ITER987_ADAPTER_DRY_RUN', None)

    before = hashlib.sha256(WORK_PAK.read_bytes()).hexdigest()
    assert before == PRISTINE_SHA256, 'the work tree pak is not pristine before the run'
    print('work pak pristine before the run:', before, flush=True)

    # Install the hook on the IMPORTED harness module, before the observer imports it.
    import sys
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import tools._native_menu_input as menu
    menu.subprocess = _SubprocessProxy(menu.subprocess)
    print('the harness module hook is installed on', menu.__file__, flush=True)

    observer = ROOT / 'runs' / 'iteration1033-d0-intervention' / 'observer_1033.py'
    source = observer.read_text(encoding='utf-8')
    try:
        exec(compile(source, str(observer), 'exec'),
             {'__name__': '__main__', '__file__': str(observer)})
    finally:
        shutil.copy2(ROOT.parent / 'zlato2game' / 'Data' / 'items.pak', WORK_PAK)
        restored = hashlib.sha256(WORK_PAK.read_bytes()).hexdigest()
        print('RESTORED work pak sha256 =', restored, 'ok =', restored == PRISTINE_SHA256,
              flush=True)
        if restored != PRISTINE_SHA256:
            raise SystemExit('the work tree pak was not restored byte-exactly')


if __name__ == '__main__':
    main()
