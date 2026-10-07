"""Inventory (.inv) corpus conformance: header + item rows parse on all files."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from pak_reader import Pak  # noqa: E402
from inv_reader import parse_inv  # noqa: E402


class TestInvCorpus(unittest.TestCase):

    def test_all_inv_parse_with_items(self):
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        keys = [k for k in sp.by_name if k.endswith('.inv')]
        self.assertEqual(len(keys), 238)
        empty = []
        badnums = []
        for k in keys:
            r = parse_inv(sp.read(k))
            if not r['items']:
                empty.append(k)
            for it in r['items']:
                if not 4 <= len(it['nums']) <= 6:
                    badnums.append((k, it))
        self.assertEqual(empty, [])
        self.assertEqual(badnums, [])

    def test_weapon_trader_header_and_comment(self):
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        r = parse_inv(sp.read('scripts\\inventory\\inv008_weapon_trader.inv'))
        self.assertEqual(r['header'].get('regenerate_chance'), [75])
        # Commented-out //item rows must not parse.
        self.assertFalse(any('Unique' in i['id'] for i in r['items']))
        self.assertGreater(len(r['items']), 100)


if __name__ == '__main__':
    unittest.main(verbosity=2)
