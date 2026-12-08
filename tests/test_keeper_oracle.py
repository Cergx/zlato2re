"""Warehouse keeper (d618) entry oracle, headless port.

Fresh-context prediction for the l1_3 warehouse keeper
(Zaveduyushchiy skladom, sef (276,114)): phrase 2061 +
replies 2062/2063. Live contact will verify (Yan precedent).
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'replay'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from automation.host_paths import resolve_host_path
from replay.bt_vars import load_vars_full
from replay.cs_dialogue import evaluate_supported_dialogue
from replay.cs_reader import read_cs
from replay.dialogue_entry import (hero_item_counts, hero_parameters)
from replay.pak_reader import Pak
from replay.placed_session import dialogue_phrase_texts
from save_reader import load_world

MEMBER = 'scripts\\dialogs\\l1_1\\l1.p618_svet_1zav.d618.age.cs'
VITALS = {'EXPERIENCE': 300, 'MAXIMUM LIFE': 21, 'LIFE': 21, 'ENERGY': 21}


class KeeperOracleTest(unittest.TestCase):
    def test_entry_page(self):
        base = os.fspath(resolve_host_path('authoritative_zlato2'))
        world = load_world(open(os.path.join(base, 'Saves', 'slot0.sav'),
                                 'rb').read())[1]
        start = world.find(b'BT_VARS')
        rows = load_vars_full(world[start:world.find(b'BT_', start + 8)])
        base2 = base + '\\Data'
        nodes = read_cs(Pak(os.path.join(base2, 'scripts.pak'))
                        .read(MEMBER))['nodes']
        params = hero_parameters(world)
        params['REPUTATION'] = {n: v for n, v, _f in rows}['slava']
        params.update(VITALS)
        counts = hero_item_counts(world, Pak(os.path.join(base2, 'sdb.pak')))
        state = {n: float(v) for n, v, _f in rows}
        state.update({'LastPhrase': 0.0, 'LastAnswer': 0.0})
        page = evaluate_supported_dialogue(
            nodes, state, person_parameters=params, item_counts=counts,
            random_seed=1000)
        self.assertEqual(page['phrase_key'], 2061)
        self.assertEqual(tuple(page['reply_keys']), (2062, 2063))
        _pak, texts = dialogue_phrase_texts()
        self.assertIn('Проходи мимо', texts[2061])


if __name__ == '__main__':
    unittest.main()
