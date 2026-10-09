"""Person corpus conformance as a suite regression (from replay/test_person_corpus.py).

782 persons .scr parse from scripts.pak with every res_name present and all
13 scalar keys populated. Promoted so a parser change that drops a key
fails here instead of silently narrowing the person contract.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
from automation.host_paths import resolve_host_path
BASE = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from pak_reader import Pak  # noqa: E402
from person_script import OFFSETS, parse_person  # noqa: E402


class TestPersonCorpus(unittest.TestCase):

    def test_all_persons_parse_with_every_scalar_key(self):
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        keys = [k for k in sp.by_name
                if 'persons' in k.lower() and k.endswith('.scr')]
        self.assertEqual(len(keys), 782)
        nores = 0
        missing = 0
        for k in keys:
            p = parse_person(sp.read(k))
            if not p.res_name:
                nores += 1
            for key in OFFSETS:
                if p.scalars.get(key) is None:
                    missing += 1
        self.assertEqual(nores, 0)
        self.assertEqual(missing, 0)

    def test_trade_panel_flags_parse_uniformly(self):
        from person_script import trade_flags
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        keys = [k for k in sp.by_name
                if 'persons' in k.lower() and k.endswith('.scr')]
        self.assertEqual(len(keys), 782)
        shapes = set()
        traders = 0
        for k in keys:
            f = trade_flags(sp.read(k))
            self.assertEqual(set(f), {'change', 'repair', 'charging',
                                     'identification', 'take_off_curse'}, k)
            shapes.add(tuple(sorted(f)))
            if any(f.values()):
                traders += 1
        self.assertEqual(len(shapes), 1)
        self.assertGreater(traders, 0)
        # Vinovny trader: change + identification only.
        t = trade_flags(sp.read(
            'scripts\\persons\\l2_1.p352_vinovny_trader.scr'))
        self.assertEqual(t, {'change': 1, 'repair': 0, 'charging': 0,
                             'identification': 1, 'take_off_curse': 0})


if __name__ == '__main__':
    unittest.main(verbosity=2)
