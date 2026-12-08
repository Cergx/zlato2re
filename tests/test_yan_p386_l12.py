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
from replay.dialogue_entry import placed_dialogue_page, placed_person_entry
from replay.pak_reader import Pak
from replay.placed_session import dialogue_phrase_texts
from save_reader import load_world

PARAMS = {'EXPERIENCE': 300, 'REPUTATION': 0, 'INTELLIGENCE': 5,
          'WISDOM': 5, 'STRENGTH': 5, 'CONSTITUTION': 5, 'DEXTERITY': 5,
          'LUCK': 5, 'PERCEPTION': 5, 'MAXIMUM LIFE': 21, 'LIFE': 21,
          'ENERGY': 21}


def _rows():
    base = os.fspath(resolve_host_path('authoritative_zlato2'))
    world = load_world(open(os.path.join(base, 'Saves', 'slot0.sav'),
                            'rb').read())[1]
    start = world.find(b'BT_VARS')
    return load_vars_full(world[start:world.find(b'BT_', start + 8)])


def _yan_page(pak_levels, pak_scripts):
    entry = placed_person_entry(pak_levels, pak_scripts, 'l1_2',
                                position=(40, 138))
    return entry, placed_dialogue_page(pak_scripts, entry, _rows(),
                                       person_parameters=dict(PARAMS),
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


if __name__ == '__main__':
    unittest.main()
