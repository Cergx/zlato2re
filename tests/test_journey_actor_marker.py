"""RE-C599: the calculated Journey map in a withdrawn Tk.

The production launcher runs with a hidden root and every Toplevel
withdrawn before its first update; registered Tcl bindings and widget
commands are driven with substituted event fields. Two consumer routes:
right-click selects a speaker without acting, and Go carries the walker
through the Kotar farewell, the explicit L1_2 exit and the priest page.
"""
import os
import re
import sys
import tempfile
import time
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
    if widget is None:
        return ''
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


def button(widget, prefix):
    return next(w for w in widgets(widget)
                if w.winfo_class() == 'Button'
                and text_of(w).startswith(prefix))


def combo_with(widget, needle):
    return next((w for w in widgets(widget) if w.winfo_class() == 'TCombobox'
                 and any(needle in str(v) for v in w['values'])), None)


def numbered_replies(widget):
    return sorted((w for w in widgets(widget)
                   if w.winfo_class() == 'Button'
                   and re.match(r'^\d+\. ', text_of(w))),
                  key=lambda w: int(text_of(w).split('.')[0]))


class HiddenJourney:
    """The production Journey launcher in a withdrawn Tk, one driver call."""

    def __init__(self):
        self.errors = []

    def run(self, driver):
        errors = self.errors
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

        with mock.patch.object(tkinter, 'Tk', HiddenTk), \
                mock.patch.object(tkinter, 'Toplevel', HiddenTop):
            with tempfile.TemporaryDirectory(
                    dir=os.path.join(ROOT, 'runs'),
                    prefix='journey-marker-') as out:
                main(['--play', '--save-file', DOOR_SAVE, '--output', out])


