"""Yan (L1_2 P386 snake thief) live-verified entry page, headless port.

Pass-47 live frame (chapel, night): the port's fresh-context prediction
matches the native page string-for-string: phrase 2127 + replies
2128/2129. Save-invariant (authoritative slot0 and travelled
disposable slot0 agree) and seed/context-invariant.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'replay'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))

from automation.host_paths import resolve_host_path
from replay.bt_vars import load_vars_full
from replay.dialogue_entry import (hero_parameters, placed_dialogue_page,
                                   placed_person_entry)
from replay.pak_reader import Pak
from replay.placed_session import dialogue_phrase_texts
from save_reader import load_world

VITALS = {'EXPERIENCE': 300, 'MAXIMUM LIFE': 21, 'LIFE': 21, 'ENERGY': 21}


def _world():
    base = os.fspath(resolve_host_path('authoritative_zlato2'))
    return load_world(open(os.path.join(base, 'Saves', 'slot0.sav'),
                           'rb').read())[1]


def _rows(world):
    start = world.find(b'BT_VARS')
    return load_vars_full(world[start:world.find(b'BT_', start + 8)])


def _yan_page(pak_levels, pak_scripts):
    world = _world()
    rows = _rows(world)
    entry = placed_person_entry(pak_levels, pak_scripts, 'l1_2',
                                position=(40, 138))
    params = hero_parameters(world)
    params['REPUTATION'] = {n: v for n, v, _f in rows}['slava']
    params.update(VITALS)
    return entry, placed_dialogue_page(pak_scripts, entry, rows,
                                       person_parameters=params,
                                       random_seed=1000)


class YanP386Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
        cls.pak_levels = Pak(os.path.join(base, 'levels.pak'))
        cls.pak_scripts = Pak(os.path.join(base, 'scripts.pak'))
        _pak, cls.texts = dialogue_phrase_texts()

    def test_entry_is_yan(self):
        entry, _ = _yan_page(self.pak_levels, self.pak_scripts)
        self.assertEqual(entry['display_name'], 'Ян')
        self.assertIn('d386', entry['dialogue_member'])

    def test_live_phrase_and_replies(self):
        _, page = _yan_page(self.pak_levels, self.pak_scripts)
        self.assertEqual(page['phrase_key'], 2127)
        self.assertEqual(tuple(page['reply_keys']), (2128, 2129))
        self.assertEqual(
            self.texts[2127],
            'Привет. Тебя когда-нибудь преследовала навязчивая идея?')
        self.assertEqual(self.texts[2128], 'Нет пока... А что?')
        self.assertEqual(self.texts[2129], 'Пока...')

    def test_snake_rant_continuation(self):
        from replay.cs_dialogue import evaluate_supported_dialogue
        from replay.cs_reader import read_cs
        member = ('scripts\\dialogs\\l1_1\\l1_2.p386_snake_thief'
                  '.d386.age.cs')
        nodes = read_cs(self.pak_scripts.read(member))['nodes']
        world = _world()
        rows = _rows(world)
        params = hero_parameters(world)
        params['REPUTATION'] = {n: v for n, v, _f in rows}['slava']
        params.update(VITALS)
        state = {n: float(v) for n, v, _f in rows}
        state.update({'LastPhrase': 2127.0, 'LastAnswer': 2128.0})
        page = evaluate_supported_dialogue(
            nodes, state, person_parameters=params, random_seed=1000)
        self.assertEqual(page['phrase_key'], 1003)
        self.assertEqual(tuple(page['reply_keys']), (2131, 1252))
        self.assertIn('королевская кобра', self.texts[1003].lower())

    def test_farewell_closes(self):
        from replay.cs_dialogue import evaluate_supported_dialogue
        from replay.cs_reader import read_cs
        member = ('scripts\\dialogs\\l1_1\\l1_2.p386_snake_thief'
                  '.d386.age.cs')
        nodes = read_cs(self.pak_scripts.read(member))['nodes']
        world = _world()
        rows = _rows(world)
        params = hero_parameters(world)
        params['REPUTATION'] = {n: v for n, v, _f in rows}['slava']
        params.update(VITALS)
        state = {n: float(v) for n, v, _f in rows}
        state.update({'LastPhrase': 2127.0, 'LastAnswer': 2129.0})
        page = evaluate_supported_dialogue(
            nodes, state, person_parameters=params, random_seed=1000)
        self.assertTrue(page['close_requested'])

    def _walk(self, phrase, answer):
        from replay.cs_dialogue import evaluate_supported_dialogue
        from replay.cs_reader import read_cs
        member = ('scripts\\dialogs\\l1_1\\l1_2.p386_snake_thief'
                  '.d386.age.cs')
        nodes = read_cs(self.pak_scripts.read(member))['nodes']
        world = _world()
        rows = _rows(world)
        params = hero_parameters(world)
        params['REPUTATION'] = {n: v for n, v, _f in rows}['slava']
        params.update(VITALS)
        state = {n: float(v) for n, v, _f in rows}
        state.update({'LastPhrase': float(phrase),
                      'LastAnswer': float(answer)})
        return evaluate_supported_dialogue(
            nodes, state, person_parameters=params, random_seed=1000)

    def test_joke_branch_closes(self):
        page = self._walk(1003, 2131)
        self.assertEqual(page['phrase_key'], 2132)
        self.assertEqual(tuple(page['reply_keys']), (808,))
        page = self._walk(2132, 808)
        self.assertTrue(page['close_requested'])

    def test_second_farewell_closes(self):
        page = self._walk(1003, 1252)
        self.assertTrue(page['close_requested'])


if __name__ == '__main__':
    unittest.main()
