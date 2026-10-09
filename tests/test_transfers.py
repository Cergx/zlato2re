"""Level-transfer census: triggers -> tg_exit scripts -> targets.

259 .sef files carry 1381 trigger records (455 is_transition, all with
scripts; 447 CURSOR_ANOTHER_LOCATION). 176 distinct tg_exit scripts
resolve case-insensitively (script_names are UPPER, files lower) to 175
WD_LoadArea(level, entry) targets + 1 RS_GlobalMap.

POLICY NOTE (measured 2026-10-07): 61 basenames ship in multiple level
dirs and 136/455 trigger targets differ by which duplicate is read, so
same-level preference is a census convenience, NOT a native contract -
the shape asserts (176/175/1) are policy-invariant, per-target identities
are not. The port implements no transfer: triggers render as red dots
with no action; wiring is separate work.
"""
import os
import re
import sys
import unittest
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from pak_reader import Pak  # noqa: E402
from sef_text import parse_persons  # noqa: E402


def level_transfers(levels_pak):
    """{script_name: ('loadarea', level, entry) | ('globalmap',)}.

    Census helper (test-local, not port behavior). Case-insensitive
    script match follows existing port convention; same-level preference
    is arbitrary where duplicates differ (136/455 targets) - shape only.
    """
    low = defaultdict(list)
    for k in levels_pak.by_name:
        if k.endswith('.scr'):
            low[k.split(chr(92))[-1].lower()].append(k)
    out = {}
    for k in levels_pak.by_name:
        if not k.endswith('.sef'):
            continue
        lvl = k.split(chr(92))[-2]
        src = levels_pak.read(k).decode('cp1251', 'replace')
        if 'triggers:' not in src:
            continue
        for p in parse_persons(src.split('triggers:')[-1]):
            if not p.get('is_transition'):
                continue
            s = p.get('script_name')
            if s in out:
                continue
            cands = low.get(s.lower(), [])
            same = [c for c in cands if (chr(92) + lvl + chr(92)) in c]
            key = same[0] if same else (cands[0] if cands else None)
            if key is None:
                continue
            body = levels_pak.read(key).decode('cp1251', 'replace')
            m = re.search(r'WD_LoadArea\(\s*"([^"]+)"\s*,\s*"([^"]+)"',
                          body)
            if m:
                out[s] = ('loadarea', m.group(1), m.group(2))
            elif 'RS_GlobalMap' in body:
                out[s] = ('globalmap',)
    return out


class TestLevelTransfers(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.lv = Pak(os.path.join(BASE, 'levels.pak'))
        cls.tr = level_transfers(cls.lv)

    def test_transfer_shape_is_pinned(self):
        kinds = [v[0] for v in self.tr.values()]
        self.assertEqual(len(self.tr), 176)
        self.assertEqual(kinds.count('loadarea'), 175)
        self.assertEqual(kinds.count('globalmap'), 1)

    def test_l1_3_exit_targets_l1_2(self):
        t = self.tr.get('tg_exit_L1_2.scr') or self.tr.get('TG_EXIT_L1_2.SCR')
        self.assertIsNotNone(t)
        self.assertEqual(t[0], 'loadarea')
        self.assertEqual(t[1], 'L1_2')

    def test_mutation_control__globalmap_arm_exists(self):
        """The globalmap arm is real: exactly one script takes it."""
        gm = [s for s, v in self.tr.items() if v[0] == 'globalmap']
        self.assertEqual(len(gm), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
