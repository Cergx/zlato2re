"""C396: source-pin one current-area L3_2 placed-dialogue input bundle."""
import hashlib
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from automation.host_paths import resolve_host_path  # noqa: E402
import placed_dialogue  # noqa: E402
from dialogue_entry import (configured_area_save_inputs,  # noqa: E402
                            configured_session_inputs, placed_person_entry,
                            page_text)

DATA = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
SLOT3 = os.path.join(ROOT, 'runtime', 'disposable', 'work', 'game', 'Saves',
                     'slot3.sav')
SLOT3_SHA = ('b5aaab2dbc98b54a7a54ad913433cd9c7cfbc80f86f1c35948087504632'
             '827c4')
MEMBER = ('scripts\\dialogs\\l3_1\\'
          'l3_2.p344_marvian_podstrekatel.d344.age.cs')


def sha(data):
    return hashlib.sha256(data).hexdigest()


class TestC396L32Producer(unittest.TestCase):
    def test_c396_l32_exact_current_area_producer(self):
        levels = __import__('pak_reader').Pak(os.path.join(DATA, 'levels.pak'))
        scripts = __import__('pak_reader').Pak(os.path.join(DATA, 'scripts.pak'))
        sdb = __import__('pak_reader').Pak(os.path.join(DATA, 'sdb.pak'))
        with open(SLOT3, 'rb') as stream:
            self.assertEqual(sha(stream.read()), SLOT3_SHA)

        # The current actor arrives from configured slot3 (BT_INFO L3_1);
        # there is deliberately no configured L3_2 save to borrow.
        rows, counts = configured_area_save_inputs('L3_1')
        session = configured_session_inputs('L3_1')
        self.assertEqual(len(rows), 919)
        self.assertEqual(len(counts), 79)
        from save_browser import configured_save_slots
        self.assertEqual([s.file_name for s in configured_save_slots()
                          if s.saved_area_key == 'L3_2'], [])

        entry = placed_person_entry(levels, scripts, 'l3_2', (110, 85))
        self.assertEqual(entry['person_id'], 'L3_2.P344_Marvian_Podstrekatel')
        self.assertEqual(entry['position'], [110, 85])
        self.assertEqual(entry['dialogue_member'], MEMBER)
        self.assertEqual(sha(scripts.read(MEMBER)),
                         'eae7ae7621b2ebb15f3e8abf301c4b121004e8981e76fc47bca8c980e69dbc13')

        page = placed_dialogue.placed_dialogue_page(
            scripts, entry, rows, item_counts=counts, **session)
        self.assertEqual(page['phrase_key'], 16871)
        self.assertEqual(list(page['reply_keys']), [2803])
        texts = dict(page_text(sdb, page['phrase_key'], page['reply_keys']))
        view = placed_dialogue.open_placed_dialogue_at(
            levels, scripts, texts, 'l3_2', (110, 85), rows,
            item_counts=counts, **session)
        self.assertEqual(view['person_id'], entry['person_id'])
        self.assertEqual(view['dialogue_member'], MEMBER)
        self.assertEqual(view['phrase_key'], 16871)
        self.assertEqual(view['reply_keys'], [2803])
        self.assertEqual(view['position'], [110, 85])
        self.assertEqual(view['state_writes'], (('item', 1.0),))


if __name__ == '__main__':
    unittest.main()
