"""Inventory (.inv) corpus conformance: header + item rows parse on all files."""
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

    def test_sef_scr_inv_join_is_total(self):
        """Every sef scr_inv stem resolves to scripts\\inventory\\<stem>.inv
        exact-case, corpus-wide. Supersedes the stale 12-miss note."""
        import re
        from sef_text import level_inhabitants
        lp = Pak(os.path.join(BASE, 'levels.pak'))
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        back = chr(92)
        sefs = {}
        for k in lp.by_name:
            m = re.match(r'levels' + re.escape(back)
                         + r'(single|multiplayer)' + re.escape(back)
                         + r'([^' + re.escape(back) + r']+)' + re.escape(back)
                         + r'(.+\.sef)$', k, re.I)
            if m:
                sefs.setdefault(m.group(2), []).append(k)
        hit = miss = 0
        bad = []
        for level, keys in sorted(sefs.items()):
            for sk in keys:
                for rec in level_inhabitants(lp, level, sef_name=sk):
                    if not rec[7]:
                        continue
                    ikey = ('scripts' + back + 'inventory' + back
                            + rec[7] + '.inv')
                    if ikey in sp.by_name:
                        hit += 1
                    else:
                        miss += 1
                        bad.append(rec[7])
        self.assertGreater(hit, 1000)
        self.assertEqual(miss, 0, bad[:10])

    def test_header_keys_match_native_table(self):
        """All 238 carry the 3 native key-table scalars
        (regenerate_chance/chance_decrease/quantity_decrease, 0x14092060);
        level_offset appears in 46. special/item are row-level."""
        import collections
        sp = Pak(os.path.join(BASE, 'scripts.pak'))
        hk = collections.Counter()
        n = 0
        for k in sp.by_name:
            if not k.endswith('.inv'):
                continue
            n += 1
            for h in parse_inv(sp.read(k))['header']:
                hk[h] += 1
        self.assertEqual(n, 238)
        for h in ('regenerate_chance', 'chance_decrease',
                  'quantity_decrease'):
            self.assertEqual(hk[h], 238, h)
        self.assertEqual(hk['level_offset'], 46)


if __name__ == '__main__':
    unittest.main(verbosity=2)
