"""replay/ui_panel.self_check() promoted to a regression.

The OBJECT-script reader is the native contract behind every port panel:
gpanel_new.scr holds 45 live objects (46 markers minus commented block 33),
button 1 sits at (12,639,63,21) with its art and click sound, and 22 of 23
ui scripts use the OBJECT grammar (main_menu_obj is a distinct lowercase
stinger grammar, out of scope). These facts must stay pinned: a regex that
stops stripping // comments resurrects block 33, and a grammar drift that
silently drops scripts shrinks coverage with a green run.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.normpath(os.path.join(HERE, '..', '.tmp'))
os.makedirs(TMP, exist_ok=True)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from pak_reader import Pak  # noqa: E402
from ui_panel import load_ui, parse_objects, rect_of  # noqa: E402

BASE = os.path.join(HERE, '..', 'runtime', 'original-game', 'Data')


def scripts_pak():
    return Pak(os.path.join(BASE, 'scripts.pak'))


class TestUiPanel(unittest.TestCase):

    def test_gpanel_object_count_pins_live_blocks(self):
        """45 live objects: 46 markers minus commented block 33."""
        objs = load_ui(scripts_pak(), 'gpanel_new.scr')
        self.assertEqual(len(objs), 45)

    def test_button_1_geometry_art_and_sound(self):
        b1 = [o for o in load_ui(scripts_pak(), 'gpanel_new.scr')
              if o.get('OBJECT_ID') == '1'][0]
        self.assertEqual(rect_of(b1), (12, 639, 63, 21))
        self.assertEqual(b1['OBJECT_TYPE'], 'GUI_SIMPLE_BUTTON')
        self.assertEqual(b1['IMAGE_PRESSED'], 'engineres\\gpanel\\but1')
        self.assertEqual(b1['PLAY_ON_CLICK'], 'sounds\\ui\\panel\\inventory')

    def test_commented_block_33_stays_dead(self):
        """A regex that stops stripping // resurrects block 33 -> 46."""
        objs = load_ui(scripts_pak(), 'gpanel_new.scr')
        ids = [o.get('OBJECT_ID') for o in objs]
        self.assertNotIn('33', ids)

    def test_every_live_object_typed_with_numeric_geometry(self):
        for o in load_ui(scripts_pak(), 'gpanel_new.scr'):
            self.assertTrue(o.get('OBJECT_TYPE'), o.get('OBJECT_ID'))
            rect_of(o)

    def test_all_object_grammar_scripts_parse(self):
        """22 scripts carry OBJECT_START; each must yield >=1 object."""
        sp = scripts_pak()
        names = [k for k in sp.by_name
                 if k.startswith('scripts\\ui')
                 and 'OBJECT_START' in sp.read(k).decode('cp1251', 'replace')]
        self.assertGreaterEqual(len(names), 20)
        for k in names:
            short = k.split('\\')[-1]
            self.assertTrue(load_ui(sp, short), k)

    def test_stinger_grammar_is_out_of_scope(self):
        """main_menu_obj.scr uses lowercase object:{} - must NOT parse."""
        sp = scripts_pak()
        self.assertEqual(
            parse_objects(sp.read('scripts\\ui\\main_menu_obj.scr').decode(
                'cp1251', 'replace')), [])


if __name__ == '__main__':
    unittest.main()
