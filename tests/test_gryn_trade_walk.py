"""Gryn (L1_2 P388) trade-walk oracle, headless port.

Fresh-context walk to the trade panel, locked BEFORE live contact:
2195 ->(5945 trade ask)-> 5946 ->(4456)-> close + RS_PassToTradePanel
(0x0700000D). The live trip verifies the panel prices against the
shop oracle per shown row.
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
from replay.dialogue_entry import (hero_item_counts, hero_parameters,
                                   placed_person_entry)
from replay.pak_reader import Pak
from replay.placed_session import dialogue_phrase_texts
from save_reader import load_world

MEMBER = 'scripts\\dialogs\\l1_1\\l1_2.p388_kojemyaka.d388.age.cs'
VITALS = {'EXPERIENCE': 300, 'MAXIMUM LIFE': 21, 'LIFE': 21, 'ENERGY': 21}


def _world(slot='slot0'):
    path = resolve_host_path('authoritative_zlato2') / 'Saves' / (slot + '.sav')
    return load_world(path.read_bytes())[1]


def _inputs(pak_scripts, sdb_pak, slot='slot0'):
    world = _world(slot)
    start = world.find(b'BT_VARS')
    rows = load_vars_full(world[start:world.find(b'BT_', start + 8)])
    nodes = read_cs(pak_scripts.read(MEMBER))['nodes']
    params = hero_parameters(world)
    params['REPUTATION'] = {n: v for n, v, _f in rows}['slava']
    params.update(VITALS)
    counts = hero_item_counts(world, sdb_pak)
    base_state = {n: float(v) for n, v, _f in rows}
    return nodes, params, counts, base_state


def _answer(nodes, params, counts, base_state, phrase, answer):
    state = dict(base_state)
    state.update({'LastPhrase': float(phrase),
                  'LastAnswer': float(answer)})
    return evaluate_supported_dialogue(nodes, state,
                                       person_parameters=params,
                                       item_counts=counts, random_seed=1000)


class GrynTradeWalkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
        cls.pak_levels = Pak(os.path.join(base, 'levels.pak'))
        cls.pak_scripts = Pak(os.path.join(base, 'scripts.pak'))
        cls.sdb_pak = Pak(os.path.join(base, 'sdb.pak'))
        _pak, cls.texts = dialogue_phrase_texts()
        (cls.nodes, cls.params, cls.counts,
         cls.base_state) = _inputs(cls.pak_scripts, cls.sdb_pak)

    def test_entry_is_gryn(self):
        entry = placed_person_entry(self.pak_levels, self.pak_scripts,
                                    'l1_2', position=(238, 266))
        self.assertEqual(entry['display_name'], 'Кузнец Грын')
        self.assertEqual(entry['dialogue_member'], MEMBER)

    def test_slot8_opening_matches_native_keyboard_order(self):
        nodes, params, counts, state = _inputs(self.pak_scripts, self.sdb_pak,
                                               slot='slot8')
        # The saved LastPhrase/LastAnswer are from Kotar. Gryn starts afresh.
        self.assertEqual((state['LastPhrase'], state['LastAnswer']), (15151, 13699))
        for answer in (-1, 0):
            with self.subTest(entry_answer=answer):
                page = _answer(nodes, params, counts, state, 0, answer)
                self.assertEqual(page['phrase_key'], 2195)
                self.assertEqual(tuple(page['reply_keys']), (2196, 16308, 5945))
                self.assertEqual(self.texts[page['reply_keys'][2]],
                                 'Я хочу посмотреть на твои изделия.')

    def test_trade_ask_leads_to_5946(self):
        page = _answer(self.nodes, self.params, self.counts,
                       self.base_state, 2195, 5945)
        self.assertEqual(page['phrase_key'], 5946)
        self.assertEqual(tuple(page['reply_keys']), (4456,))
        self.assertEqual(self.texts[5946], 'Это всегда пожалуйста.')

    def test_trade_reply_closes_with_panel(self):
        page = _answer(self.nodes, self.params, self.counts,
                       self.base_state, 5946, 4456)
        self.assertTrue(page['close_requested'])
        cmds = [c for c in page['policy_commands']
                if c.get('command_id') == 0x0700000D]
        self.assertEqual(len(cmds), 1)
        self.assertEqual(cmds[0]['effect'], 'trade-panel')


class InterTraderWalkTest(unittest.TestCase):
    """P662 one-click trade oracle (second merchant, spread data)."""

    @classmethod
    def setUpClass(cls):
        base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
        cls.pak_levels = Pak(os.path.join(base, 'levels.pak'))
        cls.pak_scripts = Pak(os.path.join(base, 'scripts.pak'))
        cls.sdb_pak = Pak(os.path.join(base, 'sdb.pak'))
        _pak, cls.texts = dialogue_phrase_texts()

    def test_one_click_trade(self):
        from replay.cs_reader import read_cs
        member = 'scripts\\dialogs\\l1_1\\l0_inter_traider2.age.cs'
        entry = placed_person_entry(self.pak_levels, self.pak_scripts,
                                    'l1_2', position=(155, 123))
        self.assertEqual(entry['display_name'], 'Торговец всякой всячиной')
        world = _world()
        start = world.find(b'BT_VARS')
        rows = load_vars_full(world[start:world.find(b'BT_', start + 8)])
        nodes = read_cs(self.pak_scripts.read(member))['nodes']
        params = hero_parameters(world)
        params['REPUTATION'] = {n: v for n, v, _f in rows}['slava']
        params.update(VITALS)
        counts = hero_item_counts(world, self.sdb_pak)
        base_state = {n: float(v) for n, v, _f in rows}
        page = _answer(nodes, params, counts, base_state, 10783, 10784)
        self.assertTrue(page['close_requested'])
        cmds = [c for c in page['policy_commands']
                if c.get('command_id') == 0x0700000D]
        self.assertEqual(len(cmds), 1)


if __name__ == '__main__':
    unittest.main()
