"""Child-process probe: a mocked STOP refuses before any fitted Tk effect."""
import json
import os
import sys
import tkinter
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

import automation.control_state as control
import input_play
from automation.host_paths import resolve_host_path
from pak_reader import Pak
from scene_render import load_scene
from tests.test_tk_journey_panel import _make_gated_tk, _probe_gate


class _Case:
    def addCleanup(self, *_args, **_kwargs):
        pass

    def fail(self, message):
        raise AssertionError(message)


class _Sink:
    def __init__(self, record, name):
        self.record = record
        self.name = name

    def __call__(self, *_args, **_kwargs):
        self.record[self.name] += 1
        raise AssertionError('refused launch reached %s' % self.name)


def main():
    base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
    levels = Pak(os.path.join(base, 'levels.pak'))
    scripts = Pak(os.path.join(base, 'scripts.pak'))
    persons = Pak(os.path.join(base, 'persons.pak'))
    sdb = Pak(os.path.join(base, 'sdb.pak'))
    scene = load_scene(levels, 'l1_3', levels, scripts, persons)
    pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
    record = {'root_requests': 0, 'roots': 0, 'focus': 0, 'state': 0,
              'mainloop': 0, 'toplevel': 0}
    real_tk = tkinter.Tk
    gated_tk = _make_gated_tk(_Case(), lambda label: _probe_gate(_Case(), label),
                              record, real_tk)
    with mock.patch.object(control, 'read_control_state',
                           return_value={'stop_marker': True}):
        with mock.patch.object(tkinter.Tk, 'mainloop', _Sink(record, 'mainloop')):
            with mock.patch.object(tkinter, 'Toplevel', _Sink(record, 'toplevel')):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    try:
                        input_play.play(
                            scene, scale=7, levels_pak=levels,
                            scripts_pak=scripts, persons_pak=persons,
                            sdb_pak=sdb, dialogue_pages=pages)
                    except AssertionError as exc:
                        if 'STOP marker present' not in str(exc):
                            raise
                    else:
                        raise SystemExit('launch did not refuse')
    record['roots'] = len(record['roots']) if isinstance(record['roots'], list) else record['roots']
    print(json.dumps(record, sort_keys=True))
    if any(record[key] for key in record):
        raise SystemExit('refused launch had effects: %r' % record)


if __name__ == '__main__':
    main()
