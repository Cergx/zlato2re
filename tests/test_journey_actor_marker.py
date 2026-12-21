"""RE-C599: the calculated Journey map in a withdrawn Tk.

The production launcher runs with a hidden root and every Toplevel
withdrawn before its first update; registered Tcl bindings and widget
commands are driven with substituted event fields. Two consumer routes:
right-click selects a speaker without acting, and Go carries the walker
through the Kotar farewell, the explicit L1_2 exit and the priest page.
"""
import io
import json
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

import placed_terminal  # noqa: E402
from replay.input_play import journey_map_marker_hit, main  # noqa: E402

FIXTURES = os.path.join(ROOT, 'tests', 'fixtures', 'skirmish')
DOOR_SAVE = os.path.join(FIXTURES, 'door-l1_3-slot.sav')
MANIFEST_DIR = os.path.join(ROOT, 'runs', 'journey-map-acceptance')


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

def contains(box, x, y):
    return box[0] <= x <= box[2] and box[1] <= y <= box[3]


def image_geometry(label):
    """The installed map image and the offset the production handler computes."""
    name = str(label.cget('image'))
    width = int(label.tk.call('image', 'width', name))
    height = int(label.tk.call('image', 'height', name))
    offset_x = max(0, (label.winfo_width() - width) // 2)
    offset_y = max(0, (label.winfo_height() - height) // 2)
    return name, width, height, offset_x, offset_y


def widget_point(label, point):
    """Translate image coordinates to the label coordinates a click delivers.

    The exact same offset rule as `journey_marker_select`: the image is
    centred in the label, so a withdrawn label with a requested size larger
    than the image has a positive offset.
    """
    _name, width, height, offset_x, offset_y = image_geometry(label)
    x, y = point
    assert 0 <= x < width and 0 <= y < height, (x, y, width, height)
    return x + offset_x, y + offset_y


def image_color(label, point):
    name, *_ = image_geometry(label)
    return tuple(int(v) for v in
                 label.tk.call(name, 'get', point[0], point[1]))


def marker_of(markers, kind, **fields):
    return next(marker for marker in markers
                if marker['kind'] == kind
                and all(marker.get(key) == value
                        for key, value in fields.items()))


def clear_icon_point(marker, markers):
    """A pixel of the icon outside every other icon and every caption."""
    for x in range(marker['box'][0], marker['box'][2] + 1):
        for y in range(marker['box'][1], marker['box'][3] + 1):
            if any(other is not marker
                   and (contains(other['box'], x, y)
                        or (other.get('label_box')
                            and contains(other['label_box'], x, y)))
                   for other in markers):
                continue
            return x, y
    raise AssertionError('no open icon pixel for %r' % (marker.get('label'),))


def caption_point(marker, markers):
    """A pixel of the caption outside all icons and all other captions."""
    own = next(index for index, other in enumerate(markers)
               if other is marker)
    box = marker['label_box']
    for x in range(box[0], box[2] + 1):
        for y in range(box[1], box[3] + 1):
            if any(contains(other['box'], x, y) for other in markers):
                continue
            covering = [index for index, other in enumerate(markers)
                        if other.get('label_box')
                        and contains(other['label_box'], x, y)]
            if covering == [own]:
                return x, y
    raise AssertionError('no caption-only pixel for %r'
                         % (marker.get('label'),))


def overlap_point(left_box, right_box, markers, ignore=()):
    """A pixel inside both boxes and no other marker box or caption."""
    x0 = max(left_box[0], right_box[0])
    y0 = max(left_box[1], right_box[1])
    x1 = min(left_box[2], right_box[2])
    y1 = min(left_box[3], right_box[3])
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            if any(not any(other is ignored for ignored in ignore)
                   and (contains(other['box'], x, y)
                        or (other.get('label_box')
                            and contains(other['label_box'], x, y)))
                   for other in markers):
                continue
            return x, y
    return None


EARNED_KEYS = ('committed', 'requests', 'owner', 'script_owners', 'party',
               'diary_roots', 'diary_pending', 'diary_rows')


def freeze(session):
    """Read the installed session's earned and identity fields, read-only."""
    out = io.StringIO()
    session.print_inspect(out)
    data = json.loads(out.getvalue())
    diary = data['calculated_diary'] or {}
    walker = data['walker'] or {}
    return {
        'committed': data['committed_overrides'],
        'requests': data['quest_requests'],
        'owner': data['current_owner'],
        'script_owners': data['script_owners'],
        'party': data['party'],
        'diary_roots': [root['key'] for root in diary.get('roots', [])],
        'diary_pending': [row['key'] for row in diary.get('pending', [])],
        'diary_rows': len(data['calculated_diary_rows']),
        'walker': [walker.get('level'), walker.get('x'), walker.get('y')],
        'page': data['page'],
    }


def earned_core(view):
    """Earned fields that travel does not author (the diary has its own
    equality assertions)."""
    return {key: view[key] for key in EARNED_KEYS
            if not key.startswith('diary')}


def earned(view):
    return {key: view[key] for key in EARNED_KEYS}


def summary(view):
    """A compact manifest form of a frozen view."""
    owner = view['owner'] or {}
    return {
        'committed': view['committed'],
        'request_references': [row['reference'] for row in view['requests']],
        'owner_person': owner.get('person_name'),
        'owner_world_level': owner.get('world_level'),
        'owner_items': [(row['item_reference'], row['amount'])
                        for row in owner.get('items', ())],
        'script_owners': {person: len(rows)
                          for person, rows in (view['script_owners'] or {}).items()},
        'party': len(view['party'] or ()),
        'diary_roots': view['diary_roots'],
        'diary_rows': view['diary_rows'],
        'walker': view['walker'],
        'page': view['page'],
    }


class HiddenJourney:
    """The production Journey launcher in a withdrawn Tk, one driver call."""

    def __init__(self, geometry='1440x1040'):
        self.errors = []
        self.sessions = []
        self.geometry = geometry

    def run(self, driver):
        errors = self.errors
        sessions = self.sessions
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            sessions.append(session)
            return session

        real_top = tkinter.Toplevel
        geometry = self.geometry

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
                self.geometry(geometry)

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
                mock.patch.object(tkinter, 'Toplevel', HiddenTop), \
                mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                                  capture_session):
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


    # -- RE-C599 r2: all three targets selected directly on the map ----------
    def _label(self, panel):
        return next(w for w in widgets(panel)
                    if w.winfo_class() == 'Label'
                    and str(w.bind('<Button-3>')))

    def _hidden(self, root):
        for widget in widgets(root):
            if isinstance(widget, (tkinter.Tk, tkinter.Toplevel)):
                self.assertFalse(widget.winfo_ismapped(), widget)

    def _send_image(self, root, panel, point, sequence='<Button-3>',
                    update=True):
        label = self._label(panel)
        x, y = widget_point(label, point)
        send(label, sequence, x, y)
        if update:
            root.update()
        return x, y, image_geometry(label)[3:]

    def _inspect(self, session):
        out = io.StringIO()
        session.print_inspect(out)
        return json.loads(out.getvalue())

    def _diary(self, session):
        """The ACTUAL diary roots/pending and every calculated row."""
        data = self._inspect(session)
        diary = data['calculated_diary'] or {}
        return {'roots': [root['key'] for root in diary.get('roots', [])],
                'pending': [row['key'] for row in diary.get('pending', [])],
                'rows': data['calculated_diary_rows']}

    def _reply_by_key(self, root, panel, session, key, data):
        keys = list(session.view['selectable_keys'])
        self.assertIn(key, keys)
        buttons = numbered_replies(panel)
        self.assertEqual(len(buttons), len(keys))
        ordinal = keys.index(key)
        text = text_of(buttons[ordinal])
        self.assertTrue(text.startswith('%d. ' % (ordinal + 1)), text)
        data['replies'].append({'key': key, 'button_index': ordinal,
                                'button': text[:60]})
        buttons[ordinal].invoke()
        root.update()
        return None if session.view is None else session.view['phrase_key']

    def _wait_page(self, root, session, page, timeout=120.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            root.update()
            if session.view is not None and (
                    page is None or session.view.get('phrase_key') == page):
                return
            time.sleep(0.005)
        self.fail('page %r not reached: %r'
                  % (page, None if session.view is None
                     else session.view.get('phrase_key')))

    def _actor_combo(self, panel):
        return next(w for w in widgets(panel)
                    if w.winfo_class() == 'TCombobox'
                    and not any('entry=' in str(v) for v in w['values']))

    def _exit_combo(self, panel):
        return next(w for w in widgets(panel)
                    if w.winfo_class() == 'TCombobox'
                    and any('entry=' in str(v) for v in w['values']))

    def _status(self, panel):
        return text_of(panel.journey_status)

    def test_map_route_farewell_exit_priest(self):
        """Kotar, the L1_2 exit and the priest chosen on the map, one panel."""
        runner = HiddenJourney()
        data = {'steps': [], 'pages': [], 'replies': [], 'refusals': []}
        frozen = {}

        def driver(root):
            panel = self._panel(root)
            session = runner.sessions[0]
            status = panel.journey_status
            label = self._label(panel)
            name, width, height = image_geometry(label)[:3]
            data['image'] = [name, width, height]
            # a different initial selection: the guardian icon, not Kotar
            markers = list(panel.journey_markers)
            guardian = marker_of(markers, 'actor',
                                 person_id='L1_2.P134_Svetlograd_Guardian')
            self._send_image(root, panel, clear_icon_point(guardian, markers))
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             'L1_2.P134_Svetlograd_Guardian')
            data['initial_selection'] = panel.journey_actor_choice

            # Kotar through the registered right-click binding
            kotar = marker_of(markers, 'actor', person_id='L1_3.P1_Kotar')
            self.assertIn((255, 170, 40),
                          [image_color(label, corner) for corner in
                           ((kotar['box'][0], kotar['box'][1]),
                            (kotar['box'][2], kotar['box'][3]))])
            before = freeze(session)
            motion_before = getattr(panel, 'journey_motion', None)
            exit_before = panel.journey_exit_choice
            point = clear_icon_point(kotar, markers)
            x, y, offset = self._send_image(root, panel, point)
            choice = panel.journey_actor_choice
            rows = session.speaker_rows()
            row_index = next(i for i, row in enumerate(rows)
                             if row['person_id'] == 'L1_3.P1_Kotar'
                             and list(row['position']) == [284, 68])
            combo = self._actor_combo(panel)
            displayed = str(combo.get())
            self.assertEqual(combo.current(), row_index)
            self.assertEqual(displayed, str(combo['values'][row_index]))
            self.assertIn('284,68', displayed)
            self.assertIn('Верховный Жрец Котар', displayed)
            self.assertIn('L1_3.P1_Kotar', displayed)
            self.assertEqual(choice, {'person_id': 'L1_3.P1_Kotar',
                                      'position': [284, 68]})
            self.assertIn('Journey actor selected', text_of(status))
            self.assertIn('(284, 68)', text_of(status))
            data['steps'].append({
                'action': 'rclick-kotar', 'image_point': list(point),
                'widget_point': [x, y], 'offset': list(offset),
                'choice': choice, 'combo_index': row_index,
                'combo_row': displayed, 'source_row': {
                    key: rows[row_index][key] for key in
                    ('person_id', 'position', 'display_name')}})
            # a repeat keeps the same selection and changes nothing
            self._send_image(root, panel, point)
            self.assertEqual(panel.journey_actor_choice, choice)
            self.assertEqual(combo.current(), row_index)
            self.assertEqual(str(combo.get()), displayed)
            # no motion, page, exit change or reward change before Go
            self.assertIs(getattr(panel, 'journey_motion', None), motion_before)
            self.assertIsNone(session.view)
            self.assertEqual(panel.journey_exit_choice, exit_before)
            self.assertEqual(earned(freeze(session)), earned(before))

            # Go walks to Kotar and opens 16546
            button(panel, 'Go to selected actor').invoke()
            root.update()
            self.assertEqual(session.view['phrase_key'], 16546)
            data['pages'].append(16546)
            # an open page refuses a map selection and keeps the choices
            exit_marker = marker_of(panel.journey_markers, 'exit',
                                    script='tg_exit_L1_2.scr')
            self._send_image(root, panel, clear_icon_point(
                exit_marker, panel.journey_markers))
            self.assertIn('dismiss the open page first', text_of(status))
            self.assertIsNone(panel.journey_exit_choice)
            data['refusals'].append({'action': 'select while page open',
                                     'status': text_of(status)})
            self.assertEqual(session.view['phrase_key'], 16546)
            # the offered replies by their keys and live button indices
            self.assertEqual(self._reply_by_key(root, panel, session,
                                                13649, data), 12711)
            data['pages'].append(12711)
            self.assertEqual(self._reply_by_key(root, panel, session,
                                                15021, data), 15151)
            data['pages'].append(15151)
            self.assertEqual(self._reply_by_key(root, panel, session,
                                                13699, data), None)
            data['pages'].append(None)

            after_kotar = freeze(session)
            frozen['after_kotar'] = after_kotar
            data['after_kotar'] = summary(after_kotar)
            self.assertEqual(after_kotar['committed'].get('Kotar_povtor'), 1.0)
            self.assertEqual(session.hero_owner.current_owner
                             .count_reference(1019), 1)
            self.assertEqual(
                [row['reference'] for row in session._inventory_rows()
                 if row['reference'] == 1019], [1019])
            self.assertEqual(after_kotar['diary_roots'], [482])
            self.assertGreater(after_kotar['diary_rows'], 0)
            self.assertEqual([(row['reference'], row.get('stage_reference'))
                              for row in after_kotar['requests']],
                             [('road', None), ('road', 'road_1')])
            owner = after_kotar['owner']
            self.assertEqual(owner['person_name'], 'Hero')
            self.assertIn('world_level', owner)
            owned = [(row['item_reference'], row['amount'])
                     for row in owner['items']]
            self.assertEqual([row for row in owned if row[0] == 1019],
                             [(1019, 1)])
            self.assertIn((812, 1000), owned)
            self.assertIn('script_owners', after_kotar)

            button(panel, 'Inventory').invoke()
            root.update()
            listing = []
            for widget in widgets(root):
                if widget.winfo_class() == 'Listbox':
                    listing.extend(str(value) for value in widget.get(0, 'end'))
            data['inventory'] = listing
            bracelet = [line for line in listing if 'Браслет Алдана' in line]
            self.assertEqual(len(bracelet), 1, listing)
            self.assertIn('x1', bracelet[0])
            self.assertTrue(any('Деньги' in line and 'x1000' in line
                                for line in listing), listing)
            button(panel, 'Journal').invoke()
            root.update()
            journal = '\n'.join(
                widget.get('1.0', 'end') for widget in widgets(root)
                if widget.winfo_class() == 'Text')
            data['journal'] = journal[:400]
            self.assertIn('Дорога в Марвию', journal)
            self.assertIn('11.05.1124', journal)
            self._hidden(root)

            # the L1_2 exit selected on the map: no travel before Take
            markers = panel.journey_markers
            exit_marker = marker_of(markers, 'exit', script='tg_exit_L1_2.scr')
            self.assertIn((70, 210, 235),
                          [image_color(label, corner) for corner in
                           ((exit_marker['box'][0], exit_marker['box'][1]),
                            (exit_marker['box'][2], exit_marker['box'][3]))])
            actor_before = dict(panel.journey_actor_choice)
            level_before = session.level
            walker_before = (session.walker.x, session.walker.y)
            point = clear_icon_point(exit_marker, markers)
            x, y, offset = self._send_image(root, panel, point)
            choice = panel.journey_exit_choice
            exit_rows = session.exit_rows()
            exit_index = next(i for i, row in enumerate(exit_rows)
                              if row['script'] == 'tg_exit_L1_2.scr')
            exit_row = exit_rows[exit_index]
            exit_combo = self._exit_combo(panel)
            self.assertEqual(choice['script'], exit_row['script'])
            self.assertEqual(choice['target'], exit_row['target'])
            self.assertEqual(choice['entry_token'], exit_row['entry_token'])
            self.assertEqual(choice['command'], exit_row['command'])
            self.assertEqual(exit_combo.current(), exit_index)
            self.assertIn('tg_exit_L1_2', str(exit_combo.get()))
            self.assertIn('Journey exit selected', text_of(status))
            self.assertEqual(panel.journey_actor_choice, actor_before)
            self.assertEqual(session.level, level_before)
            self.assertEqual((session.walker.x, session.walker.y),
                             walker_before)
            self.assertIsNone(session.view)
            data['steps'].append({
                'action': 'rclick-exit', 'image_point': list(point),
                'widget_point': [x, y], 'offset': list(offset),
                'choice': {key: choice[key] for key in
                           ('script', 'target', 'entry_token')},
                'combo_index': exit_index,
                'combo_row': str(exit_combo.get())})

            # Take is a transition, not a walk: the walker jumps in one update
            motion = getattr(panel, 'journey_motion', None)
            motion_index = None if motion is None else motion.get('index')
            button(panel, 'Take selected exit').invoke()
            root.update()
            self.assertEqual(session.level, 'l1_2')
            self.assertEqual((session.walker.x, session.walker.y),
                             (3714, 463))
            self.assertIn('x=3714 y=463', text_of(status))
            self.assertIsNone(panel.journey_actor_choice)
            self.assertIs(getattr(panel, 'journey_motion', None), motion)
            if motion is not None:
                self.assertEqual(motion.get('index'), motion_index)
            arrival = freeze(session)
            frozen['arrival'] = arrival
            data['arrival'] = summary(arrival)
            self.assertEqual(arrival['walker'], ['l1_2', 3714, 463])
            self.assertEqual(earned(arrival), earned(after_kotar))
            self._hidden(root)

            # the priest caption, outside every icon
            markers = panel.journey_markers
            priest = marker_of(markers, 'actor',
                               person_id='L0.P741_priest1')
            point = caption_point(priest, markers)
            self.assertEqual(journey_map_marker_hit(markers, *point),
                             (priest, None))
            motion_before = getattr(panel, 'journey_motion', None)
            x, y, offset = self._send_image(root, panel, point)
            self.assertEqual(panel.journey_actor_choice,
                             {'person_id': 'L0.P741_priest1',
                              'position': list(priest['position'])})
            self.assertIs(getattr(panel, 'journey_motion', None), motion_before)
            self.assertIsNone(session.view)
            data['steps'].append({
                'action': 'rclick-priest-caption', 'image_point': list(point),
                'widget_point': [x, y], 'offset': list(offset),
                'choice': panel.journey_actor_choice})
            button(panel, 'Go to selected actor').invoke()
            root.update()
            motion = panel.journey_motion
            self.assertEqual(motion['kind'], 'actor')
            self.assertEqual(motion['person_id'], 'L0.P741_priest1')
            self.assertGreater(len(motion['steps']), 0)
            data['priest_steps'] = len(motion['steps'])
            self._wait_page(root, session, 5224)
            data['pages'].append(5224)
            self.assertEqual(list(session.view['selectable_keys']), [568])
            self.assertEqual(self._reply_by_key(root, panel, session,
                                               568, data), None)
            data['pages'].append(None)
            after_priest = freeze(session)
            frozen['after_priest'] = after_priest
            data['after_priest'] = summary(after_priest)
            self.assertEqual(earned(after_priest), earned(after_kotar))
            self.assertEqual(session.hero_owner.current_owner
                             .count_reference(1019), 1)
            self._hidden(root)

        # no journey audio in the acceptance run
        with mock.patch.dict(os.environ, {'ZLATO2RE_JOURNEY_AUDIO': '0'}):
            runner.run(driver)
        self.assertEqual(runner.errors, [])

        # the retained list path as the control for the earned fields
        control = HiddenJourney()
        control_data = {}

        def control_driver(root):
            panel = self._panel(root)
            session = control.sessions[0]
            combo = self._actor_combo(panel)
            index = next(i for i, value in enumerate(combo['values'])
                         if 'L1_3.P1_Kotar' in str(value))
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            root.update()
            button(panel, 'Go to selected actor').invoke()
            root.update()
            for key in (13649, 15021, 13699):
                keys = list(session.view['selectable_keys'])
                numbered_replies(panel)[keys.index(key)].invoke()
                root.update()
            control_data['after_kotar'] = freeze(session)
            exit_combo = self._exit_combo(panel)
            index = next(i for i, value in enumerate(exit_combo['values'])
                         if 'tg_exit_L1_2' in str(value))
            exit_combo.current(index)
            exit_combo.event_generate('<<ComboboxSelected>>')
            root.update()
            button(panel, 'Take selected exit').invoke()
            root.update()
            control_data['arrival'] = freeze(session)
            combo = self._actor_combo(panel)
            index = next(i for i, value in enumerate(combo['values'])
                         if 'P741_priest1' in str(value))
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            root.update()
            button(panel, 'Go to selected actor').invoke()
            root.update()
            self._wait_page(root, session, 5224)
            numbered_replies(panel)[0].invoke()
            root.update()
            control_data['after_priest'] = freeze(session)

        with mock.patch.dict(os.environ, {'ZLATO2RE_JOURNEY_AUDIO': '0'}):
            control.run(control_driver)
        self.assertEqual(control.errors, [])
        for stage in ('after_kotar', 'arrival', 'after_priest'):
            self.assertEqual(earned(control_data[stage]),
                             earned(frozen[stage]), stage)
        os.makedirs(MANIFEST_DIR, exist_ok=True)
        with open(os.path.join(MANIFEST_DIR, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'route': 'map right-click only',
                       'control': 'retained combo path',
                       'earned_equal_across_paths': True,
                       **data}, stream, ensure_ascii=False, indent=2,
                      default=list)

    def test_refused_click_preserves_the_scheduled_walk(self):
        """A refused different-actor click keeps the live walk, and the SAME
        walk opens 5224/568 with no second Go at both window sizes; the
        direct left-click retarget is the control. The diary rows are
        compared at farewell, arrival, priest open and close."""
        for geometry in ('1440x1040', '1280x720'):
            with self.subTest(geometry=geometry):
                self._refused_click_preserves_the_scheduled_walk(geometry)

    def _refused_click_preserves_the_scheduled_walk(self, geometry):
        runner = HiddenJourney(geometry)
        data = {'geometry': geometry}

        def sample(panel, session, motion):
            return {
                'motion_object': id(motion),
                'index': motion.get('index'),
                'after_id': motion.get('after_id'),
                'token': motion.get('token'),
                'state': motion.get('state'),
                'kind': motion.get('kind'),
                'person_id': motion.get('person_id'),
                'walker': [session.walker.x, session.walker.y],
                'actor_choice': dict(panel.journey_actor_choice or {}),
                'exit_choice': panel.journey_exit_choice,
                'actor_combo': str(self._actor_combo(panel).get()),
                'page': (None if session.view is None
                         else session.view.get('phrase_key')),
                'image': str(self._label(panel).cget('image')),
            }

        def to_l12(root, panel, session):
            markers = list(panel.journey_markers)
            kotar = marker_of(markers, 'actor', person_id='L1_3.P1_Kotar')
            self._send_image(root, panel, clear_icon_point(kotar, markers))
            button(panel, 'Go to selected actor').invoke()
            root.update()
            self._wait_page(root, session, 16546)
            for key in (13649, 15021, 13699):
                keys = list(session.view['selectable_keys'])
                numbered_replies(panel)[keys.index(key)].invoke()
                root.update()
            exit_marker = marker_of(panel.journey_markers, 'exit',
                                    script='tg_exit_L1_2.scr')
            self._send_image(root, panel,
                             clear_icon_point(exit_marker,
                                              panel.journey_markers))
            button(panel, 'Take selected exit').invoke()
            root.update()
            self.assertEqual(session.level, 'l1_2')

        def driver(root):
            panel = self._panel(root)
            session = runner.sessions[0]
            data['before'] = self._diary(session)
            to_l12(root, panel, session)
            data['farewell'] = self._diary(session)
            data['arrival'] = self._diary(session)
            # the priest walk by right-click + Go
            markers = list(panel.journey_markers)
            priest = marker_of(markers, 'actor', person_id='L0.P741_priest1')
            self._send_image(root, panel, caption_point(priest, markers))
            button(panel, 'Go to selected actor').invoke()
            root.update()
            motion = panel.journey_motion
            self.assertEqual(motion['kind'], 'actor')
            self.assertEqual(motion['person_id'], 'L0.P741_priest1')
            before = sample(panel, session, motion)
            # a right-click on ANOTHER actor is refused while walking; it is
            # sent without an update so no timer can advance the walk
            markers = list(panel.journey_markers)
            other = next(marker for marker in markers
                         if marker['kind'] == 'actor'
                         and marker['person_id'] != 'L0.P741_priest1')
            self._send_image(root, panel,
                             clear_icon_point(other, markers),
                             update=False)
            self.assertIn('stop the active ground route first',
                          text_of(panel.journey_status))
            after = sample(panel, session, motion)
            self.assertEqual(before, after)
            data['refused'] = {'status': text_of(panel.journey_status)[:160],
                               'before': before, 'after': after}
            data['mid'] = self._diary(session)
            # the direct left-click on the SAME priest is the control: the
            # hit is real, the guard refuses it too and the walk is kept
            markers = list(panel.journey_markers)
            priest = marker_of(markers, 'actor', person_id='L0.P741_priest1')
            self._send_image(root, panel, caption_point(priest, markers),
                             sequence='<Button-1>', update=False)
            self.assertIn('stop the active route first',
                          text_of(panel.journey_status))
            self.assertEqual(sample(panel, session, motion), before)
            data['left_click_control'] = {
                'status': text_of(panel.journey_status)[:160],
                'same_object': panel.journey_motion is motion}
            # no second Go: the SAME timer chain follows the original
            # walk to the page; the journal samples every update
            data['earned_farewell'] = earned_core(freeze(session))
            journal = []
            observed = set()

            def after_pending(value):
                try:
                    return bool(root.tk.call('after', 'info', value))
                except tkinter.TclError:
                    return False

            deadline = time.monotonic() + 240.0
            while time.monotonic() < deadline:
                root.update()
                current = panel.journey_motion
                after_id = None if current is None else current.get('after_id')
                if after_id is not None:
                    observed.add(after_id)
                entry = [current is motion,
                         None if current is None else current.get('index'),
                         after_id,
                         None if current is None else current.get('state'),
                         0]
                if not journal or journal[-1][:4] != entry[:4]:
                    # one pending journey callback at most: a
                    # retired token is never registered again
                    entry[4] = sum(1 for value in observed
                                   if after_pending(value))
                    journal.append(entry)
                if (session.view is not None
                        and session.view.get('phrase_key') == 5224):
                    break
                time.sleep(0.005)
            data['journal'] = journal
            data['motion_events'] = list(motion['events'])
            data['motion_steps'] = len(motion['steps'])
            data['motion_final'] = {'index': motion.get('index'),
                                    'state': motion.get('state'),
                                    'chunk': motion.get('chunk', 1),
                                    'after_id': motion.get('after_id')}
            self._wait_page(root, session, 5224)
            data['priest_open'] = self._diary(session)
            data['earned_open'] = earned_core(freeze(session))
            self.assertEqual(list(session.view['selectable_keys']), [568])
            numbered_replies(panel)[0].invoke()
            root.update()
            data['priest_close'] = self._diary(session)
            data['priest_close_page'] = (None if session.view is None
                                         else session.view.get('phrase_key'))
            # the direct left-click route to the same page, from idle
            markers = list(panel.journey_markers)
            priest = marker_of(markers, 'actor', person_id='L0.P741_priest1')
            self._send_image(root, panel, caption_point(priest, markers),
                             sequence='<Button-1>')
            control_motion = panel.journey_motion
            self.assertEqual(control_motion.get('kind'), 'actor')
            self.assertEqual(control_motion.get('person_id'),
                             'L0.P741_priest1')
            self._wait_page(root, session, 5224)
            data['left_priest_open'] = self._diary(session)
            self.assertEqual(list(session.view['selectable_keys']), [568])
            numbered_replies(panel)[0].invoke()
            root.update()
            data['left_priest_close'] = self._diary(session)
            self._hidden(root)

        with mock.patch.dict(os.environ, {'ZLATO2RE_JOURNEY_AUDIO': '0'}):
            runner.run(driver)
        self.assertEqual(runner.errors, [])
        # the refused click moved no scheduled field at all
        for key in ('motion_object', 'index', 'after_id', 'token', 'state',
                    'kind', 'person_id', 'walker', 'actor_choice',
                    'exit_choice', 'actor_combo', 'page', 'image'):
            self.assertEqual(data['refused']['before'][key],
                             data['refused']['after'][key], key)
        self.assertIsNotNone(data['refused']['before']['after_id'])
        self.assertTrue(data['left_click_control']['same_object'])
        # the diary rows are actual rows, equal across the stages that do
        # not author new entries, and the priest close adds none
        self.assertEqual(data['farewell'], data['arrival'])
        self.assertEqual(data['farewell'], data['priest_open'])
        self.assertEqual(data['farewell'], data['priest_close'])
        # travel itself leaves the diary unchanged: rows present before
        # travel and at arrival must also be present mid-walk and at the page
        # (2732 sampled only from arrival onward)
        # measured shape: the diary is empty before the walk, one row
        # loads during it and stays equal at arrival, page open and close
        # (2732 sampled only from arrival onward)
        self.assertEqual(data['before']['rows'], [])
        self.assertEqual(data['before']['roots'], [])
        self.assertEqual(data['mid']['rows'], data['arrival']['rows'])
        self.assertEqual(data['mid']['rows'], data['priest_open']['rows'])
        self.assertEqual(data['mid']['rows'], data['priest_close']['rows'])
        self.assertEqual(data['mid']['roots'], data['arrival']['roots'])
        self.assertEqual(data['mid']['pending'], data['arrival']['pending'])
        # the priest page 5224 is closed, not merely re-rendered
        self.assertNotEqual(data['priest_close_page'], 5224)
        # no second Go: one contiguous run, every step exactly once, one
        # live token at a time, and no failure event
        journal = data['journal']
        self.assertTrue(journal)
        self.assertTrue(all(entry[0] for entry in journal))
        indexes = [entry[1] for entry in journal if entry[1] is not None]
        self.assertTrue(indexes)
        self.assertEqual(indexes, sorted(set(indexes)))
        # one firing advances exactly its chunk; only the last may be
        # partial - the events below prove every step ran exactly once
        chunk = data['motion_final']['chunk']
        deltas = [b - a for a, b in zip(indexes, indexes[1:])]
        self.assertTrue(all(delta == chunk for delta in deltas[:-1]), deltas)
        self.assertEqual(indexes[-1], data['motion_steps'])
        after_ids = []
        for entry in journal:
            value = entry[2]
            if value is None or (after_ids and after_ids[-1] == value):
                continue
            self.assertNotIn(value, after_ids)
            after_ids.append(value)
        self.assertLessEqual(max(entry[4] for entry in journal), 1)
        steps = [event for event in data['motion_events']
                 if event['event'] == 'step']
        self.assertEqual([event['index'] for event in steps],
                         list(range(1, data['motion_steps'] + 1)))
        self.assertEqual([event for event in data['motion_events']
                          if event['event'] in ('failure',
                                                'presentation_refused',
                                                'stopped_mismatch')], [])
        self.assertEqual(data['motion_final']['index'], data['motion_steps'])
        # the earned Kotar result survives the walk and the priest page
        self.assertEqual(data['earned_farewell'], data['earned_open'])
        # the direct left-click route reaches the same state
        self.assertEqual(data['farewell'], data['left_priest_open'])
        self.assertEqual(data['farewell'], data['left_priest_close'])
        self.assertTrue(data['priest_open']['rows'])
        with open(os.path.join(MANIFEST_DIR,
                               'joined-acceptance-%s.json' % geometry), 'w',
                  encoding='utf-8') as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2,
                      default=list)

    def test_live_timer_and_second_go(self):
        """The same priest walk without a further Go: the live after timer is
        registered across firings, the earned/Diary state is sampled before
        travel, mid-walk and at arrival, and a second Go is either refused or
        replaces the walk with the old timer retired."""
        runner = HiddenJourney()
        data = {}

        def registered(root, after_id):
            if after_id is None:
                return None
            try:
                return str(root.tk.call('after', 'info', after_id))
            except tkinter.TclError:
                return None

        def driver(root):
            panel = self._panel(root)
            session = runner.sessions[0]
            markers = list(panel.journey_markers)
            kotar = marker_of(markers, 'actor', person_id='L1_3.P1_Kotar')
            self._send_image(root, panel, clear_icon_point(kotar, markers))
            button(panel, 'Go to selected actor').invoke()
            root.update()
            self._wait_page(root, session, 16546)
            for key in (13649, 15021, 13699):
                keys = list(session.view['selectable_keys'])
                numbered_replies(panel)[keys.index(key)].invoke()
                root.update()
            exit_marker = marker_of(panel.journey_markers, 'exit',
                                    script='tg_exit_L1_2.scr')
            self._send_image(root, panel,
                             clear_icon_point(exit_marker,
                                              panel.journey_markers))
            button(panel, 'Take selected exit').invoke()
            root.update()
            self.assertEqual(session.level, 'l1_2')
            data['arrival'] = self._diary(session)

            markers = list(panel.journey_markers)
            priest = marker_of(markers, 'actor', person_id='L0.P741_priest1')
            self._send_image(root, panel, caption_point(priest, markers))
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             'L0.P741_priest1')
            data['before_go'] = self._diary(session)
            button(panel, 'Go to selected actor').invoke()
            root.update()
            motion = panel.journey_motion
            self.assertEqual(motion['kind'], 'actor')
            first_id = motion['after_id']
            index0 = motion['index']
            self.assertIsNotNone(registered(root, first_id))
            data['before_walk'] = {'diary': self._diary(session),
                                   'index': index0, 'after_id': first_id,
                                   'walker': [session.walker.x,
                                              session.walker.y]}
            # one tick fires: the same motion advances and reschedules
            deadline = time.monotonic() + 20.0
            while time.monotonic() < deadline:
                root.update()
                if motion['index'] != index0:
                    break
                time.sleep(0.005)
            self.assertNotEqual(motion['index'], index0)
            self.assertIs(panel.journey_motion, motion)
            second_id = motion['after_id']
            self.assertNotEqual(second_id, first_id)
            self.assertIsNone(registered(root, first_id))
            self.assertIsNotNone(registered(root, second_id))
            data['mid_walk'] = {'diary': self._diary(session),
                                'index': motion['index'],
                                'after_id': second_id,
                                'walker': [session.walker.x,
                                           session.walker.y]}
            self.assertEqual(data['mid_walk']['diary'],
                             data['before_walk']['diary'])
            # a second Go during the walk: refused or a replacement whose
            # old timer is retired
            button(panel, 'Go to selected actor').invoke()
            root.update()
            after_go = panel.journey_motion
            if after_go is motion:
                data['second_go'] = {'branch': 'kept',
                                     'after_id': motion['after_id'],
                                     'status': text_of(panel.journey_status)[:160]}
                self.assertIsNotNone(registered(root, motion['after_id']))
            else:
                data['second_go'] = {
                    'branch': 'replaced', 'old_id': second_id,
                    'new_id': after_go['after_id'],
                    'old_registered': registered(root, second_id),
                    'new_registered': bool(registered(root,
                                                      after_go['after_id'])),
                    'status': text_of(panel.journey_status)[:160]}
                self.assertIsNone(registered(root, second_id))
                self.assertIsNotNone(registered(root, after_go['after_id']))
            self._wait_page(root, session, 5224)
            data['priest_open'] = self._diary(session)
            self.assertEqual(list(session.view['selectable_keys']), [568])
            numbered_replies(panel)[0].invoke()
            root.update()
            data['priest_close'] = self._diary(session)
            self.assertIsNone(session.view)
            self._hidden(root)

        with mock.patch.dict(os.environ, {'ZLATO2RE_JOURNEY_AUDIO': '0'}):
            runner.run(driver)
        self.assertEqual(runner.errors, [])
        # the walk rescheduled exactly once per firing and stayed one motion
        self.assertEqual(data['before_walk']['diary'], data['arrival'])
        self.assertEqual(data['mid_walk']['diary'], data['arrival'])
        self.assertEqual(data['priest_open'], data['arrival'])
        self.assertEqual(data['priest_close'], data['arrival'])
        self.assertIn(data['second_go']['branch'], ('kept', 'replaced'))
        with open(os.path.join(MANIFEST_DIR, 'live-timer-second-go.json'),
                  'w', encoding='utf-8') as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2,
                      default=list)

    def test_direct_left_click_route(self):
        """The left click alone acts at both supported window sizes."""
        for geometry in ('1440x1040', '1280x720'):
            with self.subTest(geometry=geometry):
                self._direct_left_click_route(geometry)

    def _direct_left_click_route(self, geometry):
        runner = HiddenJourney(geometry)
        data = {}

        def driver(root):
            panel = self._panel(root)
            session = runner.sessions[0]
            markers = list(panel.journey_markers)
            kotar = marker_of(markers, 'actor', person_id='L1_3.P1_Kotar')
            self._send_image(root, panel, clear_icon_point(kotar, markers),
                             sequence='<Button-1>')
            self._wait_page(root, session, 16546)
            for key in (13649, 15021, 13699):
                keys = list(session.view['selectable_keys'])
                numbered_replies(panel)[keys.index(key)].invoke()
                root.update()
            exit_marker = marker_of(panel.journey_markers, 'exit',
                                    script='tg_exit_L1_2.scr')
            self._send_image(root, panel,
                             clear_icon_point(exit_marker,
                                              panel.journey_markers),
                             sequence='<Button-1>')
            deadline = time.monotonic() + 120.0
            while time.monotonic() < deadline and session.level != 'l1_2':
                root.update()
                time.sleep(0.005)
            self.assertEqual(session.level, 'l1_2')
            data['arrival'] = self._diary(session)
            markers = list(panel.journey_markers)
            priest = marker_of(markers, 'actor', person_id='L0.P741_priest1')
            # independent counter: the Go button's own Tcl command is wrapped,
            # so a hidden Go invocation would be counted, not assumed
            go = button(panel, 'Go to selected actor')
            go_calls = []
            go_command = go.cget('command')

            def counted_go():
                go_calls.append(1)
                root.tk.call(go_command)

            go.configure(command=counted_go)
            wrapped_command = go.cget('command')
            self.assertNotEqual(wrapped_command, go_command)
            self._send_image(root, panel, caption_point(priest, markers),
                             sequence='<Button-1>')
            motion = panel.journey_motion
            self.assertEqual(motion['kind'], 'actor')
            self.assertEqual(motion['person_id'], 'L0.P741_priest1')
            data['motion'] = {'kind': motion['kind'],
                              'person_id': motion['person_id'],
                              'steps': len(motion.get('steps') or ())}
            self.assertGreater(len(motion.get('steps') or ()), 0)
            self._wait_page(root, session, 5224)
            data['priest_open'] = self._diary(session)
            self.assertEqual(list(session.view['selectable_keys']), [568])
            numbered_replies(panel)[0].invoke()
            root.update()
            data['priest_close'] = self._diary(session)
            data['page_after_close'] = (None if session.view is None
                                        else session.view.get('phrase_key'))
            self.assertIsNone(session.view)
            # the live counter and the wrapped widget are read only now,
            # after arrival, page open and close - not after the click
            data['go_calls_late'] = list(go_calls)
            data['go_widget_same_late'] = (button(panel, 'Go to selected actor')
                                          is go)
            data['go_command_preserved'] = (go.cget('command') == wrapped_command
                                             and wrapped_command != go_command)
            self._hidden(root)

        with mock.patch.dict(os.environ, {'ZLATO2RE_JOURNEY_AUDIO': '0'}):
            runner.run(driver)
        self.assertEqual(runner.errors, [])
        self.assertEqual(data['go_calls_late'], [])
        self.assertTrue(data['go_widget_same_late'])
        self.assertTrue(data['go_command_preserved'])
        self.assertNotEqual(data['page_after_close'], 5224)
        self.assertEqual(data['priest_open'], data['arrival'])
        self.assertEqual(data['priest_close'], data['arrival'])
        with open(os.path.join(MANIFEST_DIR,
                               'direct-left-click-%s.json' % geometry), 'w',
                  encoding='utf-8') as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2,
                      default=list)

    def test_map_selection_safety(self):
        """Refusals through the same controls keep a usable state."""
        runner = HiddenJourney()
        data = {'refusals': [], 'replies': []}

        def driver(root):
            panel = self._panel(root)
            session = runner.sessions[0]
            status = panel.journey_status

            def selected_point(marker, markers):
                return clear_icon_point(marker, markers)

            def refused(point, needle):
                before = freeze(session)
                motion = getattr(panel, 'journey_motion', None)
                choice = panel.journey_actor_choice
                level = session.level
                view = None if session.view is None else session.view['phrase_key']
                walker = (session.walker.x, session.walker.y)
                self._send_image(root, panel, point)
                self.assertIn(needle, text_of(status))
                self.assertEqual(panel.journey_actor_choice, choice)
                self.assertIs(getattr(panel, 'journey_motion', None), motion)
                self.assertEqual(session.level, level)
                self.assertEqual(None if session.view is None
                                 else session.view['phrase_key'], view)
                self.assertEqual((session.walker.x, session.walker.y), walker)
                self.assertEqual(earned(freeze(session)), earned(before))
                data['refusals'].append({'needle': needle,
                                         'status': text_of(status)[:160]})

            markers = list(panel.journey_markers)
            guardian = marker_of(markers, 'actor',
                                 person_id='L1_2.P134_Svetlograd_Guardian')
            self._send_image(root, panel, selected_point(guardian, markers))
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             'L1_2.P134_Svetlograd_Guardian')
            # an unavailable actor row (duplicate person id) refuses at Go
            combo = self._actor_combo(panel)
            duplicate = next(i for i, value in enumerate(combo['values'])
                             if 'L0.P744_oficer1' in str(value))
            combo.current(duplicate)
            combo.event_generate('<<ComboboxSelected>>')
            root.update()
            motion = getattr(panel, 'journey_motion', None)
            button(panel, 'Go to selected actor').invoke()
            root.update()
            self.assertIn('ambiguous in the current scene', text_of(status))
            self.assertIs(getattr(panel, 'journey_motion', None), motion)
            self.assertIsNone(session.view)
            data['refusals'].append({'needle': 'duplicate row',
                                     'status': text_of(status)[:160]})
            # a valid selection again, then the open page
            markers = list(panel.journey_markers)
            kotar = marker_of(markers, 'actor', person_id='L1_3.P1_Kotar')
            self._send_image(root, panel, selected_point(kotar, markers))
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             'L1_3.P1_Kotar')
            button(panel, 'Go to selected actor').invoke()
            root.update()
            self.assertEqual(session.view['phrase_key'], 16546)
            markers = list(panel.journey_markers)
            exit_marker = marker_of(markers, 'exit',
                                    script='tg_exit_L1_2.scr')
            refused(selected_point(exit_marker, markers),
                    'dismiss the open page first')
            self.assertIsNone(panel.journey_exit_choice)
            self.assertEqual(self._reply_by_key(root, panel, session,
                                                13649, data), 12711)
            refused(selected_point(marker_of(panel.journey_markers, 'actor',
                                             person_id='L1_3.P1_Kotar'),
                                   panel.journey_markers),
                    'dismiss the open page first')
            self.assertEqual(self._reply_by_key(root, panel, session,
                                                15021, data), 15151)
            self.assertEqual(self._reply_by_key(root, panel, session,
                                                13699, data), None)
            # the control path to L1_2, where the map is dense enough for
            # the remaining cases
            exit_combo = self._exit_combo(panel)
            index = next(i for i, value in enumerate(exit_combo['values'])
                         if 'tg_exit_L1_2' in str(value))
            exit_combo.current(index)
            exit_combo.event_generate('<<ComboboxSelected>>')
            root.update()
            button(panel, 'Take selected exit').invoke()
            root.update()
            self.assertEqual(session.level, 'l1_2')
            self.assertIsNone(panel.journey_actor_choice)

            markers = list(panel.journey_markers)
            # ambiguous icon overlap: two real icons share pixels
            ambiguous = None
            for left_index, left in enumerate(markers):
                if left['kind'] != 'actor':
                    continue
                for right in markers[left_index + 1:]:
                    if right['kind'] != 'actor':
                        continue
                    point = overlap_point(left['box'], right['box'], markers,
                                          ignore=(left, right))
                    if point is not None:
                        ambiguous = (left, right, point)
                        break
                if ambiguous is not None:
                    break
            self.assertIsNotNone(ambiguous, 'no natural icon overlap')
            left, right, point = ambiguous
            refused(point, 'ambiguous markers')
            data['ambiguous'] = {'left': left['person_id'],
                                 'right': right['person_id'],
                                 'point': list(point)}
            self._send_image(root, panel, selected_point(left, markers))
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             left['person_id'])
            # icon priority: a caption under another icon selects the icon
            priority = None
            for icon in markers:
                if icon['kind'] != 'actor':
                    continue
                for caption in markers:
                    if caption is icon or not caption.get('label_box'):
                        continue
                    point = overlap_point(icon['box'], caption['label_box'],
                                          markers, ignore=(icon, caption))
                    if point is not None:
                        priority = (icon, caption, point)
                        break
                if priority is not None:
                    break
            self.assertIsNotNone(priority, 'no natural icon/caption overlap')
            icon, caption, point = priority
            self._send_image(root, panel, point)
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             icon['person_id'])
            self.assertIn(icon['person_id'], text_of(status))
            data['priority'] = {'icon': icon['person_id'],
                                'caption': caption['person_id'],
                                'point': list(point)}
            # a one-shot speaker read failure: consumed, restored, retried
            markers = list(panel.journey_markers)
            priest = marker_of(markers, 'actor',
                               person_id='L0.P741_priest1')
            point = selected_point(priest, markers)
            real_reader = session.speaker_rows
            calls = []

            def failing_reader():
                calls.append(1)
                raise RuntimeError('injected speaker read failure')

            session.speaker_rows = failing_reader
            try:
                refused(point, 'current speakers unavailable')
            finally:
                del session.speaker_rows
            self.assertEqual(calls, [1])
            self.assertEqual(session.speaker_rows, real_reader)
            self._send_image(root, panel, point)
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             'L0.P741_priest1')
            # a stale marker position refuses and the same click recovers
            markers = list(panel.journey_markers)
            priest = marker_of(markers, 'actor',
                               person_id='L0.P741_priest1')
            point = selected_point(priest, markers)
            saved = list(priest['position'])
            priest['position'] = [0, 0]
            try:
                chose = dict(panel.journey_actor_choice)
                self._send_image(root, panel, point)
                self.assertIn('no longer current at', text_of(status))
                self.assertEqual(panel.journey_actor_choice, chose)
                data['refusals'].append({'needle': 'stale marker',
                                         'status': text_of(status)[:160]})
            finally:
                priest['position'] = saved
            self._send_image(root, panel, point)
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             'L0.P741_priest1')
            # the selector changed after the right-click: Go follows it
            markers = list(panel.journey_markers)
            other = next(marker for marker in markers
                         if marker['kind'] == 'actor'
                         and marker['person_id'] != 'L0.P741_priest1')
            self._send_image(root, panel, selected_point(other, markers))
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             other['person_id'])
            combo = self._actor_combo(panel)
            index = next(i for i, value in enumerate(combo['values'])
                         if 'L0.P741_priest1' in str(value))
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            root.update()
            button(panel, 'Go to selected actor').invoke()
            root.update()
            motion = panel.journey_motion
            self.assertEqual(motion['kind'], 'actor')
            self.assertEqual(motion['person_id'], 'L0.P741_priest1')
            # during that walk another selection is refused
            markers = list(panel.journey_markers)
            refused(selected_point(marker_of(markers, 'actor',
                                             person_id=other['person_id']),
                                   markers),
                    'stop the active ground route first')
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             'L0.P741_priest1')
            self._wait_page(root, session, 5224)
            self.assertEqual(list(session.view['selectable_keys']), [568])
            self._reply_by_key(root, panel, session, 568, data)
            # a stale choice at Go refuses, then the same Go succeeds
            markers = list(panel.journey_markers)
            priest = marker_of(markers, 'actor',
                               person_id='L0.P741_priest1')
            self._send_image(root, panel, selected_point(priest, markers))
            calls = []
            session.speaker_rows = failing_reader
            try:
                motion = getattr(panel, 'journey_motion', None)
                button(panel, 'Go to selected actor').invoke()
                root.update()
                self.assertIn('Journey actor refused', text_of(status))
                self.assertIs(getattr(panel, 'journey_motion', None), motion)
                self.assertEqual(panel.journey_actor_choice['person_id'],
                                 'L0.P741_priest1')
            finally:
                del session.speaker_rows
            self.assertEqual(calls, [1])
            button(panel, 'Go to selected actor').invoke()
            root.update()
            self._wait_page(root, session, 5224)
            self._reply_by_key(root, panel, session, 568, data)
            self._hidden(root)

        with mock.patch.dict(os.environ, {'ZLATO2RE_JOURNEY_AUDIO': '0'}):
            runner.run(driver)
        self.assertEqual(runner.errors, [])
        with open(os.path.join(MANIFEST_DIR, 'safety.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2,
                      default=list)


if __name__ == '__main__':
    unittest.main()