class JourneyActorMarkerTest(unittest.TestCase):
    def _run(self, driver):
        runner = HiddenJourney()
        runner.run(driver)
        self.assertEqual(runner.errors, [])

    def _panel(self, root):
        button(root, 'Open calculated journey').invoke()
        root.update()
        panel = next(w for w in root.winfo_children()
                     if isinstance(w, tkinter.Toplevel))
        self.assertFalse(panel.winfo_ismapped())
        return panel

    def test_right_click_selects_a_speaker_without_acting(self):
        data = {}

        def driver(root):
            panel = self._panel(root)
            status = panel.journey_status
            image = next(w for w in widgets(panel)
                         if str(w.bind('<Button-3>')))
            name = str(image.cget('image'))
            data['image'] = (int(image.tk.call('image', 'width', name)),
                             int(image.tk.call('image', 'height', name)))
            before = text_of(status)
            self.assertIn('Walker:', before)
            self.assertNotIn('page=', before)
            # the Kotar speaker at cell (284,68): world (3414,616), scale 5
            send(image, '<Button-3>', 3414 // 5, 616 // 5)
            root.update()
            selected = text_of(status)
            self.assertIn('Journey actor selected', selected)
            self.assertIn('L1_3.P1_Kotar', selected)
            self.assertIn('(284, 68)', selected)
            self.assertIn('left-click still approaches', selected)
            # no move and no page: the installed map image is unchanged
            self.assertNotIn('page=', selected)
            self.assertEqual(str(image.cget('image')), name)
            choice = panel.journey_actor_choice
            self.assertEqual(choice['person_id'], 'L1_3.P1_Kotar')
            self.assertEqual(list(choice['position']), [284, 68])
            combo = combo_with(panel, 'L1_3.P1_Kotar')
            index = combo.current()
            value = str(combo.get())
            self.assertGreaterEqual(index, 0)
            self.assertIn('284,68', value)
            self.assertEqual(str(combo['values'][index]), value)
            # a repeat keeps the same selection
            send(image, '<Button-3>', 3414 // 5, 616 // 5)
            root.update()
            self.assertEqual(combo.current(), index)
            self.assertEqual(str(combo.get()), value)
            data['combo'] = (index, value)

        self._run(driver)

    def test_go_through_farewell_travel_and_priest(self):
        data = {'pages': []}

        def driver(root):
            panel = self._panel(root)
            status = panel.journey_status
            image = next(w for w in widgets(panel)
                         if str(w.bind('<Button-3>')))
            data['exit_index_at_start'] = combo_with(
                panel, 'tg_exit_L1_2').current()
            send(image, '<Button-3>', 3414 // 5, 616 // 5)
            root.update()
            button(panel, 'Go to selected actor').invoke()
            root.update()
            data['pages'].append(text_of(status))
            self.assertIn('page=16546', data['pages'][-1])
            for _step in range(3):
                replies = numbered_replies(panel)
                self.assertTrue(replies)
                data.setdefault('replies', []).append(
                    text_of(replies[0])[:40])
                replies[0].invoke()
                root.update()
                data['pages'].append(text_of(status))
            self.assertIn('page=12711', data['pages'][1])
            self.assertIn('page=15151', data['pages'][2])
            self.assertNotIn('page=', data['pages'][3])  # farewell closes
            # the earned result is visible in the Journey's own consumers:
            # the 1019 bracelet and the money in the inventory listing, and
            # the registered diary entry in the journal text
            button(panel, 'Inventory').invoke()
            root.update()
            listing = []
            for w in widgets(root):
                if w.winfo_class() == 'Listbox':
                    listing.extend(str(v) for v in w.get(0, 'end'))
                elif w.winfo_class() == 'Text':
                    listing.append(w.get('1.0', 'end'))
            joined = '\n'.join(listing)
            data['inventory'] = joined[:400]
            self.assertIn('Браслет Алдана', joined)
            self.assertIn('Деньги', joined)
            button(panel, 'Journal').invoke()
            root.update()
            journal = '\n'.join(
                w.get('1.0', 'end') for w in widgets(root)
                if w.winfo_class() == 'Text')
            data['journal'] = journal[:400]
            self.assertIn('Дорога в Марвию', journal)
            exit_combo = combo_with(panel, 'tg_exit_L1_2')
            self.assertIsNotNone(exit_combo)
            # the speaker selection did not change the exit choice
            self.assertEqual(exit_combo.current(),
                             data['exit_index_at_start'])
            index = next(i for i, v in enumerate(exit_combo['values'])
                         if 'tg_exit_L1_2' in str(v))
            exit_combo.current(index)
            exit_combo.event_generate('<<ComboboxSelected>>')
            root.update()
            button(panel, 'Take selected exit').invoke()
            root.update()
            travelled = text_of(status)
            self.assertIn('Journey exit L1_2', travelled)
            self.assertIn('x=3714 y=463', travelled)
            priest = combo_with(panel, 'P741_priest1')
            self.assertIsNotNone(priest)
            index = next(i for i, v in enumerate(priest['values'])
                         if 'P741_priest1' in str(v))
            priest.current(index)
            priest.event_generate('<<ComboboxSelected>>')
            root.update()
            button(panel, 'Go to selected actor').invoke()
            root.update()
            # another selection during the active walk is refused and the
            # chosen speaker is not replaced
            choice_before = dict(panel.journey_actor_choice)
            first = str(priest['values'][0]).split()[0]
            x, y = (int(part) for part in first.split(','))
            # the label centres the image: same geometry convention, only
            # to place the pointer over the marker
            image_name = str(image.cget('image'))
            image_w = int(image.tk.call('image', 'width', image_name))
            image_h = int(image.tk.call('image', 'height', image_name))
            offset = (max(0, (image.winfo_width() - image_w) // 2),
                      max(0, (image.winfo_height() - image_h) // 2))
            send(image, '<Button-3>',
                 (x * 12 + 6) // 5 + offset[0], (y * 9 + 4) // 5 + offset[1])
            root.update()
            refused = text_of(status)
            self.assertIn('Journey actor select refused', refused)
            self.assertIn('ground route first', refused)
            self.assertEqual(panel.journey_actor_choice, choice_before)
            hint = next((text_of(w) for w in widgets(panel)
                         if text_of(w).startswith('Map: left-click')), '')
            self.assertIn('speaker', hint)
            deadline = time.monotonic() + 90
            while time.monotonic() < deadline:
                root.update()
                if 'page=5224' in text_of(status):
                    break
                time.sleep(0.005)
            data['priest'] = text_of(status)
            self.assertIn('page=5224', data['priest'])
            self.assertIn('L0.P741_priest1', data['priest'])
            replies = numbered_replies(panel)
            self.assertTrue(replies)
            self.assertIn('уйти', text_of(replies[0]))
            replies[0].invoke()
            root.update()
            data['after_priest'] = text_of(status)
            self.assertNotIn('page=', data['after_priest'])

        self._run(driver)


if __name__ == '__main__':
    unittest.main()
