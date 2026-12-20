"""RE-C599: right-click an actor marker in the calculated Journey map.

Withdrawn Tk only: the production launcher runs with every Toplevel
withdrawn before its first update, and the registered <Button-3> binding of
the map image is driven with substituted event fields. Selection is checked
against the live speaker rows (person id AND position), never against a
success string alone, and it must not move, plan, open or take anything.
"""
import os
import re
import sys
import tempfile
import tkinter
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

from replay.input_play import main  # noqa: E402

FIXTURES = os.path.join(ROOT, 'tests', 'fixtures', 'skirmish')
DOOR_SAVE = os.path.join(FIXTURES, 'door-l1_3-slot.sav')


def widgets(root):
    stack = [root]
    while stack:
        widget = stack.pop()
        yield widget
        stack.extend(widget.winfo_children())


def text_of(widget):
    try:
        return str(widget.cget('text'))
    except tkinter.TclError:
        return ''


def send(widget, sequence, x=0, y=0):
    """Run the registered Tcl binding with Tk's own field substitutions."""
    script = str(widget.bind(sequence))
    found = re.search(r'\[(\d+\S+)', script)
    assert found is not None, script
    values = {'%#': '0', '%b': '0', '%f': '0', '%h': '1', '%k': '0',
              '%s': '0', '%t': '0', '%w': '1', '%x': str(x), '%y': str(y),
              '%A': '??', '%E': '0', '%K': '??', '%N': '0',
              '%W': str(widget), '%T': '0', '%X': '0', '%Y': '0', '%D': '0'}
    widget.tk.call(found.group(1), *[values.get(field, '??')
                                    for field in widget._subst_format])


class JourneyActorMarkerTest(unittest.TestCase):
    def test_right_click_selects_a_speaker_without_acting(self):
        errors = []
        data = {}
        real_top = tkinter.Toplevel

        class HiddenTop(real_top):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                self.withdraw()

            def deiconify(self):
                return None

            def lift(self):
                return None

            def focus_force(self, *a, **k):
                return None

        class HiddenTk(tkinter.Tk):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                self.withdraw()
                self.geometry('1280x1040')

            def state(self, *a, **k):
                if a and a[0] == 'zoomed':
                    return None
                return super().state(*a, **k)

            def focus_force(self, *a, **k):
                return None

            def focus_set(self, *a, **k):
                return None

            def mainloop(self, *a, **k):
                try:
                    def report(*exc):
                        import traceback
                        errors.append(exc)
                        traceback.print_exception(*exc)
                    self.report_callback_exception = report
                    driver(self)
                finally:
                    self.destroy()

        def driver(root):
            button = next(w for w in widgets(root)
                          if isinstance(w, tkinter.Button)
                          and text_of(w).startswith('Open calculated journey'))
            button.invoke()
            root.update()
            panel = next(w for w in root.winfo_children()
                         if isinstance(w, tkinter.Toplevel))
            self.assertFalse(panel.winfo_ismapped())
            image = next(w for w in widgets(panel)
                         if str(w.bind('<Button-3>')))
            name = str(image.cget('image'))
            self.assertTrue(name)
            data['image'] = (int(image.tk.call('image', 'width', name)),
                             int(image.tk.call('image', 'height', name)))
            status = getattr(panel, 'journey_status', None)
            self.assertIsNotNone(status)
            before = text_of(status)
            self.assertIn('Walker:', before)
            self.assertNotIn('page=', before)
            # the Kotar speaker at cell (284,68): world (3414,616) at scale 5
            data['point'] = (3414 // 5, 616 // 5)
            send(image, '<Button-3>', *data['point'])
            root.update()
            selected = text_of(status)
            data['selected'] = selected
            self.assertIn('Journey actor selected', selected)
            self.assertIn('L1_3.P1_Kotar', selected)
            self.assertIn('(284, 68)', selected)
            self.assertIn('left-click still approaches', selected)
            # selection alone neither moved nor opened anything: the same
            # map image stays installed (a walk would repaint) and no page
            self.assertNotIn('page=', selected)
            self.assertEqual(str(image.cget('image')), name)
            choice = getattr(panel, 'journey_actor_choice', None)
            self.assertIsInstance(choice, dict)
            self.assertEqual(choice['person_id'], 'L1_3.P1_Kotar')
            self.assertEqual(list(choice['position']), [284, 68])
            combo = next(w for w in widgets(panel)
                         if w.winfo_class() == 'TCombobox'
                         and any('Kotar' in str(v) for v in w['values']))
            index = combo.current()
            value = str(combo.get())
            self.assertGreaterEqual(index, 0)
            self.assertIn('L1_3.P1_Kotar', value)
            self.assertIn('284,68', value)
            self.assertEqual(
                str(combo['values'][index]), value)
            # a repeat keeps the same selection
            send(image, '<Button-3>', *data['point'])
            root.update()
            self.assertEqual(combo.current(), index)
            self.assertEqual(str(combo.get()), value)
            go = next(w for w in widgets(panel)
                      if isinstance(w, tkinter.Button)
                      and text_of(w).startswith('Go to selected actor'))
            data['go_state'] = str(go.cget('state'))
            go.invoke()
            root.update()
            opened = text_of(status)
            data['opened'] = opened
            self.assertIn('page=16546', opened)
            self.assertIn('L1_3.P1_Kotar', opened)

        with mock.patch.object(tkinter, 'Tk', HiddenTk), \
                mock.patch.object(tkinter, 'Toplevel', HiddenTop):
            with tempfile.TemporaryDirectory(
                    dir=os.path.join(ROOT, 'runs'),
                    prefix='journey-marker-') as out:
                main(['--play', '--save-file', DOOR_SAVE, '--output', out])
        self.assertEqual(errors, [])
        self.assertEqual(data['go_state'], 'normal')


if __name__ == '__main__':
    unittest.main()
