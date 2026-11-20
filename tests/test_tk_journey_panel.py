"""RE-C254 gated real-Tk shared-session journey smoke."""
import ctypes
import hashlib
import io
import json
import os
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

GATE = os.environ.get('ZLATO2RE_TK_UI') == '1'


class _ProbeLastInput(ctypes.Structure):
    _fields_ = [('cbSize', ctypes.c_uint), ('dwTime', ctypes.c_uint)]


def _probe_gate(case, label):
    from automation.control_state import (ControlRefused, read_control_state,
                                           require_control_ready)
    now = read_control_state(ROOT)
    try:
        require_control_ready(now, environment='OMP')
    except ControlRefused as exc:
        case.fail('%s: control gate refused: %s' % (label, exc))
    if _KEYBOARD_BASELINE[0] is not None:
        from automation.input_gate import require_no_new_input
        try:
            require_no_new_input(_KEYBOARD_BASELINE[0], what=label)
        except Exception as exc:
            case.fail('%s: operator activity after injected keys: %s'
                      % (label, exc))
        return
    last_now = _ProbeLastInput()
    last_now.cbSize = ctypes.sizeof(last_now)
    getter = ctypes.windll.user32.GetLastInputInfo
    try:
        getter.argtypes = None
    except (AttributeError, TypeError):
        pass
    getter(ctypes.byref(last_now))
    idle_now = (ctypes.windll.kernel32.GetTickCount()
                - last_now.dwTime) / 1000.0
    if idle_now < 120.0:
        case.fail('%s: operator activity latched (idle %.1fs)'
                  % (label, idle_now))


def _make_gated_tk(case, gate, record, real_tk):
    def gated_tk(*args, **kwargs):
        gate('before Tk root creation')
        record['root_requests'] += 1
        root = real_tk(*args, **kwargs)
        record['roots'].append(root)
        case.addCleanup(_probe_cleanup, root)
        real_focus = root.focus_force

        def gated_focus(*focus_args, **focus_kwargs):
            gate('before focus_force')
            record['focus'] += 1
            return real_focus(*focus_args, **focus_kwargs)

        root.focus_force = gated_focus
        real_state = root.state

        def gated_state(*state_args, **state_kwargs):
            gate('before window state')
            record['state'] += 1
            return real_state(*state_args, **state_kwargs)

        root.state = gated_state
        return root
    return gated_tk


_ACQ_DIR = None
_KEYBOARD_BASELINE = [None]


def _choose_exit(panel, needle):
    def find(widget):
        for child in widget.winfo_children():
            if child.winfo_class() == 'TCombobox':
                values = [str(value) for value in child['values']]
                if any('exit' in value or 'tg_' in value for value in values):
                    return child
            found = find(child)
            if found is not None:
                return found
        return None
    combo = find(panel)
    if combo is None:
        raise AssertionError('journey exit selector is absent')
    values = [str(value) for value in combo['values']]
    index = next(i for i, value in enumerate(values) if needle in value)
    combo.current(index)
    combo.event_generate('<<ComboboxSelected>>')
    panel.update()
    panel.focus_force()
    panel.tk.call('focus', '-force', panel._w)
    panel.update()
    return combo


def _journey_status(panel):
    label = getattr(panel, 'journey_status', None)
    if label is not None:
        return label.cget('text')
    labels = [c for c in panel.winfo_children()
              if c.winfo_class() == 'Label']
    return _journey_status(panel)


def _wait_status(case, panel, needle, timeout=60.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        panel.update()
        if needle in _journey_status(panel):
            return
        time.sleep(0.02)
    case.fail('%r not reached; status=%r'
              % (needle, _journey_status(panel)))


def _choose_actor(panel, needle):
    def find(widget):
        for child in widget.winfo_children():
            if child.winfo_class() == 'TCombobox':
                values = [str(value) for value in child['values']]
                if not any('executable' in value or 'unavailable:' in value
                           for value in values):
                    return child
            found = find(child)
            if found is not None:
                return found
        return None
    combo = find(panel)
    if combo is None:
        raise AssertionError('journey actor selector is absent')
    values = [str(value) for value in combo['values']]
    index = next(i for i, value in enumerate(values) if needle in value)
    combo.current(index)
    combo.event_generate('<<ComboboxSelected>>')
    panel.update()
    panel.focus_force()
    panel.tk.call('focus', '-force', panel._w)
    panel.update()
    if str(panel.focus_get()) != str(panel):
        raise AssertionError('actor selector left focus on %r'
                             % (panel.focus_get(),))
    return combo


def _inventory_window(panel):
    import tkinter
    for child in panel.winfo_children():
        if child.winfo_class() != 'Toplevel':
            continue
        try:
            if 'inventory' in child.title().lower():
                return child
        except tkinter.TclError:
            pass
    return None


def _inventory_parts(panel):
    window = _inventory_window(panel)
    if window is None:
        raise AssertionError('no journey inventory window')

    def walk(widget):
        for child in widget.winfo_children():
            yield child
            yield from walk(child)
    listing = next((child for child in walk(window)
                    if child.winfo_class() == 'Listbox'), None)
    detail = next((child for child in walk(window)
                   if child.winfo_class() == 'Text'), None)
    total = next((child for child in walk(window)
                  if child.winfo_class() == 'Label'
                  and 'Carried total' in str(child.cget('text'))), None)
    if listing is None or detail is None or total is None:
        raise AssertionError('inventory widgets missing')
    return listing, detail, total


def _inventory_select_row(panel, index):
    listing, detail, _total = _inventory_parts(panel)
    listing.selection_clear(0, 'end')
    listing.selection_set(index)
    listing.event_generate('<<ListboxSelect>>')
    panel.update()
    return detail.get('1.0', 'end-1c')


def _inventory_listing(panel):
    listing, _detail, total = _inventory_parts(panel)
    return '\n'.join(listing.get(0, 'end')), total.cget('text')


def _trade_window(panel):
    import tkinter
    for child in panel.winfo_children():
        if child.winfo_class() != 'Toplevel':
            continue
        try:
            if 'trade request' in child.title().lower():
                return child
        except tkinter.TclError:
            pass
    return None


def _trade_labels(panel):
    window = _trade_window(panel)
    if window is None:
        return []

    def walk(widget):
        for child in widget.winfo_children():
            yield child
            yield from walk(child)
    return [str(child.cget('text')) for child in walk(window)
            if child.winfo_class() == 'Label']


def _journal_window(panel):
    import tkinter
    for child in panel.winfo_children():
        if child.winfo_class() != 'Toplevel':
            continue
        try:
            if 'journal' in child.title().lower():
                return child
        except tkinter.TclError:
            pass
    return None


def _journal_view_text(panel):
    window = _journal_window(panel)
    if window is None:
        raise AssertionError('no journey journal window')

    def find_text(widget):
        for child in widget.winfo_children():
            if child.winfo_class() == 'Text':
                return child.get('1.0', 'end-1c')
            found = find_text(child)
            if found is not None:
                return found
        return None
    text = find_text(window)
    if text is None:
        raise AssertionError('journal text widget missing')
    return text


def _party_window(panel):
    import tkinter
    for child in panel.winfo_children():
        if child.winfo_class() != 'Toplevel':
            continue
        try:
            if 'journey party' in child.title().lower():
                return child
        except tkinter.TclError:
            pass
    return None


def _party_view_text(panel):
    window = _party_window(panel)
    if window is None:
        raise AssertionError('no journey party window')

    def find_text(widget):
        for child in widget.winfo_children():
            if child.winfo_class() == 'Text':
                return child.get('1.0', 'end-1c')
            found = find_text(child)
            if found is not None:
                return found
        return None
    text = find_text(window)
    if text is None:
        raise AssertionError('party text widget missing')
    return text


def _capture_party(case, panel, out_dir, name, gate):
    from PIL import ImageGrab
    window = _party_window(panel)
    case.assertIsNotNone(window)
    gate('before party capture lift %s' % name)
    window.lift()
    window.attributes('-topmost', True)
    window.update_idletasks()
    window.update()
    time.sleep(0.15)
    gate('before party capture %s' % name)
    x, y = window.winfo_rootx(), window.winfo_rooty()
    w, h = window.winfo_width(), window.winfo_height()
    ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
        os.path.join(out_dir, name + '.png'))
    window.attributes('-topmost', False)


def _acquisition():
    global _ACQ_DIR
    if _ACQ_DIR is None:
        stamp = time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())
        _ACQ_DIR = os.path.join(
            ROOT, 'runs', 'c255-acq-%s-%d-%d'
            % (stamp, os.getpid(), time.time_ns() % 1000000))
        os.makedirs(_ACQ_DIR, exist_ok=False)
    return _ACQ_DIR


def _probe_cleanup(root):
    try:
        if root.winfo_exists():
            root.destroy()
    except Exception:
        pass



@unittest.skipUnless(GATE, 'real-Tk journey smoke requires ZLATO2RE_TK_UI=1')
class TestTkJourneyPanel(unittest.TestCase):
    def setUp(self):
        self._journey_audio_env = os.environ.get('ZLATO2RE_JOURNEY_AUDIO')
        os.environ.setdefault('ZLATO2RE_JOURNEY_AUDIO', '0')

    def tearDown(self):
        if self._journey_audio_env is None:
            os.environ.pop('ZLATO2RE_JOURNEY_AUDIO', None)
        else:
            os.environ['ZLATO2RE_JOURNEY_AUDIO'] = self._journey_audio_env

    def test_c333_l10_5_owner_rows_exact(self):
        from types import SimpleNamespace
        import placed_checkpoint

        def owner(rows):
            items = [SimpleNamespace(item_reference=reference, amount=amount,
                                     kind=None, raw_flags=0, stack_limit=0)
                     for reference, amount in rows]
            return SimpleNamespace(
                current_owner=SimpleNamespace(items=tuple(items)))

        good = placed_checkpoint._l10_5_owner(owner(((812, 1000), (532, 1))))
        self.assertEqual([(row[1], row[2]) for row in good],
                         [(812, 1000), (532, 1)])
        with self.assertRaisesRegex(
                placed_checkpoint.PlacedCheckpointError,
                'exactly one 532x1 row and one 812x1000 row'):
            placed_checkpoint._l10_5_owner(
                owner(((532, 1), (812, 1000), (812, 1000))))
        with self.assertRaisesRegex(
                placed_checkpoint.PlacedCheckpointError,
                'exactly one 532x1 row and one 812x1000 row'):
            placed_checkpoint._l10_5_owner(owner(((532, 1), (532, 1),
                                                  (812, 1000))))
        with self.assertRaisesRegex(
                placed_checkpoint.PlacedCheckpointError,
                'exactly one 532x1 row and one 812x1000 row'):
            placed_checkpoint._l10_5_owner(owner(((812, 1000),)))

    def test_setup_failure_registered_cleanup(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from PIL import ImageTk
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play

        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0,
                  'mainloop': 0, 'toplevel': 0, 'action': 0, 'capture': 0}
        real_tk = tkinter.Tk
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record, real_tk)
        def sink_mainloop(*args, **kwargs):
            record['mainloop'] += 1
        def sink_toplevel(*args, **kwargs):
            record['toplevel'] += 1
            raise AssertionError('post-root failure created a Toplevel')
        def sink_action(*args, **kwargs):
            record['action'] += 1
            raise AssertionError('post-root failure reached an action')
        def sink_capture(*args, **kwargs):
            record['capture'] += 1
            raise AssertionError('post-root failure reached a capture')
        from PIL import Image
        import placed_terminal
        import placed_checkpoint
        with mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                               side_effect=sink_action):
            with mock.patch.object(Image.Image, 'save', sink_capture):
                with mock.patch.object(tkinter.Tk, 'mainloop',
                                       side_effect=sink_mainloop):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=sink_toplevel):
                        with mock.patch.object(tkinter, 'Tk',
                                               side_effect=gated_tk):
                            with mock.patch.object(
                                    input_play, '_overlay_static_hud',
                                    side_effect=OSError(
                                        'injected post-root setup failure')):
                                with self.assertRaisesRegex(
                                        OSError,
                                        'injected post-root setup failure'):
                                    input_play.play(
                                        scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        self.assertEqual(record['root_requests'], 1)
        self.assertEqual(len(record['roots']), 1)
        self.assertGreaterEqual(record['focus'], 1)
        self.assertEqual(record['mainloop'], 0)
        self.assertEqual(record['toplevel'], 0)
        self.assertEqual(record['action'], 0)
        self.assertEqual(record['capture'], 0)
        with self.assertRaisesRegex(AssertionError, 'reached an action'):
            sink_action()
        record['action'] = 0
        with self.assertRaisesRegex(AssertionError, 'reached a capture'):
            sink_capture()
        record['capture'] = 0
        root = record['roots'][0]
        self.doCleanups()
        try:
            alive = root.winfo_exists()
        except tkinter.TclError:
            alive = False
        self.assertFalse(alive)


    def test_zz_resume_saved_document(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.path.join(_acquisition(), 'journey-save.json')
        if not os.path.isfile(path):
            self.test_visible_journey_panel_route()
        self.assertTrue(os.path.isfile(path),
                        'paired UI-earned journey save is absent')
        out_dir = os.path.join(_acquisition(), 'resume-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        original_mainloop = tkinter.Tk.mainloop
        roots = []
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(entries(child))
            return found

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        with open(os.path.join(_acquisition(), 'save-shots',
                               'boundary.json'), encoding='utf-8') as stream:
            saved_boundary = json.load(stream)['observed']

        panel_box = {}

        def gate(label, widget=None):
            widget = widget or panel_box['panel']
            _probe_gate(self, label)
            root_hwnd = ctypes.windll.user32.GetAncestor(
                widget.winfo_id(), 2)
            if ctypes.windll.user32.GetForegroundWindow() != root_hwnd:
                self.fail('%s: resumed panel is not foreground' % label)

        def act(text):
            gate('before %s' % text)
            find_text(panel_box['panel'], text).invoke()
            panel_box['panel'].update()

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before resume control')
            find_text(root, 'Open calculated journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if isinstance(w, tkinter.Toplevel)]
            self.assertEqual(len(tops), 1)
            panel = tops[0]
            panel_box['panel'] = panel
            roots.append(root)
            _probe_gate(self, 'before resume panel focus')
            panel.lift()
            panel.focus_force()
            root.update()
            panel.update()
            time.sleep(0.15)
            labels = [c for c in panel.winfo_children()
                      if c.winfo_class() == 'Label']
            status = _journey_status(panel)
            self.assertIn('x=3714 y=463 cell=309,51', status)
            self.assertNotIn('page=', status)
            start_walker = [created[0].walker.x, created[0].walker.y]
            explicit_path = os.path.join(_acquisition(),
                                         'resume-explicit.json')
            path_entry = entries(panel)[0]
            gate('before explicit destination check')
            self.assertEqual(path_entry.get(), explicit_path)
            act('Save journey')
            self.assertIn('Journey saved 2871 bytes', _journey_status(panel))
            self.assertTrue(os.path.isfile(explicit_path))
            passive = snapshot()
            for key in ('current_owner', 'committed_overrides', 'quest_requests',
                        'calculated_diary', 'calculated_diary_rows', 'walker'):
                self.assertEqual(passive[key],
                                 saved_boundary['arrival_state'][key])
            panel.update()
            gate('before resume capture')
            x, y = panel.winfo_rootx(), panel.winfo_rooty()
            w, h = panel.winfo_width(), panel.winfo_height()
            ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                os.path.join(out_dir, '01-resume-destination.png'))
            act('List speakers')
            panel.update()
            listing = _journey_status(panel)
            priest = next(token for token in listing.split()
                          if token.startswith('L0.') and 'P741_priest1' in token)
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            panel.update()
            self.assertIn('page=5224', _journey_status(panel))
            choices = [c for c in panel.winfo_children()
                       if c.winfo_class() == 'Frame']
            choice_frame = choices[-1]
            buttons = [c for c in choice_frame.winfo_children()
                       if c.winfo_class() == 'Button']
            self.assertTrue(buttons)
            gate('before priest reply')
            buttons[0].invoke()
            panel.update()
            post_priest = snapshot()
            for key in ('current_owner', 'committed_overrides', 'quest_requests',
                        'calculated_diary', 'calculated_diary_rows', 'walker'):
                self.assertEqual(post_priest[key],
                                 saved_boundary['priest_state'][key])
            act('Inventory')
            panel.update()
            inventory_text, _inventory_total = _inventory_listing(panel)
            self.assertIn('Браслет Алдана', inventory_text)
            act('Journal')
            panel.update()
            journal = _journal_view_text(panel)
            self.assertIn('Дорога в Марвию', journal)
            self.assertIn('11.05.1124', journal)
            session = created[0]
            with open(os.path.join(out_dir, 'boundary.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'start': start_walker,
                           'passive': passive,
                           'post_priest': post_priest,
                           'destination': [session.walker.x, session.walker.y],
                           'owner': repr(session.hero_owner),
                           'committed': session.committed,
                           'requests': session.quest_requests,
                           'diary': session.calculated_diary.roots[0].key
                           if session.calculated_diary.roots else None,
                           'rows': len(session.calculated_diary_rows),
                           'screenshots': ['01-resume-destination.png']},
                          stream, ensure_ascii=False, indent=2)
            act('Restart')
            panel.update()
            self.assertIn('x=3354 y=643', _journey_status(panel))
            act('Open / nearest speaker')
            panel.update()
            self.assertIn('page=16546', _journey_status(panel))
            panel.destroy()
            root.destroy()

        tkinter.Tk.mainloop = fake_mainloop
        real_tk = tkinter.Tk
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record, real_tk)
        try:
            with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
              with mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                                     side_effect=capture_session):
                input_play.play(
                    scene, scale=7, levels_pak=levels,
                    scripts_pak=scripts, persons_pak=persons,
                    sdb_pak=sdb, dialogue_pages=pages,
                    resume_checkpoint_path=path,
                    checkpoint_path=os.path.join(
                        _acquisition(), 'resume-explicit.json'))
        finally:
            tkinter.Tk.mainloop = original_mainloop
        self.assertEqual(len(record['roots']), 1)
        self.assertGreaterEqual(record['focus'], 1)


    def test_zzz_guardian_resume(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.path.join(_acquisition(), 'guardian-save.json')
        if not os.path.isfile(path):
            self.test_visible_journey_panel_route()
        self.assertTrue(os.path.isfile(path),
                        'paired guardian acquisition is absent')
        out_dir = os.path.join(_acquisition(), 'guardian-resume-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        original_mainloop = tkinter.Tk.mainloop
        created = []

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(entries(child))
            return found

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        with open(os.path.join(_acquisition(), 'save-shots', 'boundary.json'),
                  encoding='utf-8') as stream:
            saved_boundary = json.load(stream)['observed']['guardian_state']

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before guardian resume control')
            find_text(root, 'Open calculated journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if isinstance(w, tkinter.Toplevel)]
            self.assertEqual(len(tops), 1)
            panel = tops[0]
            _probe_gate(self, 'before guardian panel focus')
            panel.lift()
            panel.focus_force()
            root.update()
            panel.update()
            labels = [c for c in panel.winfo_children()
                      if c.winfo_class() == 'Label']
            status = _journey_status(panel)
            self.assertIn('x=438 y=520', status)
            self.assertNotIn('page=', status)
            passive = snapshot()
            for key in ('current_owner', 'committed_overrides', 'quest_requests',
                        'calculated_diary', 'calculated_diary_rows', 'walker'):
                self.assertEqual(passive[key], saved_boundary[key])
            x, y = panel.winfo_rootx(), panel.winfo_rooty()
            w, h = panel.winfo_width(), panel.winfo_height()
            time.sleep(0.15)
            ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                os.path.join(out_dir, '01-guardian-resume.png'))
            find_text(panel, 'List speakers').invoke()
            panel.update()
            listing = _journey_status(panel)
            guardian = next(token for token in listing.split()
                            if token.startswith('L1_1.')
                            and 'P389_Crying_Guardian' in token)
            _choose_actor(panel, 'P389_Crying_Guardian')
            find_text(panel, 'Go to selected actor').invoke()
            panel.update()
            self.assertIn('page=2188', _journey_status(panel))
            pre_reply = snapshot()
            self.assertTrue(pre_reply['replies'])
            frames = [c for c in panel.winfo_children()
                      if c.winfo_class() == 'Frame']
            buttons = [c for c in frames[-1].winfo_children()
                       if c.winfo_class() == 'Button']
            buttons[0].invoke()
            panel.update()
            self.assertEqual(snapshot()['committed_overrides'],
                             saved_boundary['committed_overrides'])
            self.assertIn('reference=1019',
                          self._journey_text(panel, 'Inventory'))
            journal = self._journey_text(panel, 'Journal')
            self.assertIn('Дорога в Марвию', journal)
            self.assertIn('11.05.1124', journal)
            find_text(panel, 'Restart').invoke()
            panel.update()
            self.assertIn('x=3354 y=643', _journey_status(panel))
            find_text(panel, 'Open / nearest speaker').invoke()
            panel.update()
            self.assertIn('page=16546', _journey_status(panel))
            session = created[0].print_inspect(io.StringIO())
            panel.destroy()
            root.destroy()

        tkinter.Tk.mainloop = fake_mainloop
        real_tk = tkinter.Tk
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record, real_tk)
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        try:
            with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                with mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                                       side_effect=capture):
                    input_play.play(
                        scene, scale=7, levels_pak=levels,
                        scripts_pak=scripts, persons_pak=persons,
                        sdb_pak=sdb, dialogue_pages=pages,
                        resume_checkpoint_path=path,
                        checkpoint_path=os.path.join(
                            _acquisition(), 'guardian-resume-explicit.json'))
        finally:
            tkinter.Tk.mainloop = original_mainloop
        self.assertEqual(len(record['roots']), 1)

    def _journey_text(self, panel, button):
        import tkinter
        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None
        find_text(panel, button).invoke()
        panel.update()
        if button.lower() == 'journal':
            return _journal_view_text(panel)
        labels = [c for c in panel.winfo_children()
                  if c.winfo_class() == 'Label']
        return _journey_status(panel)

    def test_visible_journey_panel_route(self):
        import ctypes
        from automation.control_state import (ControlRefused,
                                               read_control_state,
                                               require_control_ready)

        state = read_control_state(ROOT)
        try:
            require_control_ready(state, environment='OMP')
        except ControlRefused as exc:
            self.skipTest('operator control gate refused: %s' % exc)
        class _LastInput(ctypes.Structure):
            _fields_ = [('cbSize', ctypes.c_uint),
                        ('dwTime', ctypes.c_uint)]
        last = _LastInput()
        last.cbSize = ctypes.sizeof(last)
        getter = ctypes.windll.user32.GetLastInputInfo
        getter.argtypes = None
        getter(ctypes.byref(last))
        idle = (ctypes.windll.kernel32.GetTickCount() - last.dwTime) / 1000.0
        if idle < 120.0:
            self.skipTest('operator-away idle gate refused: idle %.1fs' % idle)

        control_gate = lambda label: _probe_gate(self, label)
        import tkinter
        from PIL import ImageGrab
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import travel
        import placed_terminal
        import placed_checkpoint
        from unittest import mock

        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        out_dir = os.path.join(_acquisition(), 'save-shots')
        self.assertFalse(os.path.exists(os.path.join(out_dir, 'boundary.json')),
                         'acquisition output collision before desktop effects')
        self.assertFalse(os.path.exists(
            os.path.join(_acquisition(), 'journey-save.json')),
            'acquisition document collision before desktop effects')
        os.makedirs(out_dir, exist_ok=True)
        observed = {}
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        original_mainloop = tkinter.Tk.mainloop

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def find_button(widget, text):
            matches = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        label = child.cget('text')
                    except Exception:
                        label = ''
                    if label.lower() == text.lower():
                        return child
                    if text.lower() in label.lower():
                        matches.append(child)
                found = find_button(child, text)
                if found is not None:
                    return found
            return matches[0] if matches else None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def find_class(widget, name):
            for child in widget.winfo_children():
                if child.winfo_class() == name:
                    return child
                found = find_class(child, name)
                if found is not None:
                    return found
            return None

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            control_gate('before journey control')
            find_text(root, 'Open calculated journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if isinstance(w, tkinter.Toplevel)]
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def raise_panel():
                panel.lift()
                panel.focus_force()
                root.update()
                panel.update()

            keyboard_baseline = [None]

            def gate(label):
                if keyboard_baseline[0] is None:
                    control_gate(label)
                else:
                    from automation.control_state import (
                        read_control_state, require_control_ready)
                    from automation.input_gate import (
                        require_no_new_input)
                    require_control_ready(read_control_state(ROOT),
                                          environment='OMP')
                    require_no_new_input(keyboard_baseline[0], what=label)
                raise_panel()
                root_hwnd = ctypes.windll.user32.GetAncestor(
                    panel.winfo_id(), 2)
                if ctypes.windll.user32.GetForegroundWindow() != root_hwnd:
                    self.fail('%s: journey window is not foreground' % label)

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no journey button %r' % text)
                button.invoke()
                panel.update()

            from automation.control_state import (
                read_control_state, require_control_ready)
            from automation.input_gate import (
                last_input_tick, require_foreground, require_no_new_input)
            user32 = ctypes.windll.user32
            key_hwnd = user32.GetAncestor(panel.winfo_id(), 2)
            key_vk = {'Up': 0x26, 'Down': 0x28, 'Left': 0x25,
                      'Right': 0x27, 'm': 0x4D, 'Return': 0x0D,
                      '1': 0x31, 'Control': 0x11}
            def key_ready(label, focus=True):
                if keyboard_baseline[0] is None:
                    gate('before real keyboard sequence')
                    keyboard_baseline[0] = last_input_tick(user32=user32)
                require_control_ready(read_control_state(ROOT),
                                      environment='OMP')
                require_no_new_input(keyboard_baseline[0], what=label,
                                     user32=user32)
                if focus:
                    raise_panel()
                require_foreground(key_hwnd, os.getpid(), what=label,
                                   user32=user32)

            def key_down(keysym, label, control=False, focus=True):
                key_ready(label, focus=focus)
                if control:
                    user32.keybd_event(key_vk['Control'], 0, 0, 0)
                vk = key_vk[keysym]
                scan = user32.MapVirtualKeyW(vk, 0)
                user32.keybd_event(vk, scan, 0, 0)
                panel.update()
                keyboard_baseline[0] = last_input_tick(user32=user32)

            def key_up(keysym, label, control=False, focus=True):
                key_ready(label, focus=focus)
                vk = key_vk[keysym]
                scan = user32.MapVirtualKeyW(vk, 0)
                user32.keybd_event(vk, scan, 2, 0)
                if control:
                    user32.keybd_event(key_vk['Control'], 0, 2, 0)
                panel.update()
                keyboard_baseline[0] = last_input_tick(user32=user32)

            def keypress(keysym, label, control=False, focus=True):
                key_down(keysym, label, control=control, focus=focus)
                key_up(keysym, label + ' release', control=control,
                       focus=focus)

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                frame = frames[-1]
                return [c for c in frame.winfo_children()
                        if c.winfo_class() == 'Button']

            class _WorkArea(ctypes.Structure):
                _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                            ('right', ctypes.c_long), ('bottom', ctypes.c_long)]

            def assert_on_work_area(widget, label):
                area = _WorkArea()
                self.assertTrue(ctypes.windll.user32.SystemParametersInfoW(
                    0x30, 0, ctypes.byref(area), 0))
                top = widget.winfo_rooty()
                bottom = top + widget.winfo_height()
                self.assertGreaterEqual(top, area.top,
                                        '%s starts above the work area' % label)
                self.assertLessEqual(bottom, area.bottom,
                                     '%s extends under the taskbar: %d > %d'
                                     % (label, bottom, area.bottom))

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                panel.update()
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            gate('before first read')
            observed['fresh'] = status()
            from types import SimpleNamespace
            if not hasattr(panel, 'test_hooks'):
                self.fail('first Toplevel %r (children %r) lacks test_hooks'
                          % (panel.title(), [c.winfo_class() for c in panel.winfo_children()]))
            hooks = panel.test_hooks
            parent_state = hooks['state']
            gate('before parent HUD inventory')
            hooks['toggle_inventory']()
            self.assertFalse(parent_state['inventory_visible'])
            rect = hooks['inventory_hud_rect']
            frame_size = hooks['frame_size']()
            base_size = hooks['base_size']
            self.assertIsNotNone(rect)
            if rect is not None:
                widget_x = ((rect[0] + rect[2] // 2) * frame_size[0]
                            // base_size[0])
                widget_y = ((rect[1] + rect[3] // 2) * frame_size[1]
                            // base_size[1])
                gate('before parent HUD click')
                hooks['on_image_click'](SimpleNamespace(x=widget_x,
                                                        y=widget_y))
                self.assertFalse(parent_state['inventory_visible'])
            player = hooks['player']
            before_player = (player.x, player.y)
            gate('before parent Player key')
            hooks['on_key'](SimpleNamespace(keysym='w'))
            self.assertEqual((player.x, player.y), before_player)
            before_clock = parent_state['game_clock']
            gate('before parent clock observation')
            time.sleep(0.25)
            gate('after parent clock observation')
            self.assertIs(parent_state['game_clock'], before_clock)
            self.assertIsNone(parent_state['clock_after_id'])
            observed['parent_effects'] = {
                'inventory_visible': parent_state['inventory_visible'],
                'inventory_hud_rect': rect,
                'player': [player.x, player.y],
                'clock_ticking': parent_state['clock_after_id'] is not None,
            }
            shot('01-fresh')
            self.assertIsNone(find_text(root, 'Start admitted Kotar'))
            self.assertEqual(find_text(root, 'Inventory is in the calculated '
                                             'journey panel').cget('state'),
                             'disabled')
            gate('before D')
            panel.on_key(SimpleNamespace(keysym='d'))
            self.assertIn('Progression is in the calculated journey panel.',
                          find_text(panel, 'Progression is in the calculated '
                                           'journey panel.').cget('text'))
            gate('before V')
            panel.on_key(SimpleNamespace(keysym='v'))
            self.assertIn('Inventory is in the calculated journey panel.',
                          find_text(panel, 'Inventory is in the calculated '
                                           'journey panel.').cget('text'))
            act('Open / nearest speaker')
            open_exit_combo = _choose_exit(panel, 'tg_exit_L1_2.scr')
            self.assertIn('executable', open_exit_combo.get())
            open_exit_state = snapshot()
            open_exit_photo = panel.winfo_children()[0].image
            open_exit_choices = [child.winfo_id() for child in choices()]
            act('Take selected exit')
            observed['exit_open_refused'] = status()
            self.assertIn('Journey exit refused:', observed['exit_open_refused'])
            self.assertEqual(snapshot(), open_exit_state)
            self.assertIs(panel.winfo_children()[0].image, open_exit_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             open_exit_choices)
            save_dir = _acquisition()
            journey_path = os.path.join(save_dir, 'journey-save.json')
            self.assertFalse(os.path.exists(journey_path))
            path_entry = find_entries(panel)[0]
            gate('before open-page refusal path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, journey_path)
            open_photo = panel.winfo_children()[0].image
            open_choices = [child.winfo_id() for child in choices()]
            open_state = snapshot()
            act('Save journey')
            self.assertIn('cannot save while a page is open', status())
            self.assertEqual(snapshot(), open_state)
            self.assertIs(panel.winfo_children()[0].image, open_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             open_choices)
            self.assertFalse(os.path.exists(journey_path))
            act('Load journey')
            self.assertIn('cannot load while a page is open', status())
            self.assertEqual(snapshot(), open_state)
            self.assertIs(panel.winfo_children()[0].image, open_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             open_choices)
            self.assertFalse(os.path.exists(journey_path))
            shot('01d-open-page-refused')
            control_photo = panel.winfo_children()[0].image
            control_choices = [child.winfo_id() for child in choices()]
            self.assertTrue(control_choices)
            real_button = tkinter.Button
            button_fault = {'armed': True}
            control_model = snapshot()
            control_player = (hooks['player'].x, hooks['player'].y)

            def fail_button(*args, **kwargs):
                if button_fault['armed']:
                    button_fault['armed'] = False
                    tkinter.Button = real_button
                    raise OSError('injected control preparation failure')
                return real_button(*args, **kwargs)

            with mock.patch.object(tkinter, 'Button', side_effect=fail_button):
                act('Open / nearest speaker')
                panel.update()
            self.assertIs(tkinter.Button, real_button)
            self.assertIn('Journey refused: injected control preparation '
                          'failure', status())
            self.assertIs(panel.winfo_children()[0].image, control_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             control_choices)
            self.assertTrue(choices())
            self.assertEqual(snapshot(), control_model)
            self.assertEqual((hooks['player'].x, hooks['player'].y),
                             control_player)
            shot('01c-control-refused')
            gate('before retained offered play')
            old_command = choices()[0].cget('command')
            choices()[0].invoke()
            panel.update()
            self.assertIn('page=12711', status())
            self.assertTrue(choices())
            self.assertNotEqual(choices()[0].cget('command'), old_command)
            self.assertIn('page=12711', status())
            with mock.patch.object(created[0], 'choose',
                                   side_effect=OSError('injected choice failure')):
                gate('before choice refusal')
                choices()[0].invoke()
                panel.update()
            self.assertIn('Journey refused: injected choice failure', status())
            shot('01b-choice-refused')
            for index in range(2):
                act('Open / nearest speaker')
                observed['farewell-%d' % (index + 1)] = status()
                shot('0%d-farewell' % (index + 2))
                buttons = choices()
                self.assertTrue(buttons)
                gate('before reply %d' % (index + 1))
                buttons[0].invoke()
                panel.update()
            observed['earned'] = snapshot()
            observed['pre_exit_state'] = snapshot()
            act('List exits')
            first_exit = _choose_exit(panel, 'tg_exit_L1_2.scr')
            self.assertIn('executable', first_exit.get())
            observed['first_exit_selected'] = first_exit.get()
            shot('04a-first-exit-selected')
            real_compose = input_play.compose
            old_photo = panel.winfo_children()[0].image
            old_choices = [child.winfo_id() for child in choices()]
            fault = {'armed': True}

            def fail_compose(*args, **kwargs):
                if fault['armed']:
                    fault['armed'] = False
                    input_play.compose = real_compose
                    raise OSError('injected Tk presentation failure')
                return real_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_compose):
                act('Take selected exit')
                panel.update()
            self.assertIs(input_play.compose, real_compose)
            self.assertIs(panel.winfo_children()[0].image, old_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             old_choices)
            observed['refused'] = status()
            observed['refused_state'] = snapshot()
            shot('05-refused')
            self.assertIn('Journey exit refused: injected Tk presentation '
                          'failure', observed['refused'])
            act('Take selected exit')
            panel.update()
            observed['arrival'] = status()
            observed['arrival_state'] = snapshot()
            shot('05-arrival')
            bad_path = os.path.join(save_dir, 'invalid-profile.json')
            with open(bad_path, 'wb') as stream:
                stream.write(b'{}')
            path_entry = find_entries(panel)[0]
            gate('before invalid profile path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, bad_path)
            bad_state = snapshot()
            bad_photo = panel.winfo_children()[0].image
            bad_choices = [child.winfo_id() for child in choices()]
            act('Load journey')
            observed['invalid_profile_refused'] = status()
            self.assertIn('checkpoint has missing or unsupported fields',
                          observed['invalid_profile_refused'])
            self.assertEqual(snapshot(), bad_state)
            self.assertIs(panel.winfo_children()[0].image, bad_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             bad_choices)
            with open(bad_path, 'rb') as stream:
                self.assertEqual(stream.read(), b'{}')
            gate('before journey save path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, journey_path)
            act('Save journey')
            observed['saved'] = status()
            self.assertIn('Journey saved', observed['saved'])
            self.assertGreater(os.path.getsize(journey_path), 0)
            with open(journey_path, 'rb') as stream:
                saved_bytes = stream.read()
            real_replace = placed_checkpoint.os.replace

            def fail_replace(*args, **kwargs):
                placed_checkpoint.os.replace = real_replace
                raise OSError('injected writer preparation failure')

            with mock.patch.object(placed_checkpoint.os, 'replace',
                                   side_effect=fail_replace):
                act('Save journey')
            self.assertIs(placed_checkpoint.os.replace, real_replace)
            observed['save_refused'] = status()
            observed['save_refused_state'] = snapshot()
            self.assertEqual(observed['save_refused_state'],
                             observed['arrival_state'])
            self.assertIn('Journey save refused: injected writer preparation '
                          'failure', observed['save_refused'])
            with open(journey_path, 'rb') as stream:
                self.assertEqual(stream.read(), saved_bytes)
            shot('05b-save-refused')
            act('Save journey')
            self.assertIn('Journey saved', status())
            act('Restart')
            observed['restart_after_save'] = status()
            observed['restart_after_save_state'] = snapshot()
            self.assertIn('x=3354 y=643', observed['restart_after_save'])
            empty_state = snapshot()
            load_photo = panel.winfo_children()[0].image
            load_choices = [child.winfo_id() for child in choices()]
            real_prepare = input_play.compose

            def fail_prepare(*args, **kwargs):
                input_play.compose = real_prepare
                raise OSError('injected load presentation failure')

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_prepare):
                act('Load journey')
            self.assertIs(input_play.compose, real_prepare)
            observed['load_refused'] = status()
            self.assertIn('injected load presentation failure',
                          observed['load_refused'])
            self.assertIn('Journey load refused:', observed['load_refused'])
            self.assertEqual(snapshot(), empty_state)
            self.assertIs(panel.winfo_children()[0].image, load_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             load_choices)
            with open(journey_path, 'rb') as stream:
                self.assertEqual(stream.read(), saved_bytes)
            shot('05b-load-refused')
            act('Load journey')
            observed['loaded'] = status()
            observed['loaded_state'] = snapshot()
            self.assertIn('Journey loaded from', observed['loaded'])
            self.assertEqual(observed['loaded_state']['walker'],
                             observed['arrival_state']['walker'])
            act('List speakers')
            listing = status()
            priest_id = next(token for token in listing.split()
                             if token.startswith('L0.')
                             and 'P741_priest1' in token)
            self.assertEqual(priest_id, 'L0.P741_priest1')
            priest_combo = _choose_actor(panel, priest_id)
            self.assertIn('P741_priest1', priest_combo.get())
            shot('06a-priest-selected')
            act('Go to selected actor')
            panel.update()
            observed['priest'] = status()
            shot('06-priest')
            _choose_actor(panel, priest_id)
            open_state = snapshot()
            open_photo = panel.winfo_children()[0].image
            open_choices = [child.winfo_id() for child in choices()]
            act('Go to selected actor')
            observed['actor_open_refused'] = status()
            self.assertIn('Journey actor refused:', observed['actor_open_refused'])
            self.assertEqual(snapshot(), open_state)
            self.assertIs(panel.winfo_children()[0].image, open_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             open_choices)
            keypress('Right', 'open-page journey arrow')
            observed['step_open_refused'] = status()
            self.assertIn('cannot walk while a page is open',
                          observed['step_open_refused'])
            self.assertEqual(snapshot(), open_state)
            self.assertIs(panel.winfo_children()[0].image, open_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             open_choices)
            act('Local map')
            observed['map_open_page'] = status()
            self.assertIn('Journey map (PORT_ONLY):',
                          observed['map_open_page'])
            self.assertEqual(snapshot(), open_state)
            self.assertIs(panel.winfo_children()[0].image, open_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             open_choices)
            shot('06b-map-open-page')
            assert_on_work_area(choices()[0], 'open-page reply under Local map')
            self.assertTrue(choices())
            keypress('1', 'priest offered reply digit')
            observed['priest_state'] = snapshot()
            step_labels = {(0, -1): 'Step up', (-1, 0): 'Step left',
                           (1, 0): 'Step right', (0, 1): 'Step down'}
            step_dirs = list(step_labels)

            def parse_map(text):
                lines = text.splitlines()
                self.assertEqual(lines[0], 'Journey map (PORT_ONLY):')
                self.assertIn('PORT_ONLY', lines[1])
                self.assertIn('x=columns y=rows', lines[1])
                rows = lines[2:15]
                self.assertEqual(len(rows), 13)
                self.assertTrue(all(len(row) == 13 for row in rows))
                self.assertEqual(rows[6][6], '@')
                self.assertIn('Legend:', lines[15])
                self.assertIn('Walker:', lines[16])
                return text, rows

            def map_state():
                act('Local map')
                return parse_map(status())

            def glyph(rows, direction):
                return rows[6 + direction[1]][6 + direction[0]]

            def clear_direction():
                rows = map_state()[1]
                return next(direction for direction in step_dirs
                            if glyph(rows, direction) == '.')

            move_state = snapshot()
            observed['step_start'] = move_state
            map_text, map_rows = map_state()
            observed['map_start'] = map_text
            self.assertIn('center=%d,%d' % (move_state['walker']['x'],
                                            move_state['walker']['y']),
                          map_text)
            direction = next(direction for direction in step_dirs
                             if glyph(map_rows, direction) == '.')
            key_name = {(0, -1): 'Up', (-1, 0): 'Left',
                        (1, 0): 'Right', (0, 1): 'Down'}[direction]
            shot('07z-step-start')
            from PIL import ImageChops
            from PIL import ImageGrab as _StepGrab
            render = panel.winfo_children()[0]
            render_box = (render.winfo_rootx(), render.winfo_rooty(),
                          render.winfo_rootx() + render.winfo_width(),
                          render.winfo_rooty() + render.winfo_height())
            gate('before step render baseline')
            import copy
            parent_movement = hooks.get('movement')
            parent_camera = (copy.deepcopy(vars(parent_movement.camera))
                             if parent_movement is not None else None)
            parent_dialogue = {
                key: hooks['state'].get(key) for key in (
                    'dialogue_page', 'dialogue_admission',
                    'dialogue_reply_selected', 'dialogue_callback_epoch')}
            refresh_photo = panel.winfo_children()[0].image
            refresh_choices = [child.winfo_id() for child in choices()]
            real_actor_rows = created[0].speaker_rows

            def fail_actor_rows():
                created[0].speaker_rows = real_actor_rows
                raise OSError('injected actor row refresh failure')

            with mock.patch.object(created[0], 'speaker_rows',
                                   side_effect=fail_actor_rows):
                keypress(key_name, 'faulted actor refresh arrow')
            self.assertEqual(created[0].speaker_rows, real_actor_rows)
            observed['actor_refresh_refused'] = status()
            self.assertIn('injected actor row refresh failure',
                          observed['actor_refresh_refused'])
            self.assertEqual(snapshot(), move_state)
            self.assertIs(panel.winfo_children()[0].image, refresh_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             refresh_choices)
            before_render = _StepGrab.grab(bbox=render_box)
            keypress(key_name, 'clear journey arrow')
            observed['step_one'] = status()
            moved = snapshot()
            self.assertEqual(moved['walker']['x'],
                             move_state['walker']['x'] + direction[0] * 12)
            self.assertEqual(moved['walker']['y'],
                             move_state['walker']['y'] + direction[1] * 12)
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(moved[key], move_state[key])
            gate('before step render comparison')
            after_render = _StepGrab.grab(bbox=render_box)
            self.assertIsNotNone(ImageChops.difference(
                before_render, after_render).getbbox(),
                'clear step changed reported XY but not rendered pixels')
            shot('07a-step-moved')
            moved_map, moved_rows = map_state()
            self.assertIn('center=%d,%d' % (moved['walker']['x'],
                                            moved['walker']['y']), moved_map)
            self.assertEqual(moved_rows[6][6], '@')
            observed['map_moved'] = moved_map
            keypress('m', 'refresh map key')
            self.assertIn('center=%d,%d' % (moved['walker']['x'],
                                            moved['walker']['y']), status())
            shot('07a2-map-moved')
            parent_player = hooks.get('player')
            parent_xy = ((parent_player.x, parent_player.y)
                         if parent_player is not None else None)
            key_down(key_name, 'held arrow first press')
            held_once = snapshot()
            self.assertEqual(held_once['walker']['x'],
                             moved['walker']['x'] + direction[0] * 12)
            key_down(key_name, 'held arrow repeat')
            self.assertEqual(snapshot(), held_once)
            key_up(key_name, 'held arrow release')
            opposite = (-direction[0], -direction[1])
            opposite_key = {(0, -1): 'Up', (-1, 0): 'Left',
                            (1, 0): 'Right', (0, 1): 'Down'}[opposite]
            keypress(opposite_key, 'opposite arrow after release')
            self.assertEqual(snapshot()['walker'], moved['walker'])
            before_modified = snapshot()
            keypress(key_name, 'control-modified arrow', control=True)
            self.assertEqual(snapshot(), before_modified)
            if parent_xy is not None:
                self.assertEqual((parent_player.x, parent_player.y), parent_xy)
            step_photo = panel.winfo_children()[0].image
            assert_on_work_area(find_button(panel, 'Local map'),
                                'Local map control')
            assert_on_work_area(find_button(panel, 'Step down'),
                                'Step down control')
            step_choices = [child.winfo_id() for child in choices()]
            real_walk_map = created[0].walk_map

            def fail_walk_map():
                created[0].walk_map = real_walk_map
                raise OSError('injected local map failure')

            with mock.patch.object(created[0], 'walk_map',
                                   side_effect=fail_walk_map):
                act('Local map')
            self.assertEqual(created[0].walk_map, real_walk_map)
            observed['map_refused'] = status()
            self.assertIn('Journey map refused: injected local map '
                          'failure', observed['map_refused'])
            self.assertEqual(snapshot(), moved)
            self.assertIs(panel.winfo_children()[0].image, step_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             step_choices)
            shot('07b-map-refused')
            retry_map, _ = map_state()
            self.assertIn('center=%d,%d' % (moved['walker']['x'],
                                            moved['walker']['y']), retry_map)
            real_step_compose = input_play.compose
            step_fault = {'armed': True}

            def fail_step_compose(*args, **kwargs):
                if step_fault['armed']:
                    step_fault['armed'] = False
                    input_play.compose = real_step_compose
                    raise OSError('injected step presentation failure')
                return real_step_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_step_compose):
                keypress(key_name, 'faulted clear arrow')
            self.assertIs(input_play.compose, real_step_compose)
            observed['step_refused'] = status()
            self.assertIn('injected step presentation failure',
                          observed['step_refused'])
            self.assertEqual(snapshot(), moved)
            self.assertIs(panel.winfo_children()[0].image, step_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             step_choices)
            shot('07c-step-refused')
            keypress(key_name, 'retry clear arrow')
            retried = snapshot()['walker']
            self.assertEqual(retried['x'],
                             moved['walker']['x'] + direction[0] * 12)
            self.assertEqual(retried['y'],
                             moved['walker']['y'] + direction[1] * 12)
            opposite = (-direction[0], -direction[1])
            opposite_rows = map_state()[1]
            if glyph(opposite_rows, opposite) == '.':
                act(step_labels[opposite])
                self.assertEqual(snapshot()['walker'], moved['walker'])
                observed['step_opposite'] = status()
            blocked_search = 0
            while True:
                rows = map_state()[1]
                blocked = [direction for direction in step_dirs
                           if glyph(rows, direction) == '#']
                if blocked:
                    break
                clear = [direction for direction in step_dirs
                         if glyph(rows, direction) == '.']
                if not clear:
                    self.fail('no map-shown clear step advances to a blocked '
                              'cardinal glyph')
                act(step_labels[clear[0]])
                blocked_search += 1
                if blocked_search > 40:
                    self.fail('no map-shown blocked cardinal step reached')
            blocked_direction = blocked[0]
            blocked_key = {(0, -1): 'Up', (-1, 0): 'Left',
                           (1, 0): 'Right', (0, 1): 'Down'}[blocked_direction]
            blocked_state = snapshot()
            blocked_photo = panel.winfo_children()[0].image
            blocked_choices = [child.winfo_id() for child in choices()]
            keypress(blocked_key, 'blocked journey arrow')
            observed['step_blocked'] = status()
            self.assertIn('Journey step refused:', observed['step_blocked'])
            self.assertEqual(snapshot(), blocked_state)
            self.assertIs(panel.winfo_children()[0].image, blocked_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             blocked_choices)
            shot('07d-step-blocked')
            act('Inventory')
            panel.update()
            observed['inventory'], _inventory_total = _inventory_listing(panel)
            shot('07-inventory')
            act('Journal')
            panel.update()
            observed['journal'] = _journal_view_text(panel)
            shot('08-journal')
            act('List exits')
            observed['exits'] = status()
            self.assertIn('tg_exit_L1_1.scr', observed['exits'])
            current_script = 'tg_exit_L1_1.scr'
            self.assertIn('exit-select tg_exit_L1_1.scr',
                          observed['exits'])
            exit_combo = _choose_exit(panel, current_script)
            self.assertIn('executable', exit_combo.get())
            observed['exit_selected'] = exit_combo.get()
            shot('08a-exit-selected')
            stale_state = snapshot()
            stale_photo = panel.winfo_children()[0].image
            stale_choices = [child.winfo_id() for child in choices()]
            real_exit_rows = created[0].exit_rows
            with mock.patch.object(created[0], 'exit_rows',
                                   side_effect=lambda: []):
                act('Take selected exit')
            observed['stale_refused'] = status()
            self.assertIn('selected exit is no longer in the current scene',
                          observed['stale_refused'])
            self.assertEqual(snapshot(), stale_state)
            self.assertIs(panel.winfo_children()[0].image, stale_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             stale_choices)

            exit_row_calls = {'count': 0}

            def fail_exit_rows():
                exit_row_calls['count'] += 1
                if exit_row_calls['count'] == 2:
                    created[0].exit_rows = real_exit_rows
                    raise OSError('injected exit row source failure')
                return real_exit_rows()

            with mock.patch.object(created[0], 'exit_rows',
                                   side_effect=fail_exit_rows):
                act('Take selected exit')
            self.assertEqual(created[0].exit_rows, real_exit_rows)
            observed['exit_source_refused'] = status()
            self.assertIn('injected exit row source failure',
                          observed['exit_source_refused'])
            self.assertEqual(snapshot(), stale_state)
            self.assertIs(panel.winfo_children()[0].image, stale_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             stale_choices)
            pre_onward_state = snapshot()
            observed['pre_onward_state'] = pre_onward_state
            act('Take selected exit')
            observed['onward'] = status()
            self.assertIn(current_script, observed['onward'])
            self.assertIn('cell=36,60', status())
            onward_state = snapshot()
            observed['onward_state'] = onward_state
            self.assertEqual(onward_state['walker']['level'], 'l1_1')
            self.assertEqual(onward_state['walker']['x'], 438)
            self.assertEqual(onward_state['walker']['y'], 544)
            self.assertEqual(onward_state['identity']['entry_point']['name'],
                             'L1_1_e_L1_2')
            self.assertEqual(onward_state['identity']['entry_point']['x'], 36)
            self.assertEqual(onward_state['identity']['entry_point']['y'], 60)
            self.assertEqual(onward_state['identity']['entry_point']['direction'], 5)
            for key in ('current_owner', 'quest_requests',
                        'calculated_diary', 'calculated_diary_rows'):
                self.assertEqual(onward_state[key], pre_onward_state[key])
            shot('09-onward-l1_1')
            exit_retired_state = snapshot()
            exit_retired_photo = panel.winfo_children()[0].image
            exit_retired_choices = [child.winfo_id() for child in choices()]
            act('Take selected exit')
            observed['exit_retired_refused'] = status()
            self.assertIn('select a current-scene exit row',
                          observed['exit_retired_refused'])
            self.assertEqual(snapshot(), exit_retired_state)
            self.assertIs(panel.winfo_children()[0].image, exit_retired_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             exit_retired_choices)
            stale_state = snapshot()
            stale_photo = panel.winfo_children()[0].image
            stale_choices = [child.winfo_id() for child in choices()]
            act('Go to selected actor')
            observed['stale_actor'] = status()
            self.assertIn('select a current-scene actor row',
                          observed['stale_actor'])
            self.assertEqual(snapshot(), stale_state)
            self.assertIs(panel.winfo_children()[0].image, stale_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             stale_choices)
            act('List speakers')
            listing = status()
            guardian = next(token for token in listing.split()
                            if token.startswith('L1_1.')
                            and 'P389_Crying_Guardian' in token)
            guardian_combo = _choose_actor(panel, guardian)
            self.assertIn('P389_Crying_Guardian', guardian_combo.get())
            shot('09a2-guardian-selected')
            route_state = snapshot()
            route_photo = panel.winfo_children()[0].image
            route_choices = [child.winfo_id() for child in choices()]
            real_actor_plan = created[0].walk_plan

            def fail_actor_plan(*args, **kwargs):
                created[0].walk_plan = real_actor_plan
                raise OSError('injected actor route preparation failure')

            with mock.patch.object(created[0], 'walk_plan',
                                   side_effect=fail_actor_plan):
                act('Go to selected actor')
            self.assertEqual(created[0].walk_plan, real_actor_plan)
            observed['actor_route_refused'] = status()
            self.assertIn('injected actor route preparation failure',
                          observed['actor_route_refused'])
            self.assertEqual(snapshot(), route_state)
            self.assertIs(panel.winfo_children()[0].image, route_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             route_choices)
            real_actor_open = created[0].walk_open

            def fail_actor_open():
                created[0].walk_open = real_actor_open
                raise OSError('injected actor open failure')

            with mock.patch.object(created[0], 'walk_open',
                                   side_effect=fail_actor_open):
                act('Go to selected actor')
            self.assertEqual(created[0].walk_open, real_actor_open)
            observed['actor_open_failure'] = status()
            self.assertIn('injected actor open failure',
                          observed['actor_open_failure'])
            self.assertEqual(snapshot(), route_state)
            self.assertIs(panel.winfo_children()[0].image, route_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             route_choices)
            act('Go to selected actor')
            self.assertIn('page=2237', status())
            pre_reply = snapshot()
            self.assertIn(2238, pre_reply['replies'])
            shot('09b-guardian')
            self.assertTrue(choices())
            gate('before guardian reply')
            choices()[0].invoke()
            panel.update()
            observed['guardian_state'] = snapshot()
            self.assertEqual(
                observed['guardian_state']['committed_overrides'],
                {**onward_state['committed_overrides'],
                 'CryindgGuard_povtor': 3.0})
            for key in ('current_owner', 'quest_requests',
                        'calculated_diary', 'calculated_diary_rows'):
                self.assertEqual(observed['guardian_state'][key],
                                 onward_state[key])
            guardian_path = os.path.join(_acquisition(), 'guardian-save.json')
            self.assertFalse(os.path.exists(guardian_path))
            path_entry = find_entries(panel)[0]
            gate('before guardian save path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, guardian_path)
            saved_guardian = snapshot()
            act('Save journey')
            observed['guardian_saved'] = status()
            self.assertIn('Journey saved', observed['guardian_saved'])
            self.assertTrue(os.path.isfile(guardian_path))
            with open(guardian_path, 'rb') as stream:
                guardian_bytes = stream.read()
            real_guardian_replace = placed_checkpoint.os.replace

            def fail_guardian_replace(*args, **kwargs):
                placed_checkpoint.os.replace = real_guardian_replace
                raise OSError('injected guardian writer failure')

            with mock.patch.object(placed_checkpoint.os, 'replace',
                                   side_effect=fail_guardian_replace):
                act('Save journey')
            self.assertIs(placed_checkpoint.os.replace, real_guardian_replace)
            self.assertIn('Journey save refused: injected guardian writer failure',
                          status())
            with open(guardian_path, 'rb') as stream:
                self.assertEqual(stream.read(), guardian_bytes)
            self.assertEqual(snapshot(), saved_guardian)
            act('Save journey')
            self.assertIn('Journey saved', status())
            with open(guardian_path, 'rb') as stream:
                self.assertEqual(stream.read(), guardian_bytes)
            act('Restart')
            observed['guardian_restart_state'] = snapshot()
            self.assertIn('x=3354 y=643', status())
            guardian_photo = panel.winfo_children()[0].image
            guardian_choices = [child.winfo_id() for child in choices()]
            real_guardian_compose = input_play.compose

            def fail_guardian_load(*args, **kwargs):
                input_play.compose = real_guardian_compose
                raise OSError('injected guardian load failure')

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_guardian_load):
                act('Load journey')
            self.assertIs(input_play.compose, real_guardian_compose)
            self.assertIn('injected guardian load failure', status())
            self.assertEqual(snapshot(), observed['guardian_restart_state'])
            self.assertIs(panel.winfo_children()[0].image, guardian_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             guardian_choices)
            act('Load journey')
            observed['guardian_loaded'] = status()
            loaded_guardian = snapshot()
            self.assertIn('Journey loaded from', observed['guardian_loaded'])
            for key in ('current_owner', 'committed_overrides', 'quest_requests',
                        'calculated_diary', 'calculated_diary_rows', 'walker'):
                self.assertEqual(loaded_guardian[key],
                                 saved_guardian[key])
            self.assertEqual(loaded_guardian['walker']['level'], 'l1_1')
            act('Inventory')
            earned_rows = tuple(created[0]._inventory_rows())
            bracelet_index = next(index for index, row in enumerate(earned_rows)
                                  if row['reference'] == 1019)
            item_photo = panel.winfo_children()[0].image
            item_choices = [child.winfo_id() for child in choices()]
            item_model = snapshot()
            real_item_description = placed_terminal.packaged_item_description

            def fail_item_description(*args, **kwargs):
                placed_terminal.packaged_item_description = real_item_description
                raise OSError('injected item source failure')

            with mock.patch.object(placed_terminal,
                                   'packaged_item_description',
                                   side_effect=fail_item_description):
                failed_detail = _inventory_select_row(panel, bracelet_index)
            self.assertIs(placed_terminal.packaged_item_description,
                          real_item_description)
            self.assertIn('Item detail refused:', failed_detail)
            self.assertIn('injected item source failure', failed_detail)
            self.assertEqual(snapshot(), item_model)
            self.assertIs(panel.winfo_children()[0].image, item_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             item_choices)
            observed['item_detail'] = _inventory_select_row(panel, bracelet_index)
            for needle in ('reference=1019', 'amount=1', 'packaged_name:',
                           'packaged_description:', 'packaged_weight:'):
                self.assertIn(needle, observed['item_detail'])
            self.assertNotIn('packaged_description: unavailable',
                             observed['item_detail'])
            self.assertEqual(snapshot(), item_model)
            shot('09c-item-detail')
            act('Inventory')
            self.assertIn('Браслет Алдана', _inventory_listing(panel)[0])
            act('Journal')
            self.assertIn('Дорога в Марвию', _journal_view_text(panel))
            reverse_before = snapshot()
            observed['reverse_before'] = reverse_before
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            observed['return_exit_selected'] = status()
            shot('11-return-exit-selected')
            return_state = snapshot()
            return_photo = panel.winfo_children()[0].image
            return_choices = [child.winfo_id() for child in choices()]
            real_return_travel = created[0].walk_travel

            def fail_return_travel(*args, **kwargs):
                created[0].walk_travel = real_return_travel
                raise OSError('injected return travel failure')

            with mock.patch.object(created[0], 'walk_travel',
                                   side_effect=fail_return_travel):
                act('Take selected exit')
            self.assertEqual(created[0].walk_travel, real_return_travel)
            observed['return_refused'] = status()
            self.assertIn('injected return travel failure',
                          observed['return_refused'])
            self.assertEqual(snapshot(), return_state)
            self.assertIs(panel.winfo_children()[0].image, return_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             return_choices)
            act('Take selected exit')
            observed['return_l1_2'] = status()
            self.assertIn('tg_exit_L1_2.scr', observed['return_l1_2'])
            self.assertIn('cell=312,302', status())
            return_l1_2 = snapshot()
            observed['return_l1_2_state'] = return_l1_2
            self.assertEqual(return_l1_2['walker']['level'], 'l1_2')
            self.assertEqual(return_l1_2['walker']['x'], 3750)
            self.assertEqual(return_l1_2['walker']['y'], 2722)
            shot('11a-return-l1_2')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            observed['return_priest'] = status()
            if 'page=' in status():
                self.assertTrue(choices())
                gate('before return priest reply')
                choices()[0].invoke()
                panel.update()
                observed['return_priest_reply'] = status()
            shot('11b-return-priest')
            _choose_exit(panel, 'tg_exit_L1_3.scr')
            act('Take selected exit')
            observed['return_l1_3'] = status()
            self.assertIn('tg_exit_L1_3.scr', observed['return_l1_3'])
            self.assertIn('cell=8,324', status())
            return_l1_3 = snapshot()
            observed['return_l1_3_state'] = return_l1_3
            self.assertEqual(return_l1_3['walker']['level'], 'l1_3')
            self.assertEqual(return_l1_3['walker']['x'], 102)
            self.assertEqual(return_l1_3['walker']['y'], 2920)
            shot('11c-return-l1_3')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            observed['return_kotar'] = status()
            shot('11d-return-kotar')
            reverse_after = snapshot()
            observed['reverse_after'] = reverse_after
            for key in ('current_owner', 'quest_requests',
                        'calculated_diary', 'calculated_diary_rows'):
                self.assertEqual(reverse_after[key], reverse_before[key])
            self.assertEqual(reverse_after['current_owner'], return_l1_2['current_owner'])
            act('Restart')
            panel.update()
            observed['restart'] = status()
            observed['restart_state'] = snapshot()
            shot('09-restart')
            self.assertNotIn('page=', observed['restart'])
            keypress('m', 'restart map key')
            restart_map, restart_rows = parse_map(status())
            observed['restart_map'] = restart_map
            self.assertIn('center=3354,643', restart_map)
            self.assertEqual(restart_rows[6][6], '@')
            shot('09a-map-restart')
            assert_on_work_area(find_button(panel, 'Local map'),
                                'Restart Local map control')
            restart_direction = next(
                direction for direction in step_dirs
                if glyph(restart_rows, direction) == '.')
            restart_key = {(0, -1): 'Up', (-1, 0): 'Left',
                           (1, 0): 'Right', (0, 1): 'Down'}[restart_direction]
            keypress(restart_key, 'restart journey arrow')
            restarted_step = snapshot()
            self.assertEqual(restarted_step['walker']['x'],
                             observed['restart_state']['walker']['x']
                             + restart_direction[0] * 12)
            self.assertEqual(restarted_step['walker']['y'],
                             observed['restart_state']['walker']['y']
                             + restart_direction[1] * 12)
            self.assertIn('Journey step', status())
            keypress('m', 'restarted map key')
            restarted_map, _ = parse_map(status())
            self.assertIn('center=%d,%d' % (restarted_step['walker']['x'],
                                            restarted_step['walker']['y']),
                          restarted_map)
            shot('09b-map-restarted-step')
            act('List items')
            observed['stale_items'], stale_total = _inventory_listing(panel)
            self.assertIn('Inventory unavailable', observed['stale_items'])
            self.assertIn('unavailable', stale_total)
            act('Item detail')
            observed['stale_item'] = _inventory_parts(panel)[1].get(
                '1.0', 'end-1c')
            self.assertNotIn('reference=1019', observed['stale_item'])
            edit_entry = find_entries(panel)[1]
            gate('before editable item focus')
            edit_entry.focus_force()
            panel.update()
            edit_state = snapshot()
            edit_parent = ((parent_player.x, parent_player.y)
                           if parent_player is not None else None)
            edit_before = edit_entry.get()
            keypress('1', 'digit while editing item selector', focus=False)
            self.assertEqual(snapshot(), edit_state)
            self.assertEqual(edit_entry.get(), edit_before + '1')
            if edit_parent is not None:
                self.assertEqual((parent_player.x, parent_player.y),
                                 edit_parent)
            panel.focus_force()
            panel.update()
            kotar_combo = _choose_actor(panel, 'P1_Kotar')
            self.assertIn('P1_Kotar', kotar_combo.get())
            act('Go to selected actor')
            observed['fresh_play'] = status()
            shot('10-fresh-play')
            assert_on_work_area(choices()[0], 'fresh offered reply')
            fresh_state_view = created[0].view
            key_down('1', 'fresh offered reply held press')
            fresh_reply = snapshot()
            key_down('1', 'fresh offered reply repeat')
            self.assertEqual(snapshot(), fresh_reply)
            key_up('1', 'fresh offered reply release')
            self.assertNotEqual(created[0].view, fresh_state_view)
            fresh_state = snapshot()
            fresh_photo = panel.winfo_children()[0].image
            fresh_choices = [child.winfo_id() for child in choices()]
            act('Local map')
            observed['fresh_map'] = status()
            self.assertIn('Journey map (PORT_ONLY):',
                          observed['fresh_map'])
            self.assertEqual(snapshot(), fresh_state)
            self.assertIs(panel.winfo_children()[0].image, fresh_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             fresh_choices)
            shot('10b-fresh-map')
            assert_on_work_area(find_button(panel, 'Local map'),
                                'fresh Local map control')
            observed['keyboard_baseline'] = keyboard_baseline[0]
            _KEYBOARD_BASELINE[0] = keyboard_baseline[0]
            panel.destroy()
            root.destroy()

        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        tkinter.Tk.mainloop = fake_mainloop
        control_gate('before ordinary launch')
        real_tk = tkinter.Tk
        launch_record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(self, control_gate, launch_record, real_tk)

        try:
            with mock.patch.object(tkinter, 'Tk',
                                   side_effect=gated_tk):
              with mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                                   side_effect=capture_session):
                input_play.play(scene, scale=7, levels_pak=levels,
                                scripts_pak=scripts, persons_pak=persons,
                                sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop
        getter = ctypes.windll.user32.GetLastInputInfo
        getter.argtypes = None
        getter(ctypes.byref(last))
        final_idle = None
        if observed.get('keyboard_baseline') is not None:
            if int(last.dwTime) != int(observed['keyboard_baseline']):
                self.fail('operator activity after the final injected key; '
                          'aborting')
        else:
            final_idle = (ctypes.windll.kernel32.GetTickCount()
                          - last.dwTime) / 1000.0
            if final_idle < 5.0:
                self.fail('operator activity started during the Tk run; '
                          'aborting')
        self.assertEqual(len(created), 1)
        self.assertEqual(created[0].level, 'l1_3')

        self.assertIn('cell=279,71', observed['fresh'])
        self.assertNotIn('page=', observed['fresh'])
        self.assertIn('page=12711', observed['farewell-1'])
        self.assertIn('page=15151', observed['farewell-2'])
        self.assertIn('x=3714 y=463 cell=309,51', observed['arrival'])
        self.assertIn('page=5224', observed['priest'])
        self.assertIn('Браслет Алдана', observed['inventory'])
        self.assertIn('Дорога в Марвию', observed['journal'])
        self.assertIn('11.05.1124', observed['journal'])
        self.assertIn('x=3354 y=643 cell=279,71', observed['restart'])
        self.assertIn('page=16546', observed['fresh_play'])
        earned = observed['earned']
        self.maxDiff=None
        self.assertEqual(observed['refused_state'], observed['pre_exit_state'])
        arrival = observed['arrival_state']
        priest = observed['priest_state']
        restart = observed['restart_state']
        self.assertEqual(arrival['current_owner'], earned['current_owner'])
        self.assertEqual(priest['current_owner'], earned['current_owner'])
        self.assertEqual(arrival['quest_requests'], earned['quest_requests'])
        self.assertEqual(priest['quest_requests'], earned['quest_requests'])
        self.assertEqual(arrival['calculated_diary'],
                         earned['calculated_diary'])
        self.assertEqual(priest['calculated_diary'],
                         earned['calculated_diary'])
        self.assertEqual(arrival['calculated_diary_rows'],
                         earned['calculated_diary_rows'])
        self.assertEqual(priest['calculated_diary_rows'],
                         earned['calculated_diary_rows'])
        self.assertEqual(arrival['committed_overrides'],
                         earned['committed_overrides'])
        self.assertEqual(priest['committed_overrides'],
                         earned['committed_overrides'])
        self.assertEqual(arrival['walker'], {
            'level': 'l1_2', 'x': 3714, 'y': 463,
            'start': [3354, 643], 'step': 12})
        self.assertEqual(restart['walker'], {
            'level': 'l1_3', 'x': 3354, 'y': 643,
            'start': [3354, 643], 'step': 12})
        self.assertIsNone(restart['current_owner'])
        self.assertEqual(restart['committed_overrides'], {})
        self.assertEqual(restart['quest_requests'], [])
        import datetime
        boundary = {
            'recorded_utc': datetime.datetime.now(
                datetime.timezone.utc).isoformat(),
            'operator_environment': state.get('owner_environment'),
            'idle_seconds_initial': idle,
            'idle_seconds_final': final_idle,
            'source': {
                'edge': 'tg_exit_L1_2.scr',
                'entry': 'L1_2_e_L1_3',
                'entry_cell': [309, 51],
                'center': [3714, 463],
                'source_point': [28, 2935],
                'mask_resource': 'levels\\pack\\l1_3\\bitmaps\\triggers'
                                 '\\trigger_11.csx',
                'source_level': 'l1_3',
                'source_walker_start': [3354, 643],
            },
            'screenshots': [name + '.png' for name in (
                '01-fresh', '05-refused', '05-arrival', '06-priest',
                '07-inventory', '08-journal', '09-restart', '10-fresh-play')],
            'observed': observed,
        }
        with open(os.path.join(out_dir, 'boundary.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(boundary, stream, ensure_ascii=False, indent=2)
        for name in ('01-fresh', '05-refused', '05-arrival', '06-priest',
                     '07-inventory', '08-journal', '09-restart',
                     '10-fresh-play'):
            self.assertGreater(os.path.getsize(
                os.path.join(out_dir, name + '.png')), 1000)



    @unittest.skipUnless(GATE, 'real-Tk commander payment requires ZLATO2RE_TK_UI=1')
    def test_zzzz_commander_payment(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        out_dir = os.path.join(_acquisition(), 'commander-payment-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def fake_mainloop(root, *args, **kwargs):
            from automation.input_gate import last_input_tick
            user32 = ctypes.windll.user32
            root.update()
            _probe_gate(self, 'before l10_1 journey launch')
            find_text(root, 'Open l10_1 commander payment journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if isinstance(w, tkinter.Toplevel)]
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label)
                panel.lift()
                panel.focus_force()
                root.update()
                panel.update()
                hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
                if ctypes.windll.user32.GetForegroundWindow() != hwnd:
                    self.fail('%s: journey window is not foreground' % label)

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def assert_visible(button, label):
                self.assertTrue(button.winfo_viewable(),
                                '%s is not viewable' % label)
                left = button.winfo_rootx()
                top = button.winfo_rooty()
                right = left + button.winfo_width()
                bottom = top + button.winfo_height()
                self.assertGreaterEqual(left, panel.winfo_rootx(),
                                        '%s is clipped at left' % label)
                self.assertGreaterEqual(top, panel.winfo_rooty(),
                                        '%s is clipped at top' % label)
                self.assertLessEqual(
                    right, panel.winfo_rootx() + panel.winfo_width() + 1,
                    '%s is clipped at right' % label)
                self.assertLessEqual(
                    bottom, panel.winfo_rooty() + panel.winfo_height() + 1,
                    '%s is clipped at bottom' % label)

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no button %r' % text)
                assert_visible(button, text)
                button.invoke()
                panel.update()


            def wait_page(page, timeout=40.0):
                import time
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if created[0].view is not None:
                        self.assertEqual(created[0].view['phrase_key'], page)
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached; %r' % (page, status()))

            def select_actor(name):
                gate('before actor selection %s' % name)
                _choose_actor(panel, name)
                panel.update()

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                return [c for c in frames[-1].winfo_children()
                        if c.winfo_class() == 'Button']

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            gate('before first l10_1 read')
            self.assertIn('x=2400 y=1125', status())
            self.assertIsNone(snapshot()['current_owner'])
            shot('01-l10_1-start')
            _choose_actor(panel, 'L10.P540_Turbernian_Commander')
            act('Go to selected actor')
            wait_page(7807)
            shot('02-commander')
            buttons = choices()
            self.assertGreaterEqual(len(buttons), 2)
            gate('before commander reward reply')
            buttons[1].invoke()
            panel.update()
            wait_page(8390)
            earned = snapshot()
            rows = {(row['reference'], row['amount'])
                    for row in created[0]._inventory_rows()}
            self.assertIn((812, 1000), rows)
            self.assertIn((532, 1), rows)
            shot('03-commander-earned')
            act('Dismiss')
            self.assertNotIn('page=', status())
            _choose_exit(panel, 'tg_exit_L10_2.scr')
            act('Take selected exit')
            self.assertEqual(snapshot()['walker']['level'], 'l10_2')
            shot('04-l10_2')
            _choose_actor(panel, 'L10.P543_Anarchists_Agent')
            act('Go to selected actor')
            wait_page(7741)
            shot('05-p543')
            payment_buttons = choices()
            self.assertTrue(payment_buttons)
            payment_button = payment_buttons[0]
            before_fault = snapshot()
            fault_photo = panel.winfo_children()[0].image
            fault_choices = [child.winfo_id() for child in choices()]
            real_prepare = created[0]._owners_after_item_commands

            def fail_after_prepare(candidate):
                owner, ledger = real_prepare(candidate)
                prepared = {(item.item_reference, item.amount)
                            for item in owner.current_owner.items}
                self.assertIn((812, 995), prepared)
                self.assertIn((532, 1), prepared)
                recipient = ledger.get('L10.P543_Anarchists_Agent') or {}
                self.assertEqual(recipient.get('MON_1_0_1'), 5)
                created[0]._owners_after_item_commands = real_prepare
                raise OSError('injected paired payment failure')

            with mock.patch.object(created[0], '_owners_after_item_commands',
                                   side_effect=fail_after_prepare):
                payment_button.invoke()
                panel.update()
            self.assertEqual(created[0]._owners_after_item_commands,
                             real_prepare)
            self.assertIn('injected paired payment failure', status())
            self.assertEqual(snapshot(), before_fault)
            self.assertIs(panel.winfo_children()[0].image, fault_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             fault_choices)
            shot('06-payment-refused')
            payment_button.invoke()
            panel.update()
            wait_page(7750)
            paid = snapshot()
            paid_rows = {(row['reference'], row['amount'])
                         for row in created[0]._inventory_rows()}
            self.assertIn((812, 995), paid_rows)
            self.assertIn((532, 1), paid_rows)
            recipient = dict(created[0].script_owners.get(
                'L10.P543_Anarchists_Agent') or {})
            self.assertEqual(recipient.get('MON_1_0_1'), 5)
            shot('07-payment')
            act('Inventory')
            paid_text = _inventory_listing(panel)[0]
            self.assertNotIn('unavailable', paid_text)
            for row in created[0]._inventory_rows():
                self.assertIn(row['packaged_name'], paid_text)
            act('Recipient owners')
            self.assertIn('L10.P543_Anarchists_Agent', status())
            self.assertIn('amount=5', status())
            shot('08-owners')
            act('Inventory')
            paid_text = _inventory_listing(panel)[0]
            self.assertNotIn('unavailable', paid_text)
            for row in created[0]._inventory_rows():
                self.assertIn(row['packaged_name'], paid_text)
            self.assertEqual({(row['reference'], row['amount'])
                              for row in created[0]._inventory_rows()},
                             paid_rows)
            self.assertEqual(created[0].script_owners.get(
                'L10.P543_Anarchists_Agent'), recipient)
            sword_rows = tuple(created[0]._inventory_rows())
            sword = next(row for row in sword_rows
                         if row['reference'] == 532)
            sword_index = sword_rows.index(sword)
            act('Inventory')
            sword_detail = _inventory_select_row(panel, sword_index)
            self.assertIn('reference=532 amount=1', sword_detail)
            self.assertIn('packaged_weight:', sword_detail)
            shot('08a-sword-detail')
            act('Dismiss')
            post_dismiss = snapshot()
            post_rows = {(row['reference'], row['amount'])
                         for row in created[0]._inventory_rows()}
            self.assertEqual(post_rows, paid_rows)
            self.assertEqual(created[0].script_owners.get(
                'L10.P543_Anarchists_Agent'), recipient)
            self.assertEqual(post_dismiss['current_owner'],
                             paid['current_owner'])
            import placed_checkpoint
            paid_path = os.path.join(_acquisition(), 'paid-l10.json')
            self.assertFalse(os.path.exists(paid_path))
            path_entry = find_entries(panel)[0]
            gate('before paid save path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, paid_path)
            act('Save journey')
            self.assertIn('Journey saved', status())
            self.assertTrue(os.path.isfile(paid_path))
            with open(paid_path, 'rb') as stream:
                paid_bytes = stream.read()
            self.assertGreater(len(paid_bytes), 0)
            saved_paid = snapshot()
            real_replace = placed_checkpoint.os.replace

            def fail_paid_replace(*args, **kwargs):
                placed_checkpoint.os.replace = real_replace
                raise OSError('injected paid writer failure')

            with mock.patch.object(placed_checkpoint.os, 'replace',
                                   side_effect=fail_paid_replace):
                act('Save journey')
            self.assertEqual(placed_checkpoint.os.replace, real_replace)
            self.assertIn('injected paid writer failure', status())
            with open(paid_path, 'rb') as stream:
                self.assertEqual(stream.read(), paid_bytes)
            self.assertEqual(snapshot(), saved_paid)
            act('Save journey')
            with open(paid_path, 'rb') as stream:
                self.assertEqual(stream.read(), paid_bytes)
            act('Restart')
            restarted = snapshot()
            self.assertIsNone(restarted['current_owner'])
            self.assertEqual(created[0].script_owners, {})
            self.assertIn('x=2400 y=1125', status())
            pre_load_state = snapshot()
            pre_load_photo = panel.winfo_children()[0].image
            pre_load_choices = [child.winfo_id() for child in choices()]
            real_paid_decode = placed_checkpoint.decode_paid_l10_checkpoint

            def fail_paid_decode(*args, **kwargs):
                decoded = real_paid_decode(*args, **kwargs)
                placed_checkpoint.decode_paid_l10_checkpoint = real_paid_decode
                raise OSError('injected paid reader preparation failure')

            with mock.patch.object(placed_checkpoint,
                                   'decode_paid_l10_checkpoint',
                                   side_effect=fail_paid_decode):
                act('Load journey')
            self.assertEqual(placed_checkpoint.decode_paid_l10_checkpoint,
                             real_paid_decode)
            self.assertIn('injected paid reader preparation failure', status())
            self.assertEqual(snapshot(), pre_load_state)
            self.assertIs(panel.winfo_children()[0].image, pre_load_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             pre_load_choices)
            act('Load journey')
            self.assertIn('Journey loaded from', status())
            loaded = snapshot()
            self.assertEqual(loaded['walker']['level'], 'l10_2')
            loaded_rows = {(row['reference'], row['amount'])
                           for row in created[0]._inventory_rows()}
            self.assertIn((812, 995), loaded_rows)
            self.assertIn((532, 1), loaded_rows)
            self.assertEqual(created[0].script_owners.get(
                'L10.P543_Anarchists_Agent'), recipient)
            act('Inventory')
            paid_text = _inventory_listing(panel)[0]
            self.assertNotIn('unavailable', paid_text)
            for row in created[0]._inventory_rows():
                self.assertIn(row['packaged_name'], paid_text)
            act('Recipient owners')
            self.assertIn('amount=5', status())
            loaded_swords = tuple(created[0]._inventory_rows())
            loaded_sword = next(row for row in loaded_swords
                                if row['reference'] == 532)
            loaded_index = loaded_swords.index(loaded_sword)
            act('Inventory')
            loaded_detail = _inventory_select_row(panel, loaded_index)
            self.assertIn('reference=532 amount=1', loaded_detail)
            shot('10-paid-loaded')
            import copy
            duplicate_doc = json.loads(paid_bytes.decode('utf-8'))
            duplicate_items = duplicate_doc['owner']['items']
            duplicate_row = next(row for row in duplicate_items
                                 if row['item_reference'] == 812)
            duplicate_items.append(copy.deepcopy(duplicate_row))
            duplicate_path = os.path.join(_acquisition(),
                                          'paid-l10-duplicate.json')
            with open(duplicate_path, 'w', encoding='utf-8') as stream:
                json.dump(duplicate_doc, stream, sort_keys=True,
                          ensure_ascii=False)
            with open(duplicate_path, 'rb') as stream:
                duplicate_bytes = stream.read()
            saved_paid_identity = placed_checkpoint.read_paid_l10_identity(
                placed_checkpoint.read_payload(paid_path))
            path_entry = find_entries(panel)[0]
            path_entry.delete(0, 'end')
            path_entry.insert(0, duplicate_path)
            before_duplicate = snapshot()
            duplicate_photo = panel.winfo_children()[0].image
            duplicate_choices = [child.winfo_id() for child in choices()]
            act('Load journey')
            self.assertIn('paid Hero owner is not exactly 812=995 and 532=1',
                          status())
            self.assertEqual(snapshot(), before_duplicate)
            self.assertIs(panel.winfo_children()[0].image, duplicate_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             duplicate_choices)
            with open(duplicate_path, 'rb') as stream:
                self.assertEqual(stream.read(), duplicate_bytes)
            path_entry.delete(0, 'end')
            path_entry.insert(0, paid_path)
            act('Load journey')
            self.assertIn('Journey loaded from', status())
            reloaded = snapshot()
            self.assertEqual(reloaded['walker']['level'], 'l10_2')
            reloaded_rows = [(row['reference'], row['amount'])
                             for row in created[0]._inventory_rows()]
            from collections import Counter
            self.assertEqual(Counter(reloaded_rows),
                             Counter({(812, 995): 1, (532, 1): 1}))
            for key in ('level', 'target', 'seed', 'area_key'):
                self.assertEqual(reloaded['identity'].get(key),
                                 saved_paid_identity['identity'].get(key))
            self.assertEqual([reloaded['walker']['x'],
                              reloaded['walker']['y']],
                             [saved_paid_identity['walker']['x'],
                              saved_paid_identity['walker']['y']])
            _choose_actor(panel, 'L10.P543_Anarchists_Agent')
            act('Go to selected actor')
            wait_page(7741)
            nonpayment_buttons = choices()
            self.assertGreaterEqual(len(nonpayment_buttons), 2)
            gate('before loaded nonpayment reply')
            nonpayment_buttons[1].invoke()
            panel.update()
            after_nonpayment = snapshot()
            after_rows = Counter(
                (row['reference'], row['amount'])
                for row in created[0]._inventory_rows())
            self.assertEqual(after_rows, Counter(loaded_rows))
            self.assertEqual(created[0].script_owners.get(
                'L10.P543_Anarchists_Agent'), recipient)
            self.assertEqual(after_nonpayment['current_owner'],
                             loaded['current_owner'])
            shot('11-loaded-nonpayment')
            if 'page=' in status():
                act('Dismiss')
            act('Restart')
            final_state = snapshot()
            self.assertIsNone(final_state['current_owner'])
            self.assertEqual(created[0].script_owners, {})
            self.assertIn('x=2400 y=1125', status())
            _choose_actor(panel, 'L10.P540_Turbernian_Commander')
            act('Go to selected actor')
            wait_page(7807)
            fresh_buttons = choices()
            self.assertGreaterEqual(len(fresh_buttons), 2)
            gate('before fresh commander reward reply')
            fresh_buttons[1].invoke()
            panel.update()
            wait_page(8390)
            fresh_rows = {(row['reference'], row['amount'])
                          for row in created[0]._inventory_rows()}
            self.assertIn((812, 1000), fresh_rows)
            self.assertIn((532, 1), fresh_rows)
            self.assertEqual(created[0].script_owners, {})
            shot('12a-fresh-commander-offer')
            import subprocess
            child_out = os.path.join(_acquisition(), 'paid-child.json')
            child_shot = os.path.join(out_dir, '13-paid-child.png')
            env = dict(os.environ)
            env['ZLATO2RE_TK_UI'] = '1'
            child = subprocess.run(
                [sys.executable, os.path.join(ROOT, 'tests',
                                              'paid_gui_reader.py'),
                 paid_path, child_out, child_shot,
                 str(last_input_tick(user32=user32))],
                cwd=ROOT, env=env, capture_output=True, text=True,
                timeout=180)
            self.assertEqual(child.returncode, 0,
                             child.stderr or child.stdout)
            with open(child_out, encoding='utf-8') as stream:
                child_result = json.load(stream)
            self.assertNotEqual(child_result['pid'], os.getpid())
            self.assertEqual(child_result['doc_sha256'],
                             __import__('hashlib').sha256(paid_bytes).hexdigest())
            self.assertEqual(child_result['passive_page'], None)
            self.assertEqual(child_result['passive']['walker']['level'], 'l10_2')
            self.assertEqual(child_result['passive_owner'],
                             [[812, 995], [532, 1]])
            self.assertEqual(child_result['passive_ledger'].get(
                'L10.P543_Anarchists_Agent', {}).get('MON_1_0_1'), 5)
            self.assertIn('page=7741', child_result['p543_status'])
            self.assertEqual(child_result['nonpayment_owner'],
                             [[812, 995], [532, 1]])
            self.assertEqual(child_result['nonpayment_ledger'].get(
                'L10.P543_Anarchists_Agent', {}).get('MON_1_0_1'), 5)
            self.assertIn('page=7807',
                          child_result['restart_commander_status'])
            self.assertTrue(os.path.isfile(child_shot))
            panel.destroy()
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop',
                                   autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture_session):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts, persons_pak=persons,
                                        sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop

    @unittest.skipUnless(GATE, 'real-Tk companion lifecycle requires ZLATO2RE_TK_UI=1')
    def test_zzzzz_companion_lifecycle(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        out_dir = os.path.join(_acquisition(), 'companion-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def work_area():
            class RECT(ctypes.Structure):
                _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                            ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
            rect = RECT()
            if not ctypes.windll.user32.SystemParametersInfoW(
                    0x0030, 0, ctypes.byref(rect), 0):
                raise AssertionError('SPI_GETWORKAREA failed')
            return [rect.left, rect.top, rect.right, rect.bottom]

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before l2_2_1 companion launch')
            find_text(root, 'Open l2_2_1 Zemfira companion journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label + ': before lift')
                panel.lift()
                _probe_gate(self, label + ': before focus_force')
                panel.focus_force()
                _probe_gate(self, label + ': before Tcl focus')
                panel.tk.call('focus', '-force', panel._w)
                root.update()
                panel.update()
                _probe_gate(self, label + ': after focus before foreground')
                hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
                if ctypes.windll.user32.GetForegroundWindow() != hwnd:
                    self.fail('%s: journey window is not foreground' % label)
                _probe_gate(self, label + ': after foreground before effect')

            work = work_area()
            panel.update_idletasks()
            width = min(1000, work[2] - work[0])
            height = min(990, work[3] - work[1])
            gate('before panel work-area placement')
            panel.geometry('%dx%d+%d+%d' % (width, height, work[0], work[1]))
            panel.update()
            work = work_area()
            self.assertGreaterEqual(panel.winfo_rootx(), work[0])
            self.assertGreaterEqual(panel.winfo_rooty(), work[1])
            self.assertLessEqual(panel.winfo_rootx() + panel.winfo_width(),
                                 work[2])
            self.assertLessEqual(panel.winfo_rooty() + panel.winfo_height(),
                                 work[3])

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def assert_visible(button, label):
                self.assertTrue(button.winfo_viewable(),
                                '%s is not viewable' % label)
                left = button.winfo_rootx()
                top = button.winfo_rooty()
                right = left + button.winfo_width()
                bottom = top + button.winfo_height()
                self.assertGreaterEqual(left, panel.winfo_rootx(),
                                        '%s is clipped at left' % label)
                self.assertGreaterEqual(top, panel.winfo_rooty(),
                                        '%s is clipped at top' % label)
                self.assertLessEqual(
                    right, panel.winfo_rootx() + panel.winfo_width() + 1,
                    '%s is clipped at right' % label)
                self.assertLessEqual(
                    bottom, panel.winfo_rooty() + panel.winfo_height() + 1,
                    '%s is clipped at bottom' % label)

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no button %r' % text)
                assert_visible(button, text)
                button.invoke()
                panel.update()

            def find_actor_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if values and not any('executable' in value or
                                              'unavailable:' in value
                                              for value in values):
                            return child
                    found = find_actor_combo(child)
                    if found is not None:
                        return found
                return None

            def select_actor(name):
                combo = find_actor_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if name in value)
                gate('before actor selector current %s' % name)
                combo.current(index)
                gate('before actor selector event %s' % name)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                return [c for c in frames[-1].winfo_children()
                        if c.winfo_class() == 'Button']

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            stage_path = os.path.join(out_dir, 'stages.json')
            stages = []

            def stage(name):
                session = created[0]
                stages.append({
                    'stage': name,
                    'page': None if session.view is None else
                            session.view['phrase_key'],
                    'roster': list(session.party.members),
                    'party_result': session.party_result,
                    'policy': session.policy_state.stored(),
                    'committed': dict(session.committed),
                    'walker': [session.walker.x, session.walker.y],
                    'selectable': [] if session.view is None else
                                  list(session.view['selectable_keys']),
                    'photo': str(panel.winfo_children()[0].image),
                    'choices': [child.winfo_id() for child in choices()],
                    'work_area': list(work),
                    'panel_bounds': [panel.winfo_rootx(),
                                     panel.winfo_rooty(),
                                     panel.winfo_width(),
                                     panel.winfo_height()],
                    'control_bounds': {
                        name: [button.winfo_rootx(),
                               button.winfo_rooty(),
                               button.winfo_width(),
                               button.winfo_height()]
                        for name in ('Party', 'Dismiss', 'Restart')
                        if (button := find_button(panel, name)) is not None},
                })
                with open(stage_path, 'w', encoding='utf-8') as stream:
                    json.dump({'stages': stages}, stream, ensure_ascii=False,
                              indent=1, sort_keys=True)

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                buttons = choices()
                self.assertEqual(len(buttons), len(keys))
                gate('before reply %s' % key)
                buttons[keys.index(key)].invoke()
                panel.update()

            gate('before first l2_2_1 read')
            self.assertIn('x=1200 y=567', status())
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            stage('start')
            shot('01-companion-start')
            act('Party')
            party_window = _party_window(panel)
            self.assertIsNotNone(party_window)
            party_text = _party_view_text(panel)
            self.assertIn('1. L2_1.P143_Zemfira', party_text)
            self.assertIn('companions: 1', party_text)
            select_actor('L2_1.P143_Zemfira')
            act('Go to selected actor')
            _wait_status(self, panel, 'page=886')
            shot('02-zemfira-page886')
            pick(4391)
            self.assertIn('page=4394', status())
            pick(4462)
            self.assertIn('page=4512', status())
            pick(568)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            stage('code0_flee')
            self.assertIs(_party_window(panel), party_window)
            party_text = _party_view_text(panel)
            self.assertIn('code=0', party_text)
            self.assertIn('flag=1', party_text)
            shot('03-code0-party')
            act('Open / nearest speaker')
            self.assertIn('page=886', status())
            pick(6645)
            self.assertIn('page=899', status())
            before_fault = snapshot()
            fault_policy = created[0].policy_state.stored()
            fault_roster = created[0].party.members
            fault_result = created[0].party_result
            fault_photo = panel.winfo_children()[0].image
            fault_choices = [child.winfo_id() for child in choices()]
            real_party = created[0]._apply_party

            def fail_after_party_prepare(candidate):
                roster, result = real_party(candidate)
                self.assertEqual(roster.members, ())
                self.assertEqual(result, 3.0)
                created[0]._apply_party = real_party
                raise OSError('injected companion preparation failure')

            with mock.patch.object(created[0], '_apply_party',
                                   side_effect=fail_after_party_prepare):
                pick(900)
            self.assertEqual(created[0]._apply_party, real_party)
            self.assertIn('injected companion preparation failure', status())
            self.assertEqual(snapshot(), before_fault)
            self.assertEqual(created[0].policy_state.stored(), fault_policy)
            self.assertEqual(created[0].party.members, fault_roster)
            self.assertEqual(created[0].party_result, fault_result)
            self.assertIs(panel.winfo_children()[0].image, fault_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             fault_choices)
            shot('04-companion-refused')
            pick(900)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].party.members, ())
            self.assertEqual(created[0].party_result, 3.0)
            act('Party')
            self.assertIs(_party_window(panel), party_window)
            party_text = _party_view_text(panel)
            self.assertIn('members: (none)', party_text)
            self.assertIn('companions: 0', party_text)
            self.assertIn('retained orders', party_text)
            self.assertIn('code=0', party_text)
            self.assertIn('active=no', party_text)
            self.assertIn('last authored result: 3.0', party_text)
            stage('removed_empty_inactive')
            shot('05-removed-empty-inactive')
            act('Open / nearest speaker')
            self.assertIn('page=15090', status())
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(created[0].party_result, 2.0)
            self.assertEqual(created[0].committed.get('HeroHasParty'), 2.0)
            self.assertIs(_party_window(panel), party_window)
            party_text = _party_view_text(panel)
            self.assertIn('1. L2_1.P143_Zemfira', party_text)
            self.assertIn('companions: 1', party_text)
            self.assertIn('last authored result: 2.0', party_text)
            stage('reunion_addback_before_reply')
            shot('06-reunion-addback')
            pick(15088)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('L23_zevfira_povtor'),
                             10.0)
            act('Open / nearest speaker')
            self.assertIn('page=886', status())
            pick(4391)
            pick(4443)
            self.assertIn('page=9741', status())
            pick(568)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].policy_state.stored()[
                'policies']['L2_1.P143_Zemfira'], 1)
            stage('changed_code1')
            act('Open / nearest speaker')
            self.assertIn('page=886', status())
            stage('repeated_party_before')
            before_reads = snapshot()
            read_photo = panel.winfo_children()[0].image
            read_choices = [child.winfo_id() for child in choices()]
            self.assertIs(_party_window(panel), party_window)
            party_text = _party_view_text(panel)
            self.assertIn('code=1', party_text)
            self.assertIn('flag=1', party_text)
            act('Party')
            self.assertIs(_party_window(panel), party_window)
            self.assertEqual(_party_view_text(panel), party_text)
            self.assertEqual(snapshot(), before_reads)
            self.assertEqual(created[0].view['phrase_key'], 886)
            self.assertIs(panel.winfo_children()[0].image, read_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             read_choices)
            stage('repeated_party_after')
            shot('07-changed-code1')
            act('Dismiss')
            self.assertIsNone(created[0].view)
            act('Restart')
            self.assertIn('Journey restarted at 1200,567', status())
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(created[0].policy_state.stored(),
                             {'policies': {}, 'flags': {}})
            self.assertEqual(created[0].committed, {})
            self.assertIs(_party_window(panel), party_window)
            party_text = _party_view_text(panel)
            self.assertIn('1. L2_1.P143_Zemfira', party_text)
            self.assertNotIn('code=0', party_text)
            self.assertNotIn('code=1', party_text)
            stage('restart_fresh')
            shot('08-restart-fresh')
            select_actor('L2_1.P143_Zemfira')
            act('Go to selected actor')
            _wait_status(self, panel, 'page=886')
            fresh_keys = list(created[0].view['selectable_keys'])
            self.assertIn(892, fresh_keys)
            pick(892)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(created[0].policy_state.stored(),
                             {'policies': {}, 'flags': {}})
            stage('fresh_offer_consumed')
            shot('09-fresh-offer')
            panel.destroy()
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before Toplevel creation')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before Toplevel focus_force')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop',
                                   autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture_session):
                            input_play.play(scene, scale=7, levels_pak=levels,
                                            scripts_pak=scripts,
                                            persons_pak=persons,
                                            sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop

    @unittest.skipUnless(GATE, 'real-Tk companion excursion requires ZLATO2RE_TK_UI=1')
    def test_zzzzzz_companion_excursion(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        import scene_render
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        out_dir = os.path.join(_acquisition(), 'excursion-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def work_area():
            class RECT(ctypes.Structure):
                _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                            ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
            rect = RECT()
            if not ctypes.windll.user32.SystemParametersInfoW(
                    0x0030, 0, ctypes.byref(rect), 0):
                raise AssertionError('SPI_GETWORKAREA failed')
            return [rect.left, rect.top, rect.right, rect.bottom]

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before l2_2_1 excursion launch')
            find_text(root, 'Open l2_2_1 Zemfira companion journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label + ': before lift')
                panel.lift()
                _probe_gate(self, label + ': before focus_force')
                panel.focus_force()
                _probe_gate(self, label + ': before Tcl focus')
                panel.tk.call('focus', '-force', panel._w)
                root.update()
                panel.update()
                _probe_gate(self, label + ': after focus before foreground')
                hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
                if ctypes.windll.user32.GetForegroundWindow() != hwnd:
                    self.fail('%s: journey window is not foreground' % label)
                _probe_gate(self, label + ': after foreground before effect')

            work = work_area()
            panel.update_idletasks()
            width = min(1000, work[2] - work[0])
            height = min(990, work[3] - work[1])
            gate('before excursion panel work-area placement')
            panel.geometry('%dx%d+%d+%d' % (width, height, work[0], work[1]))
            panel.update()
            work = work_area()
            self.assertLessEqual(panel.winfo_rootx() + panel.winfo_width(),
                                 work[2])
            self.assertLessEqual(panel.winfo_rooty() + panel.winfo_height(),
                                 work[3])

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def assert_visible(button, label):
                self.assertTrue(button.winfo_viewable(),
                                '%s is not viewable' % label)
                left = button.winfo_rootx()
                top = button.winfo_rooty()
                right = left + button.winfo_width()
                bottom = top + button.winfo_height()
                self.assertGreaterEqual(left, panel.winfo_rootx())
                self.assertGreaterEqual(top, panel.winfo_rooty())
                self.assertLessEqual(
                    right, panel.winfo_rootx() + panel.winfo_width() + 1)
                self.assertLessEqual(
                    bottom, panel.winfo_rooty() + panel.winfo_height() + 1)
                self.assertGreaterEqual(left, work[0])
                self.assertGreaterEqual(top, work[1])
                self.assertLessEqual(right, work[2])
                self.assertLessEqual(bottom, work[3])

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no button %r' % text)
                assert_visible(button, text)
                button.invoke()
                panel.update()

            def find_actor_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if values and not any('executable' in value or
                                              'unavailable:' in value
                                              for value in values):
                            return child
                    found = find_actor_combo(child)
                    if found is not None:
                        return found
                return None

            def select_actor(name):
                combo = find_actor_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if name in value)
                gate('before actor selector current %s' % name)
                combo.current(index)
                gate('before actor selector event %s' % name)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()

            def choices_frame():
                frames = [child for child in panel.winfo_children()
                          if child.winfo_class() == 'Frame']
                return frames[-1] if frames else None

            def find_exit_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if any('tg_' in value for value in values):
                            return child
                    found = find_exit_combo(child)
                    if found is not None:
                        return found
                return None

            def select_exit(needle):
                combo = find_exit_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if needle in value)
                gate('before exit selector current %s' % needle)
                combo.current(index)
                gate('before exit selector event %s' % needle)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()
                return combo

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                return [c for c in frames[-1].winfo_children()
                        if c.winfo_class() == 'Button']

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                buttons = choices()
                self.assertEqual(len(buttons), len(keys))
                gate('before reply %s' % key)
                buttons[keys.index(key)].invoke()
                panel.update()

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                panel.update_idletasks()
                panel.update()
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            stage_path = os.path.join(out_dir, 'stages.json')
            stages = []

            def stage(name):
                session = created[0]
                panel.update_idletasks()
                panel.update()
                inspect = snapshot()
                actor = find_actor_combo(panel)
                exits = find_exit_combo(panel)
                stages.append({
                    'stage': name,
                    'page': None if session.view is None else
                            session.view['phrase_key'],
                    'party_window': (None if _party_window(panel) is None
                                     else str(_party_window(panel))),
                    'party_text': (None if _party_window(panel) is None
                                   else _party_view_text(panel)),
                    'roster': None if session.party is None else
                              list(session.party.members),
                    'party_result': session.party_result,
                    'policy': session.policy_state.stored(),
                    'committed': dict(session.committed),
                    'walker': [session.walker.x, session.walker.y],
                    'level': session.level,
                    'entry': session.entry_point,
                    'selectable': [] if session.view is None else
                                  list(session.view['selectable_keys']),
                    'replies': [] if session.view is None else
                               list(session.view['reply_keys']),
                    'photo': str(panel.winfo_children()[0].image),
                    'choices': [child.winfo_id() for child in choices()],
                    'inspect': {
                        'current_owner': inspect['current_owner'],
                        'quest_requests': inspect['quest_requests'],
                        'calculated_diary': inspect['calculated_diary'],
                        'script_owners': inspect['script_owners'],
                        'last_reply': inspect['last_reply'],
                        'delivery': inspect['delivery'],
                    },
                    'scene': {
                        'name': session.walk_scene.name,
                        'id': id(session.walk_scene),
                        'walker_scene_id': id(session.walker.scene),
                        'same_scene': session.walker.scene is session.walk_scene,
                    },
                    'actor_selector': {
                        'values': list(actor['values']) if actor else [],
                        'index': actor.current() if actor else -1,
                    },
                    'exit_selector': {
                        'values': list(exits['values']) if exits else [],
                        'index': exits.current() if exits else -1,
                    },
                    'actor_rows': [[row['person_id'], list(row['position'])]
                                   for row in session.speaker_rows()],
                    'exit_rows': [[row['script'], row['target'],
                                   row['entry_token'], row['entry_position']]
                                  for row in session.exit_rows()],
                    'work_area': list(work),
                    'panel_bounds': [panel.winfo_rootx(),
                                     panel.winfo_rooty(),
                                     panel.winfo_width(),
                                     panel.winfo_height()],
                    'control_bounds': {
                        label: [button.winfo_rootx(),
                                button.winfo_rooty(),
                                button.winfo_width(),
                                button.winfo_height()]
                        for label in ('Party', 'Trade preview', 'Dismiss',
                                      'Restart')
                        if (button := find_button(panel, label)) is not None},
                })
                with open(stage_path, 'w', encoding='utf-8') as stream:
                    json.dump({'stages': stages}, stream, ensure_ascii=False,
                              indent=1, sort_keys=True)

            gate('before excursion start read')
            self.assertIn('x=1200 y=567', status())
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            stage('start')
            shot('01-start')
            select_actor('L2_1.P143_Zemfira')
            act('Go to selected actor')
            _wait_status(self, panel, 'page=886')
            pick(4391)
            pick(4462)
            pick(568)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            stage('code0_flee')
            shot('02-code0')
            act('Party')
            party_window = _party_window(panel)
            self.assertIsNotNone(party_window)
            party_text = _party_view_text(panel)
            self.assertIn('code=0', party_text)
            self.assertIn('flag=1', party_text)
            _capture_party(self, panel, out_dir, 'party-01-code0', gate)

            combo = select_exit('tg_exit_L2_1.scr')
            exit_values = tuple(combo['values'])
            exit_index = combo.current()
            self.assertIn('executable exit-select', exit_values[exit_index])
            before_fault = snapshot()
            fault_photo = panel.winfo_children()[0].image
            fault_choices = [child.winfo_id() for child in choices()]
            real_player_init = scene_render.Player.__init__

            def fail_after_player(self, *args, **kwargs):
                real_player_init(self, *args, **kwargs)
                if self.scene.name.casefold() == 'l2_1':
                    scene_render.Player.__init__ = real_player_init
                    raise OSError('injected destination preparation failure')

            scene_render.Player.__init__ = fail_after_player
            try:
                act('Take selected exit')
            finally:
                scene_render.Player.__init__ = real_player_init
            self.assertIs(scene_render.Player.__init__, real_player_init)
            self.assertIn('injected destination preparation failure', status())
            self.assertEqual(snapshot(), before_fault)
            self.assertEqual(tuple(combo['values']), exit_values)
            self.assertEqual(combo.current(), exit_index)
            self.assertIs(panel.winfo_children()[0].image, fault_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             fault_choices)
            stage('outward_fault')
            shot('03-outward-fault')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l2_1')
            self.assertEqual((created[0].walker.x, created[0].walker.y),
                             (594, 751))
            self.assertEqual(created[0].entry_point['name'],
                             'L2_1_e_L2_2_1')
            stage('arrived_l2_1')
            shot('04-arrived-l2_1')
            self.assertIs(_party_window(panel), party_window)
            party_text = _party_view_text(panel)
            self.assertIn('roster: unavailable', party_text)
            self.assertIn('retained orders', party_text)
            self.assertIn('code=0', party_text)
            self.assertIn('active=no', party_text)
            _capture_party(self, panel, out_dir, 'party-02-unavailable-retained', gate)
            stage('l2_1_party_retained')
            shot('05-party-unavailable-retained')
            act('Inventory')
            self.assertIsNotNone(_inventory_window(panel))
            act('Journal')
            self.assertIsNotNone(_journal_window(panel))
            inventory_rows = created[0]._inventory_rows()
            owner_before = snapshot()['current_owner']
            select_actor('L2_1.P55_Korchma_Trader1')
            act('Go to selected actor')
            _wait_status(self, panel, 'page=11654')
            shot('06-p55')
            pick(4293)
            self.assertIsNone(created[0].view)
            self.assertIsNotNone(created[0].trade_preview)
            self.assertEqual(created[0].trade_preview['inventory_reference'],
                             'inv009_armor_trader')
            preview_text = json.dumps(created[0].trade_preview, sort_keys=True)
            stage('p55_preview_before_read')
            act('Trade preview')
            trade_window = _trade_window(panel)
            self.assertIsNotNone(trade_window)
            trade_labels = _trade_labels(panel)
            self.assertTrue(any('Trade request from' in label
                                for label in trade_labels))
            self.assertTrue(any('inv009_armor_trader' in label
                                for label in trade_labels))
            self.assertTrue(any('rows 1..20 of 417' in label
                                for label in trade_labels))
            self.assertEqual(json.dumps(created[0].trade_preview,
                                        sort_keys=True), preview_text)
            self.assertEqual(snapshot()['current_owner'], owner_before)
            self.assertEqual(created[0]._inventory_rows(), inventory_rows)
            assert_visible(find_exit_combo(panel), 'preview exit selector')
            assert_visible(find_button(panel, 'Take selected exit'),
                           'preview Take selected exit')
            stage('p55_preview_readonly')
            shot('07-p55-preview')

            select_exit('tg_exit_L2_2_1.scr')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l2_2_1')
            self.assertEqual(created[0].entry_point['name'],
                             'L2_2_1_e_L2_1')
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            members_before = created[0].party.members
            self.assertIs(_party_window(panel), party_window)
            party_text = _party_view_text(panel)
            self.assertIn('1. L2_1.P143_Zemfira', party_text)
            self.assertNotIn('roster: unavailable', party_text)
            self.assertIn('code=0', party_text)
            _capture_party(self, panel, out_dir, 'party-03-returned', gate)
            stage('returned_l2_2_1')
            shot('08-returned')
            select_actor('L2_1.P143_Zemfira')
            act('Go to selected actor')
            _wait_status(self, panel, 'page=886')
            self.assertEqual(created[0].party.members, members_before)
            stage('returned_page886_no_duplicate')
            pick(4391)
            pick(4443)
            pick(568)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].policy_state.stored()[
                'policies']['L2_1.P143_Zemfira'], 1)
            stage('changed_code1')
            shot('09-changed-code1')
            act('Restart')
            self.assertIn('Journey restarted at 1200,567', status())
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(created[0].policy_state.stored(),
                             {'policies': {}, 'flags': {}})
            self.assertEqual(created[0].committed, {})
            self.assertIs(_party_window(panel), party_window)
            party_text = _party_view_text(panel)
            self.assertIn('1. L2_1.P143_Zemfira', party_text)
            self.assertNotIn('code=0', party_text)
            self.assertNotIn('code=1', party_text)
            self.assertIn('last authored result: unset', party_text)
            _capture_party(self, panel, out_dir, 'party-04-restart', gate)
            stage('restart')
            shot('10-restart')
            select_actor('L2_1.P143_Zemfira')
            act('Go to selected actor')
            _wait_status(self, panel, 'page=886')
            fresh_keys = list(created[0].view['selectable_keys'])
            self.assertIn(892, fresh_keys)
            pick(892)
            self.assertIsNone(created[0].view)
            stage('fresh_offer')
            shot('11-fresh-offer')
            close_button = find_button(party_window, 'Close party')
            self.assertIsNotNone(close_button)
            close_button.invoke()
            panel.update()
            self.assertIsNone(_party_window(panel))
            act('Restart')
            self.assertIsNone(_party_window(panel))
            act('Party')
            reactivated = _party_window(panel)
            self.assertIsNotNone(reactivated)
            self.assertIsNot(reactivated, party_window)
            self.assertIn('1. L2_1.P143_Zemfira',
                          _party_view_text(panel))
            panel.destroy()
            try:
                alive = reactivated.winfo_exists()
            except tkinter.TclError:
                alive = 0
            self.assertEqual(alive, 0)
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before Toplevel creation')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before Toplevel focus_force')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop',
                                   autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture_session):
                            input_play.play(scene, scale=7, levels_pak=levels,
                                            scripts_pak=scripts,
                                            persons_pak=persons,
                                            sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop

    @unittest.skipUnless(GATE, 'real-Tk companion persistence requires ZLATO2RE_TK_UI=1')
    def test_zzzzzzz_companion_persistence(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_checkpoint
        import placed_terminal

        out_dir = os.path.join(_acquisition(), 'companion-persistence-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def read_bytes(path):
            with open(path, 'rb') as stream:
                return stream.read()

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def work_area():
            class RECT(ctypes.Structure):
                _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                            ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
            rect = RECT()
            if not ctypes.windll.user32.SystemParametersInfoW(
                    0x0030, 0, ctypes.byref(rect), 0):
                raise AssertionError('SPI_GETWORKAREA failed')
            return [rect.left, rect.top, rect.right, rect.bottom]

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before l2_2_1 persistence launch')
            find_text(root, 'Open l2_2_1 Zemfira companion journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label + ': before lift')
                panel.lift()
                _probe_gate(self, label + ': before focus_force')
                panel.focus_force()
                _probe_gate(self, label + ': before Tcl focus')
                panel.tk.call('focus', '-force', panel._w)
                root.update()
                panel.update()
                _probe_gate(self, label + ': after focus before foreground')
                hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
                if ctypes.windll.user32.GetForegroundWindow() != hwnd:
                    self.fail('%s: journey window is not foreground' % label)
                _probe_gate(self, label + ': after foreground before effect')

            work = work_area()
            panel.update_idletasks()
            width = min(1000, work[2] - work[0])
            height = min(990, work[3] - work[1])
            gate('before persistence panel placement')
            panel.geometry('%dx%d+%d+%d' % (width, height, work[0], work[1]))
            panel.update()
            work = work_area()

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no button %r' % text)
                button.invoke()
                panel.update()

            def find_actor_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if values and not any('executable' in value or
                                              'unavailable:' in value
                                              for value in values):
                            return child
                    found = find_actor_combo(child)
                    if found is not None:
                        return found
                return None

            def select_actor(name):
                combo = find_actor_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if name in value)
                gate('before actor selection %s' % name)
                combo.current(index)
                gate('before actor event %s' % name)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                return [c for c in frames[-1].winfo_children()
                        if c.winfo_class() == 'Button']

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                buttons = choices()
                index = keys.index(key)
                gate('before reply %s' % key)
                buttons[index].invoke()
                panel.update()

            def find_entries(widget):
                found = []
                for child in widget.winfo_children():
                    if child.winfo_class() == 'Entry':
                        found.append(child)
                    found.extend(find_entries(child))
                return found

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                panel.update_idletasks()
                panel.update()
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            def stage(name):
                panel.update_idletasks()
                panel.update()
                session = created[0]
                actor = find_actor_combo(panel)
                return {
                    'stage': name,
                    'page': None if session.view is None else
                            session.view['phrase_key'],
                    'roster': list(session.party.members),
                    'party_result': session.party_result,
                    'policy': session.policy_state.stored(),
                    'committed': dict(session.committed),
                    'walker': [session.walker.x, session.walker.y],
                    'scene_id': id(session.walk_scene),
                    'player_id': id(session.walker),
                    'party_id': id(session.party),
                    'policy_id': id(session.policy_state),
                    'actor_index': actor.current() if actor else -1,
                    'actor_values': list(actor['values']) if actor else [],
                    'photo': str(panel.winfo_children()[0].image),
                    'choices': [child.winfo_id() for child in choices()],
                }

            stages = []

            def record(name):
                stages.append(stage(name))
                with open(os.path.join(out_dir, 'stages.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'stages': stages}, stream, ensure_ascii=False,
                              indent=1, sort_keys=True)

            select_actor('L2_1.P143_Zemfira')
            act('Go to selected actor')
            _wait_status(self, panel, 'page=886')
            pick(4391)
            pick(4462)
            pick(568)
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(created[0].policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            record('earned_A')
            path_entry = find_entries(panel)[0]
            a_path = os.path.join(_acquisition(), 'companion-a.json')
            fault_path = os.path.join(_acquisition(), 'companion-fault.json')
            b_path = os.path.join(_acquisition(), 'companion-b.json')
            unsupported = os.path.join(_acquisition(), 'unsupported.json')
            with open(unsupported, 'w', encoding='utf-8') as stream:
                json.dump({'schema': 99, 'profile': 'unsupported'}, stream)
            gate('before A save path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, a_path)
            act('Save journey')
            self.assertIn('Journey saved', status())
            a_bytes = read_bytes(a_path)
            self.assertIn(placed_checkpoint.WALKER_COMPANION_PROFILE,
                          a_bytes.decode('utf-8'))
            gate('before fault-path save')
            path_entry.delete(0, 'end')
            path_entry.insert(0, fault_path)
            act('Save journey')
            fault_bytes = read_bytes(fault_path)
            self.assertEqual(fault_bytes, a_bytes)

            act('Open / nearest speaker')
            self.assertIn('page=886', status())
            pick(6645)
            pick(900)
            self.assertEqual(created[0].party.members, ())
            self.assertEqual(created[0].party_result, 3.0)
            record('removed_B')
            gate('before B save path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, b_path)
            act('Save journey')
            self.assertIn('Journey saved', status())
            b_bytes = read_bytes(b_path)
            self.assertNotEqual(a_bytes, b_bytes)
            shot('01-removed-B-saved')

            real_replace = placed_checkpoint.os.replace

            def fail_replace(*args, **kwargs):
                placed_checkpoint.os.replace = real_replace
                raise OSError('injected companion writer failure')

            before_writer = stage('before_writer_fault')
            gate('before writer-fault path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, fault_path)
            with mock.patch.object(placed_checkpoint.os, 'replace',
                                   side_effect=fail_replace):
                act('Save journey')
            self.assertIs(placed_checkpoint.os.replace, real_replace)
            self.assertIn('injected companion writer failure', status())
            self.assertEqual(read_bytes(fault_path), a_bytes)
            after_writer = stage('after_writer_fault')
            before_writer.pop('stage')
            after_writer.pop('stage')
            self.assertEqual(after_writer, before_writer)
            act('Save journey')
            self.assertIn('Journey saved', status())
            self.assertEqual(read_bytes(fault_path), b_bytes)

            open_page = stage('open_page_before_load')
            act('Open / nearest speaker')
            self.assertIn('page=15090', status())
            before_open_load = stage('page_open_load_refused')
            act('Load journey')
            self.assertIn('cannot load while a page is open', status())
            after_open_load = stage('page_open_load_after')
            before_open_load.pop('stage')
            after_open_load.pop('stage')
            self.maxDiff = None
            self.assertEqual(after_open_load, before_open_load)
            before_open_save = stage('page_open_save_before')
            open_save_bytes = read_bytes(fault_path)
            act('Save journey')
            self.assertIn('cannot save while a page is open', status())
            after_open_save = stage('page_open_save_after')
            before_open_save.pop('stage')
            after_open_save.pop('stage')
            self.assertEqual(after_open_save, before_open_save)
            self.assertEqual(read_bytes(fault_path), open_save_bytes)
            act('Dismiss')

            gate('before A load path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, a_path)
            before_reader = stage('before_reader_fault')
            fault_scene = created[0].walk_scene
            fault_player = created[0].walker
            fault_party = created[0].party
            fault_policy = created[0].policy_state
            fault_photo = panel.winfo_children()[0].image
            fault_choices = [child.winfo_id() for child in choices()]
            real_decode = placed_checkpoint.decode_walker_companion_checkpoint

            def fail_decode(*args, **kwargs):
                decoded = real_decode(*args, **kwargs)
                placed_checkpoint.decode_walker_companion_checkpoint = real_decode
                raise OSError('injected companion reader failure')

            placed_checkpoint.decode_walker_companion_checkpoint = fail_decode
            try:
                act('Load journey')
            finally:
                placed_checkpoint.decode_walker_companion_checkpoint = real_decode
            self.assertIn('injected companion reader failure', status())
            after_reader = stage('after_reader_fault')
            self.assertEqual(after_reader['roster'], before_reader['roster'])
            self.assertEqual(after_reader['party_result'],
                             before_reader['party_result'])
            self.assertEqual(after_reader['policy'], before_reader['policy'])
            self.assertEqual(after_reader['committed'],
                             before_reader['committed'])
            self.assertEqual(after_reader['walker'], before_reader['walker'])
            self.assertEqual(after_reader['actor_index'],
                             before_reader['actor_index'])
            self.assertIs(created[0].walk_scene, fault_scene)
            self.assertIs(created[0].walker, fault_player)
            self.assertIs(created[0].party, fault_party)
            self.assertIs(created[0].policy_state, fault_policy)
            self.assertIs(panel.winfo_children()[0].image, fault_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             fault_choices)
            act('Load journey')
            self.assertIn('Journey loaded from', status())
            self.assertEqual(read_bytes(a_path), a_bytes)
            loaded_a = stage('loaded_A')
            self.assertEqual(loaded_a['roster'],
                             ['L2_1.P143_Zemfira'])
            self.assertEqual(loaded_a['party_result'], None)
            self.assertEqual(loaded_a['policy'],
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertEqual(loaded_a['committed'], {})
            self.assertEqual(loaded_a['walker'], [1248, 567])
            shot('02-loaded-A')

            gate('before B load path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, b_path)
            act('Load journey')
            self.assertIn('Journey loaded from', status())
            loaded_b = stage('loaded_B')
            self.assertEqual(loaded_b['roster'], [])
            self.assertEqual(loaded_b['party_result'], 3.0)
            self.assertEqual(loaded_b['committed'],
                             {'L23_zevfira_povtor': 4.0})
            act('Party')
            party_text = _party_view_text(panel)
            self.assertIn('members: (none)', party_text)
            self.assertIn('last authored result: 3.0', party_text)
            act('Inventory')
            act('Journal')
            shot('03-loaded-B-party')

            act('Open / nearest speaker')
            self.assertIn('page=15090', status())
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            pick(15088)
            self.assertEqual(created[0].party_result, 2.0)
            record('reunion_after_B')
            shot('04-reunion')

            gate('before unsupported load path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, unsupported)
            before_bad = stage('before_unsupported')
            act('Load journey')
            self.assertIn('Journey load refused', status())
            after_bad = stage('after_unsupported')
            before_bad.pop('stage')
            after_bad.pop('stage')
            self.assertEqual(after_bad, before_bad)

            import subprocess
            child_out = os.path.join(_acquisition(), 'companion-child.json')
            child_shot = os.path.join(out_dir, '05-companion-child.png')
            env = dict(os.environ)
            env['ZLATO2RE_TK_UI'] = '1'
            from automation.input_gate import last_input_tick
            child = subprocess.run(
                [sys.executable, os.path.join(ROOT, 'tests',
                                              'companion_gui_reader.py'),
                 b_path, child_out, child_shot,
                 str(last_input_tick(user32=ctypes.windll.user32))],
                cwd=ROOT, env=env, capture_output=True, text=True,
                timeout=240)
            self.assertEqual(child.returncode, 0,
                             child.stderr or child.stdout)
            with open(child_out, encoding='utf-8') as stream:
                child_result = json.load(stream)
            self.assertNotEqual(child_result['pid'], os.getpid())
            self.assertEqual(child_result['doc_sha256'],
                             __import__('hashlib').sha256(b_bytes).hexdigest())
            self.assertEqual(child_result['passive_page'], None)
            self.assertEqual(child_result['passive_stage']['roster'], [])
            self.assertEqual(child_result['passive_stage']['party_result'], 3.0)
            self.assertEqual(child_result['passive_stage']['policy'],
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertEqual(child_result['passive_stage']['walker'],
                             [1248, 567])
            self.assertEqual(child_result['reunion_page']['page'], 15090)
            self.assertEqual(child_result['changed_code1']['policy'],
                             {'policies': {'L2_1.P143_Zemfira': 1},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            self.assertEqual(child_result['restart']['walker'], [1200, 567])
            self.assertEqual(child_result['restart']['policy'],
                             {'policies': {}, 'flags': {}})
            self.assertEqual(child_result['fresh_page']['page'], 886)
            self.assertTrue(os.path.isfile(child_shot))
            self.assertTrue(os.path.isfile(
                child_shot.replace('.png', '-retained.png')))
            for capture_name in child_result['captures']:
                self.assertTrue(os.path.isfile(
                    os.path.join(out_dir, capture_name)))
            self.assertIn('members: (none)',
                          child_result['passive_party_status'])
            for stage_name in ('passive_stage', 'reunion_page', 'restart'):
                bounds = child_result[stage_name]['client_bounds']
                work = child_result[stage_name]['work_area']
                self.assertGreaterEqual(bounds[0], work[0])
                self.assertGreaterEqual(bounds[1], work[1])
                self.assertLessEqual(bounds[0] + bounds[2], work[2])
                self.assertLessEqual(bounds[1] + bounds[3], work[3])
            record('loaded_B_child_complete')
            panel.destroy()
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before Toplevel creation')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before Toplevel focus_force')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop',
                                   autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture_session):
                            input_play.play(scene, scale=7, levels_pak=levels,
                                            scripts_pak=scripts,
                                            persons_pak=persons,
                                            sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop

    @unittest.skipUnless(GATE, 'real-Tk commander progression requires ZLATO2RE_TK_UI=1')
    def test_zzzzzzzz_c334_l21_2_round_trip(self):
        from unittest import mock
        import tkinter
        from PIL import ImageGrab
        import input_play
        import placed_terminal
        import placed_checkpoint
        import scene_render

        out_dir = os.path.join(_acquisition(), 'c334-shots')
        os.makedirs(out_dir, exist_ok=True)
        save_path = ('runs/c255-acq-20261120T215302Z-19904-723200/'
                     'commander-progression-shots/c333-l10_5.journey')
        self.assertTrue(os.path.exists(save_path), save_path)
        with open(save_path, 'rb') as stream:
            save_bytes = stream.read()
        self.assertEqual(
            hashlib.sha256(save_bytes).hexdigest(),
            '6d5445e7e1f262427574d98c4366289a9edef2fc0b8f0c9bb728eab41d9046a2')
        self.assertEqual(placed_checkpoint.document_profile(save_bytes),
                         placed_checkpoint.L10_5_WALK_PROFILE)
        self.assertTrue(placed_terminal.walk_target_supported(
            'l10_5', 'tg_exit_L21_2.scr', 'l21_2'))
        self.assertTrue(placed_terminal.walk_target_supported(
            'l21_2', 'tg_exit_L10_5.scr', 'l10_5'))
        self.assertFalse(placed_terminal.walk_target_supported(
            'l10_5', 'tg_exit_L10_2_1.scr', 'l10_2_1'))
        self.assertNotIn('l21_2', placed_terminal.WALK_DESTINATIONS)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        artifact = {}

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C334 launcher')
            def find_text(widget, text):
                for child in widget.winfo_children():
                    try:
                        if text in child.cget('text'):
                            return child
                    except Exception:
                        pass
                    found = find_text(child, text)
                    if found is not None:
                        return found
                return None

            launcher = find_text(
                root, 'l10_1 commander payment journey')
            self.assertIsNotNone(launcher)
            launcher.invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]
            panel.test_hooks['audio_backend'] = None
            session = created[0]

            def gate(label):
                panel.lift()
                panel.focus_force()
                panel.update()
                hwnd = ctypes.windll.user32.GetAncestor(
                    panel.winfo_id(), 2)
                pid = ctypes.c_ulong()
                ctypes.windll.user32.GetWindowThreadProcessId(
                    hwnd, ctypes.byref(pid))
                self.assertEqual(pid.value, os.getpid())
                self.assertEqual(
                    ctypes.windll.user32.GetForegroundWindow(), hwnd,
                    '%s: journey foreground lost' % label)
                _probe_gate(self, label)

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def press(text):
                gate('before C334 %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def find_exit_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if any('tg_' in value for value in values):
                            return child
                    found = find_exit_combo(child)
                    if found is not None:
                        return found
                return None

            def select_exit(needle):
                combo = find_exit_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if needle in value)
                gate('before C334 exit current %s' % needle)
                combo.current(index)
                gate('before C334 exit event %s' % needle)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()
                return combo

            def status():
                return _journey_status(panel)

            def snapshot():
                buf = io.StringIO()
                session.print_inspect(buf)
                return json.loads(buf.getvalue())

            def owner():
                return sorted([entry['reference'], entry['amount']]
                              for entry in session._inventory_rows())

            def wait_level(level, label):
                gate('before C334 %s wait' % label)
                deadline = time.monotonic() + 120.0
                while time.monotonic() < deadline:
                    panel.update()
                    if session.level == level:
                        return
                    time.sleep(0.02)
                self.fail('%s: level %s not reached; %r'
                          % (label, level, status()))

            def shot(name):
                gate('before C334 shot %s' % name)
                x = panel.winfo_rootx()
                y = panel.winfo_rooty()
                ImageGrab.grab(
                    bbox=(x, y, x + panel.winfo_width(),
                          y + panel.winfo_height())).save(
                              os.path.join(out_dir, name + '.png'))

            gate('before C334 checkpoint state')
            self.assertEqual(session.level, 'l10_5')
            self.assertEqual(session.entry_point['name'],
                             'L10_5_e_L10_1')
            self.assertEqual([session.walker.x, session.walker.y],
                             [594, 1042])
            self.assertIsNone(session.view)
            owner_before = owner()
            committed_before = dict(session.committed)
            self.assertEqual(owner_before, [[532, 1], [812, 1000]])
            artifact.update({'start': {'level': 'l10_5',
                                       'entry': 'L10_5_e_L10_1',
                                       'xy': [594, 1042],
                                       'owner': owner_before,
                                       'committed': committed_before}})
            row = next(row for row in session.exit_rows()
                       if row['target'] == 'L21_2')
            self.assertTrue(row['executable'])
            self.assertEqual(row['entry_token'], 'L21_2_e_L10_5')
            self.assertEqual(row['entry_position'], [95, 338])
            self.assertEqual(row['direction'], 0)
            self.assertIsNotNone(row['point'])
            self.assertIsNotNone(row['rectangle'])
            combo = select_exit('tg_exit_L21_2.scr')
            photo = panel.winfo_children()[0].image
            choice = getattr(panel, 'journey_exit_choice', None)
            selected = (tuple(str(v) for v in combo['values']),
                        combo.current(), combo.get(), choice)
            real_player = scene_render.Player.__init__

            def fail_l21(player_self, *args, **kwargs):
                real_player(player_self, *args, **kwargs)
                if player_self.scene.name.casefold() == 'l21_2':
                    scene_render.Player.__init__ = real_player
                    raise OSError('injected C334 l21_2 failure')

            gate('before C334 l21_2 refusal')
            scene_render.Player.__init__ = fail_l21
            try:
                press('Take selected exit')
            finally:
                scene_render.Player.__init__ = real_player
            self.assertIn('injected C334 l21_2 failure', status())
            self.assertEqual(session.level, 'l10_5')
            self.assertEqual(tuple(str(v) for v in combo['values']),
                             selected[0])
            self.assertEqual(combo.current(), selected[1])
            self.assertEqual(combo.get(), selected[2])
            self.assertEqual(getattr(panel, 'journey_exit_choice', None),
                             selected[3])
            self.assertIs(panel.winfo_children()[0].image, photo)
            self.assertEqual(owner(), owner_before)
            self.assertEqual(dict(session.committed), committed_before)
            shot('01-l21_2-refused')
            gate('before C334 l21_2 retry')
            press('Take selected exit')
            wait_level('l21_2', 'l21_2 arrival')
            self.assertEqual(session.entry_point['name'],
                             'L21_2_e_L10_5')
            self.assertEqual([session.walker.x, session.walker.y],
                             [1146, 3046])
            self.assertEqual(panel.journey_marker_level, 'l21_2')
            self.assertIsNone(session.view)
            self.assertEqual(owner(), owner_before)
            self.assertEqual(dict(session.committed), committed_before)
            artifact['arrival'] = {'entry': 'L21_2_e_L10_5',
                                   'xy': [1146, 3046],
                                   'owner': owner(),
                                   'committed': dict(session.committed)}
            shot('02-l21_2-arrival')
            label = panel.winfo_children()[0]
            image = label.image
            ox = max(0, (label.winfo_width() - image.width()) // 2)
            oy = max(0, (label.winfo_height() - image.height()) // 2)
            boxes = [item['box'] for item in panel.journey_markers]
            labels = [item['label_box'] for item in panel.journey_markers]
            chosen = None
            for distance in (3, 4, 5, 2, 6, 8):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    tx = session.walker.x + dx * 12 * distance
                    ty = session.walker.y + dy * 9 * distance
                    if session.walker.blocked(tx, ty):
                        continue
                    ix = ((tx // 12) * 12 + 6) // 5
                    iy = ((ty // 9) * 9 + 4) // 5
                    if not (0 <= ix < image.width()
                            and 0 <= iy < image.height()):
                        continue
                    if any(b[0] <= ix <= b[2] and b[1] <= iy <= b[3]
                           for b in boxes + labels):
                        continue
                    chosen = (ix, iy, tx, ty)
                    break
                if chosen:
                    break
            self.assertIsNotNone(chosen)
            ix, iy, tx, ty = chosen
            gate('before C334 l21_2 ground click')
            label.event_generate('<Button-1>', x=ox + ix, y=oy + iy)
            panel.update()
            token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(token)
            self.assertEqual(token['kind'], 'ground')
            gate('before C334 ground wait')
            deadline = time.monotonic() + 120.0
            while time.monotonic() < deadline:
                panel.update()
                if token.get('state') == 'REACHED':
                    break
                time.sleep(0.02)
            self.assertEqual(token['state'], 'REACHED')
            walked_xy = [session.walker.x, session.walker.y]
            self.assertEqual(walked_xy, token['endpoint'])
            self.assertNotEqual(walked_xy, [1146, 3046])
            self.assertEqual(session.level, 'l21_2')
            self.assertEqual(owner(), owner_before)
            self.assertEqual(dict(session.committed), committed_before)
            artifact['walk'] = {'steps': len(token['steps']),
                                'endpoint': walked_xy}
            shot('03-l21_2-walked')
            row = next(row for row in session.exit_rows()
                       if row['target'] == 'L10_5')
            self.assertTrue(row['executable'])
            self.assertEqual(row['entry_token'], 'L10_5_e_L21_2')
            self.assertIsNotNone(row['point'])
            select_exit('tg_exit_L10_5.scr')
            gate('before C334 return take')
            press('Take selected exit')
            wait_level('l10_5', 'l10_5 return')
            self.assertEqual(session.entry_point['name'],
                             'L10_5_e_L21_2')
            self.assertEqual([session.walker.x, session.walker.y],
                             [510, 436])
            self.assertEqual(panel.journey_marker_level, 'l10_5')
            self.assertIsNone(session.view)
            self.assertEqual(owner(), owner_before)
            self.assertEqual(dict(session.committed), committed_before)
            artifact['return'] = {'entry': 'L10_5_e_L21_2',
                                  'xy': [510, 436],
                                  'owner': owner(),
                                  'committed': dict(session.committed)}
            shot('04-l10_5-returned')
            with open(os.path.join(out_dir, 'c334-route.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before C334 Toplevel')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before C334 Toplevel focus')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(
                                placed_terminal, 'PlacedTerminalSession',
                                side_effect=capture):
                            input_play.main([
                                '--play', 'l1_3',
                                '--resume-checkpoint', save_path])
        finally:
            tkinter.Tk.mainloop = original_mainloop

    def test_zzzzzzzz_commander_progression(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        import scene_render
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        out_dir = os.path.join(_acquisition(), 'commander-progression-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def read_bytes(path):
            with open(path, 'rb') as stream:
                return stream.read()

        def work_area():
            class RECT(ctypes.Structure):
                _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                            ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
            rect = RECT()
            if not ctypes.windll.user32.SystemParametersInfoW(
                    0x0030, 0, ctypes.byref(rect), 0):
                raise AssertionError('SPI_GETWORKAREA failed')
            return [rect.left, rect.top, rect.right, rect.bottom]

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before l10 progression launch')
            find_text(root, 'Open l10_1 commander payment journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label + ': before lift')
                panel.lift()
                _probe_gate(self, label + ': before focus_force')
                panel.focus_force()
                _probe_gate(self, label + ': before Tcl focus')
                panel.tk.call('focus', '-force', panel._w)
                root.update()
                panel.update()
                _probe_gate(self, label + ': after focus before foreground')
                hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
                pid = ctypes.c_ulong()
                ctypes.windll.user32.GetWindowThreadProcessId(
                    hwnd, ctypes.byref(pid))
                self.assertEqual(pid.value, os.getpid(),
                                 '%s: target HWND is not this process' % label)
                if ctypes.windll.user32.GetForegroundWindow() != hwnd:
                    self.fail('%s: journey window is not foreground' % label)
                _probe_gate(self, label + ': after foreground before effect')

            work = work_area()
            panel.update_idletasks()
            width = min(1000, work[2] - work[0])
            height = min(990, work[3] - work[1])
            gate('before progression panel placement')
            panel.geometry('%dx%d+%d+%d' % (width, height, work[0], work[1]))
            panel.update()
            work = work_area()

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def assert_visible(button, label):
                self.assertTrue(button.winfo_viewable(),
                                '%s is not viewable' % label)
                left = button.winfo_rootx()
                top = button.winfo_rooty()
                right = left + button.winfo_width()
                bottom = top + button.winfo_height()
                self.assertGreaterEqual(left, work[0])
                self.assertGreaterEqual(top, work[1])
                self.assertLessEqual(right, work[2])
                self.assertLessEqual(bottom, work[3])

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no button %r' % text)
                assert_visible(button, text)
                button.invoke()
                panel.update()


            def wait_page(page, timeout=40.0):
                import time
                gate('before page %s wait' % page)
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if created[0].view is not None:
                        self.assertEqual(created[0].view['phrase_key'], page)
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached; %r' % (page, status()))

            def find_actor_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if values and not any('executable' in value or
                                              'unavailable:' in value
                                              for value in values):
                            return child
                    found = find_actor_combo(child)
                    if found is not None:
                        return found
                return None

            def select_actor(name):
                combo = find_actor_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if name in value)
                gate('before actor current %s' % name)
                combo.current(index)
                gate('before actor event %s' % name)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()

            def find_exit_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if any('tg_' in value for value in values):
                            return child
                    found = find_exit_combo(child)
                    if found is not None:
                        return found
                return None

            def select_exit(needle):
                combo = find_exit_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if needle in value)
                gate('before exit current %s' % needle)
                combo.current(index)
                gate('before exit event %s' % needle)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()
                return combo

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                return [c for c in frames[-1].winfo_children()
                        if c.winfo_class() == 'Button']

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                buttons = choices()
                self.assertEqual(len(buttons), len(keys))
                gate('before reply %s' % key)
                assert_visible(buttons[keys.index(key)], 'reply %s' % key)
                buttons[keys.index(key)].invoke()
                panel.update()

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                panel.update_idletasks()
                panel.update()
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            stages = []

            def core(record):
                copied = dict(record)
                copied.pop('stage', None)
                return copied

            def stage(name):
                session = created[0]
                panel.update_idletasks()
                panel.update()
                actor_combo = find_actor_combo(panel)
                exit_combo = find_exit_combo(panel)
                rows = session._inventory_rows() if session.hero_owner else []
                stages.append({
                    'stage': name,
                    'level': session.level,
                    'page': None if session.view is None else
                            session.view['phrase_key'],
                    'offers': [] if session.view is None else
                              list(session.view['selectable_keys']),
                    'walker': [session.walker.x, session.walker.y],
                    'entry': session.entry_point,
                    'committed': dict(session.committed),
                    'owner': sorted([row['reference'], row['amount']]
                                    for row in rows),
                    'scene_id': id(session.walk_scene),
                    'player_id': id(session.walker),
                    'target': list(session.target),
                    'actor_selector': {
                        'values': list(actor_combo['values'])
                                  if actor_combo else [],
                        'index': actor_combo.current() if actor_combo else -1,
                    },
                    'exit_selector': {
                        'values': list(exit_combo['values'])
                                  if exit_combo else [],
                        'index': exit_combo.current() if exit_combo else -1,
                    },
                    'actor_rows': [[row['person_id'], list(row['position'])]
                                   for row in session.speaker_rows()],
                    'selected_actor': next(
                        ({'person_id': row['person_id'],
                          'position': list(row['position']),
                          'display_name': row['display_name']}
                         for row in session.speaker_rows()
                         if list(row['position']) == list(session.target)),
                        None),
                    'exit_selector_value': (exit_combo.get()
                                            if exit_combo else ''),
                    'exit_rows': [[row['script'], row['target'],
                                   row['entry_token'], row['entry_position']]
                                  for row in session.exit_rows()],
                    'photo': str(panel.winfo_children()[0].image),
                    'choices': [child.winfo_id() for child in choices()],
                    'work_area': list(work),
                    'panel_bounds': [panel.winfo_rootx(),
                                     panel.winfo_rooty(),
                                     panel.winfo_width(),
                                     panel.winfo_height()],
                })
                with open(os.path.join(out_dir, 'stages.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'stages': stages}, stream, ensure_ascii=False,
                              indent=1, sort_keys=True)
                return stages[-1]

            gate('before progression start')
            self.assertIn('x=2400 y=1125', status())
            self.assertIsNone(snapshot()['current_owner'])
            stage('start')
            shot('01-start')
            select_actor('L10.P540_Turbernian_Commander')
            act('Go to selected actor')
            wait_page(7807)
            pick(7629)
            pick(7634)
            pick(7637)
            wait_page(7640)
            act('Dismiss')
            self.assertIsNone(created[0].view)
            self.assertEqual(
                sorted([row['reference'], row['amount']]
                       for row in created[0]._inventory_rows()),
                [[532, 1], [812, 1000]])
            act('Open / nearest speaker')
            wait_page(7807)
            pick(7628)
            pick(7632)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed,
                             {'L12_Colonel_povtor': 1.0})
            stage('scalar1_owner')
            shot('02-scalar1-owner')
            mode = (os.environ.get('C331_MODE')
                    or ('fixed' if (os.environ.get('C332_MODE')
                                   or os.environ.get('C333_MODE')) else None))
            if mode:
                l102_row = next(row for row in created[0].exit_rows()
                                if row['target'] == 'L10_2')
                self.assertTrue(l102_row['executable'])
                self.assertEqual(l102_row['script'], 'tg_exit_L10_2.scr')
                combo = select_exit('tg_exit_L10_5.scr')
                l105_row = next(row for row in created[0].exit_rows()
                                if row['target'] == 'L10_5')
                self.assertEqual(l105_row['script'], 'tg_exit_L10_5.scr')
                self.assertEqual(l105_row['entry_token'], 'L10_5_e_L10_1')
                before_take = snapshot()
                before_owner = sorted([row['reference'], row['amount']]
                                      for row in created[0]._inventory_rows())
                before_committed = dict(created[0].committed)
                before_photo = panel.winfo_children()[0].image
                before_choices = [child.winfo_id() for child in choices()]
                artifact = {
                    'mode': mode,
                    'l10_5_support': l105_row['support'],
                    'l10_5_point': l105_row['point'],
                    'l10_5_entry': l105_row['exit_position']
                                  if 'exit_position' in l105_row
                                  else l105_row.get('entry_position'),
                    'l10_2_control_executable': l102_row['executable'],
                    'owner_before': before_owner,
                    'committed_before': before_committed,
                }
                if mode == 'prefix':
                    act('Take selected exit')
                    self.assertIn('selected exit is unsupported: unsupported-target',
                                  status())
                    self.assertEqual(created[0].level, 'l10_1')
                    self.assertEqual(snapshot(), before_take)
                    artifact['prefix_status'] = status()
                    with open(os.path.join(out_dir, 'c331-l10_5.json'), 'w',
                              encoding='utf-8') as stream:
                        json.dump(artifact, stream, ensure_ascii=False,
                                  sort_keys=True, indent=2)
                        stream.write('\n')
                    panel.destroy()
                    root.destroy()
                    return
                self.assertTrue(l105_row['executable'])
                import placed_terminal as _placed_terminal
                self.assertIn(('l10_1', 'tg_exit_L10_5.scr', 'l10_5'),
                              _placed_terminal.WALK_EDGE_DESTINATIONS)
                self.assertNotIn('l10_5', _placed_terminal.WALK_DESTINATIONS)
                try:
                    combo = select_exit('tg_exit_L10_5.scr')
                    row = next(row for row in created[0].exit_rows()
                               if row['target'] == 'L10_5')
                    self.assertTrue(row['executable'])
                    self.assertEqual(row['entry_token'], 'L10_5_e_L10_1')
                    before_take = snapshot()
                    before_photo = panel.winfo_children()[0].image
                    before_choices = [child.winfo_id() for child in choices()]
                    selection = {
                        'values': tuple(str(value) for value in combo['values']),
                        'index': combo.current(), 'value': combo.get(),
                        'choice': getattr(panel, 'journey_exit_choice', None)}
                    real_player_init = scene_render.Player.__init__

                    def fail_destination(player_self, *args, **kwargs):
                        real_player_init(player_self, *args, **kwargs)
                        if player_self.scene.name.casefold() == 'l10_5':
                            scene_render.Player.__init__ = real_player_init
                            raise OSError('injected C331 destination failure')

                    scene_render.Player.__init__ = fail_destination
                    try:
                        act('Take selected exit')
                    finally:
                        scene_render.Player.__init__ = real_player_init
                    self.assertIn('injected C331 destination failure', status())
                    self.assertEqual(created[0].level, 'l10_1')
                    self.assertEqual(snapshot(), before_take)
                    self.assertEqual(tuple(combo['values']), selection['values'])
                    self.assertEqual(combo.current(), selection['index'])
                    self.assertEqual(combo.get(), selection['value'])
                    self.assertEqual(getattr(panel, 'journey_exit_choice', None),
                                     selection['choice'])
                    self.assertIs(panel.winfo_children()[0].image, before_photo)
                    self.assertEqual([child.winfo_id() for child in choices()],
                                     before_choices)
                    artifact['refusal_status'] = status()
                    shot('03-l10_5-refused')
                    act('Take selected exit')
                    deadline = time.monotonic() + 90.0
                    while (time.monotonic() < deadline
                           and created[0].level != 'l10_5'):
                        panel.update()
                        time.sleep(0.02)
                    self.assertEqual(created[0].level, 'l10_5')
                    self.assertEqual(created[0].entry_point['name'],
                                     'L10_5_e_L10_1')
                    self.assertEqual([created[0].walker.x, created[0].walker.y],
                                     [1086, 1138])
                    self.assertEqual(created[0].entry_point['x'], 90)
                    self.assertEqual(created[0].entry_point['y'], 126)
                    self.assertEqual(created[0].entry_point['direction'], 0)
                    self.assertEqual(getattr(panel, 'journey_marker_level',
                                             None), 'l10_5')
                    arrival_owner = sorted(
                        [entry['reference'], entry['amount']]
                        for entry in created[0]._inventory_rows())
                    self.assertEqual(arrival_owner, before_owner)
                    self.assertEqual(created[0].committed, before_committed)
                    arrival_xy = [created[0].walker.x, created[0].walker.y]
                    shot('04-l10_5-arrival')
                    stage('l10_5_arrival')

                    # Ordinary blank map click to a nearby reachable cell.
                    label = panel.winfo_children()[0]
                    image = label.image
                    ox = max(0, (label.winfo_width() - image.width()) // 2)
                    oy = max(0, (label.winfo_height() - image.height()) // 2)
                    boxes = [item['box'] for item in panel.journey_markers]
                    labels = [item['label_box']
                              for item in panel.journey_markers]
                    chosen = None
                    for distance in (3, 4, 5, 2, 6, 8):
                        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                            tx = created[0].walker.x + dx * 12 * distance
                            ty = created[0].walker.y + dy * 12 * distance
                            if created[0].walker.blocked(tx, ty):
                                continue
                            ix = ((tx // 12) * 12 + 6) // 5
                            iy = ((ty // 9) * 9 + 4) // 5
                            if not (0 <= ix < image.width()
                                    and 0 <= iy < image.height()):
                                continue
                            if any(b[0] <= ix <= b[2] and b[1] <= iy <= b[3]
                                   for b in boxes + labels):
                                continue
                            chosen = (ix, iy, tx, ty)
                            break
                        if chosen:
                            break
                    self.assertIsNotNone(chosen)
                    ix, iy, tx, ty = chosen
                    gate('before C331 l10_5 ground click')
                    label.event_generate('<Button-1>', x=ox + ix, y=oy + iy)
                    panel.update()
                    token = getattr(panel, 'journey_motion', None)
                    self.assertIsNotNone(token)
                    self.assertEqual(token['kind'], 'ground')
                    deadline = time.monotonic() + 120.0
                    while (time.monotonic() < deadline
                           and token.get('state') != 'REACHED'):
                        panel.update()
                        time.sleep(0.02)
                    self.assertEqual(token['state'], 'REACHED')
                    final_xy = [created[0].walker.x, created[0].walker.y]
                    self.assertEqual(final_xy, token['endpoint'])
                    self.assertNotEqual(final_xy, arrival_xy)
                    self.assertEqual(created[0].level, 'l10_5')
                    self.assertEqual(
                        [event for event in token['events']
                         if event.get('event') == 'exit_handoff'], [])
                    after_walk_owner = sorted(
                        [entry['reference'], entry['amount']]
                        for entry in created[0]._inventory_rows())
                    self.assertEqual(after_walk_owner, before_owner)
                    self.assertEqual(created[0].committed, before_committed)
                    shot('05-l10_5-walked')
                    stage('l10_5_walked')
                    artifact.update({
                        'refusal_source_unchanged': True,
                        'selection_after_refusal': selection,
                        'arrival_entry': 'L10_5_e_L10_1',
                        'arrival_xy': arrival_xy,
                        'walk_endpoint': final_xy,
                        'walk_steps': len(token['steps']),
                        'owner_after': after_walk_owner,
                        'committed_after': dict(created[0].committed),
                        'marker_level': getattr(panel, 'journey_marker_level',
                                                None),
                    })
                    with open(os.path.join(out_dir, 'c331-l10_5.json'), 'w',
                              encoding='utf-8') as stream:
                        json.dump(artifact, stream, ensure_ascii=False,
                                  sort_keys=True, indent=2)
                        stream.write('\n')
                    if os.environ.get('C332_MODE') or os.environ.get('C333_MODE'):
                        c332 = {'outward_owner': after_walk_owner,
                                'outward_committed':
                                    dict(created[0].committed)}
                        select_actor('L10.P551_Debted_Woman')
                        act('Go to selected actor')
                        wait_page(5077)
                        self.assertEqual(created[0].view['phrase_key'], 5077)
                        self.assertEqual(
                            created[0].view['selectable_keys'], [568])
                        c332['contact_page'] = 5077
                        c332['contact_offers'] = [568]
                        shot('06-l10_5-contact')
                        pick(568)
                        self.assertIsNone(created[0].view)
                        self.assertEqual(
                            created[0].committed.get('L13_female1_povtor'),
                            1.0)
                        contact_owner = sorted(
                            [entry['reference'], entry['amount']]
                            for entry in created[0]._inventory_rows())
                        self.assertEqual(contact_owner, after_walk_owner)
                        c332['contact_committed'] = dict(created[0].committed)
                        c332['contact_owner'] = contact_owner
                        if os.environ.get('C333_MODE'):
                            import hashlib
                            c333 = {}
                            save_path = os.path.join(
                                out_dir, 'c333-l10_5.journey')
                            path_entry = find_entries(panel)[0]
                            gate('before C333 save path')
                            path_entry.delete(0, 'end')
                            path_entry.insert(0, save_path)
                            act('Save journey')
                            self.assertIn('Journey saved', status())
                            saved_bytes = read_bytes(save_path)
                            saved_doc = json.loads(
                                saved_bytes.decode('utf-8'))
                            self.assertEqual(
                                placed_checkpoint.document_profile(
                                    saved_bytes),
                                placed_checkpoint.L10_5_WALK_PROFILE)
                            saved_xy = [created[0].walker.x,
                                        created[0].walker.y]
                            saved_owner = sorted(
                                [entry['reference'], entry['amount']]
                                for entry in created[0]._inventory_rows())
                            saved_committed = dict(created[0].committed)
                            self.assertEqual(saved_owner, contact_owner)
                            self.assertEqual(saved_committed,
                                             c332['contact_committed'])
                            self.assertEqual(saved_xy,
                                             [created[0].walker.x,
                                              created[0].walker.y])
                            self.assertEqual(
                                saved_doc['identity']['target'], [90, 126])
                            self.assertEqual(
                                saved_doc['walker']['x'], saved_xy[0])
                            c333.update({
                                'save_path': save_path,
                                'save_bytes': len(saved_bytes),
                                'save_sha256': hashlib.sha256(
                                    saved_bytes).hexdigest(),
                                'saved_xy': saved_xy,
                                'saved_owner': saved_owner,
                                'saved_committed': saved_committed,
                            })

                            # A wrong exact entry under this profile refuses
                            # without changing the live visit or its file.
                            wrong_path = os.path.join(
                                out_dir, 'c333-wrong-entry.journey')
                            wrong = json.loads(saved_bytes.decode('utf-8'))
                            wrong['identity']['entry_point']['name'] = (
                                'L10_5_e_L10_0')
                            wrong_bytes = (json.dumps(
                                wrong, sort_keys=True,
                                ensure_ascii=False) + '\n').encode('utf-8')
                            with open(wrong_path, 'wb') as stream:
                                stream.write(wrong_bytes)
                            before_wrong = snapshot()
                            gate('before C333 wrong entry path')
                            path_entry.delete(0, 'end')
                            path_entry.insert(0, wrong_path)
                            gate('before C333 wrong entry load')
                            act('Load journey')
                            self.assertIn('Journey load refused', status())
                            self.assertIn('P551 visit', status())
                            self.assertEqual(created[0].level, 'l10_5')
                            self.assertEqual(snapshot(), before_wrong)
                            self.assertEqual(read_bytes(wrong_path),
                                             wrong_bytes)
                            c333['wrong_entry'] = {
                                'status': status(),
                                'source_unchanged': True,
                                'file_unchanged': True}
                            # A duplicated valid wallet row must fail for
                            # owner multiplicity, not entry/parse/resource.
                            duplicate_path = os.path.join(
                                out_dir, 'c333-duplicate-owner.journey')
                            duplicate = json.loads(
                                saved_bytes.decode('utf-8'))
                            duplicate['owner']['items'].append(json.loads(
                                json.dumps(
                                    duplicate['owner']['items'][0])))
                            duplicate_bytes = (json.dumps(
                                duplicate, sort_keys=True,
                                ensure_ascii=False) + '\n').encode('utf-8')
                            with open(duplicate_path, 'wb') as stream:
                                stream.write(duplicate_bytes)
                            before_duplicate = snapshot()
                            gate('before C333 duplicate owner path')
                            path_entry.delete(0, 'end')
                            path_entry.insert(0, duplicate_path)
                            gate('before C333 duplicate owner load')
                            act('Load journey')
                            self.assertIn('Journey load refused', status())
                            self.assertIn(
                                'exactly one 532x1 row and one 812x1000 row',
                                status())
                            self.assertEqual(created[0].level, 'l10_5')
                            self.assertEqual(snapshot(), before_duplicate)
                            self.assertEqual(read_bytes(duplicate_path),
                                             duplicate_bytes)
                            c333['duplicate_owner'] = {
                                'status': status(),
                                'source_unchanged': True,
                                'file_unchanged': True}
                            gate('before C333 restore save path')
                            path_entry.delete(0, 'end')
                            path_entry.insert(0, save_path)

                            # Leave the saved visit by ordinary play before Load.
                            select_exit('tg_exit_L10_1.scr')
                            act('Take selected exit')
                            deadline = time.monotonic() + 120.0
                            while (time.monotonic() < deadline
                                   and created[0].level != 'l10_1'):
                                panel.update()
                                time.sleep(0.02)
                            self.assertEqual(created[0].level, 'l10_1')
                            self.assertEqual(
                                created[0].entry_point['name'],
                                'L10_1_e_L10_5')
                            c333['left_state'] = {
                                'level': created[0].level,
                                'entry': created[0].entry_point['name'],
                                'xy': [created[0].walker.x,
                                       created[0].walker.y]}

                            # Held Load installs the bounded visit again.
                            gate('before C333 held load')
                            act('Load journey')
                            self.assertIn('Journey loaded', status())
                            self.assertEqual(created[0].level, 'l10_5')
                            self.assertEqual(
                                created[0].entry_point['name'],
                                'L10_5_e_L10_1')
                            self.assertEqual(
                                [created[0].walker.x, created[0].walker.y],
                                saved_xy)
                            self.assertEqual(
                                getattr(panel, 'journey_marker_level',
                                        None), 'l10_5')
                            self.assertIsNone(created[0].view)
                            self.assertEqual(sorted(
                                [entry['reference'], entry['amount']]
                                for entry in created[0]._inventory_rows()),
                                saved_owner)
                            self.assertEqual(dict(created[0].committed),
                                             saved_committed)
                            c333['held_loaded'] = {
                                'level': created[0].level,
                                'entry': created[0].entry_point['name'],
                                'xy': [created[0].walker.x,
                                       created[0].walker.y],
                                'marker': getattr(
                                    panel, 'journey_marker_level', None),
                                'page': None,
                                'owner': sorted(
                                    [entry['reference'], entry['amount']]
                                    for entry in created[0]._inventory_rows()),
                                'committed': dict(created[0].committed)}
                            shot('09-c333-held-loaded')

                            # The restored visit can take the authored return.
                            select_exit('tg_exit_L10_1.scr')
                            act('Take selected exit')
                            deadline = time.monotonic() + 120.0
                            while (time.monotonic() < deadline
                                   and created[0].level != 'l10_1'):
                                panel.update()
                                time.sleep(0.02)
                            self.assertEqual(created[0].level, 'l10_1')
                            self.assertEqual(
                                created[0].entry_point['name'],
                                'L10_1_e_L10_5')
                            self.assertEqual(
                                [created[0].walker.x, created[0].walker.y],
                                [174, 1282])
                            self.assertEqual(sorted(
                                [entry['reference'], entry['amount']]
                                for entry in created[0]._inventory_rows()),
                                saved_owner)
                            self.assertEqual(dict(created[0].committed),
                                             saved_committed)
                            c333['held_return_after_load'] = {
                                'entry': created[0].entry_point['name'],
                                'xy': [174, 1282],
                                'owner': saved_owner,
                                'committed': dict(created[0].committed)}

                            # A reached preparation failure preserves the real
                            # file and the visibly different l10_1 state.
                            before_fault = snapshot()
                            fault_photo = panel.winfo_children()[0].image
                            fault_choices = [child.winfo_id()
                                             for child in choices()]
                            file_before = read_bytes(save_path)
                            real_load_player = scene_render.Player.__init__

                            def fail_load(player_self, *args, **kwargs):
                                real_load_player(player_self, *args, **kwargs)
                                if player_self.scene.name.casefold() == 'l10_5':
                                    scene_render.Player.__init__ = real_load_player
                                    raise OSError('injected C333 load failure')

                            scene_render.Player.__init__ = fail_load
                            try:
                                act('Load journey')
                            finally:
                                scene_render.Player.__init__ = real_load_player
                            self.assertIn('injected C333 load failure', status())
                            self.assertEqual(created[0].level, 'l10_1')
                            self.assertEqual(snapshot(), before_fault)
                            self.assertIs(panel.winfo_children()[0].image,
                                          fault_photo)
                            self.assertEqual([child.winfo_id()
                                              for child in choices()],
                                             fault_choices)
                            self.assertEqual(read_bytes(save_path), file_before)
                            c333['load_refusal'] = {
                                'status': status(),
                                'source_unchanged': True,
                                'file_unchanged': True}
                            shot('10-c333-load-refused')

                            # Same-file retry, then the authored return.
                            act('Load journey')
                            self.assertEqual(created[0].level, 'l10_5')
                            self.assertEqual(
                                created[0].entry_point['name'],
                                'L10_5_e_L10_1')
                            select_exit('tg_exit_L10_1.scr')
                            act('Take selected exit')
                            deadline = time.monotonic() + 120.0
                            while (time.monotonic() < deadline
                                   and created[0].level != 'l10_1'):
                                panel.update()
                                time.sleep(0.02)
                            self.assertEqual(created[0].level, 'l10_1')
                            self.assertEqual(
                                [created[0].walker.x, created[0].walker.y],
                                [174, 1282])
                            self.assertEqual(sorted(
                                [entry['reference'], entry['amount']]
                                for entry in created[0]._inventory_rows()),
                                saved_owner)
                            self.assertEqual(dict(created[0].committed),
                                             saved_committed)
                            c333['retry_return'] = {
                                'entry': created[0].entry_point['name'],
                                'xy': [174, 1282],
                                'owner': saved_owner,
                                'committed': dict(created[0].committed)}
                            panel.destroy()
                            root.destroy()

                            # Separate ordinary graphical startup.
                            graph = {}

                            def fake_graph(graph_root, *args, **kwargs):
                                graph_root.update()
                                _probe_gate(self,
                                            'before C333 graphical startup')
                                button = find_text(
                                    graph_root,
                                    'Open l10_1 commander payment journey')
                                self.assertIsNotNone(button)
                                button.invoke()
                                graph_root.update()
                                tops = [w for w in
                                        graph_root.winfo_children()
                                        if w.winfo_class() == 'Toplevel']
                                self.assertEqual(len(tops), 1)
                                gpanel = tops[0]
                                gpanel.test_hooks['audio_backend'] = None
                                gsession = created[-1]
                                graph.update({
                                    'level': gsession.level,
                                    'entry': gsession.entry_point['name'],
                                    'xy': [gsession.walker.x,
                                           gsession.walker.y],
                                    'marker': gpanel.journey_marker_level,
                                    'page': (None if gsession.view is None
                                             else gsession.view['phrase_key']),
                                    'owner': sorted(
                                        [entry['reference'], entry['amount']]
                                        for entry in
                                        gsession._inventory_rows()),
                                    'committed': dict(gsession.committed)})
                                self.assertEqual(gsession.level, 'l10_5')
                                self.assertEqual(
                                    gsession.entry_point['name'],
                                    'L10_5_e_L10_1')
                                self.assertEqual(
                                    [gsession.walker.x, gsession.walker.y],
                                    saved_xy)
                                self.assertIsNone(gsession.view)
                                self.assertEqual(graph['owner'], saved_owner)
                                self.assertEqual(graph['committed'],
                                                 saved_committed)
                                gcombo = find_exit_combo(gpanel)
                                gvalues = [str(value)
                                           for value in gcombo['values']]
                                gindex = next(
                                    i for i, value in enumerate(gvalues)
                                    if 'tg_exit_L10_1.scr' in value)
                                _probe_gate(self,
                                            'before C333 graphical exit select')
                                gcombo.current(gindex)
                                gcombo.event_generate('<<ComboboxSelected>>')
                                gpanel.update()
                                gtake = find_button(gpanel,
                                                    'Take selected exit')
                                self.assertIsNotNone(gtake)
                                _probe_gate(self,
                                            'before C333 graphical take')
                                gtake.invoke()
                                deadline = time.monotonic() + 120.0
                                while (time.monotonic() < deadline
                                       and gsession.level != 'l10_1'):
                                    gpanel.update()
                                    time.sleep(0.02)
                                self.assertEqual(gsession.level, 'l10_1')
                                self.assertEqual(
                                    gsession.entry_point['name'],
                                    'L10_1_e_L10_5')
                                self.assertEqual(
                                    [gsession.walker.x, gsession.walker.y],
                                    [174, 1282])
                                graph['return_entry'] = (
                                    gsession.entry_point['name'])
                                graph['return_xy'] = [gsession.walker.x,
                                                      gsession.walker.y]
                                graph['return_owner'] = sorted(
                                    [entry['reference'], entry['amount']]
                                    for entry in gsession._inventory_rows())
                                graph['return_committed'] = dict(
                                    gsession.committed)
                                self.assertEqual(graph['return_owner'],
                                                 saved_owner)
                                self.assertEqual(graph['return_committed'],
                                                 saved_committed)
                                gpanel.destroy()
                                graph_root.destroy()

                            record3 = {'root_requests': 0, 'roots': [],
                                       'focus': 0, 'state': 0}
                            real_tk_class = type(root)
                            real_inner_mainloop = real_tk_class.mainloop
                            gated3 = _make_gated_tk(
                                self, lambda label: _probe_gate(self, label),
                                record3, real_tk_class)
                            real_tk_class.mainloop = fake_graph
                            try:
                                with mock.patch.object(
                                        tkinter, 'Tk', side_effect=gated3):
                                    with mock.patch.object(
                                            placed_terminal,
                                            'PlacedTerminalSession',
                                            side_effect=capture_session):
                                        input_play.main([
                                            '--play', 'l1_3',
                                            '--resume-checkpoint', save_path])
                            finally:
                                real_tk_class.mainloop = real_inner_mainloop
                            c333['graphical'] = graph
                            with open(os.path.join(
                                    out_dir, 'c333-l10_5-resume.json'), 'w',
                                    encoding='utf-8') as stream:
                                json.dump(c333, stream, ensure_ascii=False,
                                          sort_keys=True, indent=2)
                                stream.write('\n')
                            return
                        # Ordinal return row and one destination refusal/retry.
                        combo = select_exit('tg_exit_L10_1.scr')
                        row = next(row for row in created[0].exit_rows()
                                   if row['target'] == 'L10_1')
                        self.assertTrue(row['executable'])
                        self.assertEqual(row['entry_token'], 'L10_1_e_L10_5')
                        before_return = snapshot()
                        return_photo = panel.winfo_children()[0].image
                        return_choices = [child.winfo_id()
                                          for child in choices()]
                        return_selection = {
                            'values': tuple(str(value)
                                            for value in combo['values']),
                            'index': combo.current(), 'value': combo.get(),
                            'choice': getattr(panel, 'journey_exit_choice', None)}
                        real_return_player = scene_render.Player.__init__

                        def fail_return(player_self, *args, **kwargs):
                            real_return_player(player_self, *args, **kwargs)
                            if player_self.scene.name.casefold() == 'l10_1':
                                scene_render.Player.__init__ = real_return_player
                                raise OSError('injected C332 return failure')

                        scene_render.Player.__init__ = fail_return
                        try:
                            act('Take selected exit')
                        finally:
                            scene_render.Player.__init__ = real_return_player
                        self.assertIn('injected C332 return failure', status())
                        self.assertEqual(created[0].level, 'l10_5')
                        self.assertEqual(snapshot(), before_return)
                        self.assertEqual(tuple(combo['values']),
                                         return_selection['values'])
                        self.assertEqual(combo.current(),
                                         return_selection['index'])
                        self.assertEqual(combo.get(),
                                         return_selection['value'])
                        self.assertEqual(
                            getattr(panel, 'journey_exit_choice', None),
                            return_selection['choice'])
                        self.assertIs(panel.winfo_children()[0].image,
                                      return_photo)
                        self.assertEqual([child.winfo_id()
                                          for child in choices()],
                                         return_choices)
                        shot('07-l10_5-return-refused')
                        act('Take selected exit')
                        deadline = time.monotonic() + 120.0
                        while (time.monotonic() < deadline
                               and created[0].level != 'l10_1'):
                            panel.update()
                            time.sleep(0.02)
                        self.assertEqual(created[0].level, 'l10_1')
                        self.assertEqual(created[0].entry_point['name'],
                                         'L10_1_e_L10_5')
                        self.assertEqual(
                            [created[0].walker.x, created[0].walker.y],
                            [174, 1282])
                        self.assertEqual(getattr(panel,
                                                 'journey_marker_level',
                                                 None), 'l10_1')
                        returned_owner = sorted(
                            [entry['reference'], entry['amount']]
                            for entry in created[0]._inventory_rows())
                        self.assertEqual(returned_owner, contact_owner)
                        self.assertEqual(created[0].committed,
                                         c332['contact_committed'])
                        self.assertIsNone(created[0].view)
                        shot('08-l10_1-returned')
                        c332.update({
                            'return_refusal_status': 'injected C332 return failure',
                            'return_refusal_source_unchanged': True,
                            'return_entry': 'L10_1_e_L10_5',
                            'return_xy': [174, 1282],
                            'return_owner': returned_owner,
                            'return_committed':
                                dict(created[0].committed),
                            'same_session': True,
                        })
                        with open(os.path.join(out_dir,
                                               'c332-l10_5-return.json'),
                                  'w', encoding='utf-8') as stream:
                            json.dump(c332, stream, ensure_ascii=False,
                                      sort_keys=True, indent=2)
                            stream.write('\n')
                finally:
                    pass
                panel.destroy()
                root.destroy()
                return
            select_exit('tg_exit_L10_2.scr')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l10_2')
            self.assertEqual(created[0].entry_point['name'],
                             'L10_2_e_L10_1')
            self.assertEqual((created[0].walker.x, created[0].walker.y),
                             (318, 2497))
            select_actor('L10.P552_Debtor')
            act('Go to selected actor')
            wait_page(1620)
            shot('03-p552')
            p552_owner = sorted([row['reference'], row['amount']]
                                for row in created[0]._inventory_rows())
            pick(3285)
            self.assertIsNone(created[0].view)
            self.assertEqual(sorted([row['reference'], row['amount']]
                                    for row in created[0]._inventory_rows()),
                             p552_owner)
            self.assertEqual(created[0].committed,
                             {'L12_Colonel_povtor': 1.0})
            stage('p552_consumed')
            combo = select_exit('tg_exit_L10_1.scr')
            exit_values = tuple(combo['values'])
            exit_index = combo.current()
            before_fault = snapshot()
            fault_actor = find_actor_combo(panel)
            fault_actor_values = tuple(fault_actor['values'])
            fault_actor_index = fault_actor.current()
            fault_target = list(created[0].target)
            fault_selected_actor = next(
                ({'person_id': row['person_id'],
                  'position': list(row['position'])}
                 for row in created[0].speaker_rows()
                 if list(row['position']) == fault_target), None)
            fault_exit_value = combo.get()
            fault_photo = panel.winfo_children()[0].image
            fault_choices = [child.winfo_id() for child in choices()]
            real_player_init = scene_render.Player.__init__

            def fail_after_player(player_self, *args, **kwargs):
                real_player_init(player_self, *args, **kwargs)
                if player_self.scene.name.casefold() == 'l10_1':
                    scene_render.Player.__init__ = real_player_init
                    raise OSError('injected return preparation failure')

            scene_render.Player.__init__ = fail_after_player
            try:
                act('Take selected exit')
            finally:
                scene_render.Player.__init__ = real_player_init
            self.assertIs(scene_render.Player.__init__, real_player_init)
            self.assertIn('injected return preparation failure', status())
            self.assertEqual(snapshot(), before_fault)
            self.assertEqual(tuple(combo['values']), exit_values)
            self.assertEqual(combo.current(), exit_index)
            self.assertEqual(tuple(fault_actor['values']), fault_actor_values)
            self.assertEqual(fault_actor.current(), fault_actor_index)
            self.assertEqual(list(created[0].target), fault_target)
            after_selected_actor = next(
                ({'person_id': row['person_id'],
                  'position': list(row['position'])}
                 for row in created[0].speaker_rows()
                 if list(row['position']) == list(created[0].target)), None)
            self.assertEqual(after_selected_actor, fault_selected_actor)
            self.assertEqual(combo.get(), fault_exit_value)
            self.assertIs(panel.winfo_children()[0].image, fault_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             fault_choices)
            stage('return_fault')
            shot('04-return-fault')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l10_1')
            self.assertEqual(created[0].entry_point['name'],
                             'L10_1_e_L10_2')
            self.assertEqual((created[0].walker.x, created[0].walker.y),
                             (2682, 598))
            stale_before = stage('stale_after_handoff_before')
            act('Take selected exit')
            self.assertIn('select a current-scene exit row', status())
            stale_after = stage('stale_after_handoff_after')
            self.assertEqual(core(stale_after), core(stale_before))
            select_actor('L10.P540_Turbernian_Commander')
            act('Go to selected actor')
            wait_page(7644)
            shot('05-returned-commander')
            select_exit('tg_exit_L10_2.scr')
            open_page_before = stage('open_page_take_before')
            act('Take selected exit')
            self.assertIn('cannot select an exit while a page is open', status())
            open_page_after = stage('open_page_take_after')
            self.assertEqual(core(open_page_after), core(open_page_before))
            self.assertEqual(created[0].view['phrase_key'], 7644)
            pick(7645)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed,
                             {'L12_Colonel_povtor': 2.0})
            record_owner = sorted([row['reference'], row['amount']]
                                  for row in created[0]._inventory_rows())
            self.assertEqual(record_owner, p552_owner)
            act('Open / nearest speaker')
            wait_page(7649)
            repeat_keys = list(created[0].view['selectable_keys'])
            self.assertIn(7649, [created[0].view['phrase_key']])
            self.assertEqual(repeat_keys, [7650, 7651])
            stage('scalar2_repeat')
            shot('06-scalar2-repeat')
            act('Dismiss')
            readout_before = stage('readouts_before')
            act('Inventory')
            paid_text = _inventory_listing(panel)[0]
            self.assertNotIn('unavailable', paid_text)
            for row in created[0]._inventory_rows():
                self.assertIn(row['packaged_name'], paid_text)
            act('Recipient owners')
            self.assertIn('no authored non-Hero moves', status())
            act('Journal')
            self.assertIn('No installed journey diary',
                          _journal_view_text(panel))
            readout_after = stage('readouts_after')
            self.assertEqual(core(readout_after), core(readout_before))
            act('Restart')
            self.assertIn('x=2400 y=1125', status())
            self.assertIsNone(snapshot()['current_owner'])
            self.assertEqual(created[0].committed, {})
            stage('restart')
            shot('07-restart')
            select_actor('L10.P540_Turbernian_Commander')
            act('Go to selected actor')
            wait_page(7807)
            pick(7629)
            wait_page(8390)
            self.assertEqual(
                sorted([row['reference'], row['amount']]
                       for row in created[0]._inventory_rows()),
                [[532, 1], [812, 1000]])
            stage('fresh_owner_offer')
            shot('08-fresh-offer')
            panel.destroy()
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before Toplevel creation')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before Toplevel focus_force')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop',
                                   autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture_session):
                            input_play.play(scene, scale=7, levels_pak=levels,
                                            scripts_pak=scripts,
                                            persons_pak=persons,
                                            sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop

    @unittest.skipUnless(GATE, 'real-Tk returned commander persistence requires ZLATO2RE_TK_UI=1')
    def test_zzzzzzzzz_returned_commander_persistence(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_checkpoint
        import placed_terminal

        out_dir = os.path.join(_acquisition(), 'returned-commander-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def read_bytes(path):
            with open(path, 'rb') as stream:
                return stream.read()

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def work_area():
            class RECT(ctypes.Structure):
                _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                            ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
            rect = RECT()
            if not ctypes.windll.user32.SystemParametersInfoW(
                    0x0030, 0, ctypes.byref(rect), 0):
                raise AssertionError('SPI_GETWORKAREA failed')
            return [rect.left, rect.top, rect.right, rect.bottom]

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before returned commander launch')
            find_text(root, 'Open l10_1 commander payment journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label + ': before lift')
                panel.lift()
                _probe_gate(self, label + ': before focus_force')
                panel.focus_force()
                _probe_gate(self, label + ': before Tcl focus')
                panel.tk.call('focus', '-force', panel._w)
                root.update()
                panel.update()
                _probe_gate(self, label + ': after focus before foreground')
                hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
                if ctypes.windll.user32.GetForegroundWindow() != hwnd:
                    self.fail('%s: journey window is not foreground' % label)
                _probe_gate(self, label + ': after foreground before effect')

            work = work_area()
            panel.update_idletasks()
            width = min(1000, work[2] - work[0])
            height = min(990, work[3] - work[1])
            gate('before persistence panel placement')
            panel.geometry('%dx%d+%d+%d' % (width, height, work[0], work[1]))
            panel.update()
            work = work_area()

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no button %r' % text)
                button.invoke()
                panel.update()


            def wait_page(page, timeout=40.0):
                import time
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if created[0].view is not None:
                        self.assertEqual(created[0].view['phrase_key'], page)
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached; %r' % (page, status()))

            def find_actor_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if values and not any('executable' in value or
                                              'unavailable:' in value
                                              for value in values):
                            return child
                    found = find_actor_combo(child)
                    if found is not None:
                        return found
                return None

            def select_actor(name):
                combo = find_actor_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if name in value)
                gate('before actor current %s' % name)
                combo.current(index)
                gate('before actor event %s' % name)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                return [c for c in frames[-1].winfo_children()
                        if c.winfo_class() == 'Button']

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                buttons = choices()
                gate('before reply %s' % key)
                buttons[keys.index(key)].invoke()
                panel.update()

            def find_entries(widget):
                found = []
                for child in widget.winfo_children():
                    if child.winfo_class() == 'Entry':
                        found.append(child)
                    found.extend(find_entries(child))
                return found

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                panel.update_idletasks()
                panel.update()
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            parent_stages = []

            def stage(name):
                session = created[0]
                panel.update_idletasks()
                panel.update()
                rows = session._inventory_rows() if session.hero_owner else []
                actor_combo = find_actor_combo(panel)
                exit_combo = find_exit_combo(panel)
                record = {
                    'stage': name,
                    'level': session.level,
                    'page': None if session.view is None else
                            session.view['phrase_key'],
                    'entry': session.entry_point,
                    'walker': [session.walker.x, session.walker.y],
                    'start': list(session.walk_start),
                    'committed': dict(session.committed),
                    'owner': sorted([row['reference'], row['amount']]
                                    for row in rows),
                    'scene_id': id(session.walk_scene),
                    'player_id': id(session.walker),
                    'target': list(session.target),
                    'actor_selector': {
                        'values': list(actor_combo['values'])
                                  if actor_combo else [],
                        'index': actor_combo.current()
                                 if actor_combo else -1,
                    },
                    'exit_selector': {
                        'values': list(exit_combo['values'])
                                  if exit_combo else [],
                        'index': exit_combo.current() if exit_combo else -1,
                        'value': exit_combo.get() if exit_combo else '',
                    },
                    'selected_actor': next(
                        ({'person_id': row['person_id'],
                          'position': list(row['position'])}
                         for row in session.speaker_rows()
                         if list(row['position']) == list(session.target)),
                        None),
                    'session_values': session.session_values(),
                    'invocation': dict(session.invocation_identity),
                    'resumed': session.resumed,
                    'checkpoint_path': session.checkpoint_path,
                    'presentation': {
                        'cached_id': session.presentation.cached_id,
                        'mirror_id': session.presentation.mirror_id,
                    },
                    'delivery': {'generation': session.delivery.generation,
                                 'active': session.delivery.active},
                    'photo': str(panel.winfo_children()[0].image),
                    'choices': [child.winfo_id() for child in choices()],
                    'work_area': list(work),
                    'panel_bounds': [panel.winfo_rootx(),
                                     panel.winfo_rooty(),
                                     panel.winfo_width(),
                                     panel.winfo_height()],
                }
                parent_stages.append(record)
                return record

            def core(record):
                copied = dict(record)
                copied.pop('stage', None)
                return copied

            # Earn the returned scalar1 state through the actual route.
            select_actor('L10.P540_Turbernian_Commander')
            act('Go to selected actor')
            wait_page(7807)
            pick(7629)
            pick(7634)
            pick(7637)
            act('Dismiss')
            act('Open / nearest speaker')
            pick(7628)
            pick(7632)
            self.assertEqual(created[0].committed,
                             {'L12_Colonel_povtor': 1.0})
            def find_exit_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if any('tg_' in value for value in values):
                            return child
                    found = find_exit_combo(child)
                    if found is not None:
                        return found
                return None

            def choose_current_exit(needle):
                combo = None
                def scan(widget):
                    nonlocal combo
                    for child in widget.winfo_children():
                        if child.winfo_class() == 'TCombobox':
                            values = [str(value) for value in child['values']]
                            if any('tg_' in value for value in values):
                                combo = child
                                return True
                        if scan(child):
                            return True
                    return False
                scan(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if needle in value)
                gate('before exit current %s' % needle)
                combo.current(index)
                gate('before exit event %s' % needle)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()
                return combo

            choose_current_exit('tg_exit_L10_2.scr')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l10_2')
            select_actor('L10.P552_Debtor')
            act('Go to selected actor')
            wait_page(1620)
            pick(3285)
            choose_current_exit('tg_exit_L10_1.scr')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l10_1')
            select_actor('L10.P540_Turbernian_Commander')
            act('Go to selected actor')
            wait_page(7644)
            act('Dismiss')
            self.assertIsNone(created[0].view)
            a_path = os.path.join(_acquisition(), 'returned-a.json')
            b_path = os.path.join(_acquisition(), 'returned-b.json')
            fault_path = os.path.join(_acquisition(), 'returned-fault.json')
            path_entry = find_entries(panel)[0]
            gate('before A path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, a_path)
            act('Save journey')
            self.assertIn('Journey saved', status())
            a_bytes = read_bytes(a_path)
            self.assertIn(placed_checkpoint.RETURNED_COMMANDER_PROFILE,
                          a_bytes.decode('utf-8'))
            gate('before fault path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, fault_path)
            act('Save journey')
            self.assertEqual(read_bytes(fault_path), a_bytes)
            act('Open / nearest speaker')
            wait_page(7644)
            pick(7645)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed,
                             {'L12_Colonel_povtor': 2.0})
            gate('before B path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, b_path)
            act('Save journey')
            b_bytes = read_bytes(b_path)
            self.assertNotEqual(a_bytes, b_bytes)
            shot('01-returned-B')

            real_replace = placed_checkpoint.os.replace

            def fail_replace(*args, **kwargs):
                placed_checkpoint.os.replace = real_replace
                raise OSError('injected returned commander writer failure')

            before_writer = stage('before_writer')
            gate('before fault path B')
            path_entry.delete(0, 'end')
            path_entry.insert(0, fault_path)
            with mock.patch.object(placed_checkpoint.os, 'replace',
                                   side_effect=fail_replace):
                act('Save journey')
            self.assertIs(placed_checkpoint.os.replace, real_replace)
            self.assertIn('injected returned commander writer failure', status())
            self.assertEqual(read_bytes(fault_path), a_bytes)
            after_writer = stage('after_writer')
            self.assertEqual(core(after_writer), core(before_writer))
            act('Save journey')
            self.assertEqual(read_bytes(fault_path), b_bytes)

            act('Open / nearest speaker')
            wait_page(7649)
            gate('before open-page B path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, b_path)
            open_before = stage('open_page_before')
            open_b_load_bytes = read_bytes(b_path)
            act('Load journey')
            self.assertIn('cannot load while a page is open', status())
            after_open = stage('open_page_after')
            self.assertEqual(core(after_open), core(open_before))
            self.assertEqual(read_bytes(b_path), open_b_load_bytes)
            open_before_save = stage('open_page_save_before')
            open_b_save_bytes = read_bytes(b_path)
            act('Save journey')
            self.assertIn('cannot save while a page is open', status())
            after_open_save = stage('open_page_save_after')
            self.assertEqual(core(after_open_save), core(open_before_save))
            self.assertEqual(read_bytes(b_path), open_b_save_bytes)
            act('Dismiss')

            gate('before A load')
            path_entry.delete(0, 'end')
            path_entry.insert(0, a_path)
            act('Load journey')
            self.assertIn('Journey loaded from', status())
            loaded_a = stage('loaded_A')
            self.assertEqual(loaded_a['committed'],
                             {'L12_Colonel_povtor': 1.0})
            self.assertEqual(loaded_a['entry']['name'], 'L10_1_e_L10_2')
            self.assertEqual(loaded_a['walker'], [2598, 1078])
            act('Open / nearest speaker')
            wait_page(7644)
            pick(7645)
            self.assertEqual(created[0].committed,
                             {'L12_Colonel_povtor': 2.0})
            act('Open / nearest speaker')
            wait_page(7649)
            act('Dismiss')

            act('Restart')
            self.assertIn('x=2400 y=1125', status())
            self.assertEqual(created[0].committed, {})
            restart_stage = stage('restart')
            gate('before B load from fresh')
            path_entry.delete(0, 'end')
            path_entry.insert(0, b_path)
            act('Load journey')
            self.assertIn('Journey loaded from', status())
            loaded_b = stage('loaded_B')
            self.assertEqual(loaded_b['committed'],
                             {'L12_Colonel_povtor': 2.0})
            self.assertEqual(loaded_b['entry']['name'], 'L10_1_e_L10_2')
            self.assertEqual(loaded_b['walker'], [2598, 1078])
            act('Open / nearest speaker')
            wait_page(7649)
            repeat_offers = list(created[0].view['selectable_keys'])
            self.assertEqual(repeat_offers, [7650, 7651])
            act('Dismiss')
            gate('before A reader path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, a_path)
            gate('before live A load for B fault')
            path_entry.delete(0, 'end')
            path_entry.insert(0, a_path)
            act('Load journey')
            self.assertEqual(created[0].committed,
                             {'L12_Colonel_povtor': 1.0})
            gate('before B fault path')
            path_entry.delete(0, 'end')
            path_entry.insert(0, b_path)
            before_reader = stage('before_reader')
            reader_scene = created[0].walk_scene
            reader_player = created[0].walker
            reader_photo = panel.winfo_children()[0].image
            reader_choices = [child.winfo_id() for child in choices()]
            b_before = read_bytes(b_path)
            real_decode = placed_checkpoint.decode_returned_commander_checkpoint

            def fail_decode(*args, **kwargs):
                decoded = real_decode(*args, **kwargs)
                placed_checkpoint.decode_returned_commander_checkpoint = real_decode
                raise OSError('injected returned commander reader failure')

            placed_checkpoint.decode_returned_commander_checkpoint = fail_decode
            try:
                act('Load journey')
            finally:
                placed_checkpoint.decode_returned_commander_checkpoint = real_decode
            self.assertIn('injected returned commander reader failure', status())
            after_reader = stage('after_reader')
            self.assertEqual(core(after_reader), core(before_reader))
            self.assertIs(created[0].walk_scene, reader_scene)
            self.assertIs(created[0].walker, reader_player)
            self.assertIs(panel.winfo_children()[0].image, reader_photo)
            self.assertEqual([child.winfo_id() for child in choices()],
                             reader_choices)
            self.assertEqual(read_bytes(b_path), b_before)
            act('Load journey')
            self.assertIn('Journey loaded from', status())
            self.assertEqual(created[0].committed,
                             {'L12_Colonel_povtor': 2.0})
            self.assertEqual(read_bytes(b_path), b_before)
            stage('loaded_B_after_fault')
            act('Open / nearest speaker')
            wait_page(7649)
            self.assertEqual(list(created[0].view['selectable_keys']),
                             [7650, 7651])
            shot('02-loaded-B-repeat')
            act('Dismiss')

            import subprocess
            from automation.input_gate import last_input_tick
            child_out = os.path.join(_acquisition(), 'returned-child.json')
            child_shot = os.path.join(out_dir, '03-returned-child.png')
            env = dict(os.environ)
            env['ZLATO2RE_TK_UI'] = '1'
            child = subprocess.run(
                [sys.executable, os.path.join(ROOT, 'tests',
                                              'returned_commander_gui_reader.py'),
                 b_path, child_out, child_shot,
                 str(last_input_tick(user32=ctypes.windll.user32))],
                cwd=ROOT, env=env, capture_output=True, text=True,
                timeout=240)
            self.assertEqual(child.returncode, 0,
                             child.stderr or child.stdout)
            with open(child_out, encoding='utf-8') as stream:
                child_result = json.load(stream)
            self.assertNotEqual(child_result['pid'], os.getpid())
            self.assertEqual(child_result['doc_sha256'],
                             __import__('hashlib').sha256(b_bytes).hexdigest())
            self.assertEqual(child_result['passive_page'], None)
            self.assertEqual(child_result['passive_stage']['committed'],
                             {'L12_Colonel_povtor': 2.0})
            self.assertEqual(child_result['passive_stage']['entry']['name'],
                             'L10_1_e_L10_2')
            self.assertEqual(child_result['passive_stage']['walker'],
                             [2598, 1078])
            self.assertEqual(child_result['repeat_page']['page'], 7649)
            self.assertEqual(child_result['restart']['committed'], {})
            self.assertEqual(child_result['restart']['walker'], [2400, 1125])
            self.assertEqual(child_result['fresh_page']['page'], 7807)
            self.assertEqual(child_result['fresh_owner']['owner'],
                             [[532, 1], [812, 1000]])
            self.assertTrue(os.path.isfile(child_shot))
            for suffix in ('-repeat', '-restart', '-fresh'):
                self.assertTrue(os.path.isfile(
                    child_shot.replace('.png', suffix + '.png')))
            record = {'passive': child_result['passive_stage'],
                      'repeat': child_result['repeat_page'],
                      'restart': child_result['restart'],
                      'fresh': child_result['fresh_owner']}
            with open(os.path.join(out_dir, 'stages.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'writer': [a_path, b_path, fault_path],
                           'a_sha256': __import__('hashlib').sha256(
                               a_bytes).hexdigest(),
                           'b_sha256': __import__('hashlib').sha256(
                               b_bytes).hexdigest(),
                           'parent': parent_stages,
                           'child': record}, stream, ensure_ascii=False,
                          indent=1, sort_keys=True)
            panel.destroy()
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before Toplevel creation')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before Toplevel focus_force')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop',
                                   autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture_session):
                            input_play.play(scene, scale=7, levels_pak=levels,
                                            scripts_pak=scripts,
                                            persons_pak=persons,
                                            sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop

    @unittest.skipUnless(GATE, 'real-Tk actor markers require ZLATO2RE_TK_UI=1')
    def test_zzzzzzzzzz_actor_markers(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        out_dir = os.path.join(_acquisition(), 'actor-marker-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def work_area():
            class RECT(ctypes.Structure):
                _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                            ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
            rect = RECT()
            if not ctypes.windll.user32.SystemParametersInfoW(
                    0x0030, 0, ctypes.byref(rect), 0):
                raise AssertionError('SPI_GETWORKAREA failed')
            return [rect.left, rect.top, rect.right, rect.bottom]

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before actor marker launch')
            find_text(root, 'Open calculated journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label + ': before lift')
                panel.lift()
                _probe_gate(self, label + ': before focus_force')
                panel.focus_force()
                _probe_gate(self, label + ': before Tcl focus')
                panel.tk.call('focus', '-force', panel._w)
                root.update()
                panel.update()
                _probe_gate(self, label + ': after focus before foreground')
                hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
                if ctypes.windll.user32.GetForegroundWindow() != hwnd:
                    self.fail('%s: journey window is not foreground' % label)
                _probe_gate(self, label + ': after foreground before effect')

            work = work_area()
            panel.update_idletasks()
            width = min(1000, work[2] - work[0])
            height = min(990, work[3] - work[1])
            gate('before marker panel placement')
            panel.geometry('%dx%d+%d+%d' % (width, height, work[0], work[1]))
            panel.update()
            work = work_area()

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no button %r' % text)
                button.invoke()
                panel.update()

            def find_exit_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if any('tg_' in value for value in values):
                            return child
                    found = find_exit_combo(child)
                    if found is not None:
                        return found
                return None

            def choose_exit(needle):
                combo = find_exit_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if needle in value)
                gate('before exit current %s' % needle)
                combo.current(index)
                gate('before exit event %s' % needle)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                return [c for c in frames[-1].winfo_children()
                        if c.winfo_class() == 'Button']

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                buttons = choices()
                gate('before reply %s' % key)
                buttons[keys.index(key)].invoke()
                panel.update()

            def markers():
                panel.update_idletasks()
                panel.update()
                return list(getattr(panel, 'journey_markers', ()))

            def marker_center(marker):
                box = marker['box']
                return ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2)

            clicks = []

            def _find_combos(widget):
                found = []
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        found.append(child)
                    found.extend(_find_combos(child))
                return found

            def wait_page(page, timeout=90.0):
                import time
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if created[0].view is not None:
                        self.assertEqual(created[0].view['phrase_key'], page)
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached; %r' % (page, status()))

            def click_marker(marker):
                label = panel.winfo_children()[0]
                image = label.image
                offset_x = max(0, (label.winfo_width() - image.width()) // 2)
                offset_y = max(0, (label.winfo_height() - image.height()) // 2)
                x, y = marker_center(marker)
                clicks.append({
                    'person_id': marker['person_id'],
                    'position': list(marker['position']),
                    'marker_box': list(marker['box']),
                    'label_box': list(marker['label_box']),
                    'image_point': [x, y],
                    'event_point': [offset_x + x, offset_y + y],
                    'image_offset': [offset_x, offset_y],
                    'image_size': [image.width(), image.height()],
                    'label_bounds': [label.winfo_rootx(),
                                     label.winfo_rooty(),
                                     label.winfo_width(),
                                     label.winfo_height()],
                    'client_bounds': [panel.winfo_rootx(),
                                      panel.winfo_rooty(),
                                      panel.winfo_width(),
                                      panel.winfo_height()],
                    'work_area': list(work),
                })
                gate('before marker click %s' % marker['person_id'])
                label.event_generate('<Button-1>', x=offset_x + x,
                                     y=offset_y + y)
                panel.update()

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                panel.update_idletasks()
                panel.update()
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            stages = []

            def stage(name):
                session = created[0]
                label = panel.winfo_children()[0]
                current_markers = markers()
                item = {
                    'stage': name,
                    'level': session.level,
                    'page': None if session.view is None else
                            session.view['phrase_key'],
                    'walker': [session.walker.x, session.walker.y],
                    'committed': dict(session.committed),
                    'owner': sorted([row['reference'], row['amount']]
                                    for row in (session._inventory_rows()
                                                if session.hero_owner else [])),
                    'diary': None if getattr(session, 'calculated_diary', None)
                             is None else [root.key for root in
                                           session.calculated_diary.roots],
                    'markers': [{'kind': marker.get('kind'),
                                 'person_id': marker.get('person_id'),
                                 'script': marker.get('script'),
                                 'target': marker.get('target'),
                                 'position': marker.get('position'),
                                 'box': marker['box']}
                                for marker in current_markers],
                    'image_size': [label.image.width(), label.image.height()],
                    'label_size': [label.winfo_width(), label.winfo_height()],
                    'label_bounds': [label.winfo_rootx(),
                                     label.winfo_rooty(),
                                     label.winfo_width(),
                                     label.winfo_height()],
                    'client_bounds': [panel.winfo_rootx(),
                                      panel.winfo_rooty(),
                                      panel.winfo_width(),
                                      panel.winfo_height()],
                    'actor_choice': getattr(panel, 'journey_actor_choice', None),
                    'actor_selector': next(
                        ({'value': combo.get(),
                          'index': combo.current(),
                          'values': list(combo['values'])}
                         for combo in _find_combos(panel)
                         if not any('tg_' in str(value)
                                    for value in combo['values'])),
                        {'value': '', 'index': -1, 'values': []}),
                    'clicks': list(clicks),
                    'photo': str(label.image),
                    'choices': [child.winfo_id() for child in choices()],
                    'work_area': list(work),
                }
                stages.append(item)
                with open(os.path.join(out_dir, 'stages.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'stages': stages}, stream, ensure_ascii=False,
                              indent=1, sort_keys=True)
                return item

            def core(record):
                copied = dict(record)
                copied.pop('stage', None)
                copied.pop('clicks', None)
                copied.pop('ground_clicks', None)
                return copied

            gate('before marker start')
            self.assertIn('x=3354 y=643', status())
            current = markers()
            self.assertGreaterEqual(len(current), 3)
            kotar = next(marker for marker in current
                         if marker.get('person_id') == 'L1_3.P1_Kotar')
            image_width, image_height = panel.journey_image_size
            for marker in current:
                self.assertTrue(0 <= marker['box'][0] < marker['box'][2]
                                < image_width)
                self.assertTrue(0 <= marker['box'][1] < marker['box'][3]
                                < image_height)
                self.assertTrue(0 <= marker['label_box'][0]
                                < marker['label_box'][2] < image_width)
                self.assertTrue(0 <= marker['label_box'][1]
                                < marker['label_box'][3] < image_height)
            stage('start')
            shot('01-markers')
            # Outside-marker click must not move or open.
            label = panel.winfo_children()[0]
            before_outside = snapshot()
            gate('before outside marker click')
            label.event_generate('<Button-1>', x=1, y=1)
            panel.update()
            self.assertIn('Journey ground (PORT_ONLY) refused: click is outside the image',
                          status())
            self.assertEqual(snapshot(), before_outside)
            # A reached action fault restores the exact callable and live boundary.
            self.assertIsNone(getattr(panel, 'journey_actor_choice', None))
            before_fault = stage('before_fault')
            real_plan = created[0].walk_plan

            def fail_actor_plan(*args, **kwargs):
                created[0].walk_plan = real_plan
                raise OSError('injected marker action failure')

            created[0].walk_plan = fail_actor_plan
            try:
                click_marker(kotar)
            finally:
                created[0].walk_plan = real_plan
            self.assertIs(created[0].walk_plan, real_plan)
            self.assertIn('injected marker action failure', status())
            after_fault = stage('after_fault')
            self.assertEqual(core(after_fault), core(before_fault))
            self.assertIsNone(getattr(panel, 'journey_actor_choice', None))
            self.assertEqual(after_fault['actor_selector']['value'], '')
            self.assertEqual(after_fault['actor_selector']['index'], -1)
            shot('02-marker-fault')
            click_marker(kotar)
            wait_page(16546)
            self.assertIn('page=16546', status())
            stage('kotar_page')
            shot('03-kotar-page')
            open_before = stage('open_page_before')
            other = next(marker for marker in markers()
                         if marker.get('person_id') != 'L1_3.P1_Kotar')
            click_marker(other)
            self.assertIn('Journey marker refused', status())
            self.assertEqual(core(stage('open_page_after')), core(open_before))
            pick(13649)
            pick(15021)
            pick(13699)
            self.assertIsNone(created[0].view)
            self.assertIn([1019, 1], [[row['reference'], row['amount']]
                                      for row in created[0]._inventory_rows()])
            self.assertEqual(created[0].committed.get('Kotar_povtor'), 1.0)
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)
            stage('kotar_earned')
            act('Inventory')
            self.assertIn('reference=1019', status())
            act('Journal')
            self.assertIn('Дорога в Марвию', _journal_view_text(panel))
            shot('04-kotar-earned')
            choose_exit('tg_exit_L1_2.scr')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l1_2')
            stage('arrived_l1_2')
            self.assertTrue(markers())
            # Ambiguous marker boxes are rejected, not first-selected.
            boxes = markers()
            ambiguous = None
            for i, left in enumerate(boxes):
                for right in boxes[i + 1:]:
                    if (left['box'][0] <= right['box'][2]
                            and right['box'][0] <= left['box'][2]
                            and left['box'][1] <= right['box'][3]
                            and right['box'][1] <= left['box'][3]):
                        ambiguous = (left, right)
                        break
                if ambiguous is not None:
                    break
            self.assertIsNotNone(ambiguous)
            intersect_x = ((max(ambiguous[0]['box'][0], ambiguous[1]['box'][0])
                            + min(ambiguous[0]['box'][2], ambiguous[1]['box'][2])) // 2)
            intersect_y = ((max(ambiguous[0]['box'][1], ambiguous[1]['box'][1])
                            + min(ambiguous[0]['box'][3], ambiguous[1]['box'][3])) // 2)
            label = panel.winfo_children()[0]
            offset_x = max(0, (label.winfo_width() - label.image.width()) // 2)
            offset_y = max(0, (label.winfo_height() - label.image.height()) // 2)
            before_ambiguous = snapshot()
            gate('before ambiguous marker click')
            label.event_generate('<Button-1>', x=offset_x + intersect_x,
                                 y=offset_y + intersect_y)
            panel.update()
            self.assertIn('ambiguous actor markers', status())
            self.assertEqual(snapshot(), before_ambiguous)
            priest = next(marker for marker in markers()
                          if marker.get('person_id') == 'L0.P741_priest1')
            click_marker(priest)
            wait_page(5224)
            self.assertIn('page=5224', status())
            stage('priest_page')
            shot('05-priest-page')
            pick(created[0].view['selectable_keys'][0])
            self.assertEqual(created[0].committed.get('Kotar_povtor'), 1.0)
            self.assertIn([1019, 1], [[row['reference'], row['amount']]
                                      for row in created[0]._inventory_rows()])
            priest_replied = stage('priest_replied')
            earned = next(item for item in stages
                          if item['stage'] == 'kotar_earned')
            for key in ('owner', 'committed', 'diary'):
                self.assertEqual(priest_replied[key], earned[key])
            shot('06-priest-reply')
            act('Restart')
            self.assertIn('x=3354 y=643', status())
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed, {})
            fresh = next(marker for marker in markers()
                         if marker.get('person_id') == 'L1_3.P1_Kotar')
            click_marker(fresh)
            wait_page(16546)
            self.assertIn('page=16546', status())
            fresh_offers = list(created[0].view['selectable_keys'])
            self.assertTrue(fresh_offers)
            pick(fresh_offers[0])
            self.assertNotEqual(created[0].view, None)
            stage('fresh_play')
            shot('07-fresh-play')
            panel.destroy()
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before Toplevel creation')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before Toplevel focus_force')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop',
                                   autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture_session):
                            input_play.play(scene, scale=7, levels_pak=levels,
                                            scripts_pak=scripts,
                                            persons_pak=persons,
                                            sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop

    @unittest.skipUnless(GATE, 'real-Tk exit markers require ZLATO2RE_TK_UI=1')
    def test_zzzzzzzzzzz_exit_markers(self):
        from unittest import mock
        from PIL import ImageGrab
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import scene_render
        import placed_checkpoint

        out_dir = os.path.join(_acquisition(), 'exit-marker-shots')
        os.makedirs(out_dir, exist_ok=True)
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def work_area():
            class RECT(ctypes.Structure):
                _fields_ = [('left', ctypes.c_long), ('top', ctypes.c_long),
                            ('right', ctypes.c_long), ('bottom', ctypes.c_long)]
            rect = RECT()
            if not ctypes.windll.user32.SystemParametersInfoW(
                    0x0030, 0, ctypes.byref(rect), 0):
                raise AssertionError('SPI_GETWORKAREA failed')
            return [rect.left, rect.top, rect.right, rect.bottom]

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before exit marker launch')
            find_text(root, 'Open calculated journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label + ': before lift')
                panel.lift()
                _probe_gate(self, label + ': before focus_force')
                panel.focus_force()
                _probe_gate(self, label + ': before Tcl focus')
                panel.tk.call('focus', '-force', panel._w)
                root.update()
                panel.update()
                _probe_gate(self, label + ': after focus before foreground')
                hwnd = ctypes.windll.user32.GetAncestor(panel.winfo_id(), 2)
                if ctypes.windll.user32.GetForegroundWindow() != hwnd:
                    self.fail('%s: journey window is not foreground' % label)
                _probe_gate(self, label + ': after foreground before effect')

            work = work_area()
            panel.update_idletasks()
            width = min(1000, work[2] - work[0])
            height = min(990, work[3] - work[1])
            gate('before exit panel placement')
            panel.geometry('%dx%d+%d+%d' % (width, height, work[0], work[1]))
            panel.update()
            work = work_area()

            def find_button(widget, text):
                for child in widget.winfo_children():
                    if (child.winfo_class() == 'Button'
                            and child.cget('text') == text):
                        return child
                    found = find_button(child, text)
                    if found is not None:
                        return found
                return None

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no button %r' % text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                return [c for c in frames[-1].winfo_children()
                        if c.winfo_class() == 'Button']

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                gate('before reply %s' % key)
                choices()[keys.index(key)].invoke()
                panel.update()

            def choices_frame():
                frames = [child for child in panel.winfo_children()
                          if child.winfo_class() == 'Frame']
                return frames[-1] if frames else None

            def find_actor_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if values and not any('tg_' in value
                                              for value in values):
                            return child
                    found = find_actor_combo(child)
                    if found is not None:
                        return found
                return None

            def find_exit_combo(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if any('tg_' in value for value in values):
                            return child
                    found = find_exit_combo(child)
                    if found is not None:
                        return found
                return None

            def select_exit(script):
                combo = find_exit_combo(panel)
                values = [str(value) for value in combo['values']]
                index = next(i for i, value in enumerate(values)
                             if script in value)
                gate('before select exit %s' % script)
                combo.current(index)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()

            def choose_actor(person=None):
                combo = find_actor_combo(panel)
                values = [str(value) for value in combo['values']]
                if person is not None:
                    matches = [i for i, value in enumerate(values)
                               if person in value]
                    index = matches[0] if matches else next(
                        i for i, value in enumerate(values)
                        if 'L0.P741_priest1' not in value)
                else:
                    index = next(i for i, value in enumerate(values)
                                 if 'L0.P741_priest1' not in value)
                gate('before select actor %s' % person)
                combo.current(index)
                combo.event_generate('<<ComboboxSelected>>')
                panel.update()

            def markers():
                panel.update_idletasks()
                panel.update()
                return list(getattr(panel, 'journey_markers', ()))

            def ground_candidates(distance=1):
                session = created[0]
                label = panel.winfo_children()[0]
                image = label.image
                ox = max(0, (label.winfo_width() - image.width()) // 2)
                oy = max(0, (label.winfo_height() - image.height()) // 2)
                found = []
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    tx = session.walker.x + dx * 12 * distance
                    ty = session.walker.y + dy * 12 * distance
                    if session.walker.blocked(tx, ty):
                        continue
                    ix = ((tx // 12) * 12 + 6) // 5
                    iy = ((ty // 9) * 9 + 4) // 5
                    if not (0 <= ix < image.width() and 0 <= iy < image.height()):
                        continue
                    if any(marker['box'][0] <= ix <= marker['box'][2]
                           and marker['box'][1] <= iy <= marker['box'][3]
                           for marker in markers()):
                        continue
                    found.append({'direction': [dx, dy], 'endpoint': [tx, ty],
                                  'image_point': [ix, iy],
                                  'event_point': [ox + ix, oy + iy]})
                return found

            ground_clicks = []

            def click_ground(choice, label=None):
                label = panel.winfo_children()[0]
                gate('before ground %s' % choice['endpoint'])
                label.event_generate('<Button-1>', x=choice['event_point'][0],
                                     y=choice['event_point'][1])
                panel.update()
                ground_clicks.append({
                    'direction': list(choice['direction']),
                    'endpoint': list(choice['endpoint']),
                    'cell': [choice['endpoint'][0] // 12,
                             choice['endpoint'][1] // 9],
                    'image_point': list(choice['image_point']),
                    'event_point': list(choice['event_point']),
                    'image_offset': [max(0, (label.winfo_width()
                                             - label.image.width()) // 2),
                                     max(0, (label.winfo_height()
                                             - label.image.height()) // 2)],
                    'image_size': [label.image.width(), label.image.height()],
                    'label_bounds': [label.winfo_rootx(), label.winfo_rooty(),
                                     label.winfo_width(), label.winfo_height()],
                    'client_bounds': [panel.winfo_rootx(), panel.winfo_rooty(),
                                      panel.winfo_width(), panel.winfo_height()],
                    'work_area': list(work),
                    'after': [created[0].walker.x, created[0].walker.y],
                })

            def ground_choice(used=(), distance=1):
                choices_made = ground_candidates(distance)
                self.assertTrue(choices_made)
                return next(choice for choice in choices_made
                            if tuple(choice['endpoint']) not in used)

            def reachable_ground_choice(distance=1):
                session = created[0]
                for candidate in ground_candidates(distance):
                    cell = (candidate['endpoint'][0] // 12,
                            candidate['endpoint'][1] // 9)
                    try:
                        plan = session._walk_plan_goal(
                            lambda x, y: (x // 12, y // 9) == cell,
                            'probe:%d,%d' % cell, cell)
                    except Exception:
                        continue
                    if plan['steps'] and list(plan['endpoint']) != [session.walker.x,
                                                                   session.walker.y]:
                        return candidate
                return None

            def set_journey_path(path):
                entry = next(child for frame in panel.winfo_children()
                             for child in frame.winfo_children()
                             if child.winfo_class() == 'Entry')
                entry.delete(0, 'end')
                entry.insert(0, path)
                panel.update()

            def find_blocked_choice():
                session = created[0]
                label = panel.winfo_children()[0]
                for radius in range(1, 40):
                    for dx in range(-radius, radius + 1):
                        for dy in range(-radius, radius + 1):
                            if max(abs(dx), abs(dy)) != radius:
                                continue
                            tx = session.walker.x + dx * 12
                            ty = session.walker.y + dy * 12
                            if not session.walker.blocked(tx, ty):
                                continue
                            ix = ((tx // 12) * 12 + 6) // 5
                            iy = ((ty // 9) * 9 + 4) // 5
                            if not (0 <= ix < label.image.width()
                                    and 0 <= iy < label.image.height()):
                                continue
                            if any(marker['box'][0] <= ix <= marker['box'][2]
                                   and marker['box'][1] <= iy <= marker['box'][3]
                                   for marker in markers()):
                                continue
                            return {'endpoint': [tx, ty],
                                    'image_point': [ix, iy]}
                return None

            import copy
            import time

            def motion_state():
                return (getattr(panel, 'journey_motion', None) or {}).get('state')

            def wait_motion(expected, timeout=40.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if motion_state() == expected:
                        return
                    time.sleep(0.02)
                self.fail('motion state %r not reached; actual %r; status %r'
                          % (expected, motion_state(), status()))

            def wait_status(text, timeout=40.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if text in status():
                        return
                    time.sleep(0.02)
                self.fail('status %r not reached; %r' % (text, status()))

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if created[0].view is not None:
                        self.assertEqual(created[0].view['phrase_key'], page)
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached; %r' % (page, status()))

            def wait_motion_index(minimum, timeout=40.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    motion = getattr(panel, 'journey_motion', None) or {}
                    if (motion.get('state') == 'MOVING'
                            and motion.get('index', 0) >= minimum):
                        return
                    time.sleep(0.02)
                self.fail('motion index %d not reached; %r'
                          % (minimum, getattr(panel, 'journey_motion', None)))

            def receiver():
                session = created[0]
                data = snapshot()
                actor_combo = find_actor_combo(panel)
                exit_combo = find_exit_combo(panel)
                data.update({
                    'scene_id': id(session.walk_scene),
                    'player_id': id(session.walker),
                    'view_id': id(session.view),
                    'photo_id': id(panel.winfo_children()[0].image),
                    'choice_frame_id': (choices_frame().winfo_id()
                                        if choices_frame() else None),
                    'choice_buttons': [
                        {'id': child.winfo_id(), 'text': child.cget('text')}
                        for child in choices()],
                    'marker_collection_id': id(getattr(panel, 'journey_markers', None)),
                    'markers_detached': [
                        {'marker_id': id(marker), 'contents': copy.deepcopy(marker)}
                        for marker in markers()],
                    'actor_choice': copy.deepcopy(
                        getattr(panel, 'journey_actor_choice', None)),
                    'exit_choice': copy.deepcopy(
                        getattr(panel, 'journey_exit_choice', None)),
                    'actor_selector': {
                        'values': list(actor_combo['values']) if actor_combo else [],
                        'index': actor_combo.current() if actor_combo else -1,
                        'value': actor_combo.get() if actor_combo else '',
                    },
                    'exit_selector': {
                        'values': list(exit_combo['values']) if exit_combo else [],
                        'index': exit_combo.current() if exit_combo else -1,
                        'value': exit_combo.get() if exit_combo else '',
                    },
                    'ground_goal': copy.deepcopy(getattr(panel, 'ground_goal', None)),
                })
                return copy.deepcopy(data)

            clicks = []

            def click_marker(marker):
                label = panel.winfo_children()[0]
                image = label.image
                offset_x = max(0, (label.winfo_width() - image.width()) // 2)
                offset_y = max(0, (label.winfo_height() - image.height()) // 2)
                box = marker['box']
                x = (box[0] + box[2]) // 2
                y = (box[1] + box[3]) // 2
                clicks.append({
                    'kind': marker.get('kind'),
                    'person_id': marker.get('person_id'),
                    'script': marker.get('script'),
                    'target': marker.get('target'),
                    'point': marker.get('point'),
                    'marker_box': list(box),
                    'label_box': list(marker['label_box']),
                    'image_point': [x, y],
                    'event_point': [offset_x + x, offset_y + y],
                    'image_offset': [offset_x, offset_y],
                    'image_size': [image.width(), image.height()],
                    'label_bounds': [label.winfo_rootx(),
                                     label.winfo_rooty(),
                                     label.winfo_width(),
                                     label.winfo_height()],
                    'client_bounds': [panel.winfo_rootx(),
                                      panel.winfo_rooty(),
                                      panel.winfo_width(),
                                      panel.winfo_height()],
                    'work_area': list(work),
                })
                gate('before marker click %s' % marker.get('person_id',
                                                           marker.get('target')))
                label.event_generate('<Button-1>', x=offset_x + x,
                                     y=offset_y + y)
                panel.update()

            def shot(name):
                time.sleep(0.15)
                gate('before capture %s' % name)
                panel.update_idletasks()
                panel.update()
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            stages = []

            def stage(name):
                session = created[0]
                current = markers()
                actor_combo = find_actor_combo(panel)
                exit_combo = find_exit_combo(panel)
                item = {
                    'stage': name,
                    'level': session.level,
                    'page': None if session.view is None else
                            session.view['phrase_key'],
                    'walker': [session.walker.x, session.walker.y],
                    'entry': session.entry_point,
                    'committed': dict(session.committed),
                    'owner': sorted([row['reference'], row['amount']]
                                    for row in (session._inventory_rows()
                                                if session.hero_owner else [])),
                    'diary': None if getattr(session, 'calculated_diary', None)
                             is None else [root.key for root in
                                           session.calculated_diary.roots],
                    'markers': [{'kind': marker.get('kind'),
                                 'person_id': marker.get('person_id'),
                                 'script': marker.get('script'),
                                 'target': marker.get('target'),
                                 'position': marker.get('position'),
                                 'point': marker.get('point'),
                                 'box': marker['box'],
                                 'label_box': marker['label_box']}
                                for marker in current],
                    'clicks': list(clicks),
                    'ground_clicks': list(ground_clicks),
                    'actor_choice': getattr(panel, 'journey_actor_choice', None),
                    'exit_choice': getattr(panel, 'journey_exit_choice', None),
                    'actor_selector': {
                        'values': list(actor_combo['values'])
                                  if actor_combo else [],
                        'index': actor_combo.current() if actor_combo else -1,
                        'value': actor_combo.get() if actor_combo else '',
                    },
                    'exit_selector': {
                        'values': list(exit_combo['values'])
                                  if exit_combo else [],
                        'index': exit_combo.current() if exit_combo else -1,
                        'value': exit_combo.get() if exit_combo else '',
                    },
                    'requests': session.quest_requests,
                    'calculated_quests': [
                        {'key': request.key, 'child': request.child_key,
                         'value': request.value_word, 'flag': request.flag_word}
                        for request in getattr(session.calculated_quests,
                                               'pending', ())],
                    'calculated_diary': None
                    if getattr(session, 'calculated_diary', None) is None
                    else [{'key': root.key, 'value': root.value_word,
                           'flag': root.flag_word,
                           'children': list(root.children)} for root in
                          session.calculated_diary.roots],
                    'scene_id': id(session.walk_scene),
                    'player_id': id(session.walker),
                    'view_id': id(session.view),
                    'photo_id': id(panel.winfo_children()[0].image),
                    'choice_ids': [child.winfo_id() for child in choices()],
                    'ground_goal': getattr(panel, 'ground_goal', None),
                    'motion': (
                        {**copy.deepcopy(getattr(panel, 'journey_motion', None)),
                         'player': id(getattr(panel, 'journey_motion')['player'])}
                        if getattr(panel, 'journey_motion', None) else None),
                    'receiver': receiver(),
                    'work_area': list(work),
                }
                stages.append(item)
                with open(os.path.join(out_dir, 'stages.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'stages': stages}, stream, ensure_ascii=False,
                              indent=1, sort_keys=True)
                return item

            def core(record):
                copied = dict(record)
                copied.pop('stage', None)
                copied.pop('clicks', None)
                copied.pop('ground_clicks', None)
                return copied

            self.assertIn('x=3354 y=643', status())
            kotar = next(marker for marker in markers()
                         if marker.get('person_id') == 'L1_3.P1_Kotar')
            exit_marker = next(marker for marker in markers()
                               if marker.get('kind') == 'exit'
                               and marker.get('target') == 'L1_2')
            stage('start')
            shot('01-exit-markers')
            label = panel.winfo_children()[0]
            before_outside = receiver()
            gate('before outside exit-marker click')
            label.event_generate('<Button-1>', x=1, y=1)
            panel.update()
            self.assertIn('Journey ground (PORT_ONLY) refused: click is outside the image', status())
            self.assertEqual(receiver(), before_outside)
            label = panel.winfo_children()[0]
            initial_candidate = ground_choice(distance=2)
            before_initial = receiver()
            real_initial_compose = input_play.compose
            initial_calls = {'count': 0}

            def fail_initial_prepare(*args, **kwargs):
                initial_calls['count'] += 1
                if initial_calls['count'] == 1:
                    input_play.compose = real_initial_compose
                    raise OSError('injected initial preparation failure')
                return real_initial_compose(*args, **kwargs)

            input_play.compose = fail_initial_prepare
            try:
                click_ground(initial_candidate, label)
            finally:
                input_play.compose = real_initial_compose
            self.assertIs(input_play.compose, real_initial_compose)
            self.assertIn('refused initial preparation', status())
            self.assertIsNone(getattr(panel, 'journey_motion', None))
            after_initial = receiver()
            for key in ('identity', 'checkpoint_identity', 'walker',
                        'current_owner', 'committed_overrides',
                        'calculated_diary', 'calculated_diary_rows',
                        'quest_requests', 'party', 'party_result',
                        'script_owners', 'scene_id', 'player_id', 'view_id',
                        'actor_choice', 'exit_choice',
                        'actor_selector', 'exit_selector'):
                self.assertEqual(after_initial.get(key),
                                 before_initial.get(key), key)
            self.assertEqual(
                [m['contents'] for m in after_initial['markers_detached']],
                [m['contents'] for m in before_initial['markers_detached']])
            self.assertNotEqual((getattr(panel, 'journey_motion', None)
                                 or {}).get('state'), 'MOVING')
            initial_xy = [created[0].walker.x, created[0].walker.y]
            time.sleep(1.4)
            panel.update()
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             initial_xy)
            self.assertNotEqual((getattr(panel, 'journey_motion', None)
                                 or {}).get('state'), 'MOVING')
            stage('initial_preparation_refused')
            scheduling_candidate = ground_choice(distance=2)
            real_after = panel.after
            scheduling_calls = {'count': 0}

            def fail_schedule(delay, *callback_args, **callback_kwargs):
                scheduling_calls['count'] += 1
                if delay == 1200 and scheduling_calls['count'] == 1:
                    panel.after = real_after
                    raise OSError('injected scheduling failure')
                return real_after(delay, *callback_args, **callback_kwargs)

            panel.after = fail_schedule
            try:
                click_ground(scheduling_candidate, label)
            finally:
                panel.after = real_after
            self.assertIs(panel.after, real_after)
            self.assertIn('refused scheduling', status())
            failed_motion = getattr(panel, 'journey_motion', None)
            self.assertTrue(failed_motion is None
                            or failed_motion.get('after_id') is None)
            self.assertNotEqual((failed_motion or {}).get('state'), 'MOVING')
            time.sleep(1.4)
            panel.update()
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             initial_xy)
            stage('scheduling_refused')
            unsupported_path = os.path.join(out_dir, 'c278-unsupported.journey')
            set_journey_path(unsupported_path)
            unsupported_ground = ground_choice(distance=2)
            click_ground(unsupported_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            unsupported_token = panel.journey_motion
            act('Save journey')
            self.assertIn('earned l1_2 entry state', status())
            self.assertIs(panel.journey_motion, unsupported_token)
            self.assertEqual(unsupported_token['state'], 'MOVING')
            stage('unsupported_profile_save_refused')
            act('Stop')
            first_ground = ground_choice(distance=4)
            click_ground(first_ground, label)
            wait_status('Journey ground moving')
            self.assertEqual(panel.journey_motion['scene_id'],
                             id(created[0].walk_scene))
            wait_motion_index(1)
            moving_one = snapshot()
            self.assertNotEqual([moving_one['walker']['x'], moving_one['walker']['y']],
                                [3354, 643])
            self.assertEqual(panel.journey_motion['state'], 'MOVING')
            stage('motion_moving_1')
            shot('01a-motion-moving-1')
            wait_motion_index(2)
            moving_two = snapshot()
            self.assertNotEqual([moving_two['walker']['x'], moving_two['walker']['y']],
                                [moving_one['walker']['x'], moving_one['walker']['y']])
            self.assertEqual(panel.journey_motion['state'], 'MOVING')
            stage('motion_moving_2')
            shot('01a2-motion-moving-2')
            act('Stop')
            stopped_token = panel.journey_motion
            self.assertEqual(stopped_token['state'], 'STOPPED')
            stopped_xy = [created[0].walker.x, created[0].walker.y]
            stage('motion_stopped')
            shot('01b-motion-stopped')
            time.sleep(1.4)
            panel.update()
            self.assertEqual([created[0].walker.x, created[0].walker.y], stopped_xy)
            self.assertEqual(stopped_token['state'], 'STOPPED')

            # A separate active route is retargeted from its actual XY.
            second_ground = ground_choice(distance=4)
            click_ground(second_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            old_token = panel.journey_motion
            retarget = ground_choice(distance=2)
            click_ground(retarget, label)
            new_token = panel.journey_motion
            self.assertIsNot(new_token, old_token)
            self.assertEqual(old_token['state'], 'STOPPED')
            self.assertEqual(old_token['reason'], 'retargeted')
            self.assertEqual(new_token['source'],
                             [created[0].walker.x, created[0].walker.y])
            old_steps = list(old_token['events'])
            stage('motion_retarget')
            time.sleep(1.4)
            panel.update()
            self.assertEqual([event for event in old_token['events']
                              if event['event'] == 'step'], old_steps and
                             [event for event in old_steps
                              if event['event'] == 'step'])
            self.assertEqual(old_token['state'], 'STOPPED')
            # The replacement may still be moving; Stop it at its actual XY.
            if new_token['state'] == 'MOVING':
                act('Stop')
            new_xy = [created[0].walker.x, created[0].walker.y]
            time.sleep(1.4)
            panel.update()
            self.assertEqual([created[0].walker.x, created[0].walker.y], new_xy)

            # Conflicting actions and invalid retargets preserve one live token.
            third_ground = ground_choice(distance=4)
            click_ground(third_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            active_token = panel.journey_motion
            outside_before = receiver()
            label.event_generate('<Button-1>', x=1, y=1)
            panel.update()
            self.assertIn('click is outside the image', status())
            self.assertIs(panel.journey_motion, active_token)
            click_marker(exit_marker)
            self.assertIn('stop the active ground route first', status())
            self.assertIs(panel.journey_motion, active_token)
            act('Step up')
            self.assertIn('stop the active ground route first', status())
            act('Open / nearest speaker')
            self.assertIn('stop the active ground route first', status())
            # Moving ground Load is covered by the C318 focused contract.
            self.assertIs(panel.journey_motion, active_token)
            self.assertEqual(receiver()['current_owner'],
                             outside_before['current_owner'])
            blocked_active = find_blocked_choice()
            self.assertIsNotNone(blocked_active)
            ox = max(0, (label.winfo_width() - label.image.width()) // 2)
            oy = max(0, (label.winfo_height() - label.image.height()) // 2)
            gate('before blocked active retarget')
            label.event_generate('<Button-1>',
                                 x=ox + blocked_active['image_point'][0],
                                 y=oy + blocked_active['image_point'][1])
            panel.update()
            self.assertIn('retarget refused', status())
            self.assertIs(panel.journey_motion, active_token)
            stage('motion_action_refused')
            act('Stop')
            stopped_third = [created[0].walker.x, created[0].walker.y]
            time.sleep(1.4)
            panel.update()
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             stopped_third)

            completion = ground_choice()
            click_ground(completion, label)
            wait_status('Journey ground moving')
            wait_motion('REACHED')
            self.assertIn('Journey ground reached (PORT_ONLY)', status())
            twice = snapshot()
            self.assertEqual([twice['walker']['x'], twice['walker']['y']],
                             completion['endpoint'])
            stage('ground_moved')
            session = created[0]
            blocked_choice = None
            for radius in range(1, 40):
                for dx in range(-radius, radius + 1):
                    for dy in range(-radius, radius + 1):
                        if max(abs(dx), abs(dy)) != radius:
                            continue
                        tx, ty = session.walker.x + dx * 12, session.walker.y + dy * 12
                        if not session.walker.blocked(tx, ty):
                            continue
                        ix = ((tx // 12) * 12 + 6) // 5
                        iy = ((ty // 9) * 9 + 4) // 5
                        if not (0 <= ix < label.image.width()
                                and 0 <= iy < label.image.height()):
                            continue
                        if any(marker['box'][0] <= ix <= marker['box'][2]
                               and marker['box'][1] <= iy <= marker['box'][3]
                               for marker in markers()):
                            continue
                        blocked_choice = {'endpoint': [tx, ty],
                                          'image_point': [ix, iy]}
                        break
                    if blocked_choice:
                        break
                if blocked_choice:
                    break
            self.assertIsNotNone(blocked_choice)
            before_blocked = receiver()
            ox = max(0, (label.winfo_width() - label.image.width()) // 2)
            oy = max(0, (label.winfo_height() - label.image.height()) // 2)
            gate('before blocked ground')
            label.event_generate('<Button-1>',
                                 x=ox + blocked_choice['image_point'][0],
                                 y=oy + blocked_choice['image_point'][1])
            panel.update()
            self.assertIn('chosen cell endpoint is blocked', status())
            self.assertEqual(receiver(), before_blocked)
            stage('after_blocked_ground')
            click_marker(kotar)
            wait_page(16546)
            self.assertIn('page=16546', status())
            open_before = receiver()
            label = panel.winfo_children()[0]
            open_ground = ground_choice()
            ox = max(0, (label.winfo_width() - label.image.width()) // 2)
            oy = max(0, (label.winfo_height() - label.image.height()) // 2)
            gate('before open-page ground click')
            label.event_generate('<Button-1>', x=ox + open_ground['image_point'][0],
                                 y=oy + open_ground['image_point'][1])
            panel.update()
            self.assertIn('dismiss the open page first', status())
            self.assertEqual(receiver(), open_before)
            stage('open_ground_refused')
            click_marker(exit_marker)
            self.assertIn('Journey marker refused', status())
            self.assertEqual(created[0].level, 'l1_3')
            stage('open_after')
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)
            self.assertIn([1019, 1], [[row['reference'], row['amount']]
                                      for row in created[0]._inventory_rows()])
            stage('earned')
            label = panel.winfo_children()[0]
            fault_ground = None
            for distance in (2, 3, 4):
                try:
                    fault_ground = ground_choice(distance=distance)
                    break
                except StopIteration:
                    continue
            self.assertIsNotNone(fault_ground)
            before_ground_fault = receiver()
            stage('before_ground_fault')
            real_walk_run = created[0].walk_run
            calls = {'count': 0}

            def fail_ground_run(*args, **kwargs):
                calls['count'] += 1
                if calls['count'] >= 2:
                    created[0].walk_run = real_walk_run
                    raise OSError('injected ground execution failure')
                return real_walk_run(*args, **kwargs)

            created[0].walk_run = fail_ground_run
            try:
                click_ground(fault_ground, label)
                wait_status('Journey ground moving')
                wait_motion('STOPPED')
            finally:
                created[0].walk_run = real_walk_run
            self.assertIs(created[0].walk_run, real_walk_run)
            self.assertIn('injected ground execution failure', status())
            stage('earned_ground_failure')
            after_ground_fault = receiver()
            self.assertTrue(after_ground_fault['current_owner'])
            moved = [after_ground_fault['walker']['x'],
                     after_ground_fault['walker']['y']]
            self.assertNotEqual(moved, [before_ground_fault['walker']['x'],
                                        before_ground_fault['walker']['y']])
            for key in ('current_owner', 'committed_overrides',
                        'calculated_diary', 'calculated_diary_rows',
                        'quest_requests', 'party', 'party_result',
                        'script_owners', 'identity', 'checkpoint_identity',
                        'scene_id', 'player_id', 'view_id',
                        'actor_choice', 'exit_choice',
                        'actor_selector', 'exit_selector'):
                self.assertEqual(after_ground_fault.get(key),
                                 before_ground_fault.get(key), key)
            self.assertEqual(
                [m['contents'] for m in after_ground_fault['markers_detached']],
                [m['contents'] for m in before_ground_fault['markers_detached']])
            click_ground(fault_ground, label)
            wait_motion('REACHED')
            self.assertIn('Journey ground reached (PORT_ONLY)', status())
            stage('earned_ground_retry')
            # A real preparation failure after a successful step restores the
            # last presented XY and re-presents that same state.
            prep_ground = ground_choice(distance=2)
            prep_start = [created[0].walker.x, created[0].walker.y]
            real_compose = input_play.compose
            compose_calls = {'count': 0}

            def fail_prepare(*args, **kwargs):
                compose_calls['count'] += 1
                frame = real_compose(*args, **kwargs)
                if compose_calls['count'] >= 3:
                    input_play.compose = real_compose
                    raise OSError('injected step presentation failure')
                return frame

            input_play.compose = fail_prepare
            try:
                click_ground(prep_ground, label)
                wait_status('Journey ground moving')
                time.sleep(1.5)
                panel.update()
                wait_motion('STOPPED')
            finally:
                input_play.compose = real_compose
            self.assertIs(input_play.compose, real_compose)
            self.assertIn('refused presentation', status())
            self.assertIn('presentation_refused',
                          [event['event']
                           for event in panel.journey_motion['events']])
            failed_motion = panel.journey_motion
            self.assertEqual(failed_motion['state'], 'STOPPED')
            self.assertEqual(failed_motion['index'], 1)
            failed_xy = [created[0].walker.x, created[0].walker.y]
            self.assertNotEqual(failed_xy, prep_start)
            stage('preparation_failure')
            click_ground(prep_ground, label)
            wait_status('Journey ground moving')
            wait_motion('REACHED')
            self.assertIn('Journey ground reached (PORT_ONLY)', status())
            stage('preparation_retry')
            # A nonblank existing selector selection must survive the pointer refusal.
            exit_combo = find_exit_combo(panel)
            values = [str(value) for value in exit_combo['values']]
            selected_index = next(i for i, value in enumerate(values)
                                  if 'tg_exit_L1_2.scr' in value)
            gate('before preselected exit')
            exit_combo.current(selected_index)
            gate('before preselected exit event')
            exit_combo.event_generate('<<ComboboxSelected>>')
            panel.update()
            self.assertIsNotNone(getattr(panel, 'journey_exit_choice', None))
            before_fault = receiver()
            real_player_init = scene_render.Player.__init__

            def fail_after_destination(player_self, *args, **kwargs):
                real_player_init(player_self, *args, **kwargs)
                if player_self.scene.name.casefold() == 'l1_2':
                    scene_render.Player.__init__ = real_player_init
                    raise OSError('injected destination preparation failure')

            scene_render.Player.__init__ = fail_after_destination
            try:
                act('Take selected exit')
            finally:
                scene_render.Player.__init__ = real_player_init
            self.assertIs(scene_render.Player.__init__, real_player_init)
            self.assertIn('injected destination preparation failure', status())
            after_fault = receiver()
            self.assertEqual(after_fault, before_fault)
            stage('after_exit_fault')
            self.assertIsNotNone(getattr(panel, 'journey_exit_choice', None))
            self.assertEqual(after_fault['exit_selector']['index'],
                             before_fault['exit_selector']['index'])
            self.assertEqual(after_fault['exit_selector']['value'],
                             before_fault['exit_selector']['value'])
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l1_2')
            stage('arrived_l1_2')
            shot('02-arrived-l1_2')
            label = panel.winfo_children()[0]
            ambiguous_motion_ground = ground_choice(distance=2)
            click_ground(ambiguous_motion_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            ambiguous_token = panel.journey_motion
            active_boxes = markers()
            overlap = None
            for left in active_boxes:
                for right in active_boxes:
                    if left is right:
                        continue
                    if (left['box'][0] <= right['box'][2]
                            and right['box'][0] <= left['box'][2]
                            and left['box'][1] <= right['box'][3]
                            and right['box'][1] <= left['box'][3]):
                        overlap = (left, right)
                        break
                if overlap is not None:
                    break
            self.assertIsNotNone(overlap)
            amb_x = ((max(overlap[0]['box'][0], overlap[1]['box'][0])
                      + min(overlap[0]['box'][2], overlap[1]['box'][2])) // 2)
            amb_y = ((max(overlap[0]['box'][1], overlap[1]['box'][1])
                      + min(overlap[0]['box'][3], overlap[1]['box'][3])) // 2)
            ox = max(0, (label.winfo_width() - label.image.width()) // 2)
            oy = max(0, (label.winfo_height() - label.image.height()) // 2)
            gate('before active ambiguous retarget')
            label.event_generate('<Button-1>', x=ox + amb_x, y=oy + amb_y)
            panel.update()
            self.assertIn('ambiguous actor markers', status())
            self.assertIs(panel.journey_motion, ambiguous_token)
            self.assertEqual(panel.journey_motion['state'], 'MOVING')
            stage('motion_ambiguous_refused')
            act('Stop')
            stopped_ambiguous = [created[0].walker.x, created[0].walker.y]
            time.sleep(1.4)
            panel.update()
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             stopped_ambiguous)
            handoff_ground = ground_choice(distance=2)
            click_ground(handoff_ground, label)
            wait_status('Journey ground moving')
            wait_motion('REACHED')
            self.assertIn('Journey ground reached (PORT_ONLY)', status())
            handoff_state = snapshot()
            self.assertEqual([handoff_state['walker']['x'],
                              handoff_state['walker']['y']],
                             handoff_ground['endpoint'])
            stage('ground_l1_2')
            shot('02b-arrived-l1_2-ground')
            # Save the last presented intermediate position during a live route.
            save_path = os.path.join(out_dir, 'c278-moving.journey')
            with open(save_path, 'wb') as stream:
                stream.write(b'C278-SENTINEL')
            set_journey_path(save_path)
            save_ground = ground_choice(distance=3)
            click_ground(save_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            save_token = panel.journey_motion
            save_index = save_token['index']
            save_after_id = save_token['after_id']
            save_xy = [created[0].walker.x, created[0].walker.y]
            before_save_receiver = receiver()
            with open(save_path, 'rb') as stream:
                before_save_doc = stream.read()
            self.assertEqual(before_save_doc, b'C278-SENTINEL')
            real_replace = placed_checkpoint.os.replace
            replace_calls = {'count': 0}

            def fail_save_replace(source, target):
                replace_calls['count'] += 1
                if replace_calls['count'] == 1:
                    placed_checkpoint.os.replace = real_replace
                    raise OSError('injected save publish failure')
                return real_replace(source, target)

            placed_checkpoint.os.replace = fail_save_replace
            try:
                act('Save journey')
            finally:
                placed_checkpoint.os.replace = real_replace
            self.assertIs(placed_checkpoint.os.replace, real_replace)
            self.assertIn('injected save publish failure', status())
            with open(save_path, 'rb') as stream:
                self.assertEqual(stream.read(), before_save_doc)
            self.assertIs(panel.journey_motion, save_token)
            self.assertEqual(save_token['state'], 'MOVING')
            self.assertEqual(save_token['after_id'], save_after_id)
            self.assertEqual([created[0].walker.x, created[0].walker.y], save_xy)
            self.assertEqual(receiver(), before_save_receiver)
            stage('save_fault')
            act('Save journey')
            self.assertIn('Journey saved', status())
            with open(save_path, 'rb') as stream:
                saved_bytes = stream.read()
            self.assertNotEqual(saved_bytes, before_save_doc)
            saved_profile = placed_checkpoint.document_profile(
                placed_checkpoint.read_payload(save_path))
            self.assertIs(panel.journey_motion, save_token)
            self.assertEqual(save_token['state'], 'MOVING')
            wait_motion('REACHED')
            self.assertEqual(save_token['state'], 'REACHED')
            self.assertEqual(save_token['index'], len(save_token['steps']))
            step_events = [event for event in save_token['events']
                           if event['event'] == 'step']
            self.assertEqual(len(step_events), len(save_token['steps']))
            self.assertEqual(
                len([event for event in save_token['events']
                     if event['event'] == 'reached']), 1)
            stage('save_route_completed')
            # A separate route is stopped at its first presented position, then
            # the saved intermediate document is loaded at the normal boundary.
            stop_ground = ground_choice(distance=2)
            click_ground(stop_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            act('Stop')
            act('Load journey')
            self.assertIn('Journey loaded', status())
            self.assertEqual([created[0].walker.x, created[0].walker.y], save_xy)
            self.assertEqual(created[0].committed.get('Kotar_povtor'), 1.0)
            self.assertIn([1019, 1], [[row['reference'], row['amount']]
                                      for row in created[0]._inventory_rows()])
            stage('save_load_resume')
            current_boxes = markers()
            ambiguous = None
            for i, left in enumerate(current_boxes):
                for right in current_boxes[i + 1:]:
                    if (left['box'][0] <= right['box'][2]
                            and right['box'][0] <= left['box'][2]
                            and left['box'][1] <= right['box'][3]
                            and right['box'][1] <= left['box'][3]):
                        ambiguous = (left, right)
                        break
                if ambiguous is not None:
                    break
            self.assertIsNotNone(ambiguous)
            ax = ((max(ambiguous[0]['box'][0], ambiguous[1]['box'][0])
                   + min(ambiguous[0]['box'][2], ambiguous[1]['box'][2])) // 2)
            ay = ((max(ambiguous[0]['box'][1], ambiguous[1]['box'][1])
                   + min(ambiguous[0]['box'][3], ambiguous[1]['box'][3])) // 2)
            label = panel.winfo_children()[0]
            ox = max(0, (label.winfo_width() - label.image.width()) // 2)
            oy = max(0, (label.winfo_height() - label.image.height()) // 2)
            before_ambiguous = receiver()
            gate('before ambiguous exit-scene click')
            label.event_generate('<Button-1>', x=ox + ax, y=oy + ay)
            panel.update()
            self.assertIn('ambiguous actor markers', status())
            self.assertEqual(receiver(), before_ambiguous)
            # Stale l1_3 exit box cannot invoke a retired edge.
            stale = exit_marker
            before_stale = receiver()
            label = panel.winfo_children()[0]
            image = label.image
            offset_x = max(0, (label.winfo_width() - image.width()) // 2)
            offset_y = max(0, (label.winfo_height() - image.height()) // 2)
            sx = (stale['box'][0] + stale['box'][2]) // 2
            sy = (stale['box'][1] + stale['box'][3]) // 2
            gate('before stale exit click')
            label.event_generate('<Button-1>', x=offset_x + sx,
                                 y=offset_y + sy)
            panel.update()
            # The departed scene's icon box is not a current marker and no
            # longer vetoes a reachable destination pixel; the ordinary ground
            # action starts and is stopped before it advances.
            self.assertIn('Journey ground moving', status())
            stale_motion = panel.journey_motion
            self.assertEqual(stale_motion['kind'], 'ground')
            self.assertIsNone(created[0].view)
            act('Stop')
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual(receiver(), before_stale)
            priest = next(marker for marker in markers()
                          if marker.get('person_id') == 'L0.P741_priest1')
            click_marker(priest)
            wait_status('Journey actor moving')
            wait_motion_index(1)
            stage('actor_approach_moving_1')
            shot('02c-actor-approach-1')
            wait_motion_index(1)
            stage('actor_approach_moving_2')
            shot('02d-actor-approach-2')
            # C283: an actor-moving save snapshots position/progress only.
            actor_save_path = os.path.join(out_dir, 'c283-actor-moving.journey')
            with open(actor_save_path, 'wb') as stream:
                stream.write(b'C283-ACTOR-SENTINEL')
            set_journey_path(actor_save_path)
            actor_save_token = panel.journey_motion
            actor_save_after_id = actor_save_token['after_id']
            actor_save_xy = [created[0].walker.x, created[0].walker.y]
            before_actor_save_receiver = receiver()
            with open(actor_save_path, 'rb') as stream:
                before_actor_doc = stream.read()
            real_actor_replace = placed_checkpoint.os.replace
            actor_replace_calls = {'count': 0}

            def fail_actor_save_replace(source, target):
                actor_replace_calls['count'] += 1
                if actor_replace_calls['count'] == 1:
                    placed_checkpoint.os.replace = real_actor_replace
                    raise OSError('injected actor save publish failure')
                return real_actor_replace(source, target)

            placed_checkpoint.os.replace = fail_actor_save_replace
            try:
                act('Save journey')
            finally:
                placed_checkpoint.os.replace = real_actor_replace
            self.assertIs(placed_checkpoint.os.replace, real_actor_replace)
            self.assertGreaterEqual(actor_replace_calls['count'], 1)
            with open(actor_save_path, 'rb') as stream:
                self.assertEqual(stream.read(), before_actor_doc)
            self.assertIs(panel.journey_motion, actor_save_token)
            self.assertEqual(actor_save_token['state'], 'MOVING')
            self.assertIsNotNone(actor_save_token['after_id'])
            presented_actor_positions = [actor_save_xy]
            presented_actor_positions.extend(
                event['xy'] for event in actor_save_token['events']
                if event['event'] == 'step')
            self.assertIn([created[0].walker.x, created[0].walker.y],
                          presented_actor_positions)
            actor_fault_receiver = receiver()
            for key in ('identity', 'checkpoint_identity', 'current_owner',
                        'committed_overrides', 'calculated_diary',
                        'calculated_diary_rows', 'quest_requests', 'party',
                        'party_result', 'script_owners', 'scene_id',
                        'player_id', 'view_id', 'actor_selector',
                        'exit_selector'):
                self.assertEqual(actor_fault_receiver.get(key),
                                 before_actor_save_receiver.get(key), key)
            self.assertIsNone(created[0].view)
            stage('actor_save_fault')
            act('Save journey')
            save_deadline = time.monotonic() + 30.0
            while time.monotonic() < save_deadline:
                panel.update()
                with open(actor_save_path, 'rb') as stream:
                    if stream.read() != before_actor_doc:
                        break
                time.sleep(0.02)
            actor_saved_bytes = placed_checkpoint.read_payload(actor_save_path)
            actor_saved_document = json.loads(actor_saved_bytes.decode('utf-8'))
            actor_saved_xy = [actor_saved_document['walker']['x'],
                              actor_saved_document['walker']['y']]
            presented_actor_doc_positions = [actor_save_xy]
            presented_actor_doc_positions.extend(
                event['xy'] for event in actor_save_token['events']
                if event['event'] == 'step')
            self.assertIn(actor_saved_xy, presented_actor_doc_positions)
            self.assertEqual(actor_saved_document['profile'],
                             'calculated-placed-journey-walk-closed-progress-v1')
            self.assertIs(panel.journey_motion, actor_save_token)
            self.assertEqual(actor_save_token['state'], 'MOVING')
            stage('actor_save_moving')
            wait_page(5224)
            self.assertEqual(actor_save_token['state'], 'REACHED')
            pick(created[0].view['selectable_keys'][0])
            dismiss_deadline = time.monotonic() + 5.0
            while created[0].view is not None and time.monotonic() < dismiss_deadline:
                act('Dismiss')
                panel.update()
                time.sleep(0.02)
            self.assertIsNone(created[0].view)
            self.assertEqual(tuple(created[0].target), (289, 59))
            # C284: closed post-dialogue Save at the speaker target.
            post_save_path = os.path.join(out_dir, 'c284-post-dialogue.journey')
            with open(post_save_path, 'wb') as stream:
                stream.write(b'C284-POST-SENTINEL')
            set_journey_path(post_save_path)
            post_save_xy = [created[0].walker.x, created[0].walker.y]
            post_committed = dict(created[0].committed)
            post_requests = list(created[0].quest_requests)
            before_post_receiver = receiver()
            with open(post_save_path, 'rb') as stream:
                before_post_doc = stream.read()
            real_post_replace = placed_checkpoint.os.replace
            post_replace_calls = {'count': 0}

            def fail_post_save_replace(source, target):
                post_replace_calls['count'] += 1
                if post_replace_calls['count'] == 1:
                    placed_checkpoint.os.replace = real_post_replace
                    raise OSError('injected post-dialogue save publish failure')
                return real_post_replace(source, target)

            placed_checkpoint.os.replace = fail_post_save_replace
            try:
                act('Save journey')
            finally:
                placed_checkpoint.os.replace = real_post_replace
            self.assertIs(placed_checkpoint.os.replace, real_post_replace)
            self.assertIn('injected post-dialogue save publish failure', status())
            with open(post_save_path, 'rb') as stream:
                self.assertEqual(stream.read(), before_post_doc)
            self.assertEqual(receiver(), before_post_receiver)
            stage('post_dialogue_save_fault')
            act('Save journey')
            wait_status('Journey saved')
            post_document = json.loads(
                placed_checkpoint.read_payload(post_save_path).decode('utf-8'))
            self.assertEqual(post_document['identity']['target'], [309, 51])
            self.assertEqual(len(post_document['identity']['entry_point']['name']),
                             len('L1_2_e_L1_3'))
            self.assertEqual([post_document['walker']['x'],
                              post_document['walker']['y']], post_save_xy)
            self.assertEqual(created[0].target, (289, 59))
            stage('post_dialogue_save')
            # Unsupported profile and entry are refused without mutation.
            bad_profile_path = os.path.join(out_dir, 'c284-bad-profile.json')
            bad_profile = dict(post_document)
            bad_profile['profile'] = 'calculated-unsupported-post-dialogue-v1'
            with open(bad_profile_path, 'w', encoding='utf-8') as stream:
                json.dump(bad_profile, stream, sort_keys=True, ensure_ascii=False)
            before_bad_profile = receiver()
            set_journey_path(bad_profile_path)
            act('Load journey')
            self.assertIn('Journey load refused', status())
            self.assertEqual(receiver(), before_bad_profile)
            bad_entry_path = os.path.join(out_dir, 'c284-bad-entry.json')
            bad_entry = json.loads(json.dumps(post_document))
            bad_entry['identity']['entry_point']['name'] = 'L1_2_e_UNSUPPORTED'
            with open(bad_entry_path, 'w', encoding='utf-8') as stream:
                json.dump(bad_entry, stream, sort_keys=True, ensure_ascii=False)
            before_bad_entry = receiver()
            set_journey_path(bad_entry_path)
            act('Load journey')
            self.assertIn('Journey load refused', status())
            self.assertEqual(receiver(), before_bad_entry)
            set_journey_path(post_save_path)
            stage('post_dialogue_unsupported_refused')
            # Change position, then Load the exact closed post-dialogue document.
            depart_ground = ground_choice(distance=10)
            click_ground(depart_ground, label)
            wait_status('Journey ground moving')
            wait_motion('REACHED')
            changed_xy = [created[0].walker.x, created[0].walker.y]
            self.assertEqual(changed_xy, depart_ground['endpoint'])
            self.assertNotEqual(changed_xy, post_save_xy)
            stage('post_dialogue_changed_position')
            act('Load journey')
            self.assertIn('Journey loaded', status())
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             post_save_xy)
            self.assertEqual(dict(created[0].committed), post_committed)
            self.assertEqual(list(created[0].quest_requests), post_requests)
            self.assertIsNone(created[0].view)
            self.assertNotEqual((getattr(panel, 'journey_motion', None)
                                 or {}).get('state'), 'MOVING')
            stage('post_dialogue_load')
            click_marker(priest)
            wait_page(5224)
            pick(created[0].view['selectable_keys'][0])
            dismiss_deadline = time.monotonic() + 5.0
            while created[0].view is not None and time.monotonic() < dismiss_deadline:
                act('Dismiss')
                panel.update()
                time.sleep(0.02)
            self.assertIsNone(created[0].view)
            stage('post_dialogue_reply')
            # Leave interaction reach before starting the stopped approach.
            depart_ground = ground_choice(distance=10)
            click_ground(depart_ground, label)
            wait_status('Journey ground moving')
            wait_motion('REACHED')
            # Stop a separate approach, Load the actor document, and consume
            # an offered reply from the restored position.
            click_marker(priest)
            wait_status('Journey actor moving')
            wait_motion_index(1)
            act('Stop')
            set_journey_path(actor_save_path)
            act('Load journey')
            self.assertIn('Journey loaded', status())
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             actor_saved_xy)
            self.assertIsNone(created[0].view)
            self.assertNotEqual((getattr(panel, 'journey_motion', None)
                                 or {}).get('state'), 'MOVING')
            stage('actor_save_load')
            click_marker(priest)
            wait_page(5224)
            pick(created[0].view['selectable_keys'][0])
            if created[0].view is not None:
                act('Dismiss')
            self.assertIsNone(created[0].view)
            stage('actor_save_offered_reply')
            # Move out of reach before restarting the actor route below.
            far_ground = ground_choice(distance=10)
            click_ground(far_ground, label)
            wait_status('Journey ground moving')
            wait_motion('REACHED')
            # Restart the route for the actor retarget fault below. Start the
            # fault early enough that the short priest route is still moving.
            click_marker(priest)
            wait_status('Journey actor moving')
            wait_motion_index(1)
            active_actor_token = panel.journey_motion
            real_retarget_compose = input_play.compose
            retarget_calls = {'count': 0}
            retarget_grounds = []
            for distance in (1, 2, 3, 4):
                retarget_grounds.extend(ground_candidates(distance))
            self.assertTrue(retarget_grounds)

            def fail_actor_retarget_prepare(*args, **kwargs):
                retarget_calls['count'] += 1
                if retarget_calls['count'] == 1:
                    input_play.compose = real_retarget_compose
                    raise OSError('injected actor retarget preparation failure')
                return real_retarget_compose(*args, **kwargs)

            input_play.compose = fail_actor_retarget_prepare
            try:
                for retarget_ground in retarget_grounds:
                    click_ground(retarget_ground, label)
                    if retarget_calls['count']:
                        break
            finally:
                input_play.compose = real_retarget_compose
            self.assertIs(input_play.compose, real_retarget_compose)
            self.assertGreaterEqual(retarget_calls['count'], 1)
            self.assertIs(panel.journey_motion, active_actor_token)
            self.assertEqual(active_actor_token['state'], 'MOVING')
            self.assertIsNotNone(active_actor_token['after_id'])
            self.assertIsNone(created[0].view)
            stage('actor_retarget_preparation_refused')
            act('Stop')
            actor_stopped = panel.journey_motion
            self.assertEqual(actor_stopped['state'], 'STOPPED')
            self.assertIsNone(created[0].view)
            actor_stop_xy = [created[0].walker.x, created[0].walker.y]
            time.sleep(1.4)
            panel.update()
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             actor_stop_xy)
            self.assertIsNone(created[0].view)
            stage('actor_approach_stopped')
            # Ground retarget cancels the actor token and cannot open it.
            click_marker(priest)
            wait_status('Journey actor moving')
            wait_motion_index(1)
            old_actor = panel.journey_motion
            ground_retarget = ground_choice()
            click_ground(ground_retarget, label)
            wait_status('Journey ground moving')
            self.assertIsNot(panel.journey_motion, old_actor)
            self.assertEqual(old_actor['state'], 'STOPPED')
            self.assertEqual(old_actor['reason'], 'retargeted')
            wait_motion('REACHED')
            self.assertIsNone(created[0].view)
            stage('actor_retarget_ground')
            # C291: a multi-step ground route is replaced by actor Go before
            # its pending callback is due; the old schedule must be retired.
            c291_after_records = {}
            c291_cancels = []
            c291_real_after = panel.after
            c291_real_after_cancel = panel.after_cancel

            def c291_traced_after(ms, func=None, *args):
                record = {'scheduled': time.monotonic(), 'ms': ms}
                if func is not None:
                    def wrapped(*callback_args):
                        record['ran'] = time.monotonic()
                        motion = panel.journey_motion
                        record['index_before'] = motion.get('index') if motion else None
                        result = func(*callback_args)
                        record['done'] = time.monotonic()
                        motion = panel.journey_motion
                        record['index_after'] = motion.get('index') if motion else None
                        return result
                    ident = c291_real_after(ms, wrapped, *args)
                else:
                    ident = c291_real_after(ms, *args)
                record['id'] = ident
                record['due'] = record['scheduled'] + ms / 1000.0
                c291_after_records[ident] = record
                return ident

            def c291_traced_cancel(ident):
                c291_cancels.append({'id': ident, 'at': time.monotonic()})
                return c291_real_after_cancel(ident)

            panel.after = c291_traced_after
            panel.after_cancel = c291_traced_cancel
            c291_ground = ground_choice(distance=3)
            click_ground(c291_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            c291_old_ground = panel.journey_motion
            c291_old_after = c291_old_ground['after_id']
            c291_index1_at = time.monotonic()
            c291_old_schedule = c291_after_records.get(c291_old_after)
            c291_old_deadline = (c291_old_schedule['due']
                                 if c291_old_schedule else None)
            c291_go_start = time.monotonic()
            choose_actor()
            gate('before C291 exact Go invocation')
            c291_go_button = find_button(panel, 'Go to selected actor')
            self.assertIsNotNone(c291_go_button)
            c291_go_act_start = time.monotonic()
            c291_go_button.invoke()
            c291_go_invoked = time.monotonic()
            panel.update()
            c291_go_done = time.monotonic()
            wait_status('Journey actor moving')
            c291_actor = panel.journey_motion
            c291_new_start = time.monotonic()
            c291_new_schedule = c291_after_records.get(c291_actor['after_id'])
            self.assertIsNot(c291_actor, c291_old_ground)
            self.assertEqual(c291_old_ground['state'], 'STOPPED')
            self.assertEqual(c291_old_ground['reason'], 'retargeted')
            self.assertIsNone(c291_old_ground['after_id'])
            c291_retired_events = len(c291_old_ground['events'])
            self.assertIsNotNone(c291_old_schedule)
            self.assertIsNotNone(c291_new_schedule)
            self.assertEqual(c291_old_schedule['ms'], 1200)
            self.assertEqual(c291_new_schedule['ms'], 1200)
            c291_timeline = []
            c291_last_index = c291_actor['index']
            c291_old_index_at_deadline = None
            c291_first_step_at = None
            c291_sample_until = max(c291_old_deadline + 0.2,
                                    c291_new_schedule['due'] + 0.5,
                                    c291_new_start + 4.0)
            while time.monotonic() < c291_sample_until:
                panel.update()
                now = time.monotonic()
                if c291_actor['index'] != c291_last_index:
                    c291_last_index = c291_actor['index']
                    c291_timeline.append({
                        't': round(now - c291_new_start, 3),
                        'index': c291_last_index})
                    if c291_first_step_at is None:
                        c291_first_step_at = now
                if (c291_old_index_at_deadline is None
                        and now >= c291_old_deadline):
                    c291_old_index_at_deadline = c291_actor['index']
                time.sleep(0.02)
            self.assertEqual(len(c291_old_ground['events']),
                             c291_retired_events)
            self.assertIs(panel.journey_motion, c291_actor)
            self.assertIn(c291_actor['state'], ('MOVING', 'REACHED'))
            c291_step_record = next(
                (record for record in c291_after_records.values()
                 if record.get('due', 0) >= c291_new_start - 0.01
                 and (record.get('index_after') or 0) > 0), None)
            self.assertIsNotNone(c291_step_record)
            c291_first_step_at = c291_step_record['done']
            self.assertGreaterEqual(
                round(c291_first_step_at - c291_new_schedule['due'], 3), -0.05)
            self.assertIn(c291_old_after,
                          [entry['id'] for entry in c291_cancels])
            self.assertNotIn('ran', c291_old_schedule)
            entered_before_deadline = (c291_go_act_start
                                       < c291_old_deadline)
            returned_before_deadline = (c291_go_invoked
                                        < c291_old_deadline)
            completed_before_deadline = c291_go_done < c291_old_deadline
            if entered_before_deadline:
                self.assertEqual(c291_old_index_at_deadline, 0)
            c291_timing = {
                'old_after_id': c291_old_after,
                'go_entered_before_deadline': entered_before_deadline,
                'go_returned_before_deadline': returned_before_deadline,
                'go_completed_before_deadline': completed_before_deadline,
                'go_start_after_index1_s': round(
                    c291_go_start - c291_index1_at, 3),
                'go_act_start_after_index1_s': round(
                    c291_go_act_start - c291_index1_at, 3),
                'go_invoked_after_index1_s': round(
                    c291_go_invoked - c291_index1_at, 3),
                'go_done_after_index1_s': round(
                    c291_go_done - c291_index1_at, 3),
                'deadline_after_index1_s': 1.2,
                'new_start_after_index1_s': round(
                    c291_new_start - c291_index1_at, 3),
                'old_index_at_deadline': c291_old_index_at_deadline,
                'first_step_after_new_start_s': round(
                    c291_first_step_at - c291_new_start, 3),
                'first_step_index_after': c291_step_record['index_after'],
                'first_step_callback_ran_after_new_start_s': round(
                    c291_step_record['ran'] - c291_new_start, 3),
                'timeline': c291_timeline,
                'old_schedule_ms': c291_old_schedule['ms'],
                'old_schedule_due_offset_s': round(
                    c291_old_schedule['due'] - c291_index1_at, 3),
                'old_schedule_ran': c291_old_schedule.get('ran'),
                'old_cancel_after_index1_s': round(
                    next(entry['at'] for entry in c291_cancels
                         if entry['id'] == c291_old_after) - c291_index1_at,
                    3),
                'new_schedule_ms': c291_new_schedule['ms'],
                'new_schedule_due_after_new_start_s': round(
                    c291_new_schedule['due'] - c291_new_start, 3),
                'new_callback_ran_after_new_start_s': round(
                    c291_new_schedule['ran'] - c291_new_start, 3),
                'old_events_after_retirement': c291_retired_events}
            panel.after = c291_real_after
            panel.after_cancel = c291_real_after_cancel
            with open(os.path.join(out_dir, 'c291-timing.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(c291_timing, stream, sort_keys=True, indent=1)
            stage('ground_actor_replacement_due')
            deadline = time.monotonic() + 90.0
            while time.monotonic() < deadline and created[0].view is None:
                panel.update()
                time.sleep(0.02)
            self.assertIsNotNone(created[0].view)
            self.assertEqual(c291_old_ground['state'], 'STOPPED')
            act('Dismiss')
            self.assertIsNone(created[0].view)
            # Actor A is moving; selected-actor Go replaces it with actor B.
            click_marker(priest)
            wait_status('Journey actor moving')
            wait_motion_index(1)
            old_actor_replacement = panel.journey_motion
            self.assertEqual(old_actor_replacement['person_id'],
                             'L0.P741_priest1')
            choose_actor()
            before_replacement = receiver()
            real_replacement_compose = input_play.compose
            replacement_calls = {'count': 0}

            def fail_replacement_prepare(*args, **kwargs):
                replacement_calls['count'] += 1
                if replacement_calls['count'] == 1:
                    input_play.compose = real_replacement_compose
                    raise OSError('injected actor replacement preparation failure')
                return real_replacement_compose(*args, **kwargs)

            input_play.compose = fail_replacement_prepare
            try:
                act('Go to selected actor')
            finally:
                input_play.compose = real_replacement_compose
            self.assertIs(input_play.compose, real_replacement_compose)
            self.assertGreaterEqual(replacement_calls['count'], 1)
            self.assertIs(panel.journey_motion, old_actor_replacement)
            self.assertEqual(old_actor_replacement['state'], 'MOVING')
            self.assertIsNotNone(old_actor_replacement['after_id'])
            self.assertIsNone(created[0].view)
            after_replacement = receiver()
            for key in ('identity', 'checkpoint_identity', 'current_owner',
                        'committed_overrides', 'calculated_diary',
                        'calculated_diary_rows', 'quest_requests', 'party',
                        'party_result', 'script_owners', 'scene_id',
                        'player_id', 'view_id', 'actor_selector',
                        'exit_selector'):
                self.assertEqual(after_replacement.get(key),
                                 before_replacement.get(key), key)
            stage('actor_replacement_fault')
            act('Go to selected actor')
            c282_new_actor = panel.journey_motion
            self.assertIsNot(c282_new_actor, old_actor_replacement)
            self.assertEqual(c282_new_actor['kind'], 'actor')
            self.assertEqual(old_actor_replacement['state'], 'STOPPED')
            self.assertIsNone(old_actor_replacement['after_id'])
            c282_old_events = len(old_actor_replacement['events'])
            old_deadline = time.monotonic() + 1.4
            while time.monotonic() < old_deadline:
                panel.update()
                time.sleep(0.02)
            self.assertEqual(len(old_actor_replacement['events']),
                             c282_old_events)
            self.assertIs(panel.journey_motion, c282_new_actor)
            self.assertIn(c282_new_actor['state'], ('MOVING', 'REACHED'))
            stage('actor_replacement_due_interval')
            seen_pages = []
            deadline = time.monotonic() + 90.0
            while time.monotonic() < deadline and created[0].view is None:
                panel.update()
                if created[0].view is not None:
                    seen_pages.append(created[0].view['phrase_key'])
                time.sleep(0.02)
            self.assertIsNotNone(created[0].view)
            self.assertEqual(old_actor_replacement['state'], 'STOPPED')
            replacement_page = created[0].view['phrase_key']
            seen_pages.append(replacement_page)
            self.assertNotIn(5224, seen_pages)
            self.assertEqual(seen_pages[-1], replacement_page)
            stage('actor_replacement_opened')
            act('Dismiss')
            self.assertIsNone(created[0].view)
            # Approach the selected priest again through its marker.
            click_marker(priest)
            wait_page(5224)
            self.assertIn('page=5224', status())
            select_exit('tg_exit_L1_1.scr')
            act('Approach selected exit')
            self.assertIn('dismiss the open page first', status())
            self.assertNotEqual((getattr(panel, 'journey_motion', None)
                                 or {}).get('state'), 'MOVING')
            self.assertEqual(created[0].level, 'l1_2')
            stage('exit_approach_open_page_refused')
            with open(save_path, 'rb') as stream:
                open_save_bytes = stream.read()
            act('Save journey')
            self.assertIn('cannot save while a page is open', status())
            with open(save_path, 'rb') as stream:
                self.assertEqual(stream.read(), open_save_bytes)
            pick(created[0].view['selectable_keys'][0])
            select_exit('tg_exit_L1_2_10.scr')
            act('Approach selected exit')
            self.assertIn('unsupported', status())
            self.assertNotEqual((getattr(panel, 'journey_motion', None)
                                 or {}).get('state'), 'MOVING')
            stage('exit_approach_unsupported')
            select_exit('tg_exit_L1_1.scr')
            act('Approach selected exit')
            wait_status('Journey exit moving')
            wait_motion_index(1)
            exit_token = panel.journey_motion
            self.assertEqual(exit_token['kind'], 'exit')
            stage('exit_approach_moving')
            shot('02e-exit-approach')
            # C285: Save during the moving exit approach, then let the same
            # route continue through exactly one handoff.
            exit_save_path = os.path.join(out_dir, 'c285-moving-exit.journey')
            with open(exit_save_path, 'wb') as stream:
                stream.write(b'C285-EXIT-SENTINEL')
            set_journey_path(exit_save_path)
            exit_save_token = panel.journey_motion
            exit_save_after_id = exit_save_token['after_id']
            exit_save_xy = [created[0].walker.x, created[0].walker.y]
            before_exit_save = receiver()
            with open(exit_save_path, 'rb') as stream:
                before_exit_doc = stream.read()
            real_exit_replace = placed_checkpoint.os.replace
            exit_replace_calls = {'count': 0}

            def fail_exit_save_replace(source, target):
                exit_replace_calls['count'] += 1
                if exit_replace_calls['count'] == 1:
                    placed_checkpoint.os.replace = real_exit_replace
                    raise OSError('injected exit save publish failure')
                return real_exit_replace(source, target)

            placed_checkpoint.os.replace = fail_exit_save_replace
            try:
                act('Save journey')
            finally:
                placed_checkpoint.os.replace = real_exit_replace
            self.assertIs(placed_checkpoint.os.replace, real_exit_replace)
            self.assertGreaterEqual(exit_replace_calls['count'], 1)
            with open(exit_save_path, 'rb') as stream:
                self.assertEqual(stream.read(), before_exit_doc)
            self.assertIs(panel.journey_motion, exit_save_token)
            self.assertEqual(exit_save_token['state'], 'MOVING')
            self.assertEqual(exit_save_token['after_id'], exit_save_after_id)
            after_exit_fault = receiver()
            for key in ('identity', 'checkpoint_identity', 'current_owner',
                        'committed_overrides', 'calculated_diary',
                        'calculated_diary_rows', 'quest_requests', 'party',
                        'party_result', 'script_owners', 'scene_id',
                        'player_id', 'view_id', 'actor_selector',
                        'exit_selector'):
                self.assertEqual(after_exit_fault.get(key),
                                 before_exit_save.get(key), key)
            stage('exit_save_fault')
            act('Save journey')
            save_deadline = time.monotonic() + 30.0
            while time.monotonic() < save_deadline:
                panel.update()
                with open(exit_save_path, 'rb') as stream:
                    if stream.read() != before_exit_doc:
                        break
                time.sleep(0.02)
            exit_document = json.loads(
                placed_checkpoint.read_payload(exit_save_path).decode('utf-8'))
            exit_saved_xy = [exit_document['walker']['x'],
                             exit_document['walker']['y']]
            presented_positions = [exit_save_xy]
            presented_positions.extend(
                event['xy'] for event in exit_save_token['events']
                if event['event'] == 'step')
            self.assertIn(exit_saved_xy, presented_positions)
            self.assertEqual(panel.journey_motion, exit_save_token)
            self.assertEqual(exit_save_token['state'], 'MOVING')
            stage('exit_save_moving')
            deadline = time.monotonic() + 90.0
            while time.monotonic() < deadline and created[0].level != 'l1_1':
                panel.update()
                time.sleep(0.02)
            self.assertEqual(created[0].level, 'l1_1')
            self.assertEqual(
                len([event for event in exit_save_token['events']
                     if event['event'] == 'exit_handoff']), 1)
            stage('exit_save_handoff')
            guardian_after_exit = next(
                marker for marker in markers()
                if marker.get('person_id') == 'L1_1.P389_Crying_Guardian')
            click_marker(guardian_after_exit)
            wait_page(2237)
            act('Dismiss')
            self.assertIsNone(created[0].view)
            stage('exit_save_destination_offered')
            act('Restart')
            self.assertIn('x=3354 y=643', status())
            self.assertEqual(created[0].committed, {})
            set_journey_path(exit_save_path)
            act('Load journey')
            self.assertIn('Journey loaded', status())
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             exit_saved_xy)
            self.assertIsNone(created[0].view)
            self.assertNotEqual((getattr(panel, 'journey_motion', None)
                                 or {}).get('state'), 'MOVING')
            stage('exit_save_load')
            click_marker(priest)
            wait_page(5224)
            pick(created[0].view['selectable_keys'][0])
            if created[0].view is not None:
                act('Dismiss')
            self.assertIsNone(created[0].view)
            stage('exit_save_reply')
            # C286: a selected exit replaces a moving ground route without Stop.
            c286_ground = ground_choice(distance=3)
            click_ground(c286_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            c286_old_ground = panel.journey_motion
            c286_old_after_id = c286_old_ground['after_id']
            select_exit('tg_exit_L1_1.scr')
            c286_before_receiver = receiver()
            real_c286_compose = input_play.compose
            c286_calls = {'count': 0}

            def fail_c286_publication(*args, **kwargs):
                c286_calls['count'] += 1
                if c286_calls['count'] == 1:
                    input_play.compose = real_c286_compose
                    raise OSError('injected moving-ground exit publication failure')
                return real_c286_compose(*args, **kwargs)

            input_play.compose = fail_c286_publication
            try:
                act('Approach selected exit')
            finally:
                input_play.compose = real_c286_compose
            self.assertIs(input_play.compose, real_c286_compose)
            self.assertGreaterEqual(c286_calls['count'], 1)
            self.assertIs(panel.journey_motion, c286_old_ground)
            self.assertEqual(c286_old_ground['state'], 'MOVING')
            self.assertIsNotNone(c286_old_ground['after_id'])
            # The old route may legitimately reschedule a due callback while
            # the failed publication call runs; its token stays the same.
            c286_fault_after_id = c286_old_ground['after_id']
            c286_fault_receiver = receiver()
            for key in ('identity', 'checkpoint_identity', 'current_owner',
                        'committed_overrides', 'calculated_diary',
                        'calculated_diary_rows', 'quest_requests', 'party',
                        'party_result', 'script_owners', 'scene_id',
                        'player_id', 'view_id', 'actor_selector',
                        'exit_selector'):
                self.assertEqual(c286_fault_receiver.get(key),
                                 c286_before_receiver.get(key), key)
            c286_old_events_at_fault = len(c286_old_ground['events'])
            stage('exit_retarget_fault')
            act('Approach selected exit')
            wait_status('Journey exit moving')
            c286_exit = panel.journey_motion
            self.assertIsNot(c286_exit, c286_old_ground)
            self.assertEqual(c286_old_ground['state'], 'STOPPED')
            self.assertEqual(c286_old_ground['reason'], 'retargeted')
            self.assertIsNone(c286_old_ground['after_id'])
            c286_old_events_retired = len(c286_old_ground['events'])
            self.assertEqual(c286_exit['kind'], 'exit')
            stage('exit_retarget_moving')
            deadline = time.monotonic() + 90.0
            while time.monotonic() < deadline and created[0].level != 'l1_1':
                panel.update()
                time.sleep(0.02)
            self.assertEqual(created[0].level, 'l1_1')
            self.assertEqual(
                len([event for event in c286_exit['events']
                     if event['event'] == 'exit_handoff']), 1)
            time.sleep(1.4)
            panel.update()
            self.assertEqual(c286_old_ground['state'], 'STOPPED')
            self.assertEqual(len(c286_old_ground['events']),
                             c286_old_events_retired)
            self.assertEqual(created[0].level, 'l1_1')
            c286_guardian = next(
                marker for marker in markers()
                if marker.get('person_id') == 'L1_1.P389_Crying_Guardian')
            click_marker(c286_guardian)
            wait_page(2237)
            act('Dismiss')
            self.assertIsNone(created[0].view)
            stage('exit_retarget_handoff')
            # Return to l1_2 for the retained C279 planning fault.
            act('Restart')
            set_journey_path(exit_save_path)
            act('Load journey')
            self.assertIn('Journey loaded', status())
            self.assertEqual(created[0].level, 'l1_2')
            set_journey_path(save_path)
            # C287: redirect a moving exit approach to ground without Stop.
            select_exit('tg_exit_L1_1.scr')
            act('Approach selected exit')
            wait_status('Journey exit moving')
            wait_motion_index(1)
            c287_old_exit = panel.journey_motion
            c287_old_after_id = c287_old_exit['after_id']
            c287_before_receiver = receiver()
            # The same exit action while its own route is moving refuses and
            # does not cancel the active exit.
            act('Approach selected exit')
            self.assertIn('stop the active route first', status())
            self.assertIs(panel.journey_motion, c287_old_exit)
            self.assertEqual(c287_old_exit['state'], 'MOVING')
            self.assertEqual(c287_old_exit['after_id'], c287_old_after_id)
            stage('exit_redirect_refusal')
            c287_ground = ground_choice(distance=3)
            real_c287_compose = input_play.compose
            c287_calls = {'count': 0}

            def fail_c287_publication(*args, **kwargs):
                c287_calls['count'] += 1
                if c287_calls['count'] == 1:
                    input_play.compose = real_c287_compose
                    raise OSError('injected moving-exit ground publication failure')
                return real_c287_compose(*args, **kwargs)

            input_play.compose = fail_c287_publication
            try:
                gate('before C287 raw ground fault click')
                label = panel.winfo_children()[0]
                label.event_generate('<Button-1>',
                                     x=c287_ground['event_point'][0],
                                     y=c287_ground['event_point'][1])
            finally:
                input_play.compose = real_c287_compose
            self.assertIs(input_play.compose, real_c287_compose)
            self.assertGreaterEqual(c287_calls['count'], 1)
            self.assertIs(panel.journey_motion, c287_old_exit)
            self.assertEqual(c287_old_exit['state'], 'MOVING')
            self.assertEqual(c287_old_exit['after_id'], c287_old_after_id)
            self.assertIsNotNone(c287_old_exit['after_id'])
            c287_fault_receiver = receiver()
            for key in ('identity', 'checkpoint_identity', 'current_owner',
                        'committed_overrides', 'calculated_diary',
                        'calculated_diary_rows', 'quest_requests', 'party',
                        'party_result', 'script_owners', 'scene_id',
                        'player_id', 'view_id', 'actor_selector',
                        'exit_selector'):
                self.assertEqual(c287_fault_receiver.get(key),
                                 c287_before_receiver.get(key), key)
            stage('ground_retarget_fault')
            click_ground(c287_ground, label)
            wait_status('Journey ground moving')
            c287_ground_token = panel.journey_motion
            self.assertIsNot(c287_ground_token, c287_old_exit)
            self.assertEqual(c287_ground_token['kind'], 'ground')
            self.assertEqual(c287_old_exit['state'], 'STOPPED')
            self.assertEqual(c287_old_exit['reason'], 'retargeted')
            self.assertIsNone(c287_old_exit['after_id'])
            c287_events_retired = len(c287_old_exit['events'])
            stage('ground_retarget_moving')
            wait_motion('REACHED', timeout=120.0)
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             c287_ground['endpoint'])
            time.sleep(1.4)
            panel.update()
            self.assertEqual(len(c287_old_exit['events']), c287_events_retired)
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual(
                len([event for event in c287_old_exit['events']
                     if event['event'] == 'exit_handoff']), 0)
            stage('ground_retarget_reached')
            click_marker(priest)
            wait_page(5224)
            pick(created[0].view['selectable_keys'][0])
            if created[0].view is not None:
                act('Dismiss')
            self.assertIsNone(created[0].view)
            stage('ground_retarget_reply')
            def click_current_ground():
                session = created[0]
                label = panel.winfo_children()[0]
                image = label.image
                offset_x = max(0, (label.winfo_width() - image.width()) // 2)
                offset_y = max(0, (label.winfo_height() - image.height()) // 2)
                cx, cy = session.walker.x // 12, session.walker.y // 9
                ex = (cx * 12 + 11) // 5
                ey = (cy * 9 + 8) // 5
                boxes = [marker['box'] for marker in markers()]
                for ix in range((cx * 12 + 4) // 5, ex + 1):
                    for iy in range((cy * 9 + 4) // 5, ey + 1):
                        if ix * 5 // 12 != cx or iy * 5 // 9 != cy:
                            continue
                        if any(box[0] <= ix <= box[2]
                               and box[1] <= iy <= box[3] for box in boxes):
                            continue
                        gate('before current-cell ground click %d,%d' % (cx, cy))
                        label.event_generate(
                            '<Button-1>', x=offset_x + ix, y=offset_y + iy)
                        panel.update()
                        return {'cell': [cx, cy], 'image_point': [ix, iy]}
                self.fail('no unmarked pixel in current walker cell')

            # C288: a real current-cell ground click interrupts an active route.
            c288_ground = ground_choice(distance=3)
            click_ground(c288_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            c288_old_ground = panel.journey_motion
            c288_old_xy = [created[0].walker.x, created[0].walker.y]
            c288_click = click_current_ground()
            c288_interrupt = panel.journey_motion
            self.assertIsNot(c288_interrupt, c288_old_ground)
            self.assertEqual(c288_interrupt['kind'], 'ground')
            self.assertEqual(c288_interrupt['state'], 'REACHED')
            self.assertEqual(c288_interrupt['steps'], [])
            self.assertEqual(c288_old_ground['state'], 'STOPPED')
            self.assertEqual(c288_old_ground['reason'], 'retargeted')
            self.assertIsNone(c288_old_ground['after_id'])
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             c288_old_xy)
            c288_old_events = len(c288_old_ground['events'])
            c288_old_deadline_upper = time.monotonic() + 1.2
            stage('current_cell_interrupt')
            # Start a new route immediately, before the old timer's upper
            # deadline, and observe that deadline while it is active.
            c288_next = ground_choice(distance=3)
            click_ground(c288_next, label)
            wait_status('Journey ground moving')
            c288_new_token = panel.journey_motion
            self.assertEqual(c288_new_token['index'], 0)
            while time.monotonic() < c288_old_deadline_upper + 0.1:
                panel.update()
                time.sleep(0.02)
            self.assertEqual(c288_new_token['index'], 0)
            wait_motion('REACHED', timeout=120.0)
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual(len(c288_old_ground['events']), c288_old_events)
            c288_steps = [event for event in c288_new_token['events']
                          if event['event'] == 'step']
            self.assertEqual(len(c288_steps),
                             len(c288_new_token['steps']))
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             c288_next['endpoint'])
            stage('current_cell_new_route')
            click_marker(priest)
            wait_page(5224)
            pick(created[0].view['selectable_keys'][0])
            if created[0].view is not None:
                act('Dismiss')
            self.assertIsNone(created[0].view)
            stage('current_cell_reply')
            # Start a fresh exit approach for the retained planning fault.
            select_exit('tg_exit_L1_1.scr')
            act('Approach selected exit')
            wait_status('Journey exit moving')
            wait_motion_index(1)
            act('Stop')
            self.assertEqual(panel.journey_motion['state'], 'STOPPED')
            self.assertEqual(created[0].level, 'l1_2')
            stopped_exit_xy = [created[0].walker.x, created[0].walker.y]
            time.sleep(1.4)
            panel.update()
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             stopped_exit_xy)
            self.assertEqual(created[0].level, 'l1_2')
            stage('exit_approach_stopped')
            before_plan_fault = receiver()
            failed_token = panel.journey_motion
            real_exit_rows = created[0].exit_rows

            def fail_exit_rows(*args, **kwargs):
                result = real_exit_rows(*args, **kwargs)
                created[0].exit_rows = real_exit_rows
                raise OSError('injected exit approach planning failure')
                return result

            created[0].exit_rows = fail_exit_rows
            try:
                act('Approach selected exit')
            finally:
                created[0].exit_rows = real_exit_rows
            self.assertIs(created[0].exit_rows, real_exit_rows)
            self.assertIn('injected exit approach planning failure', status())
            self.assertEqual(created[0].level, 'l1_2')
            self.assertIs(panel.journey_motion, failed_token)
            self.assertEqual(panel.journey_motion['state'], 'STOPPED')
            self.assertEqual(receiver(), before_plan_fault)
            stage('exit_planning_fault')
            act('Approach selected exit')
            deadline = time.monotonic() + 60.0
            while time.monotonic() < deadline and created[0].level != 'l1_1':
                panel.update()
                time.sleep(0.02)
            self.assertEqual(created[0].level, 'l1_1')
            self.assertEqual(
                len([event for event in panel.journey_motion['events']
                     if event['event'] == 'exit_handoff']), 1)
            stage('arrived_l1_1')
            shot('03-arrived-l1_1')
            guardian = next(marker for marker in markers()
                            if marker.get('person_id') ==
                            'L1_1.P389_Crying_Guardian')
            click_marker(guardian)
            wait_page(2237)
            self.assertIn('page=2237', status())
            pick(2238)
            guardian_result = created[0].committed.get(
                'CryindgGuard_povtor')
            self.assertEqual(guardian_result, 3.0)
            stage('guardian')
            shot('04-guardian')
            act('Inventory')
            self.assertIn('reference=1019', status())
            act('Journal')
            self.assertIn('Дорога в Марвию', _journal_view_text(panel))
            label = panel.winfo_children()[0]
            restart_ground = ground_choice(distance=2)
            click_ground(restart_ground, label)
            wait_status('Journey ground moving')
            wait_motion_index(1)
            self.assertEqual(panel.journey_motion['state'], 'MOVING')
            stage('restart_motion')
            act('Restart')
            self.assertEqual(panel.journey_motion['state'], 'STOPPED')
            self.assertIn('x=3354 y=643', status())
            self.assertEqual(created[0].committed, {})
            stage('restart_cancelled')
            label = panel.winfo_children()[0]
            fresh_ground = ground_choice()
            click_ground(fresh_ground, label)
            wait_status('Journey ground moving')
            wait_motion('REACHED')
            self.assertIn('Journey ground reached (PORT_ONLY)', status())
            fresh_state = snapshot()
            self.assertEqual([fresh_state['walker']['x'],
                              fresh_state['walker']['y']],
                             fresh_ground['endpoint'])
            fresh = next(marker for marker in markers()
                         if marker.get('person_id') == 'L1_3.P1_Kotar')
            click_marker(fresh)
            wait_page(16546)
            self.assertIn('page=16546', status())
            fresh_offers = list(created[0].view['selectable_keys'])
            self.assertTrue(fresh_offers)
            pick(fresh_offers[0])
            stage('fresh')
            shot('05-fresh')
            act('Dismiss')
            self.assertIsNone(created[0].view)

            label = panel.winfo_children()[0]
            close_ground = ground_choice(distance=2)
            click_ground(close_ground, label)
            wait_status('Journey ground moving')
            close_motion = panel.journey_motion
            self.assertEqual(close_motion['state'], 'MOVING')
            stage('close_motion')
            panel.destroy()
            root.update()
            time.sleep(1.5)
            root.update()
            self.assertEqual(close_motion['state'], 'STOPPED')
            self.assertIsNone(close_motion['after_id'])
            root.destroy()

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before Toplevel creation')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before Toplevel focus_force')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop',
                                   autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture_session):
                            input_play.play(scene, scale=7, levels_pak=levels,
                                            scripts_pak=scripts,
                                            persons_pak=persons,
                                            sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop


    def test_zzzzzzzzzzzz_c293_reply_preparation(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from PIL import ImageTk
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C293 setup')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture_session(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            stream = io.StringIO()
            created[0].print_inspect(stream)
            return json.loads(stream.getvalue())

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        original_mainloop = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening calculated journey')
            open_button = find_button(root, 'Open calculated journey')
            self.assertIsNotNone(open_button, 'no calculated journey button')
            open_button.invoke()
            root.update_idletasks()
            root.update()
            tops = [widget for widget in root.winfo_children()
                    if widget.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]

            def gate(label):
                _probe_gate(self, label)
                panel.lift()
                panel.focus_force()
                panel.tk.call('focus', '-force', panel._w)
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, 'no journey button %r' % text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def choices():
                frames = [child for child in panel.winfo_children()
                          if child.winfo_class() == 'Frame']
                return [child for child in frames[-1].winfo_children()
                        if child.winfo_class() == 'Button']

            def entries():
                found = []
                def walk(widget):
                    for child in widget.winfo_children():
                        if child.winfo_class() == 'Entry':
                            found.append(child)
                        walk(child)
                walk(panel)
                return found

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before reply %s' % key)
                choices()[keys.index(key)].invoke()
                panel.update()

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    view = created[0].view
                    if view is not None and view['phrase_key'] == page:
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached; %r' % (page, status()))

            gate('before Kotar selection')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            self.assertEqual(created[0].view['phrase_key'], 16546)
            real_read_payload = placed_terminal.placed_checkpoint.read_payload
            with mock.patch.object(placed_terminal.placed_checkpoint,
                                   'read_payload', wraps=real_read_payload) as reads:
                with self.assertRaises(
                        placed_terminal.PlacedSessionRefused) as order:
                    created[0].walk_load_journey_position(
                        os.path.join(out_dir, 'missing-c296.journey'))
            self.assertIn('page is open', str(order.exception))
            self.assertEqual(reads.call_count, 0)
            pick(13649)
            self.assertEqual(created[0].view['phrase_key'], 12711)
            gate('before numeric advance')
            panel.event_generate('<KeyPress-1>')
            panel.update()
            self.assertEqual(created[0].view['phrase_key'], 15151)
            farewell_view = created[0].view
            farewell_photo = panel.winfo_children()[0].image
            farewell_pixels = ImageTk.getimage(
                farewell_photo).convert('RGBA').tobytes()
            farewell_choice_texts = [child.cget('text')
                                     for child in choices()]
            farewell_state = snapshot()
            real_compose = input_play.compose
            fault = {'count': 0}

            def fail_once(*args, **kwargs):
                if fault['count'] == 0:
                    fault['count'] += 1
                    input_play.compose = real_compose
                    raise OSError('injected C293 reply frame preparation failure')
                return real_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_once):
                gate('before C293 farewell reply')
                choices()[0].invoke()
                panel.update()
            self.assertEqual(fault['count'], 1)
            self.assertIs(input_play.compose, real_compose)
            self.assertIs(created[0].view, farewell_view)
            self.assertEqual(snapshot(), farewell_state)
            restored_photo = panel.winfo_children()[0].image
            self.assertEqual(ImageTk.getimage(
                restored_photo).convert('RGBA').tobytes(), farewell_pixels)
            self.assertEqual([child.cget('text') for child in choices()],
                             farewell_choice_texts)
            after_fault = status()
            self.assertIn('injected C293 reply frame preparation failure',
                          after_fault)
            self.assertIn('the same offer is retained', after_fault)
            offered_reply = farewell_view['selectable_keys'][0]
            gate('before C293 farewell retry')
            pick(offered_reply)
            self.assertIsNone(created[0].view)
            retry_status = status()
            self.assertNotIn('same offer is retained', retry_status)
            self.assertEqual(choices(), [])
            session = created[0]
            bracelets = [row for row in session._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(session.committed.get('Kotar_povtor'), 1.0)
            self.assertEqual(session.calculated_diary.roots[0].key, 482)
            closed_state = snapshot()
            gate('before C293 destination exit')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            self.assertEqual(session.level, 'l1_2')
            gate('before C294 priest selection')
            _choose_actor(panel, 'P741_priest1')
            if os.environ.get('C294_NORMAL') == '1':
                act('Go to selected actor')
                wait_page(5224)
                self.assertEqual(session.view['phrase_key'], 5224)
                normal_motion = dict(panel.journey_motion)
                normal_steps = [event for event in normal_motion['events']
                                if event['event'] == 'step']
                self.assertGreater(len(normal_steps), 0)
                self.assertEqual(normal_motion['state'], 'REACHED')
                normal_reply = session.view['selectable_keys'][0]
                pick(normal_reply)
                self.assertIsNone(session.view)
                bracelets = [row for row in session._inventory_rows()
                             if row['reference'] == 1019]
                self.assertEqual([(row['reference'], row['amount'])
                                  for row in bracelets], [(1019, 1)])
                self.assertEqual(session.committed.get('Kotar_povtor'), 1.0)
                self.assertEqual(session.calculated_diary.roots[0].key, 482)
                with open(os.path.join(out_dir, 'c294-normal.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'page': 5224, 'reply': normal_reply,
                               'step_count': len(normal_steps),
                               'motion': {key: normal_motion.get(key)
                                          for key in ('state', 'person_id',
                                                      'endpoint', 'index')},
                               'after_priest': snapshot()},
                              stream, ensure_ascii=False, sort_keys=True)
                panel.destroy()
                root.destroy()
                return
            c294_fault = {'count': 0, 'photo': None, 'view': None,
                          'motion': None}
            callback_errors = []
            old_report = root.report_callback_exception
            def report_callback(exc, value, traceback):
                callback_errors.append(str(value))
            root.report_callback_exception = report_callback
            real_c294_compose = input_play.compose

            def fail_first_page(*args, **kwargs):
                if session.view is not None and c294_fault['count'] == 0:
                    c294_fault['count'] += 1
                    c294_fault['photo'] = panel.winfo_children()[0].image
                    c294_fault['pixels'] = ImageTk.getimage(
                        c294_fault['photo']).convert('RGBA').tobytes()
                    c294_fault['view'] = session.view
                    c294_fault['motion'] = dict(panel.journey_motion)
                    input_play.compose = real_c294_compose
                    raise OSError('injected C294 first-page preparation failure')
                return real_c294_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_first_page):
                act('Go to selected actor')
                deadline = time.monotonic() + 90.0
                while c294_fault['count'] == 0 and time.monotonic() < deadline:
                    panel.update()
                    time.sleep(0.02)
            self.assertEqual(c294_fault['count'], 1)
            self.assertIs(input_play.compose, real_c294_compose)
            self.assertIsNone(session.view)
            self.assertIs(panel.winfo_children()[0].image,
                          c294_fault['photo'])
            self.assertEqual(ImageTk.getimage(
                panel.winfo_children()[0].image).convert('RGBA').tobytes(),
                c294_fault['pixels'])
            self.assertEqual(panel.journey_motion['state'], 'REACHED')
            self.assertIsNone(panel.journey_motion['after_id'])
            events = [event['event']
                      for event in panel.journey_motion['events']]
            self.assertNotIn('actor_opened', events)
            self.assertIn('arrival_refused', events)
            self.assertEqual(choices(), [])
            self.assertEqual(callback_errors, [])
            fault_status = status()
            self.assertIn('page preparation refused', fault_status)
            self.assertIn('same actor can be selected again', fault_status)
            self.assertFalse(session.delivery.active)
            self.assertEqual((session.walker.x, session.walker.y),
                             (3546, 487))
            self.assertEqual(session.level, 'l1_2')
            self.assertEqual(panel.journey_actor_choice['person_id'],
                             'L0.P741_priest1')
            bracelets = [row for row in session._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(session.committed.get('Kotar_povtor'), 1.0)
            self.assertEqual(session.calculated_diary.roots[0].key, 482)
            before_retry_xy = [session.walker.x, session.walker.y]
            act('Go to selected actor')
            wait_page(5224)
            self.assertEqual([session.walker.x, session.walker.y],
                             before_retry_xy)
            self.assertEqual(session.view['phrase_key'], 5224)
            self.assertEqual([event['event']
                              for event in panel.journey_motion['events']]
                             .count('actor_opened'), 1)
            pick(session.view['selectable_keys'][0])
            self.assertIsNone(session.view)
            after_priest = snapshot()
            bracelets = [row for row in session._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(session.calculated_diary.roots[0].key, 482)
            # C295: fail the first destination compose on the l1_2->l1_1
            # scheduled Approach, retain the source endpoint, then retry.
            gate('before C295 exit selection')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            if os.environ.get('C295_NORMAL') == '1':
                act('Approach selected exit')
                deadline = time.monotonic() + 90.0
                while time.monotonic() < deadline and session.level != 'l1_1':
                    panel.update()
                    time.sleep(0.02)
                self.assertEqual(session.level, 'l1_1')
                normal_events = [event['event']
                                 for event in panel.journey_motion['events']]
                self.assertEqual(normal_events.count('exit_handoff'), 1)
                gate('before C295 normal guardian selection')
                _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
                act('Go to selected actor')
                wait_page(2237)
                self.assertEqual(session.view['phrase_key'], 2237)
                pick(2238)
                self.assertEqual(
                    session.committed.get('CryindgGuard_povtor'), 3.0)
                bracelets = [row for row in session._inventory_rows()
                             if row['reference'] == 1019]
                self.assertEqual([(row['reference'], row['amount'])
                                  for row in bracelets], [(1019, 1)])
                with open(os.path.join(out_dir, 'c295-normal.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'events': normal_events,
                               'guardian_page': 2237,
                               'committed': session.committed,
                               'after_guardian': snapshot()},
                              stream, ensure_ascii=False, sort_keys=True)
                panel.destroy()
                root.destroy()
                return
            c295_fault = {'count': 0, 'photo': None, 'pixels': None,
                          'motion': None, 'level': None}
            real_c295_compose = input_play.compose

            def fail_destination(*args, **kwargs):
                if session.level == 'l1_1' and c295_fault['count'] == 0:
                    c295_fault['count'] += 1
                    c295_fault['photo'] = panel.winfo_children()[0].image
                    c295_fault['pixels'] = ImageTk.getimage(
                        c295_fault['photo']).convert('RGBA').tobytes()
                    c295_fault['motion'] = dict(panel.journey_motion)
                    c295_fault['level'] = session.level
                    input_play.compose = real_c295_compose
                    raise OSError('injected C295 destination preparation failure')
                return real_c295_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_destination):
                act('Approach selected exit')
                deadline = time.monotonic() + 90.0
                while c295_fault['count'] == 0 and time.monotonic() < deadline:
                    panel.update()
                    time.sleep(0.02)
            self.assertEqual(c295_fault['count'], 1)
            if os.environ.get('C295_DEFECT') == '1':
                self.assertEqual(session.level, 'l1_1')
                self.assertIsNone(session.view)
                self.assertIs(panel.winfo_children()[0].image,
                              c295_fault['photo'])
                self.assertTrue(callback_errors)
                defect_events = [event['event']
                                 for event in c295_fault['motion']['events']]
                self.assertIn('exit_handoff', defect_events)
                act('Approach selected exit')
                defect_retry = status()
                with open(os.path.join(out_dir, 'c295-defect.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'retry_status': defect_retry,
                               'callback_errors': callback_errors,
                               'events': defect_events,
                               'level': session.level,
                               'view': session.view},
                              stream, ensure_ascii=False, sort_keys=True)
                root.report_callback_exception = old_report
                panel.destroy()
                root.destroy()
                return
            self.assertIs(input_play.compose, real_c295_compose)
            self.assertEqual(session.level, 'l1_2')
            self.assertIs(panel.winfo_children()[0].image,
                          c295_fault['photo'])
            self.assertEqual(ImageTk.getimage(
                panel.winfo_children()[0].image).convert('RGBA').tobytes(),
                c295_fault['pixels'])
            self.assertEqual(panel.journey_motion['state'], 'REACHED')
            self.assertIsNone(panel.journey_motion['after_id'])
            c295_events = [event['event']
                           for event in panel.journey_motion['events']]
            self.assertNotIn('exit_handoff', c295_events)
            self.assertIn('exit_handoff_refused', c295_events)
            self.assertEqual(callback_errors, [])
            c295_status = status()
            self.assertIn('destination preparation refused', c295_status)
            self.assertIn('source endpoint is retained', c295_status)
            self.assertEqual((session.walker.x, session.walker.y),
                             tuple(c295_fault['motion']['endpoint']))
            self.assertTrue(any(event['event'] == 'step'
                                for event in c295_fault['motion']['events']))
            fault_snapshot = snapshot()
            before_retry = (session.level, session.walker.x, session.walker.y)
            act('Approach selected exit')
            deadline = time.monotonic() + 90.0
            while time.monotonic() < deadline and session.level != 'l1_1':
                panel.update()
                time.sleep(0.02)
            self.assertEqual(session.level, 'l1_1')
            self.assertEqual([event['event']
                              for event in panel.journey_motion['events']]
                             .count('exit_handoff'), 1)
            self.assertNotEqual(before_retry, (session.level,
                                              session.walker.x,
                                              session.walker.y))
            arrival_snapshot = snapshot()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(arrival_snapshot.get(key),
                                 fault_snapshot.get(key), key)
            gate('before C295 guardian selection')
            _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
            act('Go to selected actor')
            wait_page(2237)
            self.assertEqual(session.view['phrase_key'], 2237)
            self.assertIn(2238, session.view['selectable_keys'])
            pick(2238)
            self.assertEqual(session.committed.get('CryindgGuard_povtor'), 3.0)
            self.assertIsNone(session.view)
            bracelets = [row for row in session._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(session.committed.get('Kotar_povtor'), 1.0)
            # C296 diagnostic: authored reverse Take, actual Save, Restart, Load.
            gate('before C296 reverse exit')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Approach selected exit')
            deadline = time.monotonic() + 90.0
            while time.monotonic() < deadline and session.level != 'l1_2':
                panel.update()
                time.sleep(0.02)
            self.assertEqual(session.level, 'l1_2')
            c296_entry = dict(session.entry_point or {})
            c296_xy = [session.walker.x, session.walker.y]
            c296_saved = os.path.join(out_dir, 'c296-returned.journey')
            path_entry = entries()[0]
            path_entry.delete(0, 'end')
            path_entry.insert(0, c296_saved)
            panel.update()
            act('Save journey')
            c296_save_status = status()
            self.assertIn('Journey saved', c296_save_status)
            with open(c296_saved, 'rb') as stream:
                c296_bytes = stream.read()
            self.assertGreater(len(c296_bytes), 0)
            saved_sha = __import__('hashlib').sha256(c296_bytes).hexdigest()
            real_ledger = session.script_owners
            session.script_owners = {'L0.P741_priest1': {'QST_1_0_51': 1}}
            try:
                act('Save journey')
            finally:
                session.script_owners = real_ledger
            self.assertIn('Journey save refused:', status())
            with open(c296_saved, 'rb') as stream:
                self.assertEqual(stream.read(), c296_bytes)
            act('Save journey')
            immediate_save_status = status()
            self.assertIn('Journey saved', immediate_save_status)
            c296_saved_payload = json.loads(c296_bytes)
            self.assertEqual(c296_saved_payload['schema'], 19)
            self.assertEqual(c296_saved_payload['profile'],
                             'calculated-placed-returned-journey-walk-closed-progress-v1')
            self.assertEqual(c296_saved_payload['identity']['entry_point'],
                             c296_entry)
            self.assertEqual(c296_saved_payload['committed'],
                             {'CryindgGuard_povtor': 3.0,
                              'Kotar_povtor': 1.0,
                              'L1_Svetlograd_s1_MainQuest': 1.0})
            saved_progress = snapshot()
            act('Restart')
            c296_restart = status()
            self.assertEqual(session.level, 'l1_3')
            self.assertEqual((session.walker.x, session.walker.y),
                             (3354, 643))
            self.assertIsNone(session.view)
            restart_state = snapshot()
            restart_photo = panel.winfo_children()[0].image
            restart_pixels = ImageTk.getimage(
                restart_photo).convert('RGBA').tobytes()
            # Wrong packaged entry is refused without changing installed state.
            wrong = dict(c296_saved_payload)
            wrong['identity'] = dict(wrong['identity'])
            wrong['identity']['entry_point'] = dict(
                wrong['identity']['entry_point'])
            wrong['identity']['entry_point']['name'] = 'L1_2_e_L1_3'
            wrong_path = os.path.join(out_dir, 'c296-wrong.journey')
            with open(wrong_path, 'wb') as stream:
                stream.write(json.dumps(wrong, sort_keys=True,
                                        ensure_ascii=False).encode('utf-8'))
            with open(wrong_path, 'rb') as stream:
                wrong_preimage = stream.read()
            path_entry.delete(0, 'end')
            path_entry.insert(0, wrong_path)
            panel.update()
            act('Load journey')
            wrong_status = status()
            self.assertIn('Journey load refused:', wrong_status)
            self.assertEqual(session.level, 'l1_3')
            self.assertEqual(snapshot(), restart_state)
            self.assertEqual(ImageTk.getimage(
                panel.winfo_children()[0].image).convert('RGBA').tobytes(),
                restart_pixels)
            with open(wrong_path, 'rb') as stream:
                self.assertEqual(stream.read(), wrong_preimage)
            self.assertEqual(len(wrong_preimage), len(json.dumps(
                wrong, sort_keys=True, ensure_ascii=False).encode('utf-8')))
            # Valid document: fail the first post-install preparation, retain
            # the differing live Restart frame/progress, then retry it.
            path_entry.delete(0, 'end')
            path_entry.insert(0, c296_saved)
            panel.update()
            load_fault = {'count': 0}
            real_load_compose = input_play.compose

            def fail_load_prepare(*args, **kwargs):
                if load_fault['count'] == 0:
                    load_fault['count'] += 1
                    input_play.compose = real_load_compose
                    raise OSError('injected C296 load preparation failure')
                return real_load_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_load_prepare):
                act('Load journey')
            self.assertEqual(load_fault['count'], 1)
            with open(c296_saved, 'rb') as stream:
                self.assertEqual(stream.read(), c296_bytes)
            self.assertIs(input_play.compose, real_load_compose)
            load_fault_status = status()
            self.assertIn('injected C296 load preparation failure',
                          load_fault_status)
            self.assertEqual(session.level, 'l1_3')
            self.assertEqual(snapshot(), restart_state)
            self.assertEqual(ImageTk.getimage(
                panel.winfo_children()[0].image).convert('RGBA').tobytes(),
                restart_pixels)
            act('Load journey')
            c296_load_status = status()
            self.assertIn('Journey loaded from', c296_load_status)
            c296_loaded = snapshot()
            c296_loaded_entry = dict(session.entry_point or {})
            self.assertEqual(session.level, 'l1_2')
            self.assertEqual(c296_loaded_entry, c296_entry)
            self.assertEqual((session.walker.x, session.walker.y),
                             (3750, 2722))
            self.assertEqual(session.committed,
                             {'CryindgGuard_povtor': 3.0,
                              'Kotar_povtor': 1.0,
                              'L1_Svetlograd_s1_MainQuest': 1.0})
            self.assertEqual([(row.kind, row.item_reference, row.amount)
                              for row in session.hero_owner.current_owner.items],
                             [(18, 812, 1000), (25, 1019, 1)])
            self.assertEqual([root.key for root in
                              session.calculated_diary.roots], [482])
            self.assertEqual(len(session.quest_requests), 2)
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(c296_loaded.get(key),
                                 saved_progress.get(key), key)
            self.assertIsNone(session.view)
            self.assertEqual(session.script_owners, {})
            self.assertEqual(c296_saved_payload['script_owners'], {})
            self.assertNotEqual((getattr(panel, 'journey_motion', None)
                                 or {}).get('state'), 'MOVING')
            gate('before C296 loaded priest')
            _choose_actor(panel, 'L0.P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            self.assertEqual(session.view['phrase_key'], 5224)
            pick(session.view['selectable_keys'][0])
            self.assertIsNone(session.view)
            self.assertEqual([(row.kind, row.item_reference, row.amount)
                              for row in session.hero_owner.current_owner.items],
                             [(18, 812, 1000), (25, 1019, 1)])
            self.assertEqual(session.committed.get('CryindgGuard_povtor'), 3.0)
            self.assertEqual(session.committed.get('Kotar_povtor'), 1.0)
            self.assertEqual([root.key for root in
                              session.calculated_diary.roots], [482])
            after_priest_progress = snapshot()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_priest_progress.get(key),
                                 saved_progress.get(key), key)
            act('Restart')
            self.assertEqual(session.level, 'l1_3')
            self.assertEqual((session.walker.x, session.walker.y),
                             (3354, 643))
            schema16 = os.environ.get('C296_SCHEMA16_DOC')
            schema16_reads = 0
            if schema16:
                path_entry.delete(0, 'end')
                path_entry.insert(0, schema16)
                panel.update()
                real_read = placed_terminal.placed_checkpoint.read_payload
                with mock.patch.object(placed_terminal.placed_checkpoint,
                                       'read_payload', wraps=real_read) as reads:
                    act('Load journey')
                schema16_reads = reads.call_count
                self.assertEqual(schema16_reads, 2)
                self.assertEqual(session.level, 'l1_2')
                self.assertEqual(dict(session.entry_point or {})['name'],
                                 'L1_2_e_L1_3')
                stopped_loaded = snapshot()
                schema16_xy = (session.walker.x, session.walker.y)
                gate('before C297 exit approach')
                _choose_exit(panel, 'tg_exit_L1_1.scr')
                act('Approach selected exit')
                deadline = time.monotonic() + 60.0
                while (time.monotonic() < deadline
                       and (panel.journey_motion or {}).get('index', 0) == 0):
                    panel.update()
                    time.sleep(0.02)
                token = panel.journey_motion
                self.assertEqual(token['state'], 'MOVING')
                self.assertIsNotNone(token['after_id'])
                self.assertGreater(token['index'], 0)
                self.assertNotEqual((session.walker.x, session.walker.y),
                                    schema16_xy)
                load_before = {'index': token['index'],
                               'xy': [session.walker.x, session.walker.y],
                               'after_id': token['after_id'],
                               'snapshot': snapshot(),
                               'pixels': ImageTk.getimage(
                                   panel.winfo_children()[0].image
                               ).convert('RGBA').tobytes(),
                               'exit_choice': getattr(panel, 'journey_exit_choice', None)}
                with open(schema16, 'rb') as stream:
                    schema16_bytes = stream.read()
                real_compose = input_play.compose
                fault = {'count': 0}
                def fail_load_once(*args, **kwargs):
                    if fault['count'] == 0:
                        fault['count'] += 1
                        fault['inside_snapshot'] = snapshot()
                        fault['inside_pixels'] = ImageTk.getimage(
                            panel.winfo_children()[0].image
                        ).convert('RGBA').tobytes()
                        fault['inside_index'] = token['index']
                        fault['inside_after_id'] = token['after_id']
                        input_play.compose = real_compose
                        raise OSError('injected C297 exit-approach load failure')
                    return real_compose(*args, **kwargs)
                with mock.patch.object(input_play, 'compose',
                                       side_effect=fail_load_once):
                    act('Load journey')
                self.assertEqual(fault['count'], 1)
                self.assertIs(input_play.compose, real_compose)
                fault_status = status()
                self.assertIn('injected C297 exit-approach load failure',
                              fault_status)
                self.assertTrue(panel.tk.call(
                    'after', 'info', load_before['after_id']))
                self.assertIs(panel.journey_motion, token)
                self.assertEqual(token['state'], 'MOVING')
                self.assertEqual(token['index'], load_before['index'])
                self.assertEqual(token['after_id'], load_before['after_id'])
                self.assertEqual((session.walker.x, session.walker.y),
                                 tuple(load_before['xy']))
                self.assertEqual(snapshot(), load_before['snapshot'])
                self.assertEqual(
                    [fault['inside_snapshot']['walker']['x'],
                     fault['inside_snapshot']['walker']['y']],
                    [3846, 583])
                self.assertNotEqual(fault['inside_snapshot'],
                                    load_before['snapshot'])
                self.assertEqual(fault['inside_index'], load_before['index'])
                self.assertEqual(fault['inside_after_id'],
                                 load_before['after_id'])
                self.assertEqual(ImageTk.getimage(
                    panel.winfo_children()[0].image).convert('RGBA').tobytes(),
                    load_before['pixels'])
                self.assertEqual(fault['inside_pixels'], load_before['pixels'])
                self.assertEqual(getattr(panel, 'journey_exit_choice', None),
                                 load_before['exit_choice'])
                with open(schema16, 'rb') as stream:
                    self.assertEqual(stream.read(), schema16_bytes)
                # The untouched token legitimately advances one callback.
                deadline = time.monotonic() + 3.0
                while (time.monotonic() < deadline
                       and token['index'] == load_before['index']):
                    panel.update()
                    time.sleep(0.02)
                self.assertGreater(token['index'], load_before['index'])
                retry_after_id = token['after_id']
                self.assertIsNotNone(retry_after_id)
                # Retry the identical file while still MOVING, invoking the
                # actual control without pumping Tk before the timer check.
                gate('before C297 exit-approach load retry')
                live_after_id = token['after_id']
                self.assertIsNotNone(live_after_id)
                self.assertTrue(panel.tk.call('after', 'info', live_after_id))
                find_button(panel, 'Load journey').invoke()
                with self.assertRaises(tkinter.TclError):
                    panel.tk.call('after', 'info', live_after_id)
                timer_cancelled_immediately = True
                loaded_immediate = snapshot()
                panel.update()
                c297_load_status = status()
                self.assertIn('Journey loaded from', c297_load_status)
                self.assertEqual(session.level, 'l1_2')
                self.assertEqual(dict(session.entry_point or {})['name'],
                                 'L1_2_e_L1_3')
                self.assertEqual(token['state'], 'STOPPED')
                self.assertIsNone(token['after_id'])
                self.assertEqual(token.get('reason'), 'loaded')
                self.assertEqual(snapshot(), loaded_immediate)
                for key in ('current_owner', 'committed_overrides',
                            'quest_requests', 'calculated_diary',
                            'calculated_diary_rows'):
                    self.assertEqual(loaded_immediate.get(key),
                                     stopped_loaded.get(key), key)
                self.assertEqual(
                    [row['key'] for row in
                     loaded_immediate['calculated_diary_rows']], [482])
                self.assertEqual(
                    list(loaded_immediate['calculated_diary']['roots'][0]
                         ['children']), [483])
                with self.assertRaises(tkinter.TclError):
                    panel.tk.call('after', 'info', retry_after_id)
                self.assertEqual([event['event'] for event in token['events']]
                                 .count('stop'), 1)
                stopped_index = token['index']
                deadline = time.monotonic() + 1.5
                while time.monotonic() < deadline:
                    panel.update()
                    time.sleep(0.02)
                self.assertEqual(token['index'], stopped_index)
                with self.assertRaises(tkinter.TclError):
                    panel.tk.call('after', 'info', retry_after_id)
                self.assertEqual(session.level, 'l1_2')
                gate('before C297 priest selection')
                _choose_actor(panel, 'P741_priest1')
                act('Go to selected actor')
                wait_page(5224)
                self.assertEqual(session.view['phrase_key'], 5224)
                pick(session.view['selectable_keys'][0])
                self.assertIsNone(session.view)
                after_reply = snapshot()
                for key in ('current_owner', 'committed_overrides',
                            'quest_requests', 'calculated_diary',
                            'calculated_diary_rows'):
                    self.assertEqual(after_reply.get(key),
                                     loaded_immediate.get(key), key)
                with open(os.path.join(out_dir, 'c297-exit-load.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'fault_status': fault_status,
                               'load_status': c297_load_status,
                               'fault_index': load_before['index'],
                               'retired_index': stopped_index,
                               'retry_after_id': retry_after_id,
                               'timer_cancelled_before_pump':
                                   timer_cancelled_immediately,
                               'live_after_id': live_after_id,
                               'inside_snapshot': fault['inside_snapshot'],
                               'inside_index': fault['inside_index'],
                               'inside_after_id': fault['inside_after_id'],
                               'stopped_loaded': stopped_loaded,
                               'loaded_immediate': loaded_immediate,
                               'xy_before_fault': load_before['xy'],
                               'entry': dict(session.entry_point or {}),
                               'stop_events': [event for event in token['events']
                                               if event['event'] == 'stop'],
                               'owner': snapshot()['current_owner'],
                               'committed': session.committed,
                               'requests': session.quest_requests,
                               'diary': [root.key for root in
                                         session.calculated_diary.roots],
                               'diary_rows': snapshot()['calculated_diary_rows'],
                               'diary_children': [
                                   list(root.children) for root in
                                   session.calculated_diary.roots]},
                              stream, ensure_ascii=False, sort_keys=True)
                # Restore the displaced C296 startup-document control.
                act('Restart')
                self.assertEqual(session.level, 'l1_3')
                path_entry.delete(0, 'end')
                path_entry.insert(0, c296_saved)
                panel.update()
                act('Load journey')
                self.assertIn('Journey loaded from', status())
                self.assertEqual(dict(session.entry_point or {}), c296_entry)
                self.assertEqual((session.walker.x, session.walker.y),
                                 (3750, 2722))
                act('Restart')
                startup_committed = session.walk_load_journey_position(
                    c296_saved)
                self.assertEqual(startup_committed, session.committed)
                self.assertEqual(session.level, 'l1_2')
                self.assertEqual(dict(session.entry_point or {}), c296_entry)
                self.assertEqual((session.walker.x, session.walker.y),
                                 (3750, 2722))
                act('Restart')
                path_entry.delete(0, 'end')
                path_entry.insert(0, schema16)
                panel.update()
                real_read = placed_terminal.placed_checkpoint.read_payload
                with mock.patch.object(placed_terminal.placed_checkpoint,
                                       'read_payload', wraps=real_read) as reads:
                    session.walk_load_journey_position(schema16)
                self.assertEqual(reads.call_count, 1)
                self.assertEqual(session.level, 'l1_2')
                panel.destroy()
                root.destroy()
                return
            # The startup resume entry point delegates the same document.
            startup_committed = session.walk_load_journey_position(c296_saved)
            self.assertEqual(startup_committed, session.committed)
            self.assertEqual(session.level, 'l1_2')
            self.assertEqual(dict(session.entry_point or {}), c296_entry)
            self.assertEqual((session.walker.x, session.walker.y),
                             (3750, 2722))
            with open(os.path.join(out_dir, 'c296-returned.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'save_status': c296_save_status,
                           'save_bytes': len(c296_bytes),
                           'save_sha256': saved_sha,
                           'restart_status': c296_restart,
                           'wrong_status': wrong_status,
                           'load_fault_status': load_fault_status,
                           'load_status': c296_load_status,
                           'loaded_entry': c296_loaded_entry,
                           'loaded': c296_loaded,
                           'immediate_save_status': immediate_save_status,
                           'schema16_read_count': schema16_reads,
                           'startup_committed': startup_committed},
                          stream, ensure_ascii=False, sort_keys=True)
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before Toplevel creation')
            obj = real_toplevel(*args, **kwargs)
            real_focus = obj.focus_force

            def gated_focus(*focus_args, **focus_kwargs):
                _probe_gate(self, 'before Toplevel focus_force')
                return real_focus(*focus_args, **focus_kwargs)

            obj.focus_force = gated_focus
            return obj

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture_session):
                            input_play.play(scene, scale=7, levels_pak=levels,
                                            scripts_pak=scripts,
                                            persons_pak=persons,
                                            sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop
        self.assertEqual(len(created), 1)



    def test_zzzzzzzzzzzzz_returned_journey_graphical_startup(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        path = os.environ.get('C296_RESUME_DOC')
        if not path:
            self.skipTest('C296_RESUME_DOC is not set')
        with open(path, 'rb') as stream:
            doc_bytes = stream.read()
        doc = json.loads(doc_bytes)
        _probe_gate(self, 'before C296 graphical startup')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening resumed journey')
            button = find_button(root, 'Open calculated journey')
            self.assertIsNotNone(button)
            button.invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1)
            panel = tops[0]
            panel.focus_force()
            panel.update()
            self.assertEqual(len(created), 1)
            session = created[0]
            self.assertEqual(session.level, 'l1_2')
            self.assertEqual(dict(session.entry_point or {})['name'],
                             'L1_2_e_L1_1')
            self.assertEqual((session.walker.x, session.walker.y),
                             (3750, 2722))
            self.assertIsNone(session.view)
            self.assertTrue(session.resumed)
            self.assertEqual(session.committed.get('CryindgGuard_povtor'), 3.0)
            self.assertEqual(dict(session.entry_point or {}),
                             doc['identity']['entry_point'])
            self.assertEqual(dict(session.committed), doc['committed'])
            inspect = io.StringIO()
            session.print_inspect(inspect)
            installed = json.loads(inspect.getvalue())
            observed = {'status': _journey_status(panel),
                        'level': session.level,
                        'entry': dict(session.entry_point or {}),
                        'walker': [session.walker.x, session.walker.y],
                        'committed': dict(session.committed),
                        'resumed': session.resumed,
                        'checkpoint_sha256': __import__('hashlib').sha256(
                            doc_bytes).hexdigest(),
                        'reader_sha256': reader_hashes,
                        'document': doc,
                        'installed': installed,
                        'page': None if session.view is None
                        else session.view['phrase_key']}
            os.makedirs(os.path.join(_acquisition(), 'save-shots'),
                        exist_ok=True)
            with open(os.path.join(_acquisition(), 'save-shots',
                                   'c296-graphical-startup.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(observed, stream, ensure_ascii=False, sort_keys=True)
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        reader_hashes = []
                        real_reader = placed_checkpoint.read_payload
                        def record_read(read_path):
                            payload = real_reader(read_path)
                            reader_hashes.append(__import__('hashlib').sha256(
                                payload).hexdigest())
                            return payload
                        with mock.patch.object(placed_checkpoint,
                                               'read_payload',
                                               side_effect=record_read):
                            input_play.main([
                                '--play', 'l1_3',
                                '--resume-checkpoint', path,
                                '--checkpoint-path', os.path.join(
                                    _acquisition(), 'c296-graphical.json')])
        finally:
            tkinter.Tk.mainloop = original
        self.assertEqual(len(created), 1)



    def test_zzzzzzzzzzzzzz_c298_restart_publication(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C298_SCHEMA16_DOC')
        if not path:
            self.skipTest('C298_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C298 restart')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snap():
            stream = io.StringIO()
            created[0].print_inspect(stream)
            return json.loads(stream.getvalue())

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C298 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def choices():
                frames = [child for child in panel.winfo_children()
                          if child.winfo_class() == 'Frame']
                return [child for child in frames[-1].winfo_children()
                        if child.winfo_class() == 'Button']

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C298 reply %s' % key)
                choices()[keys.index(key)].invoke()
                panel.update()

            def wait_level(level, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline and created[0].level != level:
                    panel.update()
                    time.sleep(0.02)

            act('Restart')
            self.assertIn('Journey restarted', status())
            fresh_baseline = snap()
            fresh_pixels = __import__('hashlib').sha256(
                __import__('PIL.ImageTk', fromlist=['getimage'])
                .getimage(panel.winfo_children()[0].image)
                .convert('RGBA').tobytes()).hexdigest()
            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            act('Restart')
            self.assertIn('Journey restarted', status())
            self.assertEqual(created[0].level, 'l1_3')
            path_entry = find_entries(panel)[0]
            path_entry.delete(0, 'end')
            path_entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            gate('before C298 exit')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            act('Approach selected exit')
            deadline = time.monotonic() + 60.0
            while (time.monotonic() < deadline
                   and (panel.journey_motion or {}).get('index', 0) == 0):
                panel.update()
                time.sleep(0.02)
            token = panel.journey_motion
            self.assertEqual(token['state'], 'MOVING')
            self.assertIsNotNone(token['after_id'])
            before = {'snapshot': snap(),
                      'pixels_sha256': __import__('hashlib').sha256(
                          __import__('PIL.ImageTk', fromlist=['getimage'])
                          .getimage(panel.winfo_children()[0].image)
                          .convert('RGBA').tobytes()).hexdigest(),
                      'exit_choice': getattr(panel, 'journey_exit_choice', None),
                      'level': created[0].level,
                      'entry': dict(created[0].entry_point or {}),
                      'xy': [created[0].walker.x, created[0].walker.y]}
            real_compose = input_play.compose
            fault = {'count': 0}
            def fail_once(*args, **kwargs):
                if fault['count'] == 0:
                    fault['count'] += 1
                    input_play.compose = real_compose
                    raise OSError('injected C298 restart frame failure')
                return real_compose(*args, **kwargs)
            live_after_id = token['after_id']
            with open(path, 'rb') as stream:
                checkpoint_bytes = stream.read()
            _probe_gate(self, 'before C298 restart fault')
            with mock.patch.object(input_play, 'compose', side_effect=fail_once):
                find_button(panel, 'Restart').invoke()
            self.assertEqual(fault['count'], 1)
            self.assertIs(input_play.compose, real_compose)
            fault_status = status()
            self.assertIn('injected C298 restart frame failure', fault_status)
            self.assertIn('current journey is unchanged', fault_status)
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual(dict(created[0].entry_point or {}),
                             before['entry'])
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             before['xy'])
            self.assertEqual(snap(), before['snapshot'])
            self.assertEqual(__import__('hashlib').sha256(
                __import__('PIL.ImageTk', fromlist=['getimage'])
                .getimage(panel.winfo_children()[0].image)
                .convert('RGBA').tobytes()).hexdigest(),
                before['pixels_sha256'])
            self.assertEqual(getattr(panel, 'journey_exit_choice', None),
                             before['exit_choice'])
            self.assertIs(panel.journey_motion, token)
            self.assertEqual(token['state'], 'MOVING')
            self.assertEqual(token['after_id'], live_after_id)
            self.assertTrue(panel.tk.call('after', 'info', live_after_id))
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)
            # The preserved route advances on its own callback.
            advance_index = token['index']
            deadline = time.monotonic() + 2.0
            while (time.monotonic() < deadline
                   and token['index'] == advance_index):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(token['index'], advance_index)
            self.assertEqual(created[0].level, 'l1_2')
            # Retry the same control without pumping between invocation and
            # the timer-removal check.
            gate('before C298 restart retry')
            retry_after_id = token['after_id']
            self.assertIsNotNone(retry_after_id)
            self.assertTrue(panel.tk.call('after', 'info', retry_after_id))
            find_button(panel, 'Restart').invoke()
            with self.assertRaises(tkinter.TclError):
                panel.tk.call('after', 'info', retry_after_id)
            panel.update()
            self.assertEqual(created[0].level, 'l1_3')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             [3354, 643])
            self.assertEqual(token['state'], 'STOPPED')
            self.assertIsNone(token['after_id'])
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)
            self.assertEqual(created[0].level, 'l1_3')
            self.assertEqual((created[0].walker.x, created[0].walker.y),
                             (3354, 643))
            self.assertEqual(__import__('hashlib').sha256(
                __import__('PIL.ImageTk', fromlist=['getimage'])
                .getimage(panel.winfo_children()[0].image)
                .convert('RGBA').tobytes()).hexdigest(),
                fresh_pixels)
            self.assertEqual(token.get('reason'), 'restart')
            self.assertEqual([event['event'] for event in token['events']]
                             .count('stop'), 1)
            stopped_index = token['index']
            deadline = time.monotonic() + 1.5
            while time.monotonic() < deadline:
                panel.update()
                time.sleep(0.02)
            self.assertEqual(token['index'], stopped_index)
            self.assertIsNone(created[0].view)
            gate('before C298 fresh Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            deadline = time.monotonic() + 60.0
            while (time.monotonic() < deadline
                   and (created[0].view is None
                        or created[0].view['phrase_key'] != 16546)):
                panel.update()
                time.sleep(0.02)
            self.assertIsNotNone(created[0].view)
            self.assertEqual(created[0].view['phrase_key'], 16546)
            fresh_view = created[0].view
            fresh_now = snap()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(fresh_now.get(key),
                                 fresh_baseline.get(key), key)
            gate('before C298 open-page restart')
            find_button(panel, 'Restart').invoke()
            panel.update()
            self.assertIn('Journey restart refused', status())
            self.assertIs(created[0].view, fresh_view)
            pick(fresh_view['selectable_keys'][0])
            self.assertIsNotNone(created[0].view)
            self.assertNotEqual(created[0].view['phrase_key'],
                                fresh_view['phrase_key'])
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)
            with open(os.path.join(out_dir, 'c298-restart.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'fault_status': fault_status,
                           'level': 'l1_3',
                           'xy': [3354, 643],
                           'token_state': token['state'],
                           'token_reason': token.get('reason'),
                           'old_index': stopped_index,
                           'fresh_page': fresh_view['phrase_key'],
                           'checkpoint_unchanged': True,
                           'earned_stopped_restart': True,
                           'fresh_image_equal': True,
                           'exit_selection_equal': True},
                          stream, ensure_ascii=False, sort_keys=True)
            self.assertEqual(len(created), 1)
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original


    def test_zzzzzzzzzzzzzz_c299_persistent_journal(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C299_SCHEMA16_DOC')
        if not path:
            self.skipTest('C299_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C299 journal')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def journal_window(panel):
            for child in panel.winfo_children():
                if child.winfo_class() != 'Toplevel':
                    continue
                try:
                    if 'journal' in child.title().lower():
                        return child
                except tkinter.TclError:
                    pass
            return None

        def journal_text(window):
            for child in window.winfo_children():
                if child.winfo_class() == 'Frame':
                    for text in child.winfo_children():
                        if text.winfo_class() == 'Text':
                            return text.get('1.0', 'end-1c')
            raise AssertionError('journal text missing')

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C299 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            act('Journal')
            fresh_window = journal_window(panel)
            self.assertIsNotNone(fresh_window)
            fresh_text = journal_text(fresh_window)
            self.assertIn('No installed journey diary', fresh_text)
            self.assertEqual(created[0].calculated_diary, None)
            gate('before C299 close journal')
            find_button(fresh_window, 'Close journal').invoke()
            root.update()
            self.assertIsNone(journal_window(panel))

            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            with open(path, 'rb') as stream:
                checkpoint_bytes = stream.read()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            rows = tuple(created[0].calculated_diary_rows)
            self.assertTrue(rows)
            self.assertIn(482, [root_row.key for root_row in
                               created[0].calculated_diary.roots])

            act('Journal')
            window = journal_window(panel)
            self.assertIsNotNone(window)
            loaded_text = journal_text(window)
            for row in rows:
                self.assertIn(row.title, loaded_text)
                for description in row.descriptions:
                    self.assertIn(description, loaded_text)
                if row.date_text:
                    self.assertIn(row.date_text, loaded_text)
            self.assertIn('11.05.1124', loaded_text, loaded_text)
            self.assertNotIn('Journey journal (PORT_ONLY)', status())

            gate('before C299 exit')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            act('Approach selected exit')
            deadline = time.monotonic() + 30.0
            while (time.monotonic() < deadline
                   and (panel.journey_motion or {}).get('index', 0) < 4):
                panel.update()
                time.sleep(0.02)
            self.assertEqual(panel.journey_motion['state'], 'MOVING')
            for _ in range(20):
                panel.update()
                time.sleep(0.01)
            motion_status = status()
            self.assertIn('Journey ground moving', motion_status)
            self.assertTrue(window.winfo_exists())
            self.assertEqual(journal_text(window), loaded_text)
            act('Stop')
            self.assertIn('Journey ground stopped', status())
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)
            act('Restart')
            self.assertIn('Journey restarted', status())
            self.assertEqual(created[0].level, 'l1_3')
            act('Journal')
            self.assertTrue(window.winfo_exists())
            fresh_again = journal_text(window)
            self.assertIn('No installed journey diary', fresh_again)
            for row in rows:
                self.assertNotIn(row.title, fresh_again)
            self.assertNotIn('11.05.1124', fresh_again)
            self.assertEqual(created[0].calculated_diary_rows, ())
            gate('before C299 fresh Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            deadline = time.monotonic() + 60.0
            while (time.monotonic() < deadline
                   and (created[0].view is None
                        or created[0].view['phrase_key'] != 16546)):
                panel.update()
                time.sleep(0.02)
            self.assertEqual(created[0].view['phrase_key'], 16546)
            for _key in (13649, 15021, 13699):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(_key, keys)
                gate('before C299 reply %d' % _key)
                reply_buttons(panel)[keys.index(_key)].invoke()
                panel.update()
            self.assertIsNone(created[0].view)
            self.assertEqual(panel.test_hooks['audio_backend'].results, ())
            self.assertEqual(created[0].committed.get('Kotar_povtor'), 1.0)
            earned_rows = tuple(created[0].calculated_diary_rows)
            self.assertTrue(earned_rows)
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)
            self.assertIn(483, created[0].calculated_diary.roots[0].children)
            earned_text = journal_text(window)
            for row in earned_rows:
                self.assertIn(row.title, earned_text)
                for description in row.descriptions:
                    self.assertIn(description, earned_text)
                if row.date_text:
                    self.assertIn(row.date_text, earned_text)
            self.assertNotEqual(earned_text, fresh_again)
            for stale in rows:
                if stale.title not in [row.title for row in earned_rows]:
                    self.assertNotIn(stale.title, earned_text)
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)
            artifact = {
                'fresh_empty': 'No installed journey diary' in fresh_text,
                'loaded_title_count': len(rows),
                'loaded_has_date': '11.05.1124' in loaded_text,
                'motion_status': motion_status,
                'moving_text_unchanged': True,
                'restart_empty': 'No installed journey diary' in fresh_again,
                'earned_row_count': len(earned_rows),
                'earned_root': 482,
                'earned_kotar_povtor': created[0].committed.get('Kotar_povtor'),
                'earned_text_changed': earned_text != fresh_again,
                'checkpoint_unchanged': True,
            }
            journal_path = os.path.join(out_dir, 'c299-journal.json')
            with open(journal_path, 'w', encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()
            self.assertFalse(window.winfo_exists())

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c300_journey_voice(self):
        os.environ['ZLATO2RE_JOURNEY_AUDIO'] = '1'
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C300 journey voice')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C300 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r'
                          % (page, _journey_status(panel)))

            def wait_results(count, timeout=20.0):
                backend = panel.test_hooks['audio_backend']
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    results = backend.results
                    if len(results) >= count:
                        return results
                    time.sleep(0.05)
                return backend.results

            gate('before C300 Kotar actor')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            opening_refs = tuple(created[0].view.get('audio_commands') or ())
            self.assertTrue(opening_refs, 'opening page has no authored voice')
            backend = panel.test_hooks['audio_backend']
            self.assertIsNotNone(backend)
            results = wait_results(1)
            self.assertTrue(results)
            first = results[0]
            count_after_opening = len(results)
            for _ in range(8):
                panel.update()
                time.sleep(0.02)
            act('Journal')
            panel.update()
            self.assertEqual(len(backend.results), count_after_opening)
            # A real repaint through the panel publication path must not
            # dispatch the same published view again.
            panel.test_hooks['refresh_journey']()
            panel.update()
            self.assertEqual(len(backend.results), count_after_opening)
            self.assertIn('work', os.fspath(backend._game_dir))
            # The ordinary Go action publishes the page before audio; a start
            # failure must remain visible after its own opened-page status.
            act('Dismiss')
            self.assertIsNone(created[0].view)
            gate('before C300 failed opening')
            _choose_actor(panel, 'P1_Kotar')
            real_opening_play = backend.play_dialogue_ref
            backend.play_dialogue_ref = lambda reference: (_ for _ in ()).throw(
                RuntimeError('injected C300 opening voice failure'))
            find_button(panel, 'Go to selected actor').invoke()
            panel.update()
            deadline = time.monotonic() + 20.0
            while created[0].view is None and time.monotonic() < deadline:
                panel.update()
                time.sleep(0.02)
            opened_failure = _journey_status(panel)
            backend.play_dialogue_ref = real_opening_play
            self.assertEqual(created[0].view['phrase_key'], 16546)
            self.assertIn('voice line(s) failed', opened_failure)
            self.assertIn('injected C300 opening voice failure', opened_failure)
            self.assertTrue(reply_buttons(panel))
            keys = list(created[0].view['selectable_keys'])
            self.assertIn(13649, keys)
            gate('before C300 opening reply')
            reply_buttons(panel)[keys.index(13649)].invoke()
            panel.update()
            wait_page(12711)
            successor_refs = tuple(created[0].view.get('audio_commands') or ())
            successor_result = None
            if successor_refs:
                results = wait_results(count_after_opening + 1)
                self.assertGreaterEqual(len(results), count_after_opening + 1)
                successor_result = results[count_after_opening]
            else:
                results = backend.results
                self.assertEqual(len(results), count_after_opening)
            # An accepted next page whose audio cannot start must stay visible
            # with a truthful diagnostic while the reply route continues.
            failure_text = None
            real_play = backend.play_dialogue_ref
            if successor_refs:
                keys = list(created[0].view['selectable_keys'])
                following = 15021 if 15021 in keys else keys[0]
                backend.play_dialogue_ref = lambda reference: (_ for _ in ()).throw(
                    RuntimeError('injected C300 voice start failure'))
                gate('before C300 failed-voice reply')
                reply_buttons(panel)[keys.index(following)].invoke()
                panel.update()
                failure_text = _journey_status(panel)
                backend.play_dialogue_ref = real_play
                self.assertIn('voice line(s) failed', failure_text)
                self.assertIn('injected C300 voice start failure', failure_text)
                self.assertIsNotNone(created[0].view)
                close_keys = list(created[0].view['selectable_keys'])
                self.assertIn(13699, close_keys)
                gate('before C300 farewell close')
                reply_buttons(panel)[close_keys.index(13699)].invoke()
                panel.update()
                self.assertIsNone(created[0].view)
                self.assertEqual(created[0].committed.get('Kotar_povtor'), 1.0)
                self.assertEqual(created[0].calculated_diary.roots[0].key, 482)
                self.assertIn(483,
                              created[0].calculated_diary.roots[0].children)
                farewell_journal = _journal_view_text(panel)
                self.assertIn('11.05.1124', farewell_journal)
                self.assertIn('Дорога в Марвию', farewell_journal)
                self.assertEqual(len(backend.results), count_after_opening + 1)
            cleanup_workers_empty = not backend._processes
            artifact = {
                'opening_page': 16546,
                'opening_refs': list(opening_refs),
                'opening_worker_returncode': first.get('returncode'),
                'opening_worker_stdout': first.get('stdout'),
                'opening_worker_stderr': first.get('stderr'),
                'backend_game_dir': os.fspath(backend._game_dir),
                'opening_failure_diagnostic': opened_failure,
                'successor_page': 12711,
                'successor_refs': list(successor_refs),
                'successor_worker_returncode': (None if successor_result is None
                                                else successor_result.get('returncode')),
                'successor_worker_stdout': (None if successor_result is None
                                            else successor_result.get('stdout')),
                'result_count_after_repaint': count_after_opening,
                'result_count_end': len(backend.results),
                'same_page_no_replay': True,
                'failure_diagnostic': failure_text,
                'farewell_root': 482,
                'farewell_child': 483,
                'farewell_kotar_povtor': 1.0,
                'farewell_journal_updated': True,
                'close_no_new_dispatch': True,
                'cleanup_workers_empty': cleanup_workers_empty,
            }
            with open(os.path.join(out_dir, 'c300-voice.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline and backend._processes:
                time.sleep(0.05)
            self.assertFalse(backend._processes)

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c301_carried_inventory(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C301 inventory')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def select_row(panel, index):
            listing, _detail, _total = _inventory_parts(panel)
            listing.selection_clear(0, 'end')
            listing.selection_set(index)
            listing.event_generate('<<ListboxSelect>>')
            panel.update()
            _listing, detail, _total = _inventory_parts(panel)
            return detail.get('1.0', 'end-1c')

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C301 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            act('Inventory')
            fresh_listing, fresh_total = _inventory_listing(panel)
            self.assertIn('Inventory unavailable', fresh_listing)
            self.assertIn('unavailable', fresh_total)
            self.assertEqual(created[0]._inventory_rows(), None)

            path = os.environ.get('C301_SCHEMA16_DOC')
            self.assertTrue(path)
            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            with open(path, 'rb') as stream:
                checkpoint_bytes = stream.read()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            rows = tuple(created[0]._inventory_rows())
            self.assertTrue(rows)
            act('Inventory')
            listing_text, total_text = _inventory_listing(panel)
            self.assertNotIn('Inventory unavailable', listing_text)
            for row in rows:
                self.assertIn(row['packaged_name'], listing_text)
                self.assertIn('x%d' % row['amount'], listing_text)
            self.assertIn('Carried total:', total_text)
            self.assertIn(str(len(rows)) + ' owned row', total_text)
            detail = select_row(panel, 0)
            self.assertIn(rows[0]['packaged_name'], detail)
            selected_detail = detail
            status_before_readouts = status()
            act('List items')
            self.assertEqual(status(), status_before_readouts)
            act('Item detail')
            self.assertEqual(status(), status_before_readouts)
            self.assertEqual(_inventory_parts(panel)[1].get('1.0', 'end-1c'),
                             selected_detail)

            gate('before C301 exit')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            act('Approach selected exit')
            deadline = time.monotonic() + 30.0
            while (time.monotonic() < deadline
                   and (panel.journey_motion or {}).get('index', 0) < 4):
                panel.update()
                time.sleep(0.02)
            self.assertEqual(panel.journey_motion['state'], 'MOVING')
            for _ in range(20):
                panel.update()
                time.sleep(0.01)
            motion_status = status()
            self.assertIn('Journey ground moving', motion_status)
            self.assertEqual(_inventory_listing(panel)[0], listing_text)
            self.assertEqual(_inventory_parts(panel)[1].get('1.0', 'end-1c'),
                             selected_detail)
            act('Stop')
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)

            # A reached detail-source refusal publishes no partial detail and
            # leaves the owner and playable journey unchanged.
            owner_before = repr(created[0].hero_owner)
            real_detail = created[0].print_item_detail

            def fail_detail(*args, **kwargs):
                raise OSError('injected C301 detail refusal')

            created[0].print_item_detail = fail_detail
            try:
                refusal = select_row(panel, 0)
            finally:
                created[0].print_item_detail = real_detail
            self.assertIn('Item detail refused', refusal)
            self.assertIn('injected C301 detail refusal', refusal)
            self.assertEqual(repr(created[0].hero_owner), owner_before)
            retry_detail = select_row(panel, 0)
            self.assertIn(rows[0]['packaged_name'], retry_detail)

            act('Restart')
            self.assertEqual(created[0].level, 'l1_3')
            restart_listing, restart_total = _inventory_listing(panel)
            self.assertIn('Inventory unavailable', restart_listing)
            self.assertIn('unavailable', restart_total)
            self.assertEqual(_inventory_parts(panel)[1].get('1.0', 'end-1c'), '')
            self.assertEqual(created[0]._inventory_rows(), None)

            gate('before C301 fresh Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for _key in (13649, 15021, 13699):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(_key, keys)
                gate('before C301 reply %d' % _key)
                reply_buttons(panel)[keys.index(_key)].invoke()
                panel.update()
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('Kotar_povtor'), 1.0)
            earned_rows = tuple(created[0]._inventory_rows())
            bracelet = [row for row in earned_rows
                        if row['kind'] == 25 and row['reference'] == 1019]
            self.assertEqual(len(bracelet), 1)
            self.assertEqual(bracelet[0]['amount'], 1)
            earned_listing, earned_total = _inventory_listing(panel)
            self.assertIn(bracelet[0]['packaged_name'], earned_listing)
            self.assertIn('x1', earned_listing)
            self.assertIn('Carried total:', earned_total)
            bracelet_index = earned_rows.index(bracelet[0])
            earned_detail = select_row(panel, bracelet_index)
            self.assertIn(bracelet[0]['packaged_name'], earned_detail)
            act('Journal')
            journal = _journal_view_text(panel)
            self.assertIn('Дорога в Марвию', journal)
            self.assertIn('11.05.1124', journal)
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)
            artifact = {
                'fresh_unavailable': True,
                'loaded_row_count': len(rows),
                'loaded_total': total_text,
                'moving_listing_unchanged': True,
                'moving_detail_unchanged': True,
                'detail_refusal': refusal,
                'detail_retry_succeeded': True,
                'item_actions_do_not_use_status': True,
                'restart_unavailable': True,
                'earned_row_count': len(earned_rows),
                'earned_bracelet': [bracelet[0]['kind'],
                                    bracelet[0]['reference'],
                                    bracelet[0]['amount']],
                'earned_listing_row': bracelet[0]['packaged_name'],
                'journal_root': created[0].calculated_diary.roots[0].key,
                'journal_child': 483,
                'checkpoint_unchanged': True,
            }
            with open(os.path.join(out_dir, 'c301-inventory.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c302_p55_trade_preview(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import ui_panel

        _probe_gate(self, 'before C302 trade preview')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def trade_window(panel):
            for child in panel.winfo_children():
                if child.winfo_class() != 'Toplevel':
                    continue
                try:
                    if 'trade request' in child.title().lower():
                        return child
                except tkinter.TclError:
                    pass
            return None

        def trade_parts(panel):
            window = trade_window(panel)
            if window is None:
                return None

            def walk(widget):
                for child in widget.winfo_children():
                    yield child
                    yield from walk(child)
            listing = next((child for child in walk(window)
                            if child.winfo_class() == 'Listbox'), None)
            detail = next((child for child in walk(window)
                           if child.winfo_class() == 'Text'), None)
            page_entry = next((child for child in walk(window)
                               if child.winfo_class() == 'Entry'), None)
            labels = [str(child.cget('text')) for child in walk(window)
                      if child.winfo_class() == 'Label']
            return listing, detail, page_entry, labels

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C302 l2_2_1 journey')
            button = find_button(root, 'Open l2_2_1')
            self.assertIsNotNone(button)
            button.invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_trade(timeout=10.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if trade_window(panel) is not None:
                        return trade_window(panel)
                    time.sleep(0.02)
                self.fail('trade preview did not open: %r' % status())

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C302 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            gate('before C302 outward exit')
            _choose_exit(panel, 'tg_exit_L2_1.scr')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l2_1')
            gate('before C302 P55 actor')
            _choose_actor(panel, 'L2_1.P55_Korchma_Trader1')
            act('Go to selected actor')
            wait_page(11654)
            offer = list(created[0].view['selectable_keys'])
            self.assertIn(4293, offer)
            owner_before = repr(created[0].hero_owner)
            policy_before = created[0].policy_state.stored()

            # A reached person-bound resource load refusal keeps the offer live.
            real_load = ui_panel.load_sef_inventory_rows

            def fail_load(*args, **kwargs):
                raise OSError('injected C302 resource refusal')

            ui_panel.load_sef_inventory_rows = fail_load
            try:
                pick(4293)
            finally:
                ui_panel.load_sef_inventory_rows = real_load
            refusal_status = status()
            self.assertIn('injected C302 resource refusal', refusal_status)
            self.assertEqual(created[0].view['phrase_key'], 11654)
            self.assertIsNone(trade_window(panel))
            self.assertEqual(repr(created[0].hero_owner), owner_before)
            self.assertEqual(created[0].policy_state.stored(), policy_before)

            # Retrying the same visible offer publishes the bound preview.
            pick(4293)
            window = wait_trade()
            self.assertIsNone(created[0].view)
            preview = created[0].trade_preview
            self.assertEqual(preview['inventory_reference'],
                             'inv009_armor_trader')
            self.assertEqual(preview['person_id'],
                             'L2_1.P55_Korchma_Trader1')
            rows_before = json.dumps(preview, sort_keys=True)
            listing, detail, page_entry, labels = trade_parts(panel)
            self.assertEqual(listing.size(), 20)
            self.assertTrue(any('rows 1..20 of 417' in label for label in labels))
            self.assertIn('[1]', listing.get(0))
            page_entry.delete(0, 'end')
            page_entry.insert(0, '21')
            gate('before C302 page 21')
            find_button(window, 'Go to page').invoke()
            panel.update()
            listing, detail, page_entry, labels = trade_parts(panel)
            self.assertEqual(listing.size(), 17)
            self.assertTrue(any('rows 401..417 of 417' in label for label in labels))
            self.assertIn('[401]', listing.get(0))
            listing.selection_clear(0, 'end')
            listing.selection_set(16)
            listing.event_generate('<<ListboxSelect>>')
            panel.update()
            text = detail.get('1.0', 'end-1c')
            last = preview['rows'][416]
            self.assertIn('Trade row 417 of 417', text)
            self.assertIn('MAT_1_15_1', text)
            self.assertIn('reference: 436', text)
            self.assertIn(last['packaged_name'], text)
            if last['packaged_description']:
                self.assertIn(last['packaged_description'], text)
            self.assertIn(','.join(str(value) for value in last['raw_numbers']),
                          text)
            self.assertEqual(repr(created[0].hero_owner), owner_before)
            self.assertEqual(created[0].policy_state.stored(), policy_before)
            self.assertEqual(json.dumps(created[0].trade_preview, sort_keys=True),
                             rows_before)
            page_entry = trade_parts(panel)[2]
            page_entry.delete(0, 'end')
            page_entry.insert(0, '22')
            gate('before C302 page 22 refusal')
            find_button(window, 'Go to page').invoke()
            panel.update()
            listing, detail, page_entry, labels = trade_parts(panel)
            self.assertEqual(listing.size(), 17)
            self.assertEqual(page_entry.get(), '21')
            self.assertTrue(any('Trade preview refused' in label
                                for label in labels))
            self.assertEqual(detail.get('1.0', 'end-1c'), text)
            gate('before C302 page 21 back')
            find_button(window, 'Previous page').invoke()
            panel.update()
            listing, detail, page_entry, labels = trade_parts(panel)
            self.assertEqual(listing.size(), 20)
            self.assertEqual(page_entry.get(), '20')
            find_button(window, 'Close trade preview').invoke()
            panel.update()
            self.assertIsNone(trade_window(panel))
            panel.test_hooks['refresh_journey']()
            panel.update()
            self.assertIsNone(trade_window(panel))
            self.assertIsNone(created[0].view)
            act('Trade preview')
            window = wait_trade()
            listing, detail, page_entry, labels = trade_parts(panel)
            self.assertEqual(listing.size(), 20)

            gate('before C302 return exit')
            _choose_exit(panel, 'tg_exit_L2_2_1.scr')
            act('Take selected exit')
            self.assertEqual(created[0].level, 'l2_2_1')
            self.assertIsNone(trade_window(panel))
            gate('before C302 Zemfira return')
            _choose_actor(panel, 'L2_1.P143_Zemfira')
            act('Go to selected actor')
            wait_page(886)
            for _key in (4391, 4443, 568):
                pick(_key)
            self.assertIsNone(created[0].view)
            self.assertIsNone(trade_window(panel))
            act('Restart')
            self.assertIsNone(trade_window(panel))
            artifact = {
                'refusal_status': refusal_status,
                'refusal_offer_kept': 11654,
                'preview_person': preview['person_id'],
                'preview_resource': preview['inventory_reference'],
                'page1_rows': 20,
                'page21_rows': 17,
                'row417_id': last['id'],
                'row417_reference': last['item_reference'],
                'row417_name': last['packaged_name'],
                'row417_raw': list(last['raw_numbers']),
                'owner_unchanged': True,
                'policy_unchanged': True,
                'preview_unchanged_on_browse': True,
                'reopen_same_preview': True,
                'invalid_page_keeps_rows': True,
                'dismissal_stays_closed_on_refresh': True,
                'return_no_stale_preview': True,
                'restart_no_preview': True,
            }
            with open(os.path.join(out_dir, 'c302-trade-preview.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c303_exit_marker_approach(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C303_SCHEMA16_DOC')
        if not path:
            self.skipTest('C303_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C303 marker approach')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def exit_combo(panel):
            def walk(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if values and any('executable' in value
                                          for value in values):
                            return child
                    found = walk(child)
                    if found is not None:
                        return found
                return None
            return walk(panel)

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C303 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def click_marker(marker):
                label = panel.winfo_children()[0]
                ox = max(0, (label.winfo_width() - label.image.width()) // 2)
                oy = max(0, (label.winfo_height() - label.image.height()) // 2)
                box = marker['box']
                others = [other['box'] for other in panel.journey_markers
                          if other is not marker]
                point = None
                for px in range(box[0], box[2] + 1):
                    for py in range(box[1], box[3] + 1):
                        if not any(other[0] <= px <= other[2]
                                   and other[1] <= py <= other[3]
                                   for other in others):
                            point = (px, py)
                            break
                    if point is not None:
                        break
                if point is None:
                    point = ((box[0] + box[2]) // 2, (box[1] + box[3]) // 2)
                gate('before C303 marker click')
                label.event_generate('<Button-1>',
                                     x=ox + point[0], y=oy + point[1])
                panel.update()

            def wait_level(level, timeout=60.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                if created[0].level != level:
                    self.fail('level %r not reached: %r motion=%r'
                              % (level, status(),
                                 (panel.journey_motion or {}).get('events')))

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C303 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            source_xy = [created[0].walker.x, created[0].walker.y]
            self.assertEqual(created[0].level, 'l1_2')
            self.assertGreater(abs(source_xy[1] - 2645), 0)
            source_progress = progress()
            markers = list(panel.journey_markers)
            exit_marker = next(marker for marker in markers
                               if marker.get('kind') == 'exit'
                               and marker.get('script') == 'tg_exit_L1_1.scr')
            prior_choice = getattr(panel, 'journey_exit_choice', None)
            prior_motion = getattr(panel, 'journey_motion', None)
            prior_combo = exit_combo(panel)
            prior_values = tuple(prior_combo['values'])
            prior_index = prior_combo.current()
            prior_value = prior_combo.get()

            # A reached approach refusal publishes no motion and does not
            # retain the clicked row over the prior selector.
            real_blocked = created[0].walker.blocked
            created[0].walker.blocked = lambda *args: True
            try:
                click_marker(exit_marker)
            finally:
                created[0].walker.blocked = real_blocked
            self.assertIn('Journey exit approach refused', status())
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             source_xy)
            self.assertIs(getattr(panel, 'journey_motion', None), prior_motion)
            self.assertEqual(getattr(panel, 'journey_exit_choice', None),
                             prior_choice)
            self.assertEqual(tuple(prior_combo['values']), prior_values)
            self.assertEqual(prior_combo.current(), prior_index)
            self.assertEqual(prior_combo.get(), prior_value)

            click_marker(exit_marker)
            deadline = time.monotonic() + 10.0
            while (time.monotonic() < deadline
                   and (panel.journey_motion or {}).get('state') != 'MOVING'):
                panel.update()
                time.sleep(0.02)
            token = panel.journey_motion
            self.assertIsNotNone(token)
            self.assertEqual(token['kind'], 'exit')
            self.assertEqual(token['state'], 'MOVING')
            self.assertEqual(created[0].level, 'l1_2')
            deadline = time.monotonic() + 20.0
            while (time.monotonic() < deadline and token['index'] < 1):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(token['index'], 0)
            moved_xy = [created[0].walker.x, created[0].walker.y]
            self.assertNotEqual(moved_xy, source_xy)
            self.assertEqual(created[0].level, 'l1_2')
            act('Stop')
            self.assertEqual(token['state'], 'STOPPED')
            self.assertEqual(created[0].level, 'l1_2')
            self.assertIsNone(created[0].view)

            # The same current marker completes exactly one handoff, but a
            # late first-timer refusal must preserve the installed stopped
            # route rather than discarding it.
            active_markers = list(panel.journey_markers)
            retry_marker = next(marker for marker in active_markers
                                if marker.get('kind') == 'exit'
                                and marker.get('script') == 'tg_exit_L1_1.scr')
            stopped_token = token
            real_after = panel.after

            def fail_schedule(delay, callback, *args):
                if delay == 1200:
                    panel.after = real_after
                    raise RuntimeError('injected C303 late scheduling failure')
                return real_after(delay, callback, *args)

            panel.after = fail_schedule
            try:
                click_marker(retry_marker)
            finally:
                panel.after = real_after
            self.assertIn('refused scheduling', status())
            self.assertIn('injected C303 late scheduling failure', status())
            self.assertIs(panel.journey_motion, stopped_token)
            self.assertEqual(stopped_token['state'], 'STOPPED')
            self.assertEqual(created[0].level, 'l1_2')
            click_marker(retry_marker)
            wait_level('l1_1')
            self.assertEqual(created[0].level, 'l1_1')
            handoffs = [event for event in panel.journey_motion['events']
                        if event['event'] == 'exit_handoff']
            self.assertEqual(len(handoffs), 1)
            after_handoff = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_handoff.get(key),
                                 source_progress.get(key), key)
            gate('before C303 guardian')
            _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
            act('Go to selected actor')
            wait_page(2237)
            self.assertEqual(created[0].view['phrase_key'], 2237)
            pick(2238)
            guardian_result = created[0].committed.get(
                'CryindgGuard_povtor')
            self.assertEqual(guardian_result, 3.0)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)
            # The existing l1_3 -> l1_2 marker route uses the same scheduled
            # approach and still reaches the named priest handoff.
            act('Restart')
            wait_level('l1_3')
            self.assertEqual(created[0].level, 'l1_3')
            l13_markers = list(panel.journey_markers)
            panel.test_hooks['refresh_journey']()
            panel.update()
            l13_rows = [dict(row) for row in created[0].exit_rows()
                        if row['script'] == 'tg_exit_L1_2.scr']
            l13_exit = next(marker for marker in panel.journey_markers
                            if marker.get('kind') == 'exit'
                            and marker.get('script') == 'tg_exit_L1_2.scr')
            l13_marker = {key: l13_exit.get(key)
                          for key in ('script', 'target', 'entry_token',
                                      'point', 'command', 'support')}
            l13_motion = getattr(panel, 'journey_motion', None)
            click_marker(l13_exit)
            deadline = time.monotonic() + 5.0
            while (time.monotonic() < deadline
                   and created[0].level == 'l1_3'
                   and (getattr(panel, 'journey_motion', None) or
                        {}).get('state') != 'MOVING'):
                panel.update()
                time.sleep(0.02)
            l13_status = status()
            l13_choice = getattr(panel, 'journey_exit_choice', None)
            l13_marker_supported = created[0].level == 'l1_2'
            if l13_marker_supported:
                self.assertEqual(created[0].level, 'l1_2')
            else:
                self.assertEqual(created[0].level, 'l1_3')
                self.assertIn('Journey exit approach refused', l13_status)
                self.assertIs(getattr(panel, 'journey_motion', None),
                              l13_motion)
                gate('before C303 explicit l1_3 take')
                _choose_exit(panel, 'tg_exit_L1_2.scr')
                act('Take selected exit')
                self.assertEqual(created[0].level, 'l1_2')
            gate('before C303 priest')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            self.assertEqual(created[0].view['phrase_key'], 5224)
            artifact = {
                'source_xy': source_xy,
                'approach_started_level': 'l1_2',
                'stopped_level': 'l1_2',
                'stopped_index_positive': token['index'],
                'handoffs': len(handoffs),
                'destination_level': created[0].level,
                'guardian_page': 2237,
                'guardian_reply': 2238,
                'guardian_result': guardian_result,
                'bracelet': [1019, 1],
                'diary_root': 482,
                'refusal_no_motion': True,
                'refusal_selector_preserved': True,
                'late_scheduling_preserved_stopped_route': True,
                'source_progress_equal_after_handoff': True,
                'l13_marker_walk_supported': l13_marker_supported,
                'l13_marker': l13_marker,
                'l13_rows': l13_rows,
                'l13_status': l13_status,
                'l13_choice': l13_choice,
                'l13_marker_refused_no_motion': not l13_marker_supported,
                'l13_explicit_take': not l13_marker_supported,
                'l13_destination': created[0].level,
                'priest_page': 5224,
            }
            with open(os.path.join(out_dir, 'c303-exit-marker.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c304_inventory_source_recovery(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C304_SCHEMA16_DOC')
        if not path:
            self.skipTest('C304_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C304 inventory recovery')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C304 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            path_entry = find_entries(panel)[0]
            path_entry.delete(0, 'end')
            path_entry.insert(0, path)
            panel.update()
            with open(path, 'rb') as stream:
                checkpoint_bytes = stream.read()

            # Unfaulted owner control.
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            owner_control = repr(created[0].hero_owner)
            act('Inventory')
            control_listing, control_total = _inventory_listing(panel)
            self.assertNotIn('Inventory unavailable', control_listing)
            self.assertIn('Carried total:', control_total)
            control_rows = tuple(created[0]._inventory_rows())
            self.assertTrue(control_rows)
            self.assertEqual(repr(created[0].hero_owner), owner_control)

            # Real owner change to unavailable, then a faulted refresh on the
            # next owner.
            act('Restart')
            restart_listing, restart_total = _inventory_listing(panel)
            self.assertIn('Inventory unavailable', restart_listing)
            self.assertIn('unavailable', restart_total)
            path_entry = find_entries(panel)[0]
            path_entry.delete(0, 'end')
            path_entry.insert(0, path)
            panel.update()

            real_name = placed_terminal.packaged_item_name
            calls = {'count': 0, 'reference': None}

            def fail_name(sdb_pak, reference):
                calls['count'] += 1
                calls['reference'] = reference
                if calls['count'] == 1:
                    raise OSError('injected C304 packaged name refusal')
                return real_name(sdb_pak, reference)

            placed_terminal.packaged_item_name = fail_name
            try:
                act('Load journey')
            finally:
                placed_terminal.packaged_item_name = real_name
            self.assertIs(placed_terminal.packaged_item_name, real_name)
            self.assertIn('Journey loaded from', status())
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual(repr(created[0].hero_owner), owner_control)
            failed_listing, failed_total = _inventory_listing(panel)
            self.assertIn('Inventory refused:', failed_listing)
            self.assertIn('injected C304 packaged name refusal',
                          failed_listing)
            self.assertIn('unavailable', failed_total)
            failed_detail = _inventory_parts(panel)[1].get('1.0', 'end-1c')
            self.assertEqual(failed_detail, '')
            self.assertEqual(_inventory_parts(panel)[0].curselection(), ())
            self.assertGreaterEqual(calls['count'], 1)
            self.assertIsNotNone(calls['reference'])
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)

            with open(os.path.join(out_dir, 'c304-prefix.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'fault_listing': failed_listing,
                           'fault_total': failed_total,
                           'fault_detail': failed_detail,
                           'fault_member_reference': calls['reference'],
                           'load_status': status(),
                           'owner': repr(created[0].hero_owner),
                           'checkpoint_unchanged': True}, stream,
                          ensure_ascii=False, sort_keys=True, indent=2)
                stream.write('\n')
            # Ordinary Inventory activation with the same open window and
            # restored reader must recover, not merely raise the refusal.
            act('Inventory')
            recovered_listing, recovered_total = _inventory_listing(panel)
            self.assertEqual(recovered_listing, control_listing)
            self.assertEqual(recovered_total, control_total)
            self.assertEqual(tuple(created[0]._inventory_rows()), control_rows)
            self.assertEqual(repr(created[0].hero_owner), owner_control)
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)

            # A successful unchanged-owner refresh does no redundant source
            # work; selecting the recovered exact row shows its detail.
            counts = {'calls': 0}

            def count_name(sdb_pak, reference):
                counts['calls'] += 1
                return real_name(sdb_pak, reference)

            placed_terminal.packaged_item_name = count_name
            try:
                act('Inventory')
            finally:
                placed_terminal.packaged_item_name = real_name
            self.assertEqual(counts['calls'], 0)
            detail = _inventory_select_row(panel, 0)
            self.assertIn(control_rows[0]['packaged_name'], detail)

            # The next owner change still clears to unavailable, never stale.
            act('Restart')
            after_listing, after_total = _inventory_listing(panel)
            self.assertIn('Inventory unavailable', after_listing)
            self.assertIn('unavailable', after_total)
            self.assertEqual(_inventory_parts(panel)[1].get('1.0', 'end-1c'), '')
            self.assertEqual(_inventory_parts(panel)[0].curselection(), ())

            artifact = {
                'control_rows': len(control_rows),
                'control_total': control_total,
                'fault_member_reference': calls['reference'],
                'fault_status': failed_listing,
                'fault_total': failed_total,
                'fault_detail_empty': True,
                'recovery_listing_equal': recovered_listing == control_listing,
                'recovery_total_equal': recovered_total == control_total,
                'unchanged_owner_source_calls': counts['calls'],
                'owner_unchanged': True,
                'checkpoint_unchanged': True,
                'next_owner_unavailable': True,
            }
            with open(os.path.join(out_dir, 'c304-inventory-recovery.json'),
                      'w', encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c305_launcher_reentry(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C305_SCHEMA16_DOC')
        if not path:
            self.skipTest('C305_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C305 launcher re-entry')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def journey_windows(root):
            return [child for child in root.winfo_children()
                    if child.winfo_class() == 'Toplevel']

        def widget_texts(widget):
            values = []
            for child in widget.winfo_children():
                try:
                    values.append(str(child.cget('text')))
                except Exception:
                    pass
                values.extend(widget_texts(child))
            return values

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C305 first launch')
            launcher = find_button(root, 'Open calculated journey')
            self.assertIsNotNone(launcher)
            launcher.invoke()
            root.update()
            first = journey_windows(root)[0]
            first.test_hooks['audio_backend'] = None

            def gate(label, target=None):
                _probe_gate(self, label)
                target = target or panel
                try:
                    exists = target.winfo_exists()
                except tkinter.TclError:
                    exists = False
                if not exists:
                    target = root
                target.focus_force()
                root.update()
                target.update()

            def act(panel, text):
                gate('before %s' % text, panel)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status(panel):
                return _journey_status(panel)

            def wait_page(panel, page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[-1].view is not None
                            and created[-1].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r'
                          % (page, status(panel)))

            def pick(panel, key):
                keys = list(created[-1].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C305 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            panel = first
            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            with open(path, 'rb') as stream:
                checkpoint_bytes = stream.read()
            act(panel, 'Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            act(panel, 'Inventory')
            self.assertIsNotNone(_inventory_window(panel))
            act(panel, 'Journal')
            self.assertIsNotNone(_journal_window(panel))
            gate('before C305 exit')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            act(panel, 'Approach selected exit')
            deadline = time.monotonic() + 20.0
            while (time.monotonic() < deadline
                   and (panel.journey_motion or {}).get('index', 0) < 1):
                panel.update()
                time.sleep(0.02)
            token = panel.journey_motion
            self.assertEqual(token['state'], 'MOVING')
            index_before = token['index']
            after_id = token['after_id']
            self.assertIsNotNone(after_id)
            session = created[0]
            old_exit_box = next(
                marker['box'] for marker in panel.journey_markers
                if marker.get('kind') == 'exit'
                and marker.get('script') == 'tg_exit_L1_1.scr')
            gate('before C305 close window')
            panel.destroy()
            root.update()
            self.assertFalse(first.winfo_exists())
            self.assertEqual(journey_windows(root), [])
            with self.assertRaises(tkinter.TclError):
                root.tk.call('after', 'info', after_id)
            time.sleep(1.5)
            root.update()
            self.assertEqual(token['index'], index_before)
            self.assertEqual(token['state'], 'STOPPED')
            self.assertIn('panel closed', token.get('reason') or '')
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), checkpoint_bytes)

            # Pre-fix this launcher action silently does nothing.
            gate('before C305 reopen attempt')
            launcher.invoke()
            root.update()
            reopened = journey_windows(root)
            with open(os.path.join(out_dir, 'c305-prefix.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'old_window_exists': False,
                           'timer_cancelled': True,
                           'reopen_count': len(reopened),
                           'held_bytes_unchanged': True}, stream,
                          ensure_ascii=False, sort_keys=True, indent=2)
                stream.write('\n')
            self.assertEqual(len(reopened), 1)
            second = reopened[0]
            second.test_hooks['audio_backend'] = None
            self.assertEqual(created[-1].level, 'l1_3')
            self.assertEqual((created[-1].walker.x, created[-1].walker.y),
                             (3354, 643))
            self.assertIsNone(created[-1].view)
            self.assertIsNone(_inventory_window(second))
            self.assertIsNone(_journal_window(second))
            # A panel-owned marker history from l1_2 must not refuse fresh l1_3
            # ground input. Click a point inside an old marker box that is not
            # covered by any current marker.
            current_boxes = [marker['box'] for marker in second.journey_markers]
            stale_point = None
            for px in range(old_exit_box[0], old_exit_box[2] + 1):
                for py in range(old_exit_box[1], old_exit_box[3] + 1):
                    if not any(box[0] <= px <= box[2]
                               and box[1] <= py <= box[3]
                               for box in current_boxes):
                        stale_point = (px, py)
                        break
                if stale_point is not None:
                    break
            self.assertIsNotNone(stale_point)
            label = second.winfo_children()[0]
            ox = max(0, (label.winfo_width() - label.image.width()) // 2)
            oy = max(0, (label.winfo_height() - label.image.height()) // 2)
            gate('before C305 stale marker ground click')
            label.event_generate('<Button-1>', x=ox + stale_point[0],
                                 y=oy + stale_point[1])
            second.update()
            stale_status = status(second)
            self.assertNotIn('selected exit is no longer in the current scene',
                             stale_status)
            self.assertIn('Journey ground', stale_status)
            if (getattr(second, 'journey_motion', None) or
                    {}).get('state') == 'MOVING':
                act(second, 'Stop')
            gate('before C305 second fresh Kotar')
            _choose_actor(second, 'P1_Kotar')
            act(second, 'Go to selected actor')
            wait_page(second, 16546)
            self.assertEqual(created[-1].view['phrase_key'], 16546)
            fresh_view = created[-1].view
            pick(second, fresh_view['selectable_keys'][0])

            # A live panel cannot create a second receiver.
            gate('before C305 live second attempt')
            launcher.invoke()
            root.update()
            self.assertEqual(len(journey_windows(root)), 1)
            self.assertIs(journey_windows(root)[0], second)

            # First-frame refusal releases the slot for an immediate retry.
            second.destroy()
            root.update()
            self.assertEqual(journey_windows(root), [])
            real_compose = input_play.compose
            fault = {'count': 0}

            def fail_first(*args, **kwargs):
                if fault['count'] == 0:
                    fault['count'] += 1
                    input_play.compose = real_compose
                    raise OSError('injected C305 first-frame refusal')
                return real_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose', side_effect=fail_first):
                gate('before C305 refused first frame')
                launcher.invoke()
                root.update()
            self.assertIs(input_play.compose, real_compose)
            self.assertEqual(fault['count'], 1)
            self.assertEqual(journey_windows(root), [])
            launcher_status = find_button(root, 'Open calculated journey')
            self.assertIsNotNone(launcher_status)
            texts = widget_texts(root)
            self.assertTrue(any('Calculated journey refused: injected C305 '
                                'first-frame refusal' in text
                                for text in texts),
                            [text for text in texts if text.strip()][:40])
            gate('before C305 retry after first-frame refusal')
            launcher.invoke()
            root.update()
            third_windows = journey_windows(root)
            self.assertEqual(len(third_windows), 1)
            third = third_windows[0]
            third.test_hooks['audio_backend'] = None
            self.assertEqual(created[-1].level, 'l1_3')
            self.assertEqual((created[-1].walker.x, created[-1].walker.y),
                             (3354, 643))
            self.assertIsNone(created[-1].view)
            gate('before C305 third Kotar')
            _choose_actor(third, 'P1_Kotar')
            act(third, 'Go to selected actor')
            wait_page(third, 16546)
            self.assertEqual(created[-1].view['phrase_key'], 16546)
            artifact = {
                'old_timer_cancelled': True,
                'closed_no_advance': True,
                'reopen_count': 1,
                'fresh_level': created[1].level,
                'fresh_xy': [created[1].walker.x, created[1].walker.y],
                'old_child_views_gone': True,
                'stale_marker_history_scoped': True,
                'live_second_attempt_blocked': True,
                'first_frame_refused': True,
                'retry_fresh_level': created[2].level,
                'retry_fresh_xy': [created[2].walker.x, created[2].walker.y],
                'retry_kotar_page': 16546,
                'held_bytes_unchanged': True,
            }
            with open(os.path.join(out_dir, 'c305-reentry.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            third.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c306_dismiss_offer_retention(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C306 dismiss recovery')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C306 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C306 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def image_hash():
                import hashlib
                from PIL import ImageTk
                return hashlib.sha256(
                    ImageTk.getimage(panel.winfo_children()[0].image)
                    .convert('RGBA').tobytes()).hexdigest()

            gate('before C306 Kotar actor')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            pick(13649)
            wait_page(12711)
            pick(15021)
            wait_page(15151)
            page_before = created[0].view['phrase_key']
            controls_before = [str(child.cget('text'))
                               for child in reply_buttons(panel)]
            photo_before = image_hash()
            progress_before = progress()
            text_before = status()

            real_compose = input_play.compose
            fault = {'count': 0}

            def fail_dismiss_compose(*args, **kwargs):
                if fault['count'] == 0:
                    fault['count'] += 1
                    input_play.compose = real_compose
                    raise OSError('injected C306 dismiss compose refusal')
                return real_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_dismiss_compose):
                try:
                    find_button(panel, 'Dismiss').invoke()
                except Exception:
                    pass
            self.assertIs(input_play.compose, real_compose)
            self.assertEqual(fault['count'], 1)
            prefix_status = status()
            prefix_view = created[0].view
            with open(os.path.join(out_dir, 'c306-prefix.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'page': page_before,
                           'status': prefix_status,
                           'view_after_fault': (None if prefix_view is None
                                                else prefix_view['phrase_key']),
                           'buttons_retained': [child.winfo_id()
                                                for child in reply_buttons(panel)],
                           'photo_unchanged': image_hash() == photo_before,
                           'progress_unchanged': progress() == progress_before},
                          stream, ensure_ascii=False, sort_keys=True, indent=2)
                stream.write('\n')
            self.assertIsNotNone(prefix_view)
            self.assertEqual(prefix_view['phrase_key'], 15151)
            self.assertEqual(image_hash(), photo_before)
            self.assertEqual([str(child.cget('text'))
                              for child in reply_buttons(panel)],
                             controls_before)
            self.assertIn('Journey dismiss refused', prefix_status)
            self.assertIn('injected C306 dismiss compose refusal',
                          prefix_status)
            self.assertEqual(progress(), progress_before)

            # Same Dismiss retries on the retained offer and clears once.
            act('Dismiss')
            self.assertIsNone(created[0].view)
            self.assertIn('Journey dismissed', status())
            self.assertEqual(created[0].committed,
                             progress_before['committed_overrides'])
            self.assertEqual(progress()['current_owner'],
                             progress_before['current_owner'])
            retained_frame = image_hash()
            act('Dismiss')
            self.assertIn('Journey dismiss refused: no page is open', status())
            self.assertEqual(image_hash(), retained_frame)

            # A fresh session on the same panel still offers usable Kotar
            # play; the dismissed terminal Kotar_povtor state has no page.
            act('Restart')
            self.assertEqual(created[0].level, 'l1_3')
            self.assertIsNone(created[0].view)
            gate('before C306 fresh Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            self.assertEqual(created[0].view['phrase_key'], 16546)
            fresh_page = created[0].view['phrase_key']
            pick(13649)
            self.assertIsNotNone(created[0].view)
            artifact = {
                'fault_page': page_before,
                'prefix_view_retained': 15151,
                'prefix_status': prefix_status,
                'prefix_photo_unchanged': True,
                'prefix_progress_unchanged': True,
                'retry_dismissed': True,
                'retry_no_authored_effects':
                    created[0].committed ==
                    progress_before['committed_overrides'],
                'second_dismiss_refused': True,
                'discarded_terminal_state_requires_restart': True,
                'fresh_page': fresh_page,
                'fresh_reply_page': created[0].view['phrase_key'],
            }
            with open(os.path.join(out_dir, 'c306-dismiss.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c307_nearby_first_frame(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C307 nearby first frame')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C307 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C307 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def frame_hash():
                import hashlib
                from PIL import ImageTk
                return hashlib.sha256(
                    ImageTk.getimage(panel.winfo_children()[0].image)
                    .convert('RGBA').tobytes()).hexdigest()

            self.assertEqual(created[0].level, 'l1_3')
            start_xy = [created[0].walker.x, created[0].walker.y]
            self.assertEqual(start_xy, [3354, 643])
            frame_before = frame_hash()
            progress_before = progress()
            controls_before = [str(child.cget('text'))
                               for child in reply_buttons(panel)]

            real_compose = input_play.compose
            fault = {'count': 0}

            def fail_open_compose(*args, **kwargs):
                if fault['count'] == 0:
                    fault['count'] += 1
                    input_play.compose = real_compose
                    raise OSError('injected C307 nearby compose refusal')
                return real_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_open_compose):
                try:
                    find_button(panel, 'Open / nearest speaker').invoke()
                except Exception:
                    pass
            self.assertIs(input_play.compose, real_compose)
            self.assertEqual(fault['count'], 1)
            prefix_status = status()
            prefix_view = created[0].view
            prefix_controls = reply_buttons(panel)
            with open(os.path.join(out_dir, 'c307-prefix.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'view_after_fault': (None if prefix_view is None
                                                else prefix_view['phrase_key']),
                           'status': prefix_status,
                           'button_count': len(prefix_controls),
                           'frame_refused': frame_hash() != frame_before,
                           'walker': [created[0].walker.x, created[0].walker.y],
                           'progress_changed': progress() != progress_before},
                          stream, ensure_ascii=False, sort_keys=True, indent=2)
                stream.write('\n')
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].walker.x, start_xy[0])
            self.assertEqual(created[0].walker.y, start_xy[1])
            self.assertEqual([str(child.cget('text'))
                              for child in reply_buttons(panel)],
                             controls_before)
            self.assertIn('Journey refused', prefix_status)
            self.assertIn('nearby page was not opened', prefix_status)
            self.assertEqual(progress(), progress_before)
            recovered_frame = frame_hash()

            # Same button, same panel, no Restart: a real new open.
            act('Open / nearest speaker')
            wait_page(16546)
            self.assertEqual(created[0].view['phrase_key'], 16546)
            self.assertTrue(reply_buttons(panel))
            self.assertNotEqual(frame_hash(), recovered_frame)
            pick(13649)
            self.assertIsNotNone(created[0].view)
            self.assertEqual(created[0].view['phrase_key'], 12711)

            # Existing Return binding on the supported fresh route. This is a
            # gated generated Tk event, not a physical-input proof.
            act('Dismiss')
            self.assertIsNone(created[0].view)
            act('Restart')
            self.assertEqual(created[0].level, 'l1_3')
            gate('before C307 Return event')
            panel.event_generate('<KeyPress-Return>')
            panel.update()
            wait_page(16546)
            self.assertEqual(created[0].view['phrase_key'], 16546)
            artifact = {
                'prefix_view': (None if prefix_view is None
                                else prefix_view['phrase_key']),
                'prefix_status': prefix_status,
                'prefix_walker_unchanged': True,
                'prefix_progress_unchanged': True,
                'retry_page': 16546,
                'retry_reply_page': 12711,
                'return_page': 16546,
                'return_generated_event': True,
            }
            with open(os.path.join(out_dir, 'c307-nearby.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c308_reunion_first_frame(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C308 reunion first frame')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C308 companion journey')
            find_button(root, 'Open l2_2_1').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C308 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def frame_hash():
                import hashlib
                from PIL import ImageTk
                return hashlib.sha256(
                    ImageTk.getimage(panel.winfo_children()[0].image)
                    .convert('RGBA').tobytes()).hexdigest()

            # Earn the removal through the exercised C268 route.
            gate('before C308 Zemfira')
            _choose_actor(panel, 'L2_1.P143_Zemfira')
            act('Go to selected actor')
            wait_page(886)
            pick(4391)
            wait_page(4394)
            pick(4462)
            wait_page(4512)
            pick(568)
            self.assertIsNone(created[0].view)
            gate('before C308 removal branch')
            act('Open / nearest speaker')
            wait_page(886)
            pick(6645)
            wait_page(899)
            pick(900)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].party.members, ())
            self.assertEqual(created[0].party_result, 3.0)
            self.assertEqual(created[0].policy_state.stored(),
                             {'policies': {'L2_1.P143_Zemfira': 0},
                              'flags': {'L2_1.P143_Zemfira': 1}})
            removed = progress()
            removed_xy = [created[0].walker.x, created[0].walker.y]
            arrival_frame = frame_hash()
            self.assertIsNone(created[0].view)

            # Select the actual current actor and use Go, not nearby Open.
            gate('before C308 reunion actor selection')
            _choose_actor(panel, 'L2_1.P143_Zemfira')
            self.assertIsNotNone(getattr(panel, 'journey_actor_choice', None))
            real_compose = input_play.compose
            fault = {'count': 0}

            def fail_reunion_compose(*args, **kwargs):
                if (fault['count'] == 0
                        and created[0].view is not None):
                    fault['count'] += 1
                    input_play.compose = real_compose
                    raise OSError('injected C308 reunion first-frame refusal')
                return real_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_reunion_compose):
                try:
                    find_button(panel, 'Go to selected actor').invoke()
                except Exception:
                    pass
            self.assertIs(input_play.compose, real_compose)
            self.assertEqual(fault['count'], 1)
            prefix_status = status()
            prefix_view = created[0].view
            prefix_motion = getattr(panel, 'journey_motion', None)
            with open(os.path.join(out_dir, 'c308-prefix.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump({'view_after_fault': (None if prefix_view is None
                                                else prefix_view['phrase_key']),
                           'status': prefix_status,
                           'roster': list(created[0].party.members),
                           'result': created[0].party_result,
                           'committed': created[0].committed,
                           'policy': created[0].policy_state.stored(),
                           'xy': [created[0].walker.x, created[0].walker.y],
                           'events': (prefix_motion or {}).get('events'),
                           'progress_changed': progress() != removed},
                          stream, ensure_ascii=False, sort_keys=True, indent=2)
                stream.write('\n')
            self.assertEqual(created[0].party.members, ())
            self.assertEqual(created[0].party_result, 3.0)
            self.assertEqual(created[0].committed.get('HeroHasParty'), None)
            self.assertEqual(progress(), removed)
            self.assertIsNone(created[0].view)
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             removed_xy)
            self.assertEqual(frame_hash(), arrival_frame)
            self.assertIs(prefix_motion, getattr(panel, 'journey_motion', None))
            self.assertIsNone(prefix_motion.get('after_id'))
            events = [event['event'] for event in prefix_motion.get('events', [])]
            self.assertNotIn('actor_opened', events)
            self.assertIn('arrival_refused', events)
            self.assertIn('Journey actor (PORT_ONLY) page preparation refused',
                          prefix_status)

            # Same Go, same panel, no Restart/Load/reselection.
            gate('before C308 reunion retry')
            find_button(panel, 'Go to selected actor').invoke()
            panel.update()
            wait_page(15090)
            self.assertEqual(created[0].view['phrase_key'], 15090)
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(created[0].party_result, 2.0)
            self.assertEqual(created[0].committed.get('HeroHasParty'), 2.0)
            opened_events = [event['event']
                             for event in panel.journey_motion.get('events', [])]
            self.assertEqual(opened_events.count('actor_opened'), 1)
            pick(15088)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('L23_zevfira_povtor'),
                             10.0)
            self.assertEqual(created[0].party.members,
                             ('L2_1.P143_Zemfira',))
            self.assertEqual(created[0].party_result, 2.0)
            artifact = {
                'prefix_view': (None if prefix_view is None
                                else prefix_view['phrase_key']),
                'prefix_status': prefix_status,
                'removed_roster': [],
                'removed_result': 3.0,
                'prefix_xy_unchanged': True,
                'prefix_frame_unchanged': True,
                'prefix_no_actor_opened': True,
                'retry_page': 15090,
                'retry_roster': list(created[0].party.members),
                'retry_result': created[0].party_result,
                'retry_heroparty': created[0].committed.get('HeroHasParty'),
                'close_reply': 15088,
                'close_povtor': created[0].committed.get(
                    'L23_zevfira_povtor'),
            }
            with open(os.path.join(out_dir, 'c308-reunion.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c309_midroute_timer(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C309_SCHEMA16_DOC')
        if not path:
            self.skipTest('C309_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C309 mid-route timer')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C309 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C309 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            before_progress = progress()
            gate('before C309 priest selection')
            _choose_actor(panel, 'P741_priest1')

            real_after = panel.after
            after_ids = []

            def after_with_fault(delay, callback, *args):
                if delay == 1200:
                    if after_ids:
                        panel.after = real_after
                        raise RuntimeError(
                            'injected C309 next timer registration failure')
                    after_id = real_after(delay, callback, *args)
                    after_ids.append(after_id)
                    return after_id
                return real_after(delay, callback, *args)

            panel.after = after_with_fault
            try:
                gate('before C309 priest Go')
                find_button(panel, 'Go to selected actor').invoke()
                deadline = time.monotonic() + 15.0
                while (time.monotonic() < deadline
                       and (panel.journey_motion or {}).get('state') != 'STOPPED'):
                    panel.update()
                    time.sleep(0.02)
            finally:
                panel.after = real_after
            motion = panel.journey_motion
            if motion['state'] != 'STOPPED':
                with open(os.path.join(out_dir, 'c309-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'state': motion['state'],
                               'index': motion['index'],
                               'after_id': motion.get('after_id'),
                               'fault_status': fault_status,
                               'view': (None if created[0].view is None else
                                        created[0].view['phrase_key']),
                               'events': motion.get('events')}, stream,
                              ensure_ascii=False, sort_keys=True, indent=2)
                    stream.write('\n')
            self.assertEqual(motion['state'], 'STOPPED')
            self.assertGreater(motion['index'], 0)
            self.assertLess(motion['index'], len(motion['steps']))
            self.assertIsNone(motion['after_id'])
            fault_status = status()
            self.assertIn('refused scheduling', fault_status)
            self.assertIn('injected C309 next timer registration failure',
                          fault_status)
            self.assertIsNone(created[0].view)
            self.assertEqual([event['event']
                              for event in motion.get('events', [])]
                             .count('actor_opened'), 0)
            fault_progress = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(fault_progress.get(key),
                                 before_progress.get(key), key)
            presented_xy = [created[0].walker.x, created[0].walker.y]
            presented_index = motion['index']
            self.assertEqual([event['xy'] for event in motion.get('events', [])
                              if event.get('event') == 'step'][-1],
                             presented_xy)
            self.assertTrue(after_ids)
            with self.assertRaises(tkinter.TclError):
                root.tk.call('after', 'info', after_ids[0])
            time.sleep(1.6)
            panel.update()
            self.assertEqual(motion['index'], presented_index)
            self.assertEqual(motion['state'], 'STOPPED')

            # Same Go on the held panel replans from the presented position.
            gate('before C309 priest retry')
            find_button(panel, 'Go to selected actor').invoke()
            panel.update()
            wait_page(5224)
            self.assertEqual(created[0].view['phrase_key'], 5224)
            pick(568)
            self.assertIsNone(created[0].view)
            after_progress = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_progress.get(key),
                                 before_progress.get(key), key)
            self.assertGreaterEqual(motion['index'], presented_index)
            artifact = {
                'presented_index': presented_index,
                'presented_xy': presented_xy,
                'stopped_after_id': None,
                'expired_timer_id': after_ids[0],
                'fault_status': fault_status,
                'retry_page': 5224,
                'retry_reply': 568,
                'retry_no_stale_advance': motion['index'] == presented_index,
                'owner_unchanged': True,
                'earned_progress_unchanged': True,
            }
            with open(os.path.join(out_dir, 'c309-midroute.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c310_map_exit_select(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C310 map exit select')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def exit_combo(panel):
            def walk(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if values and any('executable' in value
                                          for value in values):
                            return child
                    found = walk(child)
                    if found is not None:
                        return found
                return None
            return walk(panel)

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C310 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def wait_page(page, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_level(level, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline and created[0].level != level:
                    panel.update()
                    time.sleep(0.02)
                self.fail('level %r not reached: %r'
                          % (level, status())) if created[0].level != level else None

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C310 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def marker(script):
                return next(item for item in panel.journey_markers
                            if item.get('kind') == 'exit'
                            and item.get('script') == script)

            def exposed_point(item):
                box = item['box']
                others = [other['box'] for other in panel.journey_markers
                          if other is not item]
                for px in range(box[0], box[2] + 1):
                    for py in range(box[1], box[3] + 1):
                        if not any(other[0] <= px <= other[2]
                                   and other[1] <= py <= other[3]
                                   for other in others):
                            return px, py
                return (box[0] + box[2]) // 2, (box[1] + box[3]) // 2

            def click(item, button=1):
                label = panel.winfo_children()[0]
                ox = max(0, (label.winfo_width() - label.image.width()) // 2)
                oy = max(0, (label.winfo_height() - label.image.height()) // 2)
                px, py = exposed_point(item)
                gate('before C310 marker click')
                label.event_generate('<Button-%d>' % button,
                                     x=ox + px, y=oy + py)
                panel.update()

            # Earn Kotar through offered replies.
            gate('before C310 Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)
            earned = progress()
            earned_xy = [created[0].walker.x, created[0].walker.y]
            self.assertEqual(created[0].level, 'l1_3')

            exit_marker = marker('tg_exit_L1_2.scr')
            motion_before = getattr(panel, 'journey_motion', None)
            prior_choice = getattr(panel, 'journey_exit_choice', None)
            real_rows = created[0].exit_rows

            # A refused row read selects nothing and retains the prior choice.
            def fail_rows():
                created[0].exit_rows = real_rows
                raise OSError('injected C310 exit row refusal')
            created[0].exit_rows = fail_rows
            try:
                click(exit_marker, button=3)
            finally:
                created[0].exit_rows = real_rows
            self.assertIn('Journey marker select refused', status())
            self.assertEqual(getattr(panel, 'journey_exit_choice'),
                             prior_choice)
            self.assertEqual(created[0].level, 'l1_3')

            # The selector is built from the same validated row set; a second
            # fallible read would make this call count 2 and fail.
            reads = {'count': 0}
            def rows_once_then_refuse():
                reads['count'] += 1
                if reads['count'] > 1:
                    raise OSError('injected C310 second row refusal')
                return real_rows()
            created[0].exit_rows = rows_once_then_refuse
            try:
                click(exit_marker, button=3)
            finally:
                created[0].exit_rows = real_rows
            self.assertEqual(reads['count'], 1)
            selected = getattr(panel, 'journey_exit_choice', None)
            self.assertIsNotNone(selected)
            self.assertEqual(selected['script'], 'tg_exit_L1_2.scr')
            self.assertEqual(selected['target'], 'L1_2')
            self.assertEqual(selected['entry_token'], 'L1_2_e_L1_3')
            self.assertEqual(tuple(selected['command']), (
                'exit-select', 'tg_exit_L1_2.scr', 28, 2935))
            combo = exit_combo(panel)
            self.assertGreaterEqual(combo.current(), 0)
            self.assertIn('tg_exit_L1_2.scr', combo.get())
            selected_selector_index = combo.current()
            selected_selector_value = combo.get()
            self.assertIn('Journey exit selected', status())
            self.assertIs(getattr(panel, 'journey_motion', None), motion_before)
            self.assertEqual(created[0].level, 'l1_3')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             earned_xy)
            self.assertEqual(progress(), earned)

            # Repeated selection remains selection-only.
            click(exit_marker, button=3)
            self.assertEqual(getattr(panel, 'journey_exit_choice'), selected)
            self.assertEqual(created[0].level, 'l1_3')

            # An invalid hit retains the prior choice and starts nothing.
            label = panel.winfo_children()[0]
            gate('before C310 invalid select')
            label.event_generate('<Button-3>', x=1, y=1)
            panel.update()
            self.assertIn('Journey marker select refused', status())
            self.assertEqual(getattr(panel, 'journey_exit_choice'), selected)
            self.assertIs(getattr(panel, 'journey_motion', None), motion_before)
            self.assertEqual(created[0].level, 'l1_3')

            # The existing explicit Take consumes exactly this selection.
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].level, 'l1_2')
            arrival = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(arrival.get(key), earned.get(key), key)
            gate('before C310 priest')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            after_priest = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_priest.get(key), earned.get(key), key)

            # Left-click still schedules the existing approach; stop it.
            l12_marker = marker('tg_exit_L1_1.scr')
            click(l12_marker, button=1)
            deadline = time.monotonic() + 10.0
            while (time.monotonic() < deadline
                   and (getattr(panel, 'journey_motion', None) or
                        {}).get('state') != 'MOVING'):
                panel.update()
                time.sleep(0.02)
            moving = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(moving)
            self.assertEqual(moving['state'], 'MOVING')
            before_index = moving['index']
            deadline = time.monotonic() + 10.0
            while (time.monotonic() < deadline
                   and moving['index'] <= before_index):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(moving['index'], before_index)
            self.assertEqual(created[0].level, 'l1_2')
            act('Stop')
            self.assertEqual(moving['state'], 'STOPPED')

            artifact = {
                'selected_script': selected['script'],
                'selected_target': selected['target'],
                'selected_entry': selected['entry_token'],
                'selected_command': list(selected['command']),
                'selector_index': selected_selector_index,
                'selector_value': selected_selector_value,
                'selection_no_motion': True,
                'invalid_hit_retained_choice': True,
                'row_refusal_retained_choice': True,
                'selector_single_row_read': reads['count'],
                'take_destination': 'l1_2',
                'priest_page': 5224,
                'priest_reply': 568,
                'earned_progress_preserved': True,
                'left_click_scheduled_approach': True,
                'left_click_positive_step': True,
            }
            with open(os.path.join(out_dir, 'c310-exit-select.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.update()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c311_arrival_row_refusal(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C311_SCHEMA16_DOC')
        if not path:
            self.skipTest('C311_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C311 arrival recovery')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C311 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                if created[0].level != level:
                    self.fail('level %r not reached: %r motion=%r'
                              % (level, status(),
                                 (panel.journey_motion or {}).get('events')))

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C311 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def frame_digest():
                photo = panel.winfo_children()[0].image
                data = ImageTk.getimage(photo).convert('RGBA').tobytes()
                return hashlib.sha256(data).hexdigest()

            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            if os.environ.get('C311_NORMAL') == '1':
                act('Approach selected exit')
                deadline = time.monotonic() + 90.0
                while (time.monotonic() < deadline
                       and created[0].level != 'l1_1'):
                    panel.update()
                    time.sleep(0.02)
                self.assertEqual(created[0].level, 'l1_1')
                motion = panel.journey_motion
                self.assertEqual(motion['kind'], 'exit')
                self.assertGreater(motion['index'], 0)
                handoffs = [event for event in motion['events']
                            if event['event'] == 'exit_handoff']
                self.assertEqual(len(handoffs), 1)
                artifact = {'mode': 'normal', 'handoffs': len(handoffs),
                            'index': motion['index'],
                            'level': created[0].level,
                            'events': [event['event']
                                       for event in motion['events']]}
                with open(os.path.join(out_dir, 'c311-normal.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(artifact, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return

            # Run the actual Approach to its final presented source frame,
            # then fail only the arrival revalidation read in
            # journey_finish_exit.
            gate('before C311 approach')
            act('Approach selected exit')
            token = panel.journey_motion
            self.assertIsNotNone(token)
            self.assertEqual(token['kind'], 'exit')
            fault = {'count': 0}
            real_exit_rows = created[0].exit_rows

            def refusing_rows():
                caller = sys._getframe(1).f_code.co_name
                if caller == 'journey_finish_exit' and fault['count'] == 0:
                    fault['count'] += 1
                    created[0].exit_rows = real_exit_rows
                    fault['state'] = token['state']
                    fault['index'] = token['index']
                    fault['after'] = token['after_id']
                    fault['xy'] = [created[0].walker.x, created[0].walker.y]
                    fault['level'] = created[0].level
                    fault['view'] = created[0].view
                    fault['selection'] = getattr(panel,
                                                  'journey_exit_choice', None)
                    fault['progress'] = progress()
                    try:
                        fault['frame'] = frame_digest()
                    except Exception as exc:
                        fault['frame'] = None
                        fault['frame_error'] = str(exc)
                    raise OSError('injected C311 arrival exit-row refusal')
                return real_exit_rows()

            callback_errors = []
            old_report = root.report_callback_exception
            root.report_callback_exception = (
                lambda exc, value, traceback: callback_errors.append(str(value)))
            created[0].exit_rows = refusing_rows
            try:
                deadline = time.monotonic() + 90.0
                while fault['count'] == 0 and time.monotonic() < deadline:
                    panel.update()
                    time.sleep(0.02)
            finally:
                created[0].exit_rows = real_exit_rows
            self.assertEqual(fault['count'], 1)
            self.assertGreater(fault['index'], 0)
            self.assertEqual(fault['index'], len(token['steps']))
            self.assertEqual(fault['level'], 'l1_2')
            self.assertIsNone(fault['view'])
            expired = fault['after']
            if os.environ.get('C311_PREFIX') == '1':
                prefix = {
                    'state': fault['state'], 'index': fault['index'],
                    'after_id': fault['after'],
                    'level': fault['level'], 'xy': fault['xy'],
                    'status': status(),
                    'callback_errors': callback_errors,
                    'selection': fault['selection'],
                }
                with open(os.path.join(out_dir, 'c311-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return

            self.assertLess(fault['index'], len(token['steps']) + 1)
            self.assertEqual(token['state'], 'STOPPED')
            self.assertIsNone(token['after_id'])
            self.assertEqual(callback_errors, [])
            fault_status = status()
            self.assertIn('arrival exit read refused', fault_status)
            self.assertIn('injected C311 arrival exit-row refusal',
                          fault_status)
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             fault['xy'])
            self.assertEqual(getattr(panel, 'journey_exit_choice'),
                             fault['selection'])
            self.assertEqual(frame_digest(), fault['frame'])
            refusal_progress = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(refusal_progress.get(key),
                                 fault['progress'].get(key), key)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].level, 'l1_2')
            if expired is not None:
                with self.assertRaises(tkinter.TclError):
                    root.tk.call('after', 'info', expired)

            # The same Approach in the held panel consumes the same choice;
            # no Stop, reselection, Take, movement, Load or Restart.
            gate('before C311 retry approach')
            act('Approach selected exit')
            wait_level('l1_1')
            self.assertEqual(created[0].level, 'l1_1')
            motion = panel.journey_motion
            handoffs = [event for event in motion['events']
                        if event['event'] == 'exit_handoff']
            self.assertEqual(len(handoffs), 1)
            arrival = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(arrival.get(key), refusal_progress.get(key), key)

            gate('before C311 guardian')
            _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
            act('Go to selected actor')
            wait_page(2237)
            self.assertEqual(created[0].view['phrase_key'], 2237)
            pick(2238)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('CryindgGuard_povtor'),
                             3.0)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)

            artifact = {
                'mode': 'refused-retry',
                'presented_index': fault['index'],
                'presented_xy': fault['xy'],
                'expired_after_id': expired,
                'stopped_after_id': token['after_id'],
                'fault_status': fault_status,
                'frame_retained': True,
                'handoffs': len(handoffs),
                'destination_level': created[0].level,
                'guardian_page': 2237,
                'guardian_reply': 2238,
                'guardian_povtor': created[0].committed.get(
                    'CryindgGuard_povtor'),
                'earned_progress_preserved': True,
                'callback_errors': callback_errors,
            }
            with open(os.path.join(out_dir, 'c311-arrival.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c312_destination_frame_publication(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C312 destination publication')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def combo(panel, marker):
            def walk(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if any(marker in value for value in values):
                            return child
                    found = walk(child)
                    if found is not None:
                        return found
                return None
            return walk(panel)

        def marker_point(panel, item):
            box = item['box']
            others = [other['box'] for other in panel.journey_markers
                      if other is not item]
            for px in range(box[0], box[2] + 1):
                for py in range(box[1], box[3] + 1):
                    if not any(other[0] <= px <= other[2]
                               and other[1] <= py <= other[3]
                               for other in others):
                        return px, py
            return (box[0] + box[2]) // 2, (box[1] + box[3]) // 2

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C312 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def frame_digest():
                photo = panel.winfo_children()[0].image
                data = ImageTk.getimage(photo).convert('RGBA').tobytes()
                return hashlib.sha256(data).hexdigest()

            def marker_rows():
                return [(item.get('kind'), item.get('script'),
                         item.get('person_id'), item.get('position'))
                        for item in panel.journey_markers]

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                if created[0].level != level:
                    self.fail('level %r not reached: %r' % (level, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C312 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def click_marker(item):
                label = panel.winfo_children()[0]
                ox = max(0, (label.winfo_width() - label.image.width()) // 2)
                oy = max(0, (label.winfo_height() - label.image.height()) // 2)
                px, py = marker_point(panel, item)
                gate('before C312 marker click')
                label.event_generate('<Button-1>', x=ox + px, y=oy + py)
                panel.update()

            # Earn Kotar farewell through offered replies.
            gate('before C312 Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)

            # Select the current authored exit; no travel yet.
            gate('before C312 exit selection')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            self.assertEqual(created[0].level, 'l1_3')
            source = {
                'frame': frame_digest(),
                'markers': marker_rows(),
                'marker_level': getattr(panel, 'journey_marker_level',
                                        'l1_3'),
                'exit_values': tuple(combo(panel, 'executable')['values']),
                'exit_index': combo(panel, 'executable').current(),
                'exit_value': combo(panel, 'executable').get(),
                'actor_values': tuple(combo(panel, 'P1_Kotar')['values'])
                if combo(panel, 'P1_Kotar') else (),
                'exit_choice': getattr(panel, 'journey_exit_choice', None),
                'actor_choice': getattr(panel, 'journey_actor_choice', None),
                'progress': progress(),
                'xy': [created[0].walker.x, created[0].walker.y],
            }
            source['markers'] = list(source['markers'])
            fault = {'count': 0}
            real_photo = ImageTk.PhotoImage

            def refusing_photo(*args, **kwargs):
                if created[0].level == 'l1_2' and fault['count'] == 0:
                    fault['count'] += 1
                    fault['candidate_exits'] = [
                        (row['script'], row['target'], row['entry_token'])
                        for row in created[0].exit_rows()]
                    fault['candidate_speakers'] = [
                        (row['person_id'], list(row['position']))
                        for row in created[0].speaker_rows()]
                    fault['during'] = {
                        'frame': frame_digest(),
                        'markers': marker_rows(),
                        'marker_level': getattr(
                            panel, 'journey_marker_level', None),
                        'level': created[0].level,
                        'xy': [created[0].walker.x, created[0].walker.y],
                    }
                    ImageTk.PhotoImage = real_photo
                    raise OSError('injected C312 destination photo refusal')
                return real_photo(*args, **kwargs)

            callback_errors = []
            old_report = root.report_callback_exception
            root.report_callback_exception = (
                lambda exc, value, traceback: callback_errors.append(str(value)))
            ImageTk.PhotoImage = refusing_photo
            try:
                act('Take selected exit')
            finally:
                ImageTk.PhotoImage = real_photo
            self.assertEqual(fault['count'], 1)
            if os.environ.get('C312_PREFIX') == '1':
                prefix = {
                    'session_level': created[0].level,
                    'marker_level_attr': getattr(
                        panel, 'journey_marker_level', None),
                    'markers': marker_rows(),
                    'frame_source': source['frame'],
                    'frame_after': frame_digest(),
                    'exit_values': [str(value) for value in
                                    combo(panel, 'executable')['values']],
                    'status': status(),
                }
                with open(os.path.join(out_dir, 'c312-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertEqual(fault['during']['level'], 'l1_2')
            self.assertEqual(created[0].level, 'l1_3')
            self.assertIn(('tg_exit_L1_1.scr', 'L1_1', 'L1_1_e_L1_2'),
                          fault['candidate_exits'])
            self.assertFalse(any(entry[0] == 'tg_exit_L1_2.scr'
                                 for entry in fault['candidate_exits']))
            priest_candidate = next(
                entry for entry in fault['candidate_speakers']
                if entry[0] == 'L0.P741_priest1')
            self.assertTrue(priest_candidate[1])
            refusal_status = status()
            self.assertIn('Journey exit refused', refusal_status)
            self.assertIn('injected C312 destination photo refusal',
                          refusal_status)
            self.assertEqual(callback_errors, [])
            self.assertEqual(frame_digest(), source['frame'])
            self.assertEqual(marker_rows(), source['markers'])
            self.assertEqual(panel.journey_marker_level, 'l1_3')
            self.assertEqual(tuple(combo(panel, 'executable')['values']),
                             source['exit_values'])
            self.assertEqual(combo(panel, 'executable').current(),
                             source['exit_index'])
            self.assertEqual(combo(panel, 'executable').get(),
                             source['exit_value'])
            if combo(panel, 'P1_Kotar'):
                self.assertEqual(tuple(combo(panel, 'P1_Kotar')['values']),
                                 source['actor_values'])
            self.assertEqual(getattr(panel, 'journey_exit_choice'),
                             source['exit_choice'])
            self.assertEqual(getattr(panel, 'journey_actor_choice'),
                             source['actor_choice'])
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             source['xy'])
            refusal_progress = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(refusal_progress.get(key),
                                 source['progress'].get(key), key)
            self.assertIsNone(created[0].view)

            # Retry the same selection; destination frame, hits and selectors
            # must publish together.
            gate('before C312 retry take')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].level, 'l1_2')
            destination_frame = frame_digest()
            self.assertNotEqual(destination_frame, source['frame'])
            self.assertEqual(panel.journey_marker_level, 'l1_2')
            destination_markers = marker_rows()
            self.assertTrue(any(script == 'tg_exit_L1_1.scr'
                                for _kind, script, _person, _pos
                                in destination_markers))
            self.assertFalse(any(script == 'tg_exit_L1_2.scr'
                                 for _kind, script, _person, _pos
                                 in destination_markers))
            exit_values = [str(value)
                           for value in combo(panel, 'executable')['values']]
            self.assertFalse(any('tg_exit_L1_2.scr' in value
                                 for value in exit_values))
            self.assertTrue(any('tg_exit_L1_1.scr' in value
                                for value in exit_values))
            actor_values = [str(value)
                            for value in combo(panel,
                                               'P741_priest1')['values']]
            self.assertTrue(any('P741_priest1' in value
                                for value in actor_values))

            # The published priest marker drives actual dialogue.
            priest = next(item for item in panel.journey_markers
                          if item.get('kind') == 'actor'
                          and item.get('person_id') == 'L0.P741_priest1')
            click_marker(priest)
            wait_page(5224)
            self.assertEqual(created[0].view['phrase_key'], 5224)
            pick(568)
            self.assertIsNone(created[0].view)
            after_priest = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_priest.get(key),
                                 source['progress'].get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            # Unfaulted scheduled control on the shared publication path.
            gate('before C312 scheduled control')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            gate('before C312 scheduled approach')
            act('Approach selected exit')
            deadline = time.monotonic() + 30.0
            while (time.monotonic() < deadline
                   and created[0].level == 'l1_2'
                   and (panel.journey_motion or {}).get('state') != 'MOVING'):
                panel.update()
                time.sleep(0.02)
            self.assertEqual((panel.journey_motion or {}).get('state'),
                             'MOVING')
            moving = panel.journey_motion
            step_deadline = time.monotonic() + 30.0
            while (time.monotonic() < step_deadline
                   and moving['index'] < 1):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(moving['index'], 0)
            wait_level('l1_1')
            motion = panel.journey_motion
            handoffs = [event for event in motion['events']
                        if event['event'] == 'exit_handoff']
            self.assertEqual(len(handoffs), 1)
            self.assertEqual(panel.journey_marker_level, 'l1_1')
            self.assertTrue(panel.journey_markers)
            self.assertTrue(all(item.get('kind') in ('actor', 'exit')
                                for item in panel.journey_markers))
            current_scripts = {row['script'] for row in created[0].exit_rows()}
            final_exit_values = [str(value)
                                 for value in combo(panel,
                                                    'executable')['values']]
            self.assertFalse(any('tg_exit_L1_1.scr' in value
                                 for value in final_exit_values)
                             and 'tg_exit_L1_1.scr' not in current_scripts)

            artifact = {
                'candidate_exit': ['tg_exit_L1_1.scr', 'L1_1',
                                   'L1_1_e_L1_2'],
                'candidate_priest': ['L0.P741_priest1',
                                     list(priest_candidate[1])],
                'refusal_status': refusal_status,
                'source_frame_retained': True,
                'source_markers_retained': True,
                'source_selectors_retained': True,
                'destination_frame_changed': True,
                'destination_marker_level': 'l1_2',
                'destination_exit_rows_current': True,
                'destination_actor_rows_current': True,
                'priest_page': 5224,
                'priest_reply': 568,
                'earned_progress_preserved': True,
                'scheduled_handoffs': len(handoffs),
                'scheduled_level': created[0].level,
                'callback_errors': callback_errors,
            }
            with open(os.path.join(out_dir, 'c312-destination.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c313_marker_live_row_refusal(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C313 marker live-row refusal')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def combo(panel, marker):
            def walk(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'TCombobox':
                        values = [str(value) for value in child['values']]
                        if any(marker in value for value in values):
                            return child
                    found = walk(child)
                    if found is not None:
                        return found
                return None
            return walk(panel)

        def exposed_point(panel, item):
            box = item['box']
            others = [other['box'] for other in panel.journey_markers
                      if other is not item]
            for px in range(box[0], box[2] + 1):
                for py in range(box[1], box[3] + 1):
                    if not any(other[0] <= px <= other[2]
                               and other[1] <= py <= other[3]
                               for other in others):
                        return px, py
            return (box[0] + box[2]) // 2, (box[1] + box[3]) // 2

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C313 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None
            callback_errors = []
            root.report_callback_exception = (
                lambda exc, value, traceback: callback_errors.append(str(value)))

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def frame_digest():
                photo = panel.winfo_children()[0].image
                data = ImageTk.getimage(photo).convert('RGBA').tobytes()
                return hashlib.sha256(data).hexdigest()

            def marker_rows():
                return [(item.get('kind'), item.get('script'),
                         item.get('person_id'), item.get('position'))
                        for item in panel.journey_markers]

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                if created[0].level != level:
                    self.fail('level %r not reached: %r' % (level, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C313 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def click_marker(item, button=1):
                label = panel.winfo_children()[0]
                ox = max(0, (label.winfo_width() - label.image.width()) // 2)
                oy = max(0, (label.winfo_height() - label.image.height()) // 2)
                px, py = exposed_point(panel, item)
                gate('before C313 marker click')
                label.event_generate('<Button-%d>' % button,
                                     x=ox + px, y=oy + py)
                panel.update()

            def snapshot(label):
                exits = combo(panel, 'executable')
                actors = combo(panel, 'P741_priest1')
                return {
                    'frame': frame_digest(),
                    'markers': marker_rows(),
                    'marker_level': getattr(panel,
                                            'journey_marker_level', None),
                    'exit_values': tuple(exits['values']) if exits else (),
                    'exit_index': exits.current() if exits else -1,
                    'exit_value': exits.get() if exits else '',
                    'actor_values': tuple(actors['values']) if actors else (),
                    'actor_index': actors.current() if actors else -1,
                    'actor_value': actors.get() if actors else '',
                    'exit_choice': getattr(panel, 'journey_exit_choice', None),
                    'actor_choice': getattr(panel, 'journey_actor_choice', None),
                    'level': created[0].level,
                    'xy': [created[0].walker.x, created[0].walker.y],
                    'motion': getattr(panel, 'journey_motion', None),
                    'view': created[0].view,
                    'progress': progress(),
                    'label': label,
                }

            def assert_refusal(source, label):
                current = snapshot(label)
                self.assertEqual(current['frame'], source['frame'])
                self.assertEqual(current['markers'], source['markers'])
                self.assertEqual(current['marker_level'], source['marker_level'])
                for key in ('exit_values', 'exit_index', 'exit_value',
                            'actor_values', 'actor_index', 'actor_value',
                            'exit_choice', 'actor_choice', 'level', 'xy',
                            'motion'):
                    self.assertEqual(current[key], source[key], key)
                self.assertIsNone(current['view'])
                for key in ('current_owner', 'committed_overrides',
                            'quest_requests', 'calculated_diary',
                            'calculated_diary_rows'):
                    self.assertEqual(current['progress'].get(key),
                                     source['progress'].get(key), key)

            # Earn Kotar farewell, then Take to the installed l1_2 panel.
            gate('before C313 Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)
            gate('before C313 take')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].level, 'l1_2')

            # Actor marker: fail only the first speaker_rows read reached
            # directly from the left-click handler.
            gate('before C313 actor selection')
            _choose_actor(panel, 'P741_priest1')
            priest = next(item for item in panel.journey_markers
                          if item.get('kind') == 'actor'
                          and item.get('person_id') == 'L0.P741_priest1')
            actor_source = snapshot('actor-source')
            actor_fault = {'count': 0}
            real_speakers = created[0].speaker_rows

            def refusing_speakers():
                if (sys._getframe(1).f_code.co_name == 'journey_marker_click'
                        and actor_fault['count'] == 0):
                    actor_fault['count'] += 1
                    actor_fault['callback_errors'] = list(callback_errors)
                    actor_fault['status'] = status()
                    created[0].speaker_rows = real_speakers
                    raise OSError('injected C313 actor row refusal')
                return real_speakers()

            created[0].speaker_rows = refusing_speakers
            try:
                click_marker(priest)
            finally:
                created[0].speaker_rows = real_speakers
            self.assertEqual(actor_fault['count'], 1)
            if os.environ.get('C313_PREFIX') == '1':
                prefix = {'callback_errors': callback_errors,
                          'status': status(),
                          'level': created[0].level,
                          'frame': frame_digest()}
                with open(os.path.join(out_dir, 'c313-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertEqual(callback_errors, [])
            self.assertIn('Journey marker refused', status())
            self.assertIn('injected C313 actor row refusal', status())
            assert_refusal(actor_source, 'actor-source')
            gate('before C313 actor retry')
            click_marker(priest)
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            after_priest = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_priest.get(key),
                                 actor_source['progress'].get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            # Exit marker: fail only the first exit_rows read reached from
            # the left-click handler; the same click retries the approach.
            gate('before C313 exit selection')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            exit_marker = next(item for item in panel.journey_markers
                               if item.get('kind') == 'exit'
                               and item.get('script') == 'tg_exit_L1_1.scr')
            exit_source = snapshot('exit-source')
            exit_fault = {'count': 0}
            real_exits = created[0].exit_rows

            def refusing_exits():
                if (sys._getframe(1).f_code.co_name == 'journey_marker_click'
                        and exit_fault['count'] == 0):
                    exit_fault['count'] += 1
                    created[0].exit_rows = real_exits
                    raise OSError('injected C313 exit row refusal')
                return real_exits()

            created[0].exit_rows = refusing_exits
            try:
                click_marker(exit_marker)
            finally:
                created[0].exit_rows = real_exits
            self.assertEqual(exit_fault['count'], 1)
            self.assertEqual(callback_errors, [])
            self.assertIn('Journey marker refused', status())
            self.assertIn('injected C313 exit row refusal', status())
            assert_refusal(exit_source, 'exit-source')
            gate('before C313 exit retry')
            click_marker(exit_marker)
            deadline = time.monotonic() + 30.0
            while (time.monotonic() < deadline
                   and (getattr(panel, 'journey_motion', None) or {}
                        ).get('state') != 'MOVING'):
                panel.update()
                time.sleep(0.02)
            moving = panel.journey_motion
            self.assertIsNotNone(moving)
            self.assertEqual(moving['state'], 'MOVING')
            step_deadline = time.monotonic() + 30.0
            while time.monotonic() < step_deadline and moving['index'] < 1:
                panel.update()
                time.sleep(0.02)
            self.assertGreater(moving['index'], 0)
            gate('before C313 guardian travel')
            wait_level('l1_1')
            handoffs = [event for event in panel.journey_motion['events']
                        if event['event'] == 'exit_handoff']
            self.assertEqual(len(handoffs), 1)
            arrival = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(arrival.get(key),
                                 exit_source['progress'].get(key), key)
            self.assertEqual(getattr(panel, 'journey_marker_level'), 'l1_1')
            gate('before C313 guardian')
            _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
            act('Go to selected actor')
            wait_page(2237)
            pick(2238)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('CryindgGuard_povtor'),
                             3.0)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)

            artifact = {
                'actor_refusal_status': 'Journey marker refused: speaker '
                                        'rows unavailable',
                'actor_same_click_page': 5224,
                'actor_same_click_reply': 568,
                'actor_progress_preserved': True,
                'exit_refusal_status': 'Journey marker refused: exit rows '
                                       'unavailable',
                'exit_positive_steps': moving['index'] > 0,
                'exit_handoffs': len(handoffs),
                'exit_destination_level': created[0].level,
                'guardian_page': 2237,
                'guardian_reply': 2238,
                'guardian_povtor': created[0].committed.get(
                    'CryindgGuard_povtor'),
                'earned_progress_preserved': True,
                'frame_hits_selection_retained': True,
                'callback_errors': callback_errors,
            }
            with open(os.path.join(out_dir, 'c313-marker-recovery.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

class TestJourneyLaunchRefusal(unittest.TestCase):
    def test_launch_refusal_zero_effects(self):
        import subprocess
        script = os.path.join(ROOT, 'tests', 'journey_launch_refusal_probe.py')
        result = subprocess.run([sys.executable, script], cwd=ROOT,
                                capture_output=True, text=True, timeout=120)
        self.assertEqual(result.returncode, 0, result.stderr)
        record = json.loads(result.stdout.strip().splitlines()[-1])
        self.assertEqual(record, {'action': 0, 'capture': 0, 'focus': 0,
                                  'mainloop': 0, 'root_requests': 0,
                                  'roots': 0, 'state': 0, 'toplevel': 0})


    def test_zzzzzzzzzzzzzz_c314_bounded_exit_planning(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene, Player
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C314_SCHEMA16_DOC')
        if not path:
            self.skipTest('C314_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C314 bounded exit planning')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def exposed_point(panel, item):
            box = item['box']
            others = [other['box'] for other in panel.journey_markers
                      if other is not item]
            for px in range(box[0], box[2] + 1):
                for py in range(box[1], box[3] + 1):
                    if not any(other[0] <= px <= other[2]
                               and other[1] <= py <= other[3]
                               for other in others):
                        return px, py
            return (box[0] + box[2]) // 2, (box[1] + box[3]) // 2

        def anchors_for(session, row):
            point = list(row['point'])
            base_x = point[0] - ((point[0] - session.walker.x % Player.STEP)
                                 % Player.STEP)
            base_y = point[1] - ((point[1] - session.walker.y % Player.STEP)
                                 % Player.STEP)
            anchors = []
            for dx in range(-40, 41):
                for dy in range(-40, 41):
                    cx = base_x + dx * Player.STEP
                    cy = base_y + dy * Player.STEP
                    if (cx < 0 or cy < 0
                            or cx >= session.walk_scene.width
                            or cy >= session.walk_scene.height):
                        continue
                    anchors.append((abs(cx - point[0])
                                    + abs(cy - point[1]), cx, cy))
            return point, [row[1:] for row in sorted(anchors)]

        def legacy_plan(session, row):
            point, anchors = anchors_for(session, row)
            calls = 0
            started = time.perf_counter()
            for candidate_x, candidate_y in anchors:
                if session.walker.blocked(candidate_x, candidate_y):
                    continue
                calls += 1
                try:
                    plan = session._walk_plan_goal(
                        lambda px, py, cx=candidate_x, cy=candidate_y:
                        (px, py) == (cx, cy),
                        'exit:%s' % row['target'],
                        (candidate_x // 12, candidate_y // 9))
                except Exception:
                    continue
                return {'plan': plan, 'calls': calls,
                        'seconds': time.perf_counter() - started,
                        'point': point}
            return {'plan': None, 'calls': calls,
                    'seconds': time.perf_counter() - started, 'point': point}

        def new_plan(session, row):
            _point, anchors = anchors_for(session, row)
            started = time.perf_counter()
            try:
                plan = session._walk_plan_candidates(
                    anchors, 'exit:%s' % row['target'])
                return {'plan': plan, 'error': None,
                        'seconds': time.perf_counter() - started}
            except Exception as exc:
                return {'plan': None, 'error': str(exc),
                        'seconds': time.perf_counter() - started}

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C314 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                if created[0].level != level:
                    self.fail('level %r not reached: %r'
                              % (level, status()))

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C314 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def click_marker(item):
                label = panel.winfo_children()[0]
                ox = max(0, (label.winfo_width() - label.image.width()) // 2)
                oy = max(0, (label.winfo_height() - label.image.height()) // 2)
                px, py = exposed_point(panel, item)
                gate('before C314 marker click')
                label.event_generate('<Button-1>', x=ox + px, y=oy + py)
                panel.update()

            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            gate('before C314 l1_2 selection')
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            row = next(row for row in created[0].exit_rows()
                       if row['script'] == 'tg_exit_L1_1.scr'
                       and row['target'] == 'L1_1'
                       and row['entry_token'] == 'L1_1_e_L1_2')
            legacy = legacy_plan(created[0], row)
            self.assertIsNotNone(legacy['plan'])
            direct = new_plan(created[0], row)
            self.assertIsNotNone(direct['plan'])
            self.assertEqual(direct['plan']['search_invocations'], 1)
            self.assertEqual(direct['plan']['endpoint'],
                             list(legacy['plan']['endpoint']))
            self.assertEqual(direct['plan']['runs'],
                             [list(run) for run in legacy['plan']['runs']])
            self.assertLess(direct['plan']['search_expansions'], 65536)
            self.assertFalse(direct['plan']['search_limit_reached'])
            direct_warm = new_plan(created[0], row)
            self.assertEqual(direct_warm['plan']['endpoint'],
                             list(legacy['plan']['endpoint']))
            source_progress = progress()
            source_xy = [created[0].walker.x, created[0].walker.y]
            l12_marker = next(item for item in panel.journey_markers
                              if item.get('kind') == 'exit'
                              and item.get('script') == 'tg_exit_L1_1.scr')
            click_marker(l12_marker)
            motion = panel.journey_motion
            self.assertIsNotNone(motion)
            self.assertEqual(motion['endpoint'],
                             list(direct['plan']['endpoint']))
            self.assertEqual(motion['runs'],
                             [list(run) for run in direct['plan']['runs']])
            self.assertEqual(motion['source'],
                             list(direct['plan']['source']))
            moving_deadline = time.monotonic() + 30.0
            while (time.monotonic() < moving_deadline
                   and motion['state'] != 'MOVING'):
                panel.update()
                time.sleep(0.02)
            self.assertEqual(motion['state'], 'MOVING')
            step_deadline = time.monotonic() + 30.0
            while time.monotonic() < step_deadline and motion['index'] < 1:
                panel.update()
                time.sleep(0.02)
            self.assertGreater(motion['index'], 0)
            wait_level('l1_1')
            l12_destination_level = created[0].level
            handoffs = [event for event in motion['events']
                        if event['event'] == 'exit_handoff']
            self.assertEqual(len(handoffs), 1)
            arrival = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(arrival.get(key),
                                 source_progress.get(key), key)
            self.assertEqual(getattr(panel, 'journey_marker_level'), 'l1_1')
            gate('before C314 guardian')
            _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
            act('Go to selected actor')
            wait_page(2237)
            pick(2238)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('CryindgGuard_povtor'),
                             3.0)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)
            guardian_povtor = created[0].committed.get(
                'CryindgGuard_povtor')

            # l1_3 remains unsupported; distinguish its checked no-route or
            # budget outcome and retain the selected choice on refusal.
            gate('before C314 restart')
            act('Restart')
            wait_level('l1_3')
            gate('before C314 l1_3 selection')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            l13_row = next(row for row in created[0].exit_rows()
                           if row['script'] == 'tg_exit_L1_2.scr'
                           and row['target'] == 'L1_2'
                           and row['entry_token'] == 'L1_2_e_L1_3')
            l13_legacy = legacy_plan(created[0], l13_row)
            self.assertIsNone(l13_legacy['plan'])
            l13_direct = new_plan(created[0], l13_row)
            self.assertIsNone(l13_direct['plan'])
            l13_legacy_warm = legacy_plan(created[0], l13_row)
            self.assertIsNone(l13_legacy_warm['plan'])
            l13_direct_warm = new_plan(created[0], l13_row)
            self.assertIsNone(l13_direct_warm['plan'])
            self.assertTrue(
                'no cardinal route' in l13_direct['error']
                or '65536-anchor limit' in l13_direct['error'],
                l13_direct['error'])
            l13_choice = getattr(panel, 'journey_exit_choice', None)
            l13_xy = [created[0].walker.x, created[0].walker.y]
            l13_motion = getattr(panel, 'journey_motion', None)
            gate('before C314 l1_3 approach')
            act('Approach selected exit')
            l13_status = status()
            self.assertIn('Journey exit approach refused', l13_status)
            if 'no cardinal route' in l13_direct['error']:
                self.assertIn('no cardinal route', l13_status)
            else:
                self.assertIn('65536-anchor limit', l13_status)
            self.assertEqual(created[0].level, 'l1_3')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             l13_xy)
            self.assertEqual(getattr(panel, 'journey_exit_choice'),
                             l13_choice)
            self.assertIs(getattr(panel, 'journey_motion', None), l13_motion)
            self.assertIsNone(created[0].view)

            artifact = {
                'l12_legacy_calls': legacy['calls'],
                'l12_legacy_seconds': legacy['seconds'],
                'l12_new_invocations': direct['plan']['search_invocations'],
                'l12_new_expansions': direct['plan']['search_expansions'],
                'l12_new_limit_reached': direct['plan'][
                    'search_limit_reached'],
                'l12_new_seconds': direct['seconds'],
                'l12_new_warm_seconds': direct_warm['seconds'],
                'l12_same_endpoint': direct['plan']['endpoint']
                == list(legacy['plan']['endpoint']),
                'l12_same_runs': direct['plan']['runs']
                == [list(run) for run in legacy['plan']['runs']],
                'l12_positive_steps': motion['index'] > 0,
                'l12_handoffs': len(handoffs),
                'l12_destination_level': l12_destination_level,
                'guardian_page': 2237,
                'guardian_reply': 2238,
                'guardian_povtor': guardian_povtor,
                'l13_legacy_calls': l13_legacy['calls'],
                'l13_legacy_seconds': l13_legacy['seconds'],
                'l13_legacy_warm_calls': l13_legacy_warm['calls'],
                'l13_legacy_warm_seconds': l13_legacy_warm['seconds'],
                'l13_new_warm_seconds': l13_direct_warm['seconds'],
                'l13_new_error': l13_direct['error'],
                'l13_new_seconds': l13_direct['seconds'],
                'l13_refusal_status': l13_status,
                'l13_choice_retained': True,
                'l13_no_motion': True,
                'earned_progress_preserved': True,
            }
            with open(os.path.join(out_dir, 'c314-bounded-plan.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c315_stopped_goal_take(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        _probe_gate(self, 'before C315 stopped goal Take')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def exposed_point(panel, item):
            box = item['box']
            others = [other['box'] for other in panel.journey_markers
                      if other is not item]
            for px in range(box[0], box[2] + 1):
                for py in range(box[1], box[3] + 1):
                    if not any(other[0] <= px <= other[2]
                               and other[1] <= py <= other[3]
                               for other in others):
                        return px, py
            return (box[0] + box[2]) // 2, (box[1] + box[3]) // 2

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C315 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                if created[0].level != level:
                    self.fail('level %r not reached: %r' % (level, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C315 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def frame_image():
                photo = panel.winfo_children()[0].image
                return ImageTk.getimage(photo).convert('RGBA')

            def frame_digest():
                return hashlib.sha256(frame_image().tobytes()).hexdigest()

            def goal_patch(goal):
                gx = (goal['cell'][0] * 12 + 6) // 5
                gy = (goal['cell'][1] * 9 + 4) // 5
                image = frame_image()
                patch = []
                for y in range(gy - 3, gy + 4):
                    for x in range(gx - 3, gx + 4):
                        if 0 <= x < image.width and 0 <= y < image.height:
                            patch.append(image.getpixel((x, y)))
                return {'x': gx, 'y': gy,
                        'yellow': sum(1 for r, g, b, a in patch
                                      if r > 180 and g > 160 and b < 120),
                        'sha': hashlib.sha256(
                            bytes(value for pixel in patch
                                  for value in pixel)).hexdigest()}

            def click_marker(item):
                label = panel.winfo_children()[0]
                ox = max(0, (label.winfo_width() - label.image.width()) // 2)
                oy = max(0, (label.winfo_height() - label.image.height()) // 2)
                px, py = exposed_point(panel, item)
                gate('before C315 marker click')
                label.event_generate('<Button-1>', x=ox + px, y=oy + py)
                panel.update()

            def ground_then_stop():
                label = panel.winfo_children()[0]
                session = created[0]
                cell = (session.walker.x // 12, session.walker.y // 9)
                for radius in range(6, 13):
                    for dx, dy in ((radius, 0), (0, radius),
                                   (-radius, 0), (0, -radius),
                                   (radius, radius), (-radius, radius),
                                   (radius, -radius), (-radius, -radius)):
                        cx, cy = cell[0] + dx, cell[1] + dy
                        wx, wy = cx * 12 + 6, cy * 9 + 4
                        ix, iy = wx // 5, wy // 5
                        if (ix < 12 or iy < 12
                                or ix >= label.image.width() - 12
                                or iy >= label.image.height() - 12):
                            continue
                        if any(item['box'][0] <= ix <= item['box'][2]
                               and item['box'][1] <= iy <= item['box'][3]
                               for item in panel.journey_markers):
                            continue
                        if session.walker.blocked(wx, wy):
                            continue
                        ox = max(0, (label.winfo_width()
                                     - label.image.width()) // 2)
                        oy = max(0, (label.winfo_height()
                                     - label.image.height()) // 2)
                        gate('before C315 ground click')
                        label.event_generate('<Button-1>',
                                             x=ox + ix, y=oy + iy)
                        panel.update()
                        motion = getattr(panel, 'journey_motion', None) or {}
                        if (motion.get('state') == 'MOVING'
                                and motion.get('kind') == 'ground'
                                and panel.ground_goal is not None):
                            return motion
                self.fail('no ground target started: %s' % status())

            # Earn Kotar farewell.
            gate('before C315 Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)
            earned = progress()

            motion = ground_then_stop()
            deadline = time.monotonic() + 30.0
            while (time.monotonic() < deadline
                   and motion.get('index', 0) < 1):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(motion['index'], 0)
            goal = dict(panel.ground_goal)
            goal_cell = list(goal['cell'])
            goal_level = goal['level']
            goal_before_patch = goal_patch(goal)
            self.assertGreater(goal_before_patch['yellow'], 0)
            act('Stop')
            self.assertEqual(motion['state'], 'STOPPED')
            self.assertIsNone(motion['after_id'])
            stopped_token = motion
            stopped_xy = [created[0].walker.x, created[0].walker.y]
            self.assertIs(getattr(panel, 'journey_motion'), stopped_token)
            self.assertEqual(panel.ground_goal, goal)
            source_frame = frame_digest()

            gate('before C315 exit selection')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            before_choice = getattr(panel, 'journey_exit_choice', None)
            before_actor_choice = getattr(panel, 'journey_actor_choice', None)
            fault = {'count': 0}
            real_photo = ImageTk.PhotoImage

            def refusing_photo(*args, **kwargs):
                if created[0].level == 'l1_2' and fault['count'] == 0:
                    fault['count'] += 1
                    fault['goal'] = getattr(panel, 'ground_goal', 'missing')
                    fault['window_goal'] = getattr(panel, 'ground_goal',
                                                   'missing')
                    fault['frame'] = frame_digest()
                    ImageTk.PhotoImage = real_photo
                    raise OSError('injected C315 destination photo refusal')
                return real_photo(*args, **kwargs)

            callback_errors = []
            root.report_callback_exception = (
                lambda exc, value, traceback: callback_errors.append(str(value)))
            ImageTk.PhotoImage = refusing_photo
            try:
                act('Take selected exit')
            finally:
                ImageTk.PhotoImage = real_photo
            self.assertEqual(fault['count'], 1)
            refusal_frame = frame_digest()
            self.assertEqual(refusal_frame, source_frame)
            goal_after_fault = getattr(panel, 'ground_goal', 'missing')
            fault_status = status()
            # A known source Step + ordinary refresh distinguishes the
            # retained backing goal from the stale displayed frame.
            step_from = [created[0].walker.x, created[0].walker.y]
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                created[0].walker.step(dx, dy)
                if [created[0].walker.x, created[0].walker.y] != step_from:
                    break
            panel.test_hooks['refresh_journey']()
            panel.update()
            step_to = [created[0].walker.x, created[0].walker.y]
            self.assertNotEqual(step_to, step_from)
            goal_after_step = getattr(panel, 'ground_goal', 'missing')
            patch_after_step = (goal_patch(goal)
                                if isinstance(goal_after_step, dict) else None)
            if os.environ.get('C315_PREFIX') == '1':
                prefix = {
                    'goal_before': goal,
                    'goal_after_fault': goal_after_fault,
                    'goal_after_step': goal_after_step,
                    'source_frame': source_frame,
                    'refusal_frame': refusal_frame,
                    'goal_patch_before': goal_before_patch,
                    'goal_patch_after_step': patch_after_step,
                    'step_from': step_from,
                    'step_to': step_to,
                    'status': fault_status,
                    'callback_errors': callback_errors,
                }
                with open(os.path.join(out_dir, 'c315-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertEqual(callback_errors, [])
            refusal_status = fault_status
            self.assertIn('Journey exit refused', refusal_status)
            self.assertIn('injected C315 destination photo refusal',
                          refusal_status)
            self.assertEqual(goal_after_fault, goal)
            self.assertEqual(goal_after_step, goal)
            self.assertEqual(panel.ground_goal, goal)
            self.assertGreater(patch_after_step['yellow'], 0)
            self.assertEqual(patch_after_step['x'], goal_before_patch['x'])
            self.assertEqual(patch_after_step['y'], goal_before_patch['y'])
            self.assertIs(getattr(panel, 'journey_motion'), stopped_token)
            self.assertEqual(stopped_token['state'], 'STOPPED')
            self.assertIsNone(stopped_token['after_id'])
            self.assertEqual(getattr(panel, 'journey_exit_choice'),
                             before_choice)
            self.assertEqual(getattr(panel, 'journey_actor_choice'),
                             before_actor_choice)
            refusal_progress = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(refusal_progress.get(key),
                                 earned.get(key), key)

            # Retry the same Take; source goal must retire on success.
            gate('before C315 retry take')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].level, 'l1_2')
            self.assertIsNone(getattr(panel, 'ground_goal', None))
            self.assertIsNone(panel.ground_goal)
            self.assertEqual(getattr(panel, 'journey_marker_level'), 'l1_2')
            priest = next(item for item in panel.journey_markers
                          if item.get('kind') == 'actor'
                          and item.get('person_id') == 'L0.P741_priest1')
            click_marker(priest)
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            after_priest = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_priest.get(key), earned.get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            artifact = {
                'goal_cell': goal_cell,
                'goal_level': goal_level,
                'goal_patch': goal_before_patch,
                'stopped_index': stopped_token['index'],
                'stopped_xy': stopped_xy,
                'refusal_goal_retained': True,
                'refusal_frame_retained': refusal_frame == source_frame,
                'step_from': step_from,
                'step_to': step_to,
                'step_goal_patch': patch_after_step,
                'refusal_status': refusal_status,
                'take_goal_cleared': True,
                'destination_marker_level': 'l1_2',
                'priest_page': 5224,
                'priest_reply': 568,
                'earned_progress_preserved': True,
                'callback_errors': callback_errors,
            }
            with open(os.path.join(out_dir, 'c315-stopped-goal.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c316_ground_retarget_registration(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene, Player
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C316_SCHEMA16_DOC')
        if not path:
            self.skipTest('C316_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C316 ground retarget')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C316 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def frame_image():
                photo = panel.winfo_children()[0].image
                return ImageTk.getimage(photo).convert('RGBA')

            def patch(cell):
                image = frame_image()
                gx = (cell[0] * 12 + 6) // 5
                gy = (cell[1] * 9 + 4) // 5
                pixels = []
                for y in range(gy - 3, gy + 4):
                    for x in range(gx - 3, gx + 4):
                        if 0 <= x < image.width and 0 <= y < image.height:
                            pixels.append(image.getpixel((x, y)))
                return {'x': gx, 'y': gy,
                        'yellow': sum(1 for r, g, b, a in pixels
                                      if r > 180 and g > 160 and b < 120),
                        'sha': hashlib.sha256(
                            bytes(value for pixel in pixels
                                  for value in pixel)).hexdigest()}

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C316 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def click_marker(item):
                label = panel.winfo_children()[0]
                ox = max(0, (label.winfo_width() - label.image.width()) // 2)
                oy = max(0, (label.winfo_height() - label.image.height()) // 2)
                box = item['box']
                others = [other['box'] for other in panel.journey_markers
                          if other is not item]
                point = None
                for px in range(box[0], box[2] + 1):
                    for py in range(box[1], box[3] + 1):
                        if not any(other[0] <= px <= other[2]
                                   and other[1] <= py <= other[3]
                                   for other in others):
                            point = (px, py)
                            break
                    if point is not None:
                        break
                gate('before C316 marker click')
                label.event_generate('<Button-1>',
                                     x=ox + point[0], y=oy + point[1])
                panel.update()

            def target_for(cell, excluded):
                session = created[0]
                ix = (cell[0] * 12 + 6) // 5
                iy = (cell[1] * 9 + 4) // 5
                mod_x = session.walker.x % Player.STEP
                mod_y = session.walker.y % Player.STEP
                xs = [v for v in range(cell[0] * 12, cell[0] * 12 + 12)
                      if (v - mod_x) % Player.STEP == 0]
                ys = [v for v in range(cell[1] * 9, cell[1] * 9 + 9)
                      if (v - mod_y) % Player.STEP == 0]
                if not xs or not ys:
                    return None
                ex = min(xs, key=lambda value: abs(value - ix * 5))
                ey = min(ys, key=lambda value: abs(value - iy * 5))
                if (cell[0], cell[1]) in excluded:
                    return None
                if session.walker.blocked(ex, ey):
                    return None
                if any(marker['box'][0] <= ix <= marker['box'][2]
                       and marker['box'][1] <= iy <= marker['box'][3]
                       for marker in panel.journey_markers):
                    return None
                try:
                    plan = session._walk_plan_goal(
                        lambda px, py: (px, py) == (ex, ey),
                        'c316:%d,%d' % (cell[0], cell[1]),
                        (cell[0], cell[1]))
                except Exception:
                    return None
                if list(plan['endpoint']) != [ex, ey]:
                    return None
                return {'cell': list(cell), 'image': [ix, iy],
                        'endpoint': [ex, ey], 'steps': plan['steps']}

            def click_ground(target, now=False):
                label = panel.winfo_children()[0]
                ox = max(0, (label.winfo_width() - label.image.width()) // 2)
                oy = max(0, (label.winfo_height() - label.image.height()) // 2)
                gate('before C316 ground click')
                options = {'x': ox + target['image'][0],
                           'y': oy + target['image'][1]}
                if now:
                    options['when'] = 'now'
                label.event_generate('<Button-1>', **options)
                if not now:
                    panel.update()

            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            earned = progress()
            source_xy = [created[0].walker.x, created[0].walker.y]
            origin = (source_xy[0] // 12, source_xy[1] // 9)
            excluded = set()
            target_a = None
            for radius in range(2, 10):
                for dx, dy in ((radius, 0), (0, radius), (-radius, 0),
                               (0, -radius), (radius, radius),
                               (-radius, radius), (radius, -radius),
                               (-radius, -radius)):
                    candidate = target_for(
                        (origin[0] + dx, origin[1] + dy), excluded)
                    if (candidate is not None
                            and candidate.get('steps', 0) >= 6):
                        target_a = candidate
                        break
                if target_a is not None:
                    break
            self.assertIsNotNone(target_a)
            excluded.add(tuple(target_a['cell']))
            callback_records = []
            real_record_after = panel.after

            def record_after(delay, callback, *args):
                after_id = real_record_after(delay, callback, *args)
                if delay == 1200:
                    callback_records.append((callback, args, after_id))
                return after_id

            panel.after = record_after
            click_ground(target_a)
            panel.after = real_record_after
            motion_a = panel.journey_motion
            self.assertIsNotNone(motion_a)
            self.assertEqual(motion_a['endpoint'], target_a['endpoint'])
            deadline = time.monotonic() + 30.0
            while (time.monotonic() < deadline
                   and motion_a.get('index', 0) < 1):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(motion_a['index'], 0)
            self.assertEqual(motion_a['state'], 'MOVING')
            self.assertIsNotNone(motion_a['after_id'])
            a_after = motion_a['after_id']
            a_index = motion_a['index']
            a_xy = [created[0].walker.x, created[0].walker.y]
            self.assertEqual(panel.ground_goal['cell'], target_a['cell'])
            self.assertTrue(callback_records)
            current_cb, current_args, _current_id = callback_records[-1]
            panel.after = record_after
            current_before = motion_a['index']
            current_cb(*current_args)
            try:
                root.tk.call('after', 'cancel', _current_id)
            except tkinter.TclError:
                pass
            panel.after = real_record_after
            self.assertGreater(motion_a['index'], current_before)
            current_positive_index = motion_a['index']
            a_after = motion_a['after_id']
            a_index = motion_a['index']
            a_xy = [created[0].walker.x, created[0].walker.y]
            a_stale_callback, a_stale_args, _stale_id = callback_records[-1]
            patch_a = patch(target_a['cell'])
            self.assertGreater(patch_a['yellow'], 0)

            # Choose B from A's presented position after its own tick,
            # preferring the pinned C316 destination cell.
            target_b = None
            preferred = target_for((319, 64), excluded)
            if (preferred is not None
                    and patch(preferred['cell'])['yellow'] == 0):
                target_b = preferred
            for radius in range(2, 11):
                if target_b is not None:
                    break
                for dx, dy in ((radius, 0), (0, radius), (-radius, 0),
                               (0, -radius), (radius, radius),
                               (-radius, radius), (radius, -radius),
                               (-radius, -radius)):
                    candidate = target_for(
                        (created[0].walker.x // 12 + dx,
                         created[0].walker.y // 9 + dy), excluded)
                    if (candidate is not None
                            and patch(candidate['cell'])['yellow'] == 0):
                        target_b = candidate
                        break
                if target_b is not None:
                    break
            self.assertIsNotNone(target_b)
            patch_b = patch(target_b['cell'])
            self.assertEqual(patch_b['yellow'], 0)
            a_photo = panel.winfo_children()[0].image

            fault = {'count': 0, 'arm': True}
            recovery = {'refused': False, 'redraw_calls': 0}
            publication = {'b_prepare': 0}
            real_after = panel.after
            real_compose = input_play.compose

            def guarded_compose(*args, **kwargs):
                goal = getattr(panel, 'ground_goal', None)
                if (isinstance(goal, dict)
                        and goal.get('cell') == target_b['cell']):
                    publication['b_prepare'] += 1
                if recovery['refused']:
                    recovery['redraw_calls'] += 1
                    raise RuntimeError(
                        'injected C316 recovery redraw failure')
                return real_compose(*args, **kwargs)

            def refuse_b(delay, callback, *args):
                if (delay == 1200 and fault['arm']
                        and sys._getframe(1).f_code.co_name
                        == 'journey_publish_motion'):
                    fault['arm'] = False
                    fault['count'] += 1
                    fault['token_is_a'] = (
                        getattr(panel, 'journey_motion', None) is motion_a)
                    fault['goal_cell_at_registration'] = (
                        (panel.ground_goal or {}).get('cell'))
                    fault['photo_is_a'] = (
                        panel.winfo_children()[0].image is a_photo)
                    fault['a_after_at_registration'] = motion_a['after_id']
                    fault['a_index_at_registration'] = motion_a['index']
                    fault['a_xy_at_registration'] = [
                        created[0].walker.x, created[0].walker.y]
                    recovery['refused'] = True
                    panel.after = real_after
                    raise RuntimeError(
                        'injected C316 B initial registration failure')
                return real_after(delay, callback, *args)

            callback_errors = []
            root.report_callback_exception = (
                lambda exc, value, traceback: callback_errors.append(str(value)))
            panel.after = refuse_b
            input_play.compose = guarded_compose
            try:
                click_ground(target_b, now=True)
            finally:
                panel.after = real_after
                input_play.compose = real_compose
            self.assertEqual(fault['count'], 1)
            a_after = fault['a_after_at_registration']
            a_index = fault['a_index_at_registration']
            a_after_fault = motion_a['after_id']
            goal_after = getattr(panel, 'ground_goal', 'missing')
            patch_a_after = patch(target_a['cell'])
            patch_b_after = patch(target_b['cell'])
            status_after = status()
            if os.environ.get('C316_PREFIX') == '1':
                prefix = {
                    'target_a': target_a, 'target_b': target_b,
                    'a_token_state': motion_a['state'],
                    'a_index_before': a_index, 'a_after_before': a_after,
                    'a_after_after_fault': a_after_fault,
                    'goal_after_fault': goal_after,
                    'token_is_a_at_registration': fault['token_is_a'],
                    'goal_cell_at_registration':
                        fault['goal_cell_at_registration'],
                    'photo_is_a_at_registration': fault['photo_is_a'],
                    'patch_a_before': patch_a,
                    'patch_b_before': patch_b,
                    'patch_a_after': patch_a_after,
                    'patch_b_after': patch_b_after,
                    'status': status_after,
                    'callback_errors': callback_errors,
                }
                with open(os.path.join(out_dir, 'c316-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertEqual(callback_errors, [])
            self.assertTrue(fault['token_is_a'])
            self.assertEqual(fault['goal_cell_at_registration'],
                             target_a['cell'])
            self.assertTrue(fault['photo_is_a'])
            self.assertEqual(recovery['redraw_calls'], 0)
            self.assertEqual(publication['b_prepare'], 0)
            self.assertIs(panel.winfo_children()[0].image, a_photo)
            self.assertIn('refused scheduling', status_after)
            self.assertIn('injected C316 B initial registration failure',
                          status_after)
            self.assertIs(getattr(panel, 'journey_motion'), motion_a)
            self.assertEqual(motion_a['state'], 'MOVING')
            self.assertEqual(motion_a['after_id'], a_after)
            self.assertEqual(panel.ground_goal['cell'], target_a['cell'])
            self.assertGreater(patch_a_after['yellow'], 0)
            self.assertEqual(patch_b_after['yellow'], 0)
            self.assertEqual(patch_a_after['x'], patch_a['x'])
            self.assertEqual(patch_a_after['y'], patch_a['y'])
            self.assertEqual(created[0].level, 'l1_2')

            # Let the retained A callback advance on its own schedule.
            deadline = time.monotonic() + 5.0
            while (time.monotonic() < deadline
                   and motion_a['index'] <= a_index):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(motion_a['index'], a_index)
            self.assertEqual(motion_a['state'], 'MOVING')
            self.assertNotEqual(motion_a['after_id'], a_after)
            a_live_after = motion_a['after_id']
            a_advanced_xy = [created[0].walker.x, created[0].walker.y]

            # A candidate registered before photo preparation must be
            # cancelled if that preparation refuses; A stays usable.
            gate('before C316 preparation-fault B')
            pending_before = set(root.tk.call('after', 'info'))
            prep_fault = {'count': 0}
            real_photo = ImageTk.PhotoImage

            def fail_prep_photo(*args, **kwargs):
                if prep_fault['count'] == 0:
                    prep_fault['count'] += 1
                    ImageTk.PhotoImage = real_photo
                    raise RuntimeError(
                        'injected C316 B preparation photo failure')
                return real_photo(*args, **kwargs)

            a_photo_live = panel.winfo_children()[0].image
            label = panel.winfo_children()[0]
            ox = max(0, (label.winfo_width() - label.image.width()) // 2)
            oy = max(0, (label.winfo_height() - label.image.height()) // 2)
            ImageTk.PhotoImage = fail_prep_photo
            try:
                label.event_generate(
                    '<Button-1>', x=ox + target_b['image'][0],
                    y=oy + target_b['image'][1], when='now')
            finally:
                ImageTk.PhotoImage = real_photo
            self.assertEqual(prep_fault['count'], 1)
            pending_after = set(root.tk.call('after', 'info'))
            self.assertEqual(pending_after, pending_before)
            self.assertIn('refused initial preparation', status())
            self.assertIn('injected C316 B preparation photo failure',
                          status())
            self.assertIs(getattr(panel, 'journey_motion'), motion_a)
            self.assertEqual(motion_a['state'], 'MOVING')
            self.assertIs(panel.winfo_children()[0].image, a_photo_live)
            self.assertEqual(panel.ground_goal['cell'], target_a['cell'])
            self.assertEqual(patch(target_a['cell'])['yellow'], 13)
            self.assertEqual(patch(target_b['cell'])['yellow'], 0)
            self.assertEqual(callback_errors, [])

            # Retry the same B click; it starts from A's presented position.
            gate('before C316 retry B')
            retry_source = [created[0].walker.x, created[0].walker.y]
            label = panel.winfo_children()[0]
            ox = max(0, (label.winfo_width() - label.image.width()) // 2)
            oy = max(0, (label.winfo_height() - label.image.height()) // 2)
            label.event_generate(
                '<Button-1>', x=ox + target_b['image'][0],
                y=oy + target_b['image'][1], when='now')
            motion_b = panel.journey_motion
            self.assertIsNot(motion_b, motion_a)
            self.assertEqual(motion_b['endpoint'], target_b['endpoint'])
            self.assertEqual(motion_b['source'], retry_source)
            self.assertEqual(motion_b['state'], 'MOVING')
            foreign_before = {
                'index': motion_b['index'],
                'xy': [created[0].walker.x, created[0].walker.y],
                'events': len(motion_b['events']),
                'after_id': motion_b['after_id'],
            }
            a_stale_callback(*a_stale_args)
            foreign_after = {
                'index': motion_b['index'],
                'xy': [created[0].walker.x, created[0].walker.y],
                'events': len(motion_b['events']),
                'after_id': motion_b['after_id'],
            }
            if os.environ.get('C316_TOKEN_PREFIX') == '1':
                prefix = {
                    'motion_b_state': motion_b['state'],
                    'foreign_before': foreign_before,
                    'foreign_after': foreign_after,
                    'a_stale_after_id': _stale_id,
                }
                with open(os.path.join(out_dir, 'c316-token-prefix.json'),
                          'w', encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertEqual(foreign_after, foreign_before)
            self.assertEqual(motion_a['state'], 'STOPPED')
            self.assertEqual(motion_a['reason'], 'retargeted')
            self.assertIsNone(motion_a['after_id'])
            with self.assertRaises(tkinter.TclError):
                root.tk.call('after', 'info', a_live_after)
            deadline = time.monotonic() + 120.0
            while (time.monotonic() < deadline
                   and motion_b.get('state') != 'REACHED'):
                panel.update()
                time.sleep(0.02)
            self.assertEqual(motion_b['state'], 'REACHED')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             target_b['endpoint'])
            self.assertEqual(panel.ground_goal['cell'], target_b['cell'])
            patch_b_final = patch(target_b['cell'])
            self.assertGreater(patch_b_final['yellow'], 0)
            self.assertEqual(patch(target_a['cell'])['yellow'], 0)

            priest = next(item for item in panel.journey_markers
                          if item.get('kind') == 'actor'
                          and item.get('person_id') == 'L0.P741_priest1')
            click_marker(priest)
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            after_priest = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_priest.get(key), earned.get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            artifact = {
                'target_a': target_a, 'target_b': target_b,
                'a_after_before': a_after,
                'a_after_fault': a_after_fault,
                'a_index_before': a_index,
                'a_advanced_index': motion_a['index'],
                'a_live_after_retarget': a_live_after,
                'refusal_status': status_after,
                'recovery_redraw_calls': recovery['redraw_calls'],
                'b_prepare_before_refusal': publication['b_prepare'],
                'token_a_at_registration': fault['token_is_a'],
                'goal_a_at_registration': True,
                'photo_a_at_registration': fault['photo_is_a'],
                'a_photo_identity_retained': True,
                'prep_fault_no_candidate_timer': True,
                'prep_fault_a_photo_retained': True,
                'goal_after_fault': 'A retained',
                'patch_a_after': patch_a_after,
                'patch_b_after_fault': patch_b_after,
                'a_callback_advanced': True,
                'a_positive_current_callback_index': current_positive_index,
                'a_foreign_dispatch_b_unchanged': True,
                'foreign_before': foreign_before,
                'foreign_after': foreign_after,
                'prep_pending_before': sorted(pending_before),
                'prep_pending_after': sorted(pending_after),
                'b_retarget_source': motion_b['source'],
                'b_destination': target_b['endpoint'],
                'b_goal_cell': motion_b['cell'],
                'b_steps': motion_b['index'],
                'b_final_patch_yellow': patch_b_final['yellow'],
                'a_final_patch_yellow': patch(target_a['cell'])['yellow'],
                'priest_page': 5224,
                'priest_reply': 568,
                'earned_progress_preserved': True,
                'callback_errors': callback_errors,
            }
            with open(os.path.join(out_dir, 'c316-retarget.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c317_actor_chunk_presentation(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C317_SCHEMA16_DOC')
        if not path:
            self.skipTest('C317_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C317 actor chunk presentation')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C317 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def image_digest():
                photo = panel.winfo_children()[0].image
                data = ImageTk.getimage(photo).convert('RGBA').tobytes()
                return photo, hashlib.sha256(data).hexdigest()

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C317 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            earned = progress()
            gate('before C317 actor selection')
            _choose_actor(panel, 'P741_priest1')
            actor_choice = dict(panel.journey_actor_choice)
            act('Go to selected actor')
            motion = panel.journey_motion
            self.assertIsNotNone(motion)
            self.assertEqual(motion['kind'], 'actor')
            deadline = time.monotonic() + 30.0
            while (time.monotonic() < deadline
                   and motion.get('index', 0) < 1):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(motion['index'], 0)
            self.assertEqual(motion['state'], 'MOVING')
            presented = {
                'index': motion['index'],
                'xy': [created[0].walker.x, created[0].walker.y],
                'photo': panel.winfo_children()[0].image,
                'digest': image_digest()[1],
                'events': [dict(event) for event in motion['events']],
                'after_id': motion['after_id'],
            }
            fault = {'count': 0, 'compose_calls': 0, 'attempt_index': None,
                     'attempt_xy': None}
            real_compose = input_play.compose

            def refuse_chunk(*args, **kwargs):
                current = getattr(panel, 'journey_motion', None) or {}
                if (current is motion and current.get('state') == 'MOVING'
                        and current.get('index', 0) > presented['index']
                        and fault['count'] == 0):
                    fault['count'] += 1
                    fault['compose_calls'] += 1
                    fault['attempt_index'] = current['index']
                    fault['attempt_xy'] = [created[0].walker.x,
                                           created[0].walker.y]
                    fault['events_at_fault'] = [
                        dict(event) for event in current['events']]
                    fault['photo_at_fault'] = panel.winfo_children()[0].image
                    fault['digest_at_fault'] = image_digest()[1]
                    fault['after_at_fault'] = current['after_id']
                    fault['status_at_fault'] = status()
                    input_play.compose = real_compose
                    raise OSError(
                        'injected C317 chunk presentation refusal')
                if current is motion:
                    fault['compose_calls'] += 1
                return real_compose(*args, **kwargs)

            if os.environ.get('C317_NORMAL') == '1':
                wait_page(5224)
                normal = {
                    'mode': 'normal',
                    'steps': motion['index'],
                    'events': [event['event'] for event in motion['events']],
                    'source': motion['source'],
                    'endpoint': motion['endpoint'],
                }
                with open(os.path.join(out_dir, 'c317-normal.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(normal, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                pick(568)
                panel.destroy()
                root.destroy()
                return

            callback_errors = []
            root.report_callback_exception = (
                lambda exc, value, traceback: callback_errors.append(str(value)))
            input_play.compose = refuse_chunk
            try:
                deadline = time.monotonic() + 30.0
                while fault['count'] == 0 and time.monotonic() < deadline:
                    panel.update()
                    time.sleep(0.02)
            finally:
                input_play.compose = real_compose
            self.assertEqual(fault['count'], 1)
            fault_status = status()
            current_photo, current_digest = image_digest()
            post_events = [dict(event) for event in motion['events']]
            if os.environ.get('C317_PREFIX') == '1':
                prefix = {
                    'presented': {key: value for key, value in presented.items()
                                  if key != 'photo'},
                    'attempt_index': fault['attempt_index'],
                    'attempt_xy': fault['attempt_xy'],
                    'events_at_fault': fault['events_at_fault'],
                    'after_at_fault': fault['after_at_fault'],
                    'status_at_fault': fault['status_at_fault'],
                    'post_index': motion['index'],
                    'post_xy': [created[0].walker.x, created[0].walker.y],
                    'post_state': motion['state'],
                    'post_after': motion['after_id'],
                    'post_events': post_events,
                    'compose_calls': fault['compose_calls'],
                    'photo_identity_same': current_photo is presented['photo'],
                    'digest_same': current_digest == presented['digest'],
                    'status': fault_status,
                    'callback_errors': callback_errors,
                }
                with open(os.path.join(out_dir, 'c317-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertEqual(callback_errors, [])
            self.assertIs(getattr(panel, 'journey_motion'), motion)
            self.assertEqual(motion['state'], 'STOPPED')
            self.assertIsNone(motion['after_id'])
            self.assertEqual(motion['index'], presented['index'])
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             presented['xy'])
            self.assertIs(current_photo, presented['photo'])
            self.assertEqual(current_digest, presented['digest'])
            self.assertEqual(fault['compose_calls'], 1)
            self.assertEqual(
                [event for event in post_events
                 if event.get('event') == 'step'],
                [event for event in presented['events']
                 if event.get('event') == 'step'])
            refused = [event for event in post_events
                       if event.get('event') == 'presentation_refused']
            self.assertEqual(len(refused), 1)
            self.assertEqual(refused[0]['attempted'],
                             [presented['index'] + 1,
                              fault['attempt_index']])
            self.assertIn('presentation', fault_status)
            self.assertIn('injected C317 chunk presentation refusal',
                          fault_status)
            self.assertIsNone(created[0].view)
            self.assertEqual(getattr(panel, 'journey_actor_choice'),
                             actor_choice)
            self.assertNotIn('actor_opened',
                             [event.get('event') for event in post_events])
            refusal_progress = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(refusal_progress.get(key),
                                 earned.get(key), key)

            # Same Go and selection resumes from the retained position.
            act('Go to selected actor')
            retry = panel.journey_motion
            self.assertIsNot(retry, motion)
            self.assertEqual(retry['source'], presented['xy'])
            wait_page(5224)
            self.assertEqual(created[0].view['phrase_key'], 5224)
            opened = [event for event in retry['events']
                      if event.get('event') == 'actor_opened']
            self.assertEqual(len(opened), 1)
            pick(568)
            self.assertIsNone(created[0].view)
            after = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after.get(key), earned.get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            artifact = {
                'presented_index': presented['index'],
                'presented_xy': presented['xy'],
                'attempted_index': fault['attempt_index'],
                'attempted_xy': fault['attempt_xy'],
                'post_index': motion['index'],
                'post_state': motion['state'],
                'post_after': motion['after_id'],
                'photo_identity_retained': True,
                'photo_digest_retained': True,
                'committed_steps_unchanged': True,
                'refusal_events': 1,
                'compose_calls': fault['compose_calls'],
                'retry_source': retry['source'],
                'retry_steps': retry['index'],
                'retry_actor_opened': len(opened),
                'priest_page': 5224,
                'priest_reply': 568,
                'earned_progress_preserved': True,
                'callback_errors': callback_errors,
            }
            with open(os.path.join(out_dir, 'c317-chunk.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c318_moving_load(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C318_SCHEMA16_DOC')
        if not path:
            self.skipTest('C318_SCHEMA16_DOC is not set')
        _probe_gate(self, 'before C318 moving Load')
        saved_bytes = open(path, 'rb').read()
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C318 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def photo_snapshot():
                photo = panel.winfo_children()[0].image
                data = ImageTk.getimage(photo).convert('RGBA').tobytes()
                return photo, hashlib.sha256(data).hexdigest()

            def wait_moving(timeout=30.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    motion = getattr(panel, 'journey_motion', None) or {}
                    if (motion.get('state') == 'MOVING'
                            and motion.get('index', 0) > 0):
                        return motion
                    time.sleep(0.02)
                self.fail('moving index not reached: %s' % status())

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C318 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def ground_target(ix, iy):
                from scene_render import Player
                session = created[0]
                cell = (ix * 5 // 12, iy * 5 // 9)
                mod_x = session.walker.x % Player.STEP
                mod_y = session.walker.y % Player.STEP
                xs = [value for value in range(cell[0] * 12,
                                               cell[0] * 12 + 12)
                      if (value - mod_x) % Player.STEP == 0]
                ys = [value for value in range(cell[1] * 9,
                                               cell[1] * 9 + 9)
                      if (value - mod_y) % Player.STEP == 0]
                if not xs or not ys:
                    return None
                ex = min(xs, key=lambda value: abs(value - ix * 5))
                ey = min(ys, key=lambda value: abs(value - iy * 5))
                if session.walker.blocked(ex, ey):
                    return None
                try:
                    plan = session._walk_plan_goal(
                        lambda px, py: (px, py) == (ex, ey),
                        'c318:ground', cell)
                except Exception:
                    return None
                if list(plan['endpoint']) != [ex, ey]:
                    return None
                if plan['steps'] < 20:
                    return None
                return [ix, iy]

            def click_ground_target():
                label = panel.winfo_children()[0]
                session = created[0]
                cell = (session.walker.x // 12, session.walker.y // 9)
                for radius in range(2, 13):
                    for dx, dy in ((radius, 0), (0, radius),
                                   (-radius, 0), (0, -radius),
                                   (radius, radius), (-radius, radius),
                                   (radius, -radius), (-radius, -radius)):
                        cx, cy = cell[0] + dx, cell[1] + dy
                        wx, wy = cx * 12 + 6, cy * 9 + 4
                        ix, iy = wx // 5, wy // 5
                        if (ix < 12 or iy < 12
                                or ix >= label.image.width() - 12
                                or iy >= label.image.height() - 12):
                            continue
                        if any(item['box'][0] <= ix <= item['box'][2]
                               and item['box'][1] <= iy <= item['box'][3]
                               for item in panel.journey_markers):
                            continue
                        target = ground_target(ix, iy)
                        if target is None:
                            continue
                        ox = max(0, (label.winfo_width()
                                     - label.image.width()) // 2)
                        oy = max(0, (label.winfo_height()
                                     - label.image.height()) // 2)
                        gate('before C318 ground click')
                        label.event_generate(
                            '<Button-1>', x=ox + target[0], y=oy + target[1])
                        panel.update()
                        motion = getattr(panel, 'journey_motion', None) or {}
                        if (motion.get('state') == 'MOVING'
                                and motion.get('kind') == 'ground'
                                and len(motion.get('steps') or ()) >= 20):
                            return
                self.fail('no long ground route: %s' % status())

            def invoke_load():
                button = find_button(panel, 'Load journey')
                self.assertIsNotNone(button)
                button.invoke()

            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, path)
            panel.update()
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             [3846, 583])
            earned = progress()

            # Ground route: pre-fix guard refusal prefix.
            click_ground_target()
            token = wait_moving()
            if os.environ.get('C318_PREFIX') == '1':
                gate('before C318 ground Load')
                pre = {
                    'xy': [created[0].walker.x, created[0].walker.y],
                    'index': token['index'],
                    'after_id': token['after_id'],
                    'photo': panel.winfo_children()[0].image,
                    'digest': photo_snapshot()[1],
                    'goal': dict(panel.ground_goal),
                    'progress': progress(),
                }
                invoke_load()
                prefix = {
                    'status': status(),
                    'motion_state': token['state'],
                    'motion_index': token['index'],
                    'xy': [created[0].walker.x, created[0].walker.y],
                    'after_id': token['after_id'],
                    'photo_same': panel.winfo_children()[0].image is pre['photo'],
                    'goal_same': panel.ground_goal == pre['goal'],
                }
                with open(os.path.join(out_dir, 'c318-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            # Reached Load photo refusal (from here on fixed product).
            fault = {'count': 0}
            real_photo = ImageTk.PhotoImage

            def fail_load_photo(*args, **kwargs):
                if fault['count'] == 0:
                    fault['count'] += 1
                    fault['photo'] = panel.winfo_children()[0].image
                    fault['digest'] = photo_snapshot()[1]
                    fault['xy'] = [created[0].walker.x, created[0].walker.y]
                    ImageTk.PhotoImage = real_photo
                    raise RuntimeError('injected C318 Load photo refusal')
                return real_photo(*args, **kwargs)

            gate('before C318 ground Load fault')
            pre = {
                'xy': [created[0].walker.x, created[0].walker.y],
                'index': token['index'],
                'after_id': token['after_id'],
                'photo': panel.winfo_children()[0].image,
                'digest': photo_snapshot()[1],
                'goal': dict(panel.ground_goal),
                'progress': progress(),
            }
            ImageTk.PhotoImage = fail_load_photo
            try:
                invoke_load()
            finally:
                ImageTk.PhotoImage = real_photo
            self.assertEqual(fault['count'], 1)
            fault_status = status()
            self.assertIn('Journey load refused', fault_status)
            self.assertIn('injected C318 Load photo refusal', fault_status)
            self.assertIs(getattr(panel, 'journey_motion'), token)
            self.assertEqual(token['state'], 'MOVING')
            self.assertEqual(token['index'], pre['index'])
            self.assertEqual(token['after_id'], pre['after_id'])
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             pre['xy'])
            self.assertIs(panel.winfo_children()[0].image, pre['photo'])
            self.assertEqual(photo_snapshot()[1], pre['digest'])
            self.assertEqual(panel.ground_goal, pre['goal'])
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(progress().get(key),
                                 pre['progress'].get(key), key)
            self.assertEqual(open(path, 'rb').read(), saved_bytes)
            # The same token keeps advancing after the refused Load.
            deadline = time.monotonic() + 5.0
            while (time.monotonic() < deadline
                   and token['index'] <= pre['index']):
                panel.update()
                time.sleep(0.02)
            self.assertGreater(token['index'], pre['index'])
            self.assertEqual(token['state'], 'MOVING',
                             {'pre_index': pre['index'],
                              'post_index': token['index'],
                              'steps': len(token['steps']),
                              'events': token['events'][-3:]})
            old_after = token['after_id']
            with self.assertRaises(tkinter.TclError):
                root.tk.call('after', 'info', pre['after_id'])

            # Successful moving ground Load retires the route and goal.
            gate('before C318 ground Load retry')
            pre_success = {
                'after': token['after_id'],
                'photo': panel.winfo_children()[0].image,
            }
            invoke_load()
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             [3846, 583])
            self.assertEqual(token['state'], 'STOPPED')
            self.assertEqual(token['reason'], 'loaded')
            self.assertIsNone(token['after_id'])
            with self.assertRaises(tkinter.TclError):
                root.tk.call('after', 'info', pre_success['after'])
            self.assertIsNone(getattr(panel, 'ground_goal', None))
            self.assertIsNone(panel.ground_goal)
            self.assertEqual(getattr(panel, 'journey_marker_level'), 'l1_2')
            self.assertIsNone(created[0].view)
            loaded = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(loaded.get(key), earned.get(key), key)
            self.assertEqual(open(path, 'rb').read(), saved_bytes)

            # Actor route: moving Load succeeds and is retired.
            gate('before C318 actor selection')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            actor_token = wait_moving()
            old_actor_after = actor_token['after_id']
            gate('before C318 actor Load')
            invoke_load()
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             [3846, 583])
            self.assertEqual(actor_token['state'], 'STOPPED')
            self.assertEqual(actor_token['reason'], 'loaded')
            self.assertIsNone(actor_token['after_id'])
            with self.assertRaises(tkinter.TclError):
                root.tk.call('after', 'info', old_actor_after)
            self.assertIsNone(created[0].view)
            self.assertIsNone(panel.ground_goal)

            # Loaded state still plays the ordinary Priest offer.
            gate('before C318 priest')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            after = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after.get(key), earned.get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            artifact = {
                'ground_refusal_status': fault_status,
                'ground_refusal_token_after': pre['after_id'],
                'ground_refusal_photo_identity': True,
                'ground_refusal_progress': True,
                'ground_old_after_removed': True,
                'ground_success_xy': [3846, 583],
                'ground_success_goal_cleared': True,
                'actor_loaded': True,
                'actor_old_after_removed': True,
                'priest_page': 5224,
                'priest_reply': 568,
                'earned_progress_preserved': True,
                'checkpoint_bytes_preserved': True,
            }
            with open(os.path.join(out_dir, 'c318-moving-load.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c319_farewell_save_load(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        _probe_gate(self, 'before C319 farewell save/load')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        save_path = os.path.join(out_dir, 'c319-farewell.journey')
        if os.path.exists(save_path):
            os.remove(save_path)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C319 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C319 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def set_path():
                entry = find_entries(panel)[0]
                entry.delete(0, 'end')
                entry.insert(0, save_path)
                panel.update()

            def move_ground():
                label = panel.winfo_children()[0]
                session = created[0]
                cell = (session.walker.x // 12, session.walker.y // 9)
                for radius in range(2, 9):
                    for dx, dy in ((radius, 0), (0, radius),
                                   (-radius, 0), (0, -radius),
                                   (radius, radius), (-radius, radius),
                                   (radius, -radius), (-radius, -radius)):
                        cx, cy = cell[0] + dx, cell[1] + dy
                        wx, wy = cx * 12 + 6, cy * 9 + 4
                        ix, iy = wx // 5, wy // 5
                        if (ix < 12 or iy < 12
                                or ix >= label.image.width() - 12
                                or iy >= label.image.height() - 12):
                            continue
                        if any(item['box'][0] <= ix <= item['box'][2]
                               and item['box'][1] <= iy <= item['box'][3]
                               for item in panel.journey_markers):
                            continue
                        if session.walker.blocked(wx, wy):
                            continue
                        ox = max(0, (label.winfo_width()
                                     - label.image.width()) // 2)
                        oy = max(0, (label.winfo_height()
                                     - label.image.height()) // 2)
                        gate('before C319 ground move')
                        label.event_generate('<Button-1>',
                                             x=ox + ix, y=oy + iy)
                        panel.update()
                        motion = getattr(panel, 'journey_motion', None) or {}
                        if (motion.get('state') == 'MOVING'
                                and motion.get('kind') == 'ground'):
                            deadline = time.monotonic() + 30.0
                            while (time.monotonic() < deadline
                                   and motion.get('index', 0) < 1):
                                panel.update()
                                time.sleep(0.02)
                            if motion.get('index', 0) > 0:
                                return
                self.fail('no ground route: %s' % status())

            # Earn Kotar, move, and save the schema15 farewell profile.
            gate('before C319 Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)
            move_ground()
            act('Stop')
            saved_xy = [created[0].walker.x, created[0].walker.y]
            earned = progress()
            set_path()
            act('Save journey')
            save_status = status()
            if os.environ.get('C319_PREFIX') == '1':
                prefix = {'status': save_status,
                          'file_exists': os.path.exists(save_path),
                          'level': created[0].level,
                          'xy': saved_xy,
                          'progress': earned}
                with open(os.path.join(out_dir, 'c319-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertIn('Journey saved', save_status)
            self.assertTrue(os.path.exists(save_path))
            saved_bytes = open(save_path, 'rb').read()
            doc = placed_checkpoint.read_payload(save_path)
            self.assertEqual(placed_checkpoint.document_profile(doc),
                             placed_checkpoint.FAREWELL_WALK_PROFILE)
            self.assertEqual(json.loads(doc)['walker']['x'], saved_xy[0])
            self.assertEqual(json.loads(doc)['walker']['y'], saved_xy[1])

            # Restart to unearned state, then refuse Load frame preparation.
            act('Restart')
            self.assertEqual(created[0].level, 'l1_3')
            reset = progress()
            self.assertNotEqual(reset.get('current_owner'),
                                earned.get('current_owner'))
            set_path()
            frame_before = panel.winfo_children()[0].image
            fault = {'count': 0}
            real_photo = ImageTk.PhotoImage

            def fail_load_photo(*args, **kwargs):
                if fault['count'] == 0:
                    fault['count'] += 1
                    ImageTk.PhotoImage = real_photo
                    raise RuntimeError('injected C319 Load photo refusal')
                return real_photo(*args, **kwargs)

            gate('before C319 Load fault')
            before = {'xy': [created[0].walker.x, created[0].walker.y],
                      'progress': progress(),
                      'level': created[0].level}
            ImageTk.PhotoImage = fail_load_photo
            try:
                act('Load journey')
            finally:
                ImageTk.PhotoImage = real_photo
            self.assertEqual(fault['count'], 1)
            fault_status = status()
            self.assertIn('Journey load refused', fault_status)
            self.assertIn('injected C319 Load photo refusal', fault_status)
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             before['xy'])
            self.assertEqual(created[0].level, before['level'])
            self.assertIs(panel.winfo_children()[0].image, frame_before)
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(progress().get(key),
                                 before['progress'].get(key), key)
            self.assertEqual(open(save_path, 'rb').read(), saved_bytes)

            # Same-path retry restores the saved earned position.
            gate('before C319 Load retry')
            act('Load journey')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             saved_xy)
            self.assertEqual(created[0].level, 'l1_3')
            self.assertIsNone(created[0].view)
            loaded = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(loaded.get(key), earned.get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            artifact = {
                'save_status': save_status,
                'save_xy': saved_xy,
                'save_profile': placed_checkpoint.FAREWELL_WALK_PROFILE,
                'save_sha256': __import__('hashlib').sha256(
                    saved_bytes).hexdigest(),
                'save_path': save_path,
                'restart_xy': before['xy'],
                'refusal_status': fault_status,
                'refusal_receiver_unchanged': True,
                'load_xy': saved_xy,
                'load_progress_preserved': True,
                'bracelet': [1019, 1],
            }
            with open(os.path.join(out_dir, 'c319-save-load.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c319_graphical_resume(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        path = os.environ.get('C319_SAVE_PATH')
        if not path or not os.path.exists(path):
            self.skipTest('C319_SAVE_PATH is not set')
        _probe_gate(self, 'before C319 graphical resume')
        saved_bytes = open(path, 'rb').read()
        profile = placed_checkpoint.document_profile(saved_bytes)
        self.assertEqual(profile, placed_checkpoint.FAREWELL_WALK_PROFILE)
        saved_walker = json.loads(saved_bytes)['walker']
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C319 resumed journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None
            session = created[0]
            self.assertEqual(session.level, 'l1_3')
            self.assertEqual([session.walker.x, session.walker.y],
                             [saved_walker['x'], saved_walker['y']])
            self.assertIsNone(session.view)

            def progress():
                stream = io.StringIO()
                session.print_inspect(stream)
                return json.loads(stream.getvalue())

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and session.level != level):
                    panel.update()
                    time.sleep(0.02)
                if session.level != level:
                    self.fail('level %r not reached: %r'
                              % (level, _journey_status(panel)))

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (session.view is not None
                            and session.view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r'
                          % (page, _journey_status(panel)))

            def pick(key):
                keys = list(session.view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C319 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            resumed = progress()
            bracelets = [row for row in session._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])
            self.assertEqual(session.calculated_diary.roots[0].key, 482)

            gate('before C319 resumed exit')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertIsNone(session.view)
            arrival = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(arrival.get(key), resumed.get(key), key)
            self.assertEqual(session.calculated_diary.roots[0].key, 482)
            bracelets = [row for row in session._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            gate('before C319 resumed priest')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            pick(568)
            self.assertIsNone(session.view)
            after = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after.get(key), resumed.get(key), key)
            bracelets = [row for row in session._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            artifact = {
                'save_path': path,
                'save_sha256': __import__('hashlib').sha256(
                    saved_bytes).hexdigest(),
                'profile': profile,
                'resumed_xy': [saved_walker['x'], saved_walker['y']],
                'resumed_owner': resumed.get('current_owner'),
                'resumed_diary': 482,
                'bracelet_before': [1019, 1],
                'destination_level': session.level,
                'entry_token': 'L1_2_e_L1_3',
                'priest_page': 5224,
                'priest_reply': 568,
                'progress_preserved': True,
                'bracelet_after': [1019, 1],
            }
            out_dir = os.path.join(_acquisition(), 'save-shots')
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, 'c319-graphical-resume.json'),
                      'w', encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.main([
                            '--play', 'l1_3',
                            '--resume-checkpoint', path])
        finally:
            tkinter.Tk.mainloop = original
        self.assertEqual(len(created), 1)

    def test_zzzzzzzzzzzzzz_c320_forward_farewell_load(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        _probe_gate(self, 'before C320 forward farewell Load')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        save_path = os.path.join(out_dir, 'c320-farewell.journey')
        if os.path.exists(save_path):
            os.remove(save_path)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C320 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text, pump=True):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                if pump:
                    panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                if created[0].level != level:
                    self.fail('level %r not reached: %r'
                              % (level, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C320 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def set_path():
                entry = find_entries(panel)[0]
                entry.delete(0, 'end')
                entry.insert(0, save_path)
                panel.update()

            def move_ground():
                label = panel.winfo_children()[0]
                session = created[0]
                cell = (session.walker.x // 12, session.walker.y // 9)
                for radius in range(2, 9):
                    for dx, dy in ((radius, 0), (0, radius),
                                   (-radius, 0), (0, -radius),
                                   (radius, radius), (-radius, radius),
                                   (radius, -radius), (-radius, -radius)):
                        cx, cy = cell[0] + dx, cell[1] + dy
                        wx, wy = cx * 12 + 6, cy * 9 + 4
                        ix, iy = wx // 5, wy // 5
                        if (ix < 12 or iy < 12
                                or ix >= label.image.width() - 12
                                or iy >= label.image.height() - 12):
                            continue
                        if any(item['box'][0] <= ix <= item['box'][2]
                               and item['box'][1] <= iy <= item['box'][3]
                               for item in panel.journey_markers):
                            continue
                        if session.walker.blocked(wx, wy):
                            continue
                        ox = max(0, (label.winfo_width()
                                     - label.image.width()) // 2)
                        oy = max(0, (label.winfo_height()
                                     - label.image.height()) // 2)
                        gate('before C320 ground move')
                        label.event_generate('<Button-1>',
                                             x=ox + ix, y=oy + iy)
                        panel.update()
                        motion = getattr(panel, 'journey_motion', None) or {}
                        if (motion.get('state') == 'MOVING'
                                and motion.get('kind') == 'ground'):
                            deadline = time.monotonic() + 30.0
                            while (time.monotonic() < deadline
                                   and motion.get('index', 0) < 1):
                                panel.update()
                                time.sleep(0.02)
                            if motion.get('index', 0) > 0:
                                return
                self.fail('no ground route: %s' % status())

            # Earn, move, save, then Take the packaged exit.
            gate('before C320 Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)
            move_ground()
            act('Stop')
            saved_xy = [created[0].walker.x, created[0].walker.y]
            earned = progress()
            set_path()
            act('Save journey')
            self.assertIn('Journey saved', status())
            with open(save_path, 'rb') as stream:
                saved_bytes = stream.read()
            self.assertEqual(placed_checkpoint.document_profile(saved_bytes),
                             placed_checkpoint.FAREWELL_WALK_PROFILE)
            gate('before C320 exit')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].entry_point['name'],
                             'L1_2_e_L1_3')
            gate('before C320 forward priest')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            forward = progress()
            forward_xy = [created[0].walker.x, created[0].walker.y]
            forward_photo = panel.winfo_children()[0].image
            forward_frame = hashlib.sha256(
                ImageTk.getimage(forward_photo).convert('RGBA').tobytes()
            ).hexdigest()
            set_path()

            restart_state = None
            if (os.environ.get('C320_RESTART') == '1'
                    or os.environ.get('C320_RESTART_PREFIX') == '1'):
                restart_fault = {'count': 0}
                real_restart_photo = ImageTk.PhotoImage

                def fail_restart_photo(*args, **kwargs):
                    if restart_fault['count'] == 0:
                        restart_fault['count'] += 1
                        ImageTk.PhotoImage = real_restart_photo
                        raise RuntimeError(
                            'injected C320 Restart preparation refusal')
                    return real_restart_photo(*args, **kwargs)

                gate('before C320 Restart fault')
                ImageTk.PhotoImage = fail_restart_photo
                try:
                    act('Restart', pump=False)
                finally:
                    ImageTk.PhotoImage = real_restart_photo
                self.assertEqual(restart_fault['count'], 1, status())
                restart_status = status()
                self.assertIn('Journey restart refused', restart_status)
                self.assertIn('injected C320 Restart preparation refusal',
                              restart_status)
                restart_photo = panel.winfo_children()[0].image
                restart_frame = hashlib.sha256(
                    ImageTk.getimage(restart_photo).convert('RGBA').tobytes()
                ).hexdigest()
                self.assertEqual(restart_frame, forward_frame)
                self.assertEqual(created[0].level, 'l1_2')
                self.assertEqual([created[0].walker.x, created[0].walker.y],
                                 forward_xy)
                self.assertEqual(created[0].entry_point['name'],
                                 'L1_2_e_L1_3')
                restart_progress = progress()
                for key in ('current_owner', 'committed_overrides',
                            'quest_requests', 'calculated_diary',
                            'calculated_diary_rows'):
                    self.assertEqual(restart_progress.get(key),
                                     forward.get(key), key)
                origin_present = hasattr(created[0],
                                         '_journey_origin_start')

                if os.environ.get('C320_RESTART_PREFIX') == '1':
                    gate('before C320 Load after refused Restart')
                    act('Load journey')
                    prefix2 = {
                        'restart_status': restart_status,
                        'origin_present_after_restart': origin_present,
                        'origin_after_restart': getattr(
                            created[0], '_journey_origin_start', '<absent>'),
                        'load_status': status(),
                        'level': created[0].level,
                        'xy': [created[0].walker.x, created[0].walker.y],
                        'entry': dict(created[0].entry_point or {}),
                        'file_exists': os.path.exists(save_path),
                    }
                    with open(os.path.join(
                            out_dir, 'c320-restart-prefix.json'), 'w',
                            encoding='utf-8') as stream:
                        json.dump(prefix2, stream, ensure_ascii=False,
                                  sort_keys=True, indent=2)
                        stream.write('\n')
                    panel.destroy()
                    root.destroy()
                    return

                self.assertFalse(origin_present)
                restart_state = {
                    'status': restart_status,
                    'photo': restart_photo,
                    'frame': restart_frame,
                    'xy': list(forward_xy),
                    'entry': dict(created[0].entry_point or {}),
                    'progress': restart_progress,
                    'origin_absent': True,
                }

            if os.environ.get('C320_PREFIX') == '1':
                gate('before C320 old Load')
                act('Load journey')
                prefix = {
                    'status': status(),
                    'level': created[0].level,
                    'xy': [created[0].walker.x, created[0].walker.y],
                    'entry': dict(created[0].entry_point or {}),
                    'same_photo': panel.winfo_children()[0].image is forward_photo,
                    'file_exists': os.path.exists(save_path),
                }
                with open(os.path.join(out_dir, 'c320-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return

            # Reached Load photo refusal from the forward receiver.
            fault = {'count': 0}
            real_photo = ImageTk.PhotoImage

            def fail_load_photo(*args, **kwargs):
                if fault['count'] == 0:
                    fault['count'] += 1
                    ImageTk.PhotoImage = real_photo
                    raise RuntimeError('injected C320 forward Load photo refusal')
                return real_photo(*args, **kwargs)

            gate('before C320 forward Load fault')
            pre = {
                'level': created[0].level,
                'xy': [created[0].walker.x, created[0].walker.y],
                'scene': id(created[0].walk_scene),
                'player': id(created[0].walker),
                'entry': dict(created[0].entry_point or {}),
                'photo': panel.winfo_children()[0].image,
                'frame': forward_frame,
                'progress': progress(),
            }
            ImageTk.PhotoImage = fail_load_photo
            try:
                act('Load journey', pump=False)
            finally:
                ImageTk.PhotoImage = real_photo
            self.assertEqual(fault['count'], 1, status())
            fault_status = status()
            self.assertIn('Journey load refused', fault_status)
            self.assertIn('injected C320 forward Load photo refusal',
                          fault_status)
            post_photo = panel.winfo_children()[0].image
            self.assertIs(post_photo, pre['photo'])
            self.assertEqual(hashlib.sha256(
                ImageTk.getimage(post_photo).convert('RGBA').tobytes()
            ).hexdigest(), pre['frame'])
            self.assertEqual(created[0].level, 'l1_2')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             pre['xy'])
            self.assertEqual(id(created[0].walk_scene), pre['scene'])
            self.assertEqual(id(created[0].walker), pre['player'])
            self.assertEqual(dict(created[0].entry_point or {}), pre['entry'])
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(progress().get(key),
                                 pre['progress'].get(key), key)
            with open(save_path, 'rb') as stream:
                self.assertEqual(stream.read(), saved_bytes)

            # Same button retry installs the saved origin.
            gate('before C320 forward Load retry')
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_3')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             saved_xy)
            self.assertIsNone(created[0].entry_point)
            self.assertIsNone(created[0].view)
            self.assertEqual(panel.journey_marker_level, 'l1_3')
            self.assertIsNone(panel.journey_exit_choice)
            if panel.journey_actor_choice is not None:
                self.assertEqual(tuple(panel.journey_actor_choice['position']),
                                 (284, 68))
            motion = getattr(panel, 'journey_motion', None) or {}
            self.assertNotEqual(motion.get('state'), 'MOVING')
            loaded = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(loaded.get(key), earned.get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            # Take the packaged exit again and play Priest.
            gate('before C320 second exit')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].entry_point['name'],
                             'L1_2_e_L1_3')
            gate('before C320 second priest')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            after = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after.get(key), earned.get(key), key)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            artifact = {
                'restart_refused': restart_state is not None,
                'restart_status': (restart_state or {}).get('status'),
                'origin_absent_after_refused_restart': bool(restart_state),
                'saved_xy': saved_xy,
                'save_sha256': hashlib.sha256(saved_bytes).hexdigest(),
                'forward_xy': forward_xy,
                'forward_entry': 'L1_2_e_L1_3',
                'refusal_status': fault_status,
                'refusal_forward_unchanged': True,
                'loaded_level': 'l1_3',
                'loaded_xy': saved_xy,
                'loaded_entry_cleared': True,
                'earned_progress_preserved': True,
                'second_entry': 'L1_2_e_L1_3',
                'priest_page': 5224,
                'priest_reply': 568,
                'bracelet': [1019, 1],
            }
            artifact_name = ('c320-restart-forward-load.json'
                             if restart_state is not None
                             else 'c320-forward-load.json')
            with open(os.path.join(out_dir, artifact_name), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

    def test_zzzzzzzzzzzzzz_c321_one_load_snapshot(self):
        from unittest import mock
        import tkinter
        from PIL import ImageTk
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        _probe_gate(self, 'before C321 one-snapshot Load')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        save_path = os.path.join(out_dir, 'c321-snapshot.journey')
        if os.path.exists(save_path):
            os.remove(save_path)
        created = []
        data_store = {}
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before opening C321 journey')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text, pump=True):
                gate('before %s' % text)
                button = find_button(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                if pump:
                    panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                stream = io.StringIO()
                created[0].print_inspect(stream)
                return json.loads(stream.getvalue())

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                if created[0].level != level:
                    self.fail('level %r not reached: %r'
                              % (level, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C321 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def set_path():
                entry = find_entries(panel)[0]
                entry.delete(0, 'end')
                entry.insert(0, save_path)
                panel.update()

            def move_ground():
                label = panel.winfo_children()[0]
                session = created[0]
                cell = (session.walker.x // 12, session.walker.y // 9)
                for radius in range(2, 9):
                    for dx, dy in ((radius, 0), (0, radius),
                                   (-radius, 0), (0, -radius),
                                   (radius, radius), (-radius, radius),
                                   (radius, -radius), (-radius, -radius)):
                        cx, cy = cell[0] + dx, cell[1] + dy
                        wx, wy = cx * 12 + 6, cy * 9 + 4
                        ix, iy = wx // 5, wy // 5
                        if (ix < 12 or iy < 12
                                or ix >= label.image.width() - 12
                                or iy >= label.image.height() - 12):
                            continue
                        if any(item['box'][0] <= ix <= item['box'][2]
                               and item['box'][1] <= iy <= item['box'][3]
                               for item in panel.journey_markers):
                            continue
                        if session.walker.blocked(wx, wy):
                            continue
                        ox = max(0, (label.winfo_width()
                                     - label.image.width()) // 2)
                        oy = max(0, (label.winfo_height()
                                     - label.image.height()) // 2)
                        gate('before C321 ground move')
                        label.event_generate('<Button-1>',
                                             x=ox + ix, y=oy + iy)
                        panel.update()
                        motion = getattr(panel, 'journey_motion', None) or {}
                        if (motion.get('state') == 'MOVING'
                                and motion.get('kind') == 'ground'):
                            deadline = time.monotonic() + 30.0
                            while (time.monotonic() < deadline
                                   and motion.get('index', 0) < 1):
                                panel.update()
                                time.sleep(0.02)
                            if motion.get('index', 0) > 0:
                                return
                self.fail('no ground route: %s' % status())

            gate('before C321 Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)
            move_ground()
            act('Stop')
            a_xy = [created[0].walker.x, created[0].walker.y]
            data_store['a_xy'] = list(a_xy)
            a_progress = progress()
            set_path()
            act('Save journey')
            self.assertIn('Journey saved', status())
            with open(save_path, 'rb') as stream:
                a_bytes = stream.read()
            self.assertEqual(placed_checkpoint.document_profile(a_bytes),
                             placed_checkpoint.FAREWELL_WALK_PROFILE)
            move_ground()
            act('Stop')
            b_xy = [created[0].walker.x, created[0].walker.y]
            data_store['b_xy'] = list(b_xy)
            self.assertNotEqual(a_xy, b_xy)
            set_path()
            act('Save journey')
            with open(save_path, 'rb') as stream:
                b_bytes = stream.read()
            self.assertEqual(placed_checkpoint.document_profile(b_bytes),
                             placed_checkpoint.FAREWELL_WALK_PROFILE)
            self.assertNotEqual(a_bytes, b_bytes)
            data_store['a'] = a_bytes
            data_store['b'] = b_bytes

            with open(save_path, 'wb') as stream:
                stream.write(a_bytes)
            with open(save_path, 'rb') as stream:
                self.assertEqual(stream.read(), a_bytes)
            real_read = placed_checkpoint.read_payload
            reads = []

            def replace_after_first(path):
                data = real_read(path)
                reads.append([os.fspath(path), len(data)])
                if len(reads) == 1:
                    with open(save_path, 'wb') as stream:
                        stream.write(b_bytes)
                return data

            gate('before C321 replaced Load A')
            placed_checkpoint.read_payload = replace_after_first
            try:
                act('Load journey', pump=False)
            finally:
                placed_checkpoint.read_payload = real_read
            loaded_xy = [created[0].walker.x, created[0].walker.y]
            load_status = status()
            if os.environ.get('C321_PREFIX') == '1':
                prefix = {
                    'read_count': len(reads),
                    'load_status': load_status,
                    'a_xy': a_xy, 'b_xy': b_xy, 'loaded_xy': loaded_xy,
                    'level': created[0].level,
                    'entry': dict(created[0].entry_point or {}),
                    'file_is_b': open(save_path, 'rb').read() == b_bytes,
                }
                with open(os.path.join(out_dir, 'c321-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return

            self.assertEqual(len(reads), 1, (load_status, reads))
            self.assertEqual(loaded_xy, a_xy, (len(reads), load_status, reads))
            self.assertIn('Journey loaded', load_status)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].level, 'l1_3')
            self.assertEqual(panel.journey_marker_level, 'l1_3')
            with open(save_path, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)
            first = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(first.get(key), a_progress.get(key), key)

            gate('before C321 separate Load B')
            act('Load journey')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             b_xy)
            self.assertIsNone(created[0].view)

            gate('before C321 exit')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].entry_point['name'],
                             'L1_2_e_L1_3')
            gate('before C321 Priest')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            bracelets = [row for row in created[0]._inventory_rows()
                         if row['reference'] == 1019]
            self.assertEqual([(row['reference'], row['amount'])
                              for row in bracelets], [(1019, 1)])

            artifact = {
                'a_xy': a_xy, 'b_xy': b_xy, 'loaded_a_xy': loaded_xy,
                'same_action_read_count': len(reads),
                'file_replaced_after_first_read': True,
                'second_load_xy': b_xy,
                'priest_page': 5224, 'priest_reply': 568,
                'bracelet': [1019, 1],
                'a_sha256': hashlib.sha256(a_bytes).hexdigest(),
                'b_sha256': hashlib.sha256(b_bytes).hexdigest(),
            }
            with open(os.path.join(out_dir, 'c321-load-snapshot.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

        # Graphical first panel uses the same one-read payload; a later fresh
        # invocation sees the replacement document.
        a_bytes = data_store['a']
        b_bytes = data_store['b']
        a_xy = data_store['a_xy']
        b_xy = data_store['b_xy']
        with open(save_path, 'wb') as stream:
            stream.write(a_bytes)
        graph_reads = []
        real_graph_read = placed_checkpoint.read_payload

        def replace_graph_read(path):
            data = real_graph_read(path)
            graph_reads.append([os.fspath(path), len(data)])
            if len(graph_reads) == 1:
                with open(save_path, 'wb') as stream:
                    stream.write(b_bytes)
            return data

        graph_seen = []
        graph_created = []

        def capture_graph(*args, **kwargs):
            session = real_session(*args, **kwargs)
            graph_created.append(session)
            return session

        def fake_graph_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C321 graphical panel')
            find_button(root, 'Open calculated journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None
            graph_seen.append({
                'level': graph_created[0].level,
                'xy': [graph_created[0].walker.x,
                       graph_created[0].walker.y],
                'entry': dict(graph_created[0].entry_point or {}),
                'page': graph_created[0].view,
                'marker': panel.journey_marker_level,
            })
            panel.destroy()
            root.destroy()

        record2 = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated2 = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                                record2, tkinter.Tk)
        placed_checkpoint.read_payload = replace_graph_read
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_graph_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated2):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture_graph):
                        input_play.main([
                            '--play', 'l1_3',
                            '--resume-checkpoint', save_path])
        finally:
            placed_checkpoint.read_payload = real_graph_read
        self.assertEqual(len(graph_reads), 1, (graph_seen, graph_reads))
        self.assertEqual(graph_seen[0]['level'], 'l1_3')
        self.assertEqual(graph_seen[0]['xy'], a_xy)
        self.assertFalse(graph_seen[0]['entry'])
        self.assertIsNone(graph_seen[0]['page'])
        self.assertEqual(graph_seen[0]['marker'], 'l1_3')
        with open(save_path, 'rb') as stream:
            self.assertEqual(stream.read(), b_bytes)

        graph_seen.clear()
        graph_created.clear()
        with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                               side_effect=fake_graph_mainloop):
            with mock.patch.object(tkinter, 'Tk', side_effect=gated2):
                with mock.patch.object(placed_terminal,
                                       'PlacedTerminalSession',
                                       side_effect=capture_graph):
                    input_play.main([
                        '--play', 'l1_3',
                        '--resume-checkpoint', save_path])
        self.assertEqual(graph_seen[0]['xy'], b_xy)
        with open(os.path.join(out_dir, 'c321-graphical.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'first_read_count': 1,
                       'first_xy': a_xy,
                       'replacement_xy': b_xy,
                       'first_page': None,
                       'first_marker': 'l1_3',
                       'fresh_xy': b_xy}, stream,
                      ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')
    def test_zzzzzzzzzzzzzz_c322_context_bound_resume(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        _probe_gate(self, 'before C322 context-bound resume')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        source = os.path.join(
            'runs', 'c255-acq-20261120T164647Z-14508-127300', 'save-shots',
            'c321-snapshot.journey')
        self.assertTrue(os.path.exists(source), source)
        save_path = os.path.join(out_dir, 'c322-resume.journey')
        with open(source, 'rb') as stream:
            saved = stream.read()
        with open(save_path, 'wb') as stream:
            stream.write(saved)
        self.assertEqual(placed_checkpoint.document_profile(saved),
                         placed_checkpoint.FAREWELL_WALK_PROFILE)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def buttons_in(widget):
            return [child for child in widget.winfo_children()
                    if child.winfo_class() == 'Button']

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        def find_text(widget, text):
            for child in widget.winfo_children():
                if (child.winfo_class() == 'Button'
                        and child.cget('text') == text):
                    return child
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def label_texts(widget):
            values = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Label':
                    values.append(child.cget('text'))
                values.extend(label_texts(child))
            return values

        def wait_page(panel, page, timeout=90.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                panel.update()
                if (created[-1].view is not None
                        and created[-1].view['phrase_key'] == page):
                    return
                time.sleep(0.02)
            self.fail('page %r not reached: %r'
                      % (page, _journey_status(panel)))

        def pick(panel, key):
            keys = list(created[-1].view['selectable_keys'])
            self.assertIn(key, keys)
            reply_buttons(panel)[keys.index(key)].invoke()
            panel.update()

        def open_panel(root, label):
            _probe_gate(self, label)
            find_text(root, label).invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            return tops

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C322 alternate commander')
            observed_error = {}
            tops_before = [w for w in root.winfo_children()
                           if w.winfo_class() == 'Toplevel']
            sessions_before = len(created)
            real_walk_load = placed_terminal.PlacedTerminalSession.walk_load_position
            real_walk_enable = placed_terminal.PlacedTerminalSession.walk_enable

            def spy_walk_load(session, path, *args, **kwargs):
                observed_error['loader_called'] = True
                try:
                    return real_walk_load(session, path, *args, **kwargs)
                except Exception as exc:
                    observed_error['error'] = str(exc)
                    raise

            def spy_walk_enable(session, *args, **kwargs):
                try:
                    return real_walk_enable(session, *args, **kwargs)
                except Exception as exc:
                    observed_error.setdefault('enable_error', str(exc))
                    raise
            if os.environ.get('C322_PREFIX') == '1':
                placed_terminal.PlacedTerminalSession.walk_load_position = (
                    spy_walk_load)
                placed_terminal.PlacedTerminalSession.walk_enable = (
                    spy_walk_enable)
            try:
                commander_tops = open_panel(
                    root, 'Open l10_1 commander payment journey (PORT_ONLY)')
            finally:
                if os.environ.get('C322_PREFIX') == '1':
                    placed_terminal.PlacedTerminalSession.walk_load_position = (
                        real_walk_load)
                    placed_terminal.PlacedTerminalSession.walk_enable = (
                        real_walk_enable)
            if os.environ.get('C322_PREFIX') == '1':
                status_text = '\n'.join(label_texts(root))
                result = {
                    'panel_count': len(commander_tops),
                    'tops_before': len(tops_before),
                    'sessions_created': len(created) - sessions_before,
                    'status': status_text,
                    'level': None, 'entry': {}, 'checkpoint_path': None,
                    'loader_called': bool(observed_error.get('loader_called')),
                    'loader_error': observed_error.get('error'),
                    'enable_error': observed_error.get('enable_error'),
                }
                with open(os.path.join(out_dir, 'c322-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(result, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                root.destroy()
                return
            self.assertEqual(len(commander_tops), 1)
            commander = commander_tops[0]
            commander.test_hooks['audio_backend'] = None
            self.assertEqual(created[-1].level, 'l10_1')
            self.assertEqual(commander.journey_marker_level, 'l10_1')
            commander_path = find_entries(commander)[0].get()
            self.assertNotEqual(commander_path, save_path)
            _choose_actor(commander, 'L10.P540_Turbernian_Commander')
            find_text(commander, 'Go to selected actor').invoke()
            wait_page(commander, 7807)
            reply_buttons(commander)[1].invoke()
            wait_page(commander, 8390)
            commander.destroy()
            root.update()

            _probe_gate(self, 'before C322 alternate Zemfira')
            zemfira_tops = open_panel(
                root, 'Open l2_2_1 Zemfira companion journey (PORT_ONLY)')
            self.assertEqual(len(zemfira_tops), 1)
            zemfira = zemfira_tops[0]
            zemfira.test_hooks['audio_backend'] = None
            self.assertEqual(created[-1].level, 'l2_2_1')
            self.assertEqual(zemfira.journey_marker_level, 'l2_2_1')
            self.assertNotEqual(find_entries(zemfira)[0].get(), save_path)
            _choose_actor(zemfira, 'L2_1.P143_Zemfira')
            find_text(zemfira, 'Go to selected actor').invoke()
            wait_page(zemfira, 886)
            pick(zemfira, 4391)
            wait_page(zemfira, 4394)
            zemfira.destroy()
            root.update()

            _probe_gate(self, 'before C322 matching l1_3 resume')
            matching_tops = open_panel(
                root, 'Open calculated journey (PORT_ONLY shared session)')
            self.assertEqual(len(matching_tops), 1)
            panel = matching_tops[0]
            panel.test_hooks['audio_backend'] = None
            self.assertEqual(created[-1].level, 'l1_3')
            self.assertEqual(panel.journey_marker_level, 'l1_3')
            self.assertEqual(find_entries(panel)[0].get(), save_path)
            self.assertEqual([created[-1].walker.x, created[-1].walker.y],
                             [3354, 643])
            self.assertIsNone(created[-1].view)
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            find_text(panel, 'Take selected exit').invoke()
            deadline = time.monotonic() + 90.0
            while (time.monotonic() < deadline
                   and created[-1].level != 'l1_2'):
                panel.update()
                time.sleep(0.02)
            self.assertEqual(created[-1].level, 'l1_2')
            self.assertEqual(created[-1].entry_point['name'],
                             'L1_2_e_L1_3')
            _choose_actor(panel, 'P741_priest1')
            find_text(panel, 'Go to selected actor').invoke()
            wait_page(panel, 5224)
            pick(panel, 568)
            artifact = {
                'commander_level': 'l10_1',
                'commander_page': 7807,
                'commander_reply_page': 8390,
                'commander_marker': 'l10_1',
                'commander_path_not_resume': commander_path != save_path,
                'zemfira_level': 'l2_2_1',
                'zemfira_page': 886,
                'zemfira_reply_page': 4394,
                'zemfira_marker': 'l2_2_1',
                'matching_xy': [3354, 643],
                'matching_marker': 'l1_3',
                'matching_path': save_path,
                'priest_page': 5224,
                'priest_reply': 568,
                'source_sha256': hashlib.sha256(saved).hexdigest(),
            }
            with open(os.path.join(out_dir, 'c322-context.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.main([
                            '--play', 'l1_3',
                            '--resume-checkpoint', save_path])
        finally:
            tkinter.Tk.mainloop = original

        explicit_path = os.path.join(out_dir, 'c322-explicit-target.json')
        with open(explicit_path, 'w', encoding='utf-8') as stream:
            stream.write('{}\n')
        explicit_seen = {}

        def fake_explicit_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C322 explicit-path panel')
            find_text(root, 'Open calculated journey (PORT_ONLY shared session)').invoke()
            root.update()
            panels = [w for w in root.winfo_children()
                      if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(panels), 1)
            panel = panels[0]
            panel.test_hooks['audio_backend'] = None
            explicit_seen['path'] = find_entries(panel)[0].get()
            explicit_seen['xy'] = [created[-1].walker.x,
                                   created[-1].walker.y]
            explicit_seen['marker'] = panel.journey_marker_level
            panel.destroy()
            root.destroy()

        record2 = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated2 = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                                record2, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_explicit_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated2):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.main([
                            '--play', 'l1_3',
                            '--resume-checkpoint', save_path,
                            '--checkpoint-path', explicit_path])
        finally:
            tkinter.Tk.mainloop = original
        self.assertEqual(explicit_seen['path'], explicit_path)
        self.assertEqual(explicit_seen['xy'], [3354, 643])
        self.assertEqual(explicit_seen['marker'], 'l1_3')
        with open(os.path.join(out_dir, 'c322-context.json'), 'r',
                  encoding='utf-8') as stream:
            artifact = json.load(stream)
        artifact['explicit_path'] = explicit_seen['path']
        artifact['explicit_xy'] = explicit_seen['xy']
        with open(os.path.join(out_dir, 'c322-context.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(artifact, stream, ensure_ascii=False,
                      sort_keys=True, indent=2)
            stream.write('\n')
    def test_zzzzzzzzzzzzzz_c323_paid_snapshot(self):
        from unittest import mock
        from collections import Counter
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        _probe_gate(self, 'before C323 paid snapshot')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        save_path = os.path.join(out_dir, 'c323-paid.journey')
        if os.path.exists(save_path):
            os.remove(save_path)
        created = []
        data = {}
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def snapshot():
            stream = io.StringIO()
            created[0].print_inspect(stream)
            return json.loads(stream.getvalue())

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in child.cget('text').lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def find_entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(find_entries(child))
            return found

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C323 commander launch')
            find_text(root, 'Open l10_1 commander payment journey').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before C323 %s' % text)
                button = find_text(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r'
                          % (page, _journey_status(panel)))

            def choices():
                frames = [child for child in panel.winfo_children()
                          if child.winfo_class() == 'Frame']
                return [child for child in frames[-1].winfo_children()
                        if child.winfo_class() == 'Button']

            def set_path():
                entry = find_entries(panel)[0]
                entry.delete(0, 'end')
                entry.insert(0, save_path)
                panel.update()

            def move_ground():
                label = panel.winfo_children()[0]
                session = created[0]
                cell = (session.walker.x // 12, session.walker.y // 9)
                for radius in range(2, 9):
                    for dx, dy in ((radius, 0), (0, radius),
                                   (-radius, 0), (0, -radius)):
                        cx, cy = cell[0] + dx, cell[1] + dy
                        wx, wy = cx * 12 + 6, cy * 9 + 4
                        ix, iy = wx // 5, wy // 5
                        if (ix < 12 or iy < 12
                                or ix >= label.image.width() - 12
                                or iy >= label.image.height() - 12):
                            continue
                        if session.walker.blocked(wx, wy):
                            continue
                        ox = max(0, (label.winfo_width()
                                     - label.image.width()) // 2)
                        oy = max(0, (label.winfo_height()
                                     - label.image.height()) // 2)
                        gate('before C323 ground move')
                        label.event_generate('<Button-1>',
                                             x=ox + ix, y=oy + iy)
                        panel.update()
                        motion = getattr(panel, 'journey_motion', None) or {}
                        if (motion.get('state') == 'MOVING'
                                and motion.get('kind') == 'ground'):
                            deadline = time.monotonic() + 30.0
                            while (time.monotonic() < deadline
                                   and motion.get('index', 0) < 1):
                                panel.update()
                                time.sleep(0.02)
                            if motion.get('index', 0) > 0:
                                return
                self.fail('no paid ground route: %s'
                          % _journey_status(panel))

            gate('before C323 commander')
            _choose_actor(panel, 'L10.P540_Turbernian_Commander')
            act('Go to selected actor')
            wait_page(7807)
            choices()[1].invoke()
            wait_page(8390)
            act('Dismiss')
            _choose_exit(panel, 'tg_exit_L10_2.scr')
            act('Take selected exit')
            self.assertEqual(snapshot()['walker']['level'], 'l10_2')
            _choose_actor(panel, 'L10.P543_Anarchists_Agent')
            act('Go to selected actor')
            wait_page(7741)
            choices()[0].invoke()
            wait_page(7750)
            act('Dismiss')
            self.assertIsNone(created[0].view)
            rows = Counter((row['reference'], row['amount'])
                           for row in created[0]._inventory_rows())
            self.assertEqual(rows, Counter({(812, 995): 1, (532, 1): 1}))
            recipient = dict(created[0].script_owners.get(
                'L10.P543_Anarchists_Agent') or {})
            self.assertEqual(recipient.get('MON_1_0_1'), 5)
            set_path()
            act('Save journey')
            with open(save_path, 'rb') as stream:
                a_bytes = stream.read()
            a_xy = [created[0].walker.x, created[0].walker.y]
            self.assertEqual(placed_checkpoint.document_profile(a_bytes),
                             placed_checkpoint.PAID_L10_PROFILE)
            move_ground()
            act('Stop')
            b_xy = [created[0].walker.x, created[0].walker.y]
            self.assertNotEqual(a_xy, b_xy)
            set_path()
            act('Save journey')
            with open(save_path, 'rb') as stream:
                b_bytes = stream.read()
            self.assertEqual(placed_checkpoint.document_profile(b_bytes),
                             placed_checkpoint.PAID_L10_PROFILE)
            self.assertNotEqual(a_bytes, b_bytes)
            with open(save_path, 'wb') as stream:
                stream.write(a_bytes)
            data.update({'a': a_bytes, 'b': b_bytes,
                         'a_xy': a_xy, 'b_xy': b_xy,
                         'recipient': recipient})
            real_read = placed_checkpoint.read_payload
            reads = []

            def replace_after_first(path):
                payload = real_read(path)
                reads.append([os.fspath(path), len(payload)])
                if len(reads) == 1:
                    with open(save_path, 'wb') as stream:
                        stream.write(b_bytes)
                return payload

            gate('before C323 replaced Load A')
            placed_checkpoint.read_payload = replace_after_first
            try:
                act('Load journey')
            finally:
                placed_checkpoint.read_payload = real_read
            loaded_xy = [created[0].walker.x, created[0].walker.y]
            load_status = _journey_status(panel)
            if os.environ.get('C323_PREFIX') == '1':
                prefix = {
                    'read_count': len(reads),
                    'a_xy': a_xy, 'b_xy': b_xy,
                    'loaded_xy': loaded_xy,
                    'load_status': load_status,
                    'level': created[0].level,
                    'page': (created[0].view or {}).get('phrase_key'),
                    'file_is_b': open(save_path, 'rb').read() == b_bytes,
                }
                with open(os.path.join(out_dir, 'c323-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(prefix, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertEqual(len(reads), 1, (load_status, reads))
            self.assertEqual(loaded_xy, a_xy, (len(reads), load_status))
            self.assertEqual(created[0].level, 'l10_2')
            self.assertIsNone(created[0].view)
            self.assertEqual(panel.journey_marker_level, 'l10_2')
            loaded_rows = Counter(
                (row['reference'], row['amount'])
                for row in created[0]._inventory_rows())
            self.assertEqual(loaded_rows, rows)
            self.assertEqual(created[0].script_owners.get(
                'L10.P543_Anarchists_Agent'), recipient)
            with open(save_path, 'rb') as stream:
                self.assertEqual(stream.read(), b_bytes)
            gate('before C323 separate Load B')
            act('Load journey')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             b_xy)
            _choose_actor(panel, 'L10.P543_Anarchists_Agent')
            act('Go to selected actor')
            wait_page(7741)
            nonpayment = choices()
            self.assertGreaterEqual(len(nonpayment), 2)
            nonpayment[1].invoke()
            panel.update()
            after = snapshot()
            self.assertEqual(Counter(
                (row['reference'], row['amount'])
                for row in created[0]._inventory_rows()), rows)
            self.assertEqual(created[0].script_owners.get(
                'L10.P543_Anarchists_Agent'), recipient)
            artifact = {
                'a_xy': a_xy, 'b_xy': b_xy,
                'loaded_a_xy': loaded_xy,
                'same_action_read_count': len(reads),
                'read_lengths': [entry[1] for entry in reads],
                'a_sha256': hashlib.sha256(a_bytes).hexdigest(),
                'b_sha256': hashlib.sha256(b_bytes).hexdigest(),
                'second_load_xy': b_xy,
                'owner_rows': [[812, 995], [532, 1]],
                'recipient': recipient.get('MON_1_0_1'),
                'p543_page': 7741,
                'post_nonpayment_owner': after.get('current_owner') is not None,
            }
            with open(os.path.join(out_dir, 'c323-paid.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

        a_bytes = data['a']
        b_bytes = data['b']
        a_xy = data['a_xy']
        b_xy = data['b_xy']
        with open(save_path, 'wb') as stream:
            stream.write(a_bytes)
        graph_reads = []
        real_graph_read = placed_checkpoint.read_payload

        def replace_graph_read(path):
            payload = real_graph_read(path)
            graph_reads.append([os.fspath(path), len(payload)])
            if len(graph_reads) == 1:
                with open(save_path, 'wb') as stream:
                    stream.write(b_bytes)
            return payload

        seen = []

        def fake_graph(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C323 graphical commander')
            find_text(root, 'Open l10_1 commander payment journey').invoke()
            root.update()
            panels = [w for w in root.winfo_children()
                      if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(panels), 1)
            panel = panels[0]
            panel.test_hooks['audio_backend'] = None
            seen.append({
                'level': created[-1].level,
                'xy': [created[-1].walker.x, created[-1].walker.y],
                'marker': panel.journey_marker_level,
                'page': (created[-1].view or {}).get('phrase_key'),
                'path': find_entries(panel)[0].get(),
                'rows': Counter((row['reference'], row['amount'])
                                for row in created[-1]._inventory_rows()),
                'recipient': (created[-1].script_owners.get(
                    'L10.P543_Anarchists_Agent') or {}).get('MON_1_0_1'),
            })
            panel.destroy()
            root.destroy()

        record2 = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated2 = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                                record2, tkinter.Tk)
        placed_checkpoint.read_payload = replace_graph_read
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_graph):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated2):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.main([
                            '--play', 'l1_3',
                            '--resume-checkpoint', save_path])
        finally:
            placed_checkpoint.read_payload = real_graph_read
        self.assertEqual(len(graph_reads), 1, (seen, graph_reads))
        self.assertEqual(seen[0]['level'], 'l10_2')
        self.assertEqual(seen[0]['xy'], a_xy)
        self.assertEqual(seen[0]['marker'], 'l10_2')
        self.assertIsNone(seen[0]['page'])
        self.assertEqual(seen[0]['path'], save_path)
        self.assertEqual(seen[0]['rows'],
                         Counter({(812, 995): 1, (532, 1): 1}))
        self.assertEqual(seen[0]['recipient'], 5)
        with open(save_path, 'rb') as stream:
            self.assertEqual(stream.read(), b_bytes)

        seen.clear()
        with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                               side_effect=fake_graph):
            with mock.patch.object(tkinter, 'Tk', side_effect=gated2):
                with mock.patch.object(placed_terminal,
                                       'PlacedTerminalSession',
                                       side_effect=capture):
                    input_play.main([
                        '--play', 'l1_3',
                        '--resume-checkpoint', save_path])
        self.assertEqual(seen[0]['xy'], b_xy)
        with open(os.path.join(out_dir, 'c323-graphical.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'first_read_count': 1,
                       'first_xy': a_xy,
                       'first_marker': 'l10_2',
                       'first_page': None,
                       'first_path': save_path,
                       'first_owner_rows': [[812, 995], [532, 1]],
                       'fresh_xy': b_xy}, stream,
                      ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')
    def test_zzzzzzzzzzzzzz_c324_returned_snapshot(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        _probe_gate(self, 'before C324 returned snapshot')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        source_a = ('runs/c255-acq-20261118T163802Z-22420-771800/'
                    'save-shots/c296-returned.journey')
        source_b = ('runs/c255-acq-20261118T163802Z-22420-771800/'
                    'save-shots/c296-wrong.journey')
        self.assertTrue(os.path.exists(source_a), source_a)
        self.assertTrue(os.path.exists(source_b), source_b)
        path = os.path.join(out_dir, 'c324-returned.journey')
        with open(source_a, 'rb') as stream:
            a_bytes = stream.read()
        with open(source_b, 'rb') as stream:
            b_bytes = stream.read()
        self.assertEqual(placed_checkpoint.document_profile(a_bytes),
                         placed_checkpoint.RETURNED_JOURNEY_PROFILE)
        self.assertEqual(placed_checkpoint.document_profile(b_bytes),
                         placed_checkpoint.RETURNED_JOURNEY_PROFILE)
        with open(path, 'wb') as stream:
            stream.write(a_bytes)
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button':
                    try:
                        if text.lower() in child.cget('text').lower():
                            return child
                    except Exception:
                        pass
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C324 resumed journey button')
            button = find_button(root, 'Open calculated journey')
            self.assertIsNotNone(button)
            button.invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            result = {
                'panel_count': len(tops),
                'level': created[0].level if created else None,
                'entry': dict(created[0].entry_point or {}) if created else {},
                'xy': ([created[0].walker.x, created[0].walker.y]
                       if created else None),
                'page': None if not created or created[0].view is None
                else created[0].view['phrase_key'],
            }
            if os.environ.get('C324_PREFIX') == '1':
                with open(os.path.join(out_dir, 'c324-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(result, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                if tops:
                    tops[0].destroy()
                root.destroy()
                return
            if not tops:
                with open(os.path.join(out_dir, 'c324-refusal.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(result, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                root.destroy()
                return
            panel = tops[0]
            panel.test_hooks['audio_backend'] = None
            result['marker'] = panel.journey_marker_level

            def entries(widget):
                found = []
                for child in widget.winfo_children():
                    if child.winfo_class() == 'Entry':
                        found.append(child)
                    found.extend(entries(child))
                return found
            result['path'] = entries(panel)[0].get()
            with open(os.path.join(out_dir, 'c324-returned.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(result, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        real_read = placed_checkpoint.read_payload
        reads = []

        def replace_after_first(target):
            payload = real_read(target)
            reads.append([os.fspath(target), len(payload)])
            if len(reads) == 1:
                with open(path, 'wb') as stream:
                    stream.write(b_bytes)
            return payload

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        original = tkinter.Tk.mainloop
        placed_checkpoint.read_payload = replace_after_first
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.main([
                            '--play', 'l1_3',
                            '--resume-checkpoint', path])
        finally:
            placed_checkpoint.read_payload = real_read
            tkinter.Tk.mainloop = original
        if os.environ.get('C324_PREFIX') == '1':
            return
        self.assertEqual(len(reads), 1, reads)
        with open(os.path.join(out_dir, 'c324-returned.json'), encoding='utf-8') as stream:
            result = json.load(stream)
        self.assertEqual(result['panel_count'], 1)
        self.assertEqual(result['level'], 'l1_2')
        self.assertEqual(result['entry']['name'], 'L1_2_e_L1_1')
        self.assertEqual(result['xy'], [3750, 2722])
        self.assertIsNone(result['page'])
        self.assertEqual(result['marker'], 'l1_2')
        self.assertEqual(result['path'], path)
        self.assertEqual(os.path.getsize(path), len(b_bytes))

        # A separate invocation selects the replacement B and refuses its
        # wrong returned entry; it does not reuse the first action's payload.
        created.clear()
        with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                               side_effect=fake_mainloop):
            with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                with mock.patch.object(placed_terminal,
                                       'PlacedTerminalSession',
                                       side_effect=capture):
                    input_play.main([
                        '--play', 'l1_3',
                        '--resume-checkpoint', path])
        with open(os.path.join(out_dir, 'c324-refusal.json'), encoding='utf-8') as stream:
            refused = json.load(stream)
        self.assertEqual(refused['panel_count'], 0)
    def test_zzzzzzzzzzzzzz_c324_chapter_route(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        _probe_gate(self, 'before C324 chapter route')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        fpath = os.path.join(out_dir, 'c324-forward.journey')
        gpath = os.path.join(out_dir, 'c324-guardian.journey')
        rpath = os.path.join(out_dir, 'c324-returned.journey')
        for path in (fpath, gpath, rpath):
            if os.path.exists(path):
                os.remove(path)
        created = []
        data = {}
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if child.winfo_class() == 'Button' and (
                            child.cget('text') == text):
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def entries(widget):
            found = []
            for child in widget.winfo_children():
                if child.winfo_class() == 'Entry':
                    found.append(child)
                found.extend(entries(child))
            return found

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        original = tkinter.Tk.mainloop

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C324 journey open')
            find_text(root, 'Open calculated journey (PORT_ONLY shared session)').invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None

            def gate(label):
                _probe_gate(self, label)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before C324 %s' % text)
                button = find_text(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_level(level, timeout=90.0):
                deadline = time.monotonic() + timeout
                while (time.monotonic() < deadline
                       and created[0].level != level):
                    panel.update()
                    time.sleep(0.02)
                self.assertEqual(created[0].level, level)

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C324 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def set_path(path):
                entry = entries(panel)[0]
                entry.delete(0, 'end')
                entry.insert(0, path)
                panel.update()

            def save(path):
                set_path(path)
                act('Save journey')
                with open(path, 'rb') as stream:
                    return stream.read()

            def move_ground():
                label = panel.winfo_children()[0]
                session = created[0]
                cell = (session.walker.x // 12, session.walker.y // 9)
                for radius in range(2, 9):
                    for dx, dy in ((radius, 0), (0, radius),
                                   (-radius, 0), (0, -radius),
                                   (radius, radius), (-radius, radius),
                                   (radius, -radius), (-radius, -radius)):
                        cx, cy = cell[0] + dx, cell[1] + dy
                        wx, wy = cx * 12 + 6, cy * 9 + 4
                        ix, iy = wx // 5, wy // 5
                        if (ix < 12 or iy < 12
                                or ix >= label.image.width() - 12
                                or iy >= label.image.height() - 12):
                            continue
                        if any(item['box'][0] <= ix <= item['box'][2]
                               and item['box'][1] <= iy <= item['box'][3]
                               for item in panel.journey_markers):
                            continue
                        if session.walker.blocked(wx, wy):
                            continue
                        ox = max(0, (label.winfo_width()
                                     - label.image.width()) // 2)
                        oy = max(0, (label.winfo_height()
                                     - label.image.height()) // 2)
                        gate('before C324 ground move')
                        label.event_generate('<Button-1>',
                                             x=ox + ix, y=oy + iy)
                        panel.update()
                        motion = getattr(panel, 'journey_motion', None) or {}
                        if (motion.get('state') == 'MOVING'
                                and motion.get('kind') == 'ground'):
                            deadline = time.monotonic() + 30.0
                            while (time.monotonic() < deadline
                                   and motion.get('index', 0) < 1):
                                panel.update()
                                time.sleep(0.02)
                            if motion.get('index', 0) > 0:
                                return
                self.fail('no ground route: %s' % status())

            gate('before C324 Kotar')
            _choose_actor(panel, 'P1_Kotar')
            act('Go to selected actor')
            wait_page(16546)
            for key in (13649, 15021, 13699):
                pick(key)
            self.assertIsNone(created[0].view)
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].entry_point['name'],
                             'L1_2_e_L1_3')
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            move_ground()
            act('Stop')
            a_xy = [created[0].walker.x, created[0].walker.y]
            a_bytes = save(fpath)
            self.assertEqual(placed_checkpoint.document_profile(a_bytes),
                             placed_checkpoint.JOURNEY_WALK_PROFILE)
            move_ground()
            act('Stop')
            b_xy = [created[0].walker.x, created[0].walker.y]
            self.assertNotEqual(a_xy, b_xy)
            b_bytes = save(fpath)
            self.assertEqual(placed_checkpoint.document_profile(b_bytes),
                             placed_checkpoint.JOURNEY_WALK_PROFILE)
            self.assertNotEqual(a_bytes, b_bytes)
            data.update({'a': a_bytes, 'b': b_bytes,
                         'a_xy': a_xy, 'b_xy': b_xy})
            with open(fpath, 'wb') as stream:
                stream.write(a_bytes)
            real_read = placed_checkpoint.read_payload
            reads = []

            def replace_after_first(target):
                payload = real_read(target)
                reads.append([os.fspath(target), len(payload)])
                if len(reads) == 1:
                    with open(fpath, 'wb') as stream:
                        stream.write(b_bytes)
                return payload

            gate('before C324 forward Load A')
            placed_checkpoint.read_payload = replace_after_first
            try:
                act('Load journey')
            finally:
                placed_checkpoint.read_payload = real_read
            loaded = [created[0].walker.x, created[0].walker.y]
            load_status = status()
            if os.environ.get('C324_FORWARD_PREFIX') == '1':
                with open(os.path.join(out_dir, 'c324-forward-prefix.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump({'read_count': len(reads), 'a_xy': a_xy,
                               'b_xy': b_xy, 'loaded_xy': loaded,
                               'status': load_status}, stream,
                              ensure_ascii=False, sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            self.assertEqual(len(reads), 1, (load_status, reads))
            self.assertEqual(loaded, a_xy)
            self.assertIsNone(created[0].view)
            self.assertEqual(panel.journey_marker_level, 'l1_2')
            gate('before C324 forward Load B')
            act('Load journey')
            self.assertEqual([created[0].walker.x, created[0].walker.y], b_xy)
            # Continue to the guardian chapter.
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            act('Take selected exit')
            wait_level('l1_1')
            gate('before C324 guardian')
            _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
            act('Go to selected actor')
            wait_page(2237)
            pick(2238)
            self.assertIsNone(created[0].view)
            g_bytes = save(gpath)
            data['g'] = g_bytes
            self.assertEqual(placed_checkpoint.document_profile(g_bytes),
                             placed_checkpoint.GUARDIAN_WALK_PROFILE)
            set_path(gpath)
            act('Load journey')
            self.assertEqual(created[0].level, 'l1_1')
            self.assertIsNone(created[0].view)
            self.assertEqual(panel.journey_marker_level, 'l1_1')
            # Return to l1_2 and save the returned chapter.
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].entry_point['name'],
                             'L1_2_e_L1_1')
            r_a_xy = [created[0].walker.x, created[0].walker.y]
            r_a = save(rpath)
            self.assertEqual(placed_checkpoint.document_profile(r_a),
                             placed_checkpoint.RETURNED_JOURNEY_PROFILE)
            move_ground()
            act('Stop')
            r_b_xy = [created[0].walker.x, created[0].walker.y]
            self.assertNotEqual(r_a_xy, r_b_xy)
            r_b = save(rpath)
            self.assertEqual(placed_checkpoint.document_profile(r_b),
                             placed_checkpoint.RETURNED_JOURNEY_PROFILE)
            self.assertNotEqual(r_a, r_b)
            data.update({'r_a': r_a, 'r_b': r_b,
                         'r_a_xy': r_a_xy, 'r_b_xy': r_b_xy})
            with open(rpath, 'wb') as stream:
                stream.write(r_a)
            set_path(rpath)
            act('Load journey')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             r_a_xy)
            with open(rpath, 'wb') as stream:
                stream.write(r_b)
            act('Load journey')
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             r_b_xy)
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            artifact = {
                'forward': {'a_xy': a_xy, 'b_xy': b_xy,
                            'read_count': 1,
                            'a_sha256': hashlib.sha256(a_bytes).hexdigest(),
                            'b_sha256': hashlib.sha256(b_bytes).hexdigest()},
                'guardian': {'level': 'l1_1',
                             'held_loaded': True,
                             'sha256': hashlib.sha256(g_bytes).hexdigest()},
                'returned': {'a_xy': r_a_xy, 'b_xy': r_b_xy,
                             'held_a_loaded': True,
                             'held_b_loaded': True,
                             'priest_reply': 568,
                             'a_sha256': hashlib.sha256(r_a).hexdigest(),
                             'b_sha256': hashlib.sha256(r_b).hexdigest()},
            }
            with open(os.path.join(out_dir, 'c324-route.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.play(scene, scale=7, levels_pak=levels,
                                        scripts_pak=scripts,
                                        persons_pak=persons, sdb_pak=sdb,
                                        dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original

        r_a = data['r_a']
        r_b = data['r_b']
        r_a_xy = data['r_a_xy']
        r_b_xy = data['r_b_xy']
        with open(rpath, 'wb') as stream:
            stream.write(r_a)
        graph_reads = []
        real_graph_read = placed_checkpoint.read_payload

        def replace_graph_read(target):
            payload = real_graph_read(target)
            graph_reads.append([os.fspath(target), len(payload)])
            if len(graph_reads) == 1:
                with open(rpath, 'wb') as stream:
                    stream.write(r_b)
            return payload

        seen = {}

        def fake_graph(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C324 returned graphical')
            find_text(root, 'Open calculated journey (PORT_ONLY shared session)').invoke()
            root.update()
            panels = [w for w in root.winfo_children()
                      if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(panels), 1)
            panel = panels[0]
            panel.test_hooks['audio_backend'] = None
            seen.update({
                'level': created[-1].level,
                'entry': dict(created[-1].entry_point or {}),
                'xy': [created[-1].walker.x, created[-1].walker.y],
                'marker': panel.journey_marker_level,
                'page': (created[-1].view or {}).get('phrase_key'),
            })
            panel.destroy()
            root.destroy()

        record2 = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated2 = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                                record2, tkinter.Tk)
        placed_checkpoint.read_payload = replace_graph_read
        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_graph):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated2):
                    with mock.patch.object(placed_terminal,
                                           'PlacedTerminalSession',
                                           side_effect=capture):
                        input_play.main([
                            '--play', 'l1_3',
                            '--resume-checkpoint', rpath])
        finally:
            placed_checkpoint.read_payload = real_graph_read
        self.assertEqual(len(graph_reads), 1, graph_reads)
        self.assertEqual(seen['level'], 'l1_2')
        self.assertEqual(seen['entry']['name'], 'L1_2_e_L1_1')
        self.assertEqual(seen['xy'], r_a_xy)
        self.assertEqual(seen['marker'], 'l1_2')
        self.assertIsNone(seen['page'])
        with open(os.path.join(out_dir, 'c324-route.json'), 'r',
                  encoding='utf-8') as stream:
            artifact = json.load(stream)
        artifact['returned']['graphical_read_count'] = 1
        artifact['returned']['graphical_xy'] = r_a_xy
        artifact['returned']['graphical_marker'] = 'l1_2'
        with open(os.path.join(out_dir, 'c324-route.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(artifact, stream, ensure_ascii=False,
                      sort_keys=True, indent=2)
            stream.write('\n')
    def test_zzzzzzzzzzzzzz_c324_startup_chapters(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal
        import placed_checkpoint

        fpath = os.environ.get('C324_FORWARD_SAVE')
        gpath = os.environ.get('C324_GUARDIAN_SAVE')
        if not fpath or not gpath:
            self.skipTest('C324 chapter save paths are not set')
        self.assertTrue(os.path.exists(fpath), fpath)
        self.assertTrue(os.path.exists(gpath), gpath)
        with open(fpath, 'rb') as stream:
            fbytes = stream.read()
        with open(gpath, 'rb') as stream:
            gbytes = stream.read()
        fdoc = json.loads(fbytes)
        gdoc = json.loads(gbytes)
        self.assertEqual(placed_checkpoint.document_profile(fbytes),
                         placed_checkpoint.JOURNEY_WALK_PROFILE)
        self.assertEqual(placed_checkpoint.document_profile(gbytes),
                         placed_checkpoint.GUARDIAN_WALK_PROFILE)
        _probe_gate(self, 'before C324 chapter startup')
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if child.winfo_class() == 'Button' and (
                            child.cget('text') == text):
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def run_startup(path, action):
            created.clear()
            seen = {}
            real_read = placed_checkpoint.read_payload
            reads = []

            def counted_read(target):
                data = real_read(target)
                reads.append([os.fspath(target), len(data)])
                return data

            def fake(root, *args, **kwargs):
                root.update()
                _probe_gate(self, 'before C324 chapter startup button')
                find_text(root, 'Open calculated journey (PORT_ONLY shared session)').invoke()
                root.update()
                panels = [w for w in root.winfo_children()
                          if w.winfo_class() == 'Toplevel']
                self.assertEqual(len(panels), 1)
                panel = panels[0]
                panel.test_hooks['audio_backend'] = None
                seen.update({'level': created[-1].level,
                             'entry': dict(created[-1].entry_point or {}),
                             'xy': [created[-1].walker.x,
                                    created[-1].walker.y],
                             'marker': panel.journey_marker_level,
                             'page': (created[-1].view or {}).get('phrase_key'),
                             'committed': dict(created[-1].committed),
                             'rows': [[row['reference'], row['amount']]
                                      for row in created[-1]._inventory_rows()]})
                action(panel)
                panel.destroy()
                root.destroy()

            record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
            gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                                   record, tkinter.Tk)
            original = tkinter.Tk.mainloop
            placed_checkpoint.read_payload = counted_read
            try:
                with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                       side_effect=fake):
                    with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture):
                            input_play.main([
                                '--play', 'l1_3',
                                '--resume-checkpoint', path])
            finally:
                placed_checkpoint.read_payload = real_read
                tkinter.Tk.mainloop = original
            self.assertEqual(len(reads), 1, reads)
            return seen

        def forward_action(panel):
            def act(text):
                _probe_gate(self, 'before C324 forward %s' % text)
                find_text(panel, text).invoke()
                panel.update()
            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[-1].view is not None
                            and created[-1].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('forward page %r not reached' % (page,))
            _choose_actor(panel, 'P741_priest1')
            act('Go to selected actor')
            wait_page(5224)
            keys = list(created[-1].view['selectable_keys'])
            reply_buttons(panel)[keys.index(568)].invoke()
            panel.update()
            _choose_exit(panel, 'tg_exit_L1_1.scr')
            act('Take selected exit')
            deadline = time.monotonic() + 90.0
            while time.monotonic() < deadline and created[-1].level != 'l1_1':
                panel.update()
                time.sleep(0.02)
            self.assertEqual(created[-1].level, 'l1_1')

        def guardian_action(panel):
            _probe_gate(self, 'before C324 guardian return')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            find_text(panel, 'Take selected exit').invoke()
            panel.update()
            deadline = time.monotonic() + 90.0
            while time.monotonic() < deadline and created[-1].level != 'l1_2':
                panel.update()
                time.sleep(0.02)
            self.assertEqual(created[-1].level, 'l1_2')
            self.assertEqual(created[-1].entry_point['name'],
                             'L1_2_e_L1_1')

        fseen = run_startup(fpath, forward_action)
        self.assertEqual(fseen['level'], 'l1_2')
        self.assertEqual(fseen['entry']['name'], 'L1_2_e_L1_3')
        self.assertEqual(fseen['xy'], [fdoc['walker']['x'], fdoc['walker']['y']])
        self.assertEqual(fseen['marker'], 'l1_2')
        self.assertIsNone(fseen['page'])
        self.assertEqual(fseen['committed'].get('Kotar_povtor'), 1.0)
        self.assertIn([1019, 1], fseen['rows'])
        gseen = run_startup(gpath, guardian_action)
        self.assertEqual(gseen['level'], 'l1_1')
        self.assertEqual(gseen['entry']['name'], 'L1_1_e_L1_2')
        self.assertEqual(gseen['xy'], [gdoc['walker']['x'], gdoc['walker']['y']])
        self.assertEqual(gseen['marker'], 'l1_1')
        self.assertIsNone(gseen['page'])
        self.assertEqual(gseen['committed'].get('CryindgGuard_povtor'), 3.0)
        out_dir = os.path.join(_acquisition(), 'save-shots')
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, 'c324-startup-chapters.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump({'forward': fseen, 'guardian': gseen,
                       'read_count_each': 1}, stream,
                      ensure_ascii=False, sort_keys=True, indent=2)
            stream.write('\n')
    def test_zzzzzzzzzzzzzzz_c326_marker_redirect(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C326_SAVE')
        if not path or not os.path.exists(path):
            self.skipTest('C326_SAVE is not set')
        with open(path, 'rb') as stream:
            saved = stream.read()
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if child.winfo_class() == 'Button' and (
                            child.cget('text') == text):
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C326 journey open')
            find_text(root, 'Open calculated journey (PORT_ONLY shared session)').invoke()
            root.update()
            panel = [child for child in root.winfo_children()
                     if child.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None
            label = panel.winfo_children()[0]
            out_dir = os.path.join(_acquisition(), 'c326')
            os.makedirs(out_dir, exist_ok=True)
            artifact = {'save_sha256':
                        __import__('hashlib').sha256(saved).hexdigest()}

            def shot(name):
                from PIL import ImageGrab
                time.sleep(0.15)
                gate('before C326 capture %s' % name)
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            def gate(text):
                _probe_gate(self, text)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before C326 %s' % text)
                button = find_text(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                import io as _io
                out = _io.StringIO()
                created[0].print_inspect(out)
                return json.loads(out.getvalue())

            def wait_status(needle, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if needle in status():
                        return
                    time.sleep(0.02)
                self.fail('%r not reached: %r' % (needle, status()))

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C326 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def markers():
                panel.update_idletasks()
                panel.update()
                return list(getattr(panel, 'journey_markers', ()))

            def marker_click(item, what, update=True):
                image = label.image
                ox = max(0, (label.winfo_width() - image.width()) // 2)
                oy = max(0, (label.winfo_height() - image.height()) // 2)
                px = (item['box'][0] + item['box'][2]) // 2
                py = (item['box'][1] + item['box'][3]) // 2
                gate('before C326 %s marker click' % what)
                label.event_generate('<Button-1>', x=ox + px, y=oy + py)
                if update:
                    panel.update()

            def wait_step(token, minimum=1, timeout=45.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (token.get('state') == 'MOVING'
                            and token.get('index', 0) >= minimum):
                        return
                    if token.get('state') == 'REACHED':
                        return
                    time.sleep(0.02)
                self.fail('motion did not advance: %r' % (token,))

            def goal_visible(goal):
                from PIL import ImageTk
                image = ImageTk.getimage(label.image).convert('RGB')
                gx = (goal['cell'][0] * 12 + 6) // 5
                gy = (goal['cell'][1] * 9 + 4) // 5
                found = 0
                for x in range(max(0, gx - 6), min(image.width, gx + 7)):
                    for y in range(max(0, gy - 5), min(image.height, gy + 6)):
                        if image.getpixel((x, y)) == (255, 235, 70):
                            found += 1
                return found

            def ground_start(distance=4):
                session = created[0]
                image = label.image
                ox = max(0, (label.winfo_width() - image.width()) // 2)
                oy = max(0, (label.winfo_height() - image.height()) // 2)
                boxes = [item['box'] for item in markers()]
                candidates = []
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    tx = session.walker.x + dx * 12 * distance
                    ty = session.walker.y + dy * 12 * distance
                    if session.walker.blocked(tx, ty):
                        continue
                    ix = ((tx // 12) * 12 + 6) // 5
                    iy = ((ty // 9) * 9 + 4) // 5
                    if not (0 <= ix < image.width() and 0 <= iy < image.height()):
                        continue
                    if any(box[0] <= ix <= box[2] and box[1] <= iy <= box[3]
                           for box in boxes):
                        continue
                    candidates.append((ox + ix, oy + iy, [tx, ty]))
                for x, y, endpoint in candidates:
                    before = getattr(panel, 'journey_motion', None)
                    gate('before C326 ground click %r' % (endpoint,))
                    label.event_generate('<Button-1>', x=x, y=y)
                    panel.update()
                    token = getattr(panel, 'journey_motion', None)
                    if token is not None and token is not before:
                        wait_step(token)
                        return token, endpoint
                self.fail('no ground route started: %r' % (status(),))

            def priest_marker():
                item = next((marker for marker in markers()
                             if marker.get('person_id') == 'L0.P741_priest1'),
                            None)
                self.assertIsNotNone(item, 'Priest marker absent')
                return item

            self.assertEqual(created[0].level, 'l1_2')
            before = progress()
            priest = priest_marker()
            ground_token, ground_endpoint = ground_start()
            self.assertEqual(ground_token['kind'], 'ground')
            artifact['ground_endpoint'] = ground_endpoint
            shot('01-ground-moving')
            ground_goal = panel.ground_goal
            self.assertIsNotNone(ground_goal)
            ground_index = ground_token['index']
            ground_xy = [created[0].walker.x, created[0].walker.y]

            marker_click(priest, 'Priest redirect')
            actor_token = panel.journey_motion
            self.assertIsNot(actor_token, ground_token)
            self.assertEqual(ground_token['state'], 'STOPPED')
            self.assertEqual(ground_token['reason'], 'retargeted')
            self.assertEqual(
                len([event for event in ground_token['events']
                     if event.get('event') == 'stop'
                     and event.get('reason') == 'retargeted']), 1)
            self.assertEqual(actor_token['kind'], 'actor')
            self.assertEqual(actor_token['person_id'], 'L0.P741_priest1')
            self.assertEqual(actor_token['source'], ground_xy)
            self.assertEqual(panel.journey_actor_choice.get('person_id'),
                             'L0.P741_priest1')
            self.assertIsNone(panel.ground_goal)
            artifact.update({
                'ground_token_before': 'MOVING',
                'old_token_state': ground_token['state'],
                'old_token_reason': ground_token['reason'],
                'actor_token_kind': actor_token['kind'],
                'actor_token_person': actor_token['person_id'],
                'actor_source': list(actor_token['source']),
                'ground_goal_cleared': True})
            wait_page(5224)
            shot('02-actor-page')
            self.assertIsNone(panel.ground_goal)
            self.assertEqual(ground_token['index'], ground_index)
            self.assertTrue([event for event in actor_token['events']
                             if event.get('event') == 'step'])
            after_redirect = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_redirect.get(key), before.get(key), key)
            pick(568)
            self.assertIsNone(created[0].view)
            artifact.update({'actor_page': 5224, 'actor_reply': 568})
            after_reply = progress()

            # A real initial actor-timer refusal leaves the moving ground route
            # and its visible goal intact; the same marker retry succeeds.
            ground_token, _ = ground_start()
            self.assertEqual(ground_token['kind'], 'ground')
            ground_goal = panel.ground_goal
            ground_index = ground_token['index']
            selected_before = panel.journey_actor_choice
            real_after = panel.after

            def fail_after(delay, callback, *args):
                if delay == 1200:
                    panel.after = real_after
                    raise RuntimeError('injected C326 actor timer refusal')
                return real_after(delay, callback, *args)

            panel.after = fail_after
            try:
                marker_click(priest, 'Priest refused redirect', update=False)
            finally:
                panel.after = real_after
            self.assertIs(panel.after, real_after)
            self.assertIn('refused scheduling', status())
            self.assertIn('injected C326 actor timer refusal', status())
            self.assertIs(panel.journey_motion, ground_token)
            self.assertEqual(ground_token['state'], 'MOVING')
            self.assertEqual(panel.ground_goal, ground_goal)
            self.assertEqual(panel.ground_goal, ground_goal)
            self.assertEqual(panel.journey_actor_choice, selected_before)
            self.assertIsNone(created[0].view)
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(progress().get(key), after_reply.get(key), key)
            artifact.update({
                'refusal_status': status(),
                'ground_still_moving': ground_token['state'] == 'MOVING',
                'ground_goal_restored': panel.ground_goal == ground_goal,
                'actor_selection_restored':
                    panel.journey_actor_choice == selected_before,
                'refusal_view': None,
                'goal_visible_immediately': goal_visible(ground_goal)})
            self.assertGreater(artifact['goal_visible_immediately'], 0)
            from PIL import ImageTk
            refusal_frame = os.path.join(out_dir, '03b-refusal-frame.png')
            ImageTk.getimage(label.image).convert('RGB').save(refusal_frame)
            artifact['refusal_frame'] = os.path.basename(refusal_frame)
            shot('03-refused-ground-moves')
            panel.update()
            wait_step(ground_token, minimum=ground_index + 1)

            marker_click(priest, 'Priest retry')
            retry_token = panel.journey_motion
            self.assertIsNot(retry_token, ground_token)
            self.assertEqual(retry_token['kind'], 'actor')
            self.assertEqual(ground_token['state'], 'STOPPED')
            self.assertEqual(ground_token['reason'], 'retargeted')
            wait_page(5224)
            self.assertIsNone(panel.ground_goal)
            artifact.update({'retry_actor_page': 5224,
                             'retry_ground_retired':
                                 ground_token['state'] == 'STOPPED'})
            pick(568)
            self.assertIsNone(created[0].view)

            # A moving actor route is not replaced by another actor marker.
            others = [marker for marker in markers()
                      if marker.get('kind') == 'actor'
                      and marker.get('person_id') != 'L0.P741_priest1']
            self.assertTrue(others)
            far = max(others,
                      key=lambda marker: abs(marker['position'][0] * 12
                                             - created[0].walker.x)
                      + abs(marker['position'][1] * 9
                            - created[0].walker.y))
            marker_click(far, 'actor route')
            actor_moving = panel.journey_motion
            self.assertEqual(actor_moving['kind'], 'actor')
            wait_step(actor_moving)
            actor_selected = panel.journey_actor_choice
            marker_click(priest, 'actor while actor moving')
            self.assertIn('stop the active route first', status())
            self.assertIs(panel.journey_motion, actor_moving)
            self.assertEqual(panel.journey_actor_choice, actor_selected)
            self.assertIsNone(created[0].view)
            artifact.update({'actor_while_actor_moving_refused': True})
            act('Stop')

            # A moving exit approach is likewise not replaced by an actor.
            exit_marker = next(marker for marker in markers()
                               if marker.get('kind') == 'exit')
            marker_click(exit_marker, 'exit route')
            exit_token = panel.journey_motion
            self.assertEqual(exit_token['kind'], 'exit')
            wait_step(exit_token)
            marker_click(priest, 'actor while exit moving')
            self.assertIn('stop the active route first', status())
            self.assertIs(panel.journey_motion, exit_token)
            self.assertIsNone(created[0].view)
            artifact.update({'actor_while_exit_moving_refused': True})
            act('Stop')
            self.assertEqual(created[0].level, 'l1_2')

            # An exit marker click while ground is moving is still refused
            # without replacing or taking the active route.
            ground_token, _ = ground_start()
            exit_marker = next(marker for marker in markers()
                               if marker.get('kind') == 'exit')
            selected_exit = panel.journey_exit_choice
            level = created[0].level
            marker_click(exit_marker, 'exit')
            self.assertIn('stop the active ground route first', status())
            self.assertIs(panel.journey_motion, ground_token)
            self.assertEqual(ground_token['state'], 'MOVING')
            self.assertEqual(created[0].level, level)
            self.assertEqual(panel.journey_exit_choice, selected_exit)
            artifact.update({
                'exit_refusal': 'stop the active ground route first',
                'exit_token_same': panel.journey_motion is ground_token,
                'exit_level_unchanged': created[0].level == level,
                'exit_choice_unchanged':
                    panel.journey_exit_choice == selected_exit})
            shot('04-exit-refused')
            act('Stop')

            with open(os.path.join(out_dir, 'c326-redirect.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        original = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before C326 Toplevel creation')
            return real_toplevel(*args, **kwargs)

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture):
                            input_play.main([
                                '--play', 'l1_3',
                                '--resume-checkpoint', path])
        finally:
            tkinter.Tk.mainloop = original
    def test_zzzzzzzzzzzzzzzz_c327_label_hits(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C327_SAVE')
        if not path or not os.path.exists(path):
            self.skipTest('C327_SAVE is not set')
        with open(path, 'rb') as stream:
            saved = stream.read()
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if child.winfo_class() == 'Button' and (
                            child.cget('text') == text):
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C327 journey open')
            find_text(root, 'Open calculated journey (PORT_ONLY shared session)').invoke()
            root.update()
            panel = [child for child in root.winfo_children()
                     if child.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None
            label = panel.winfo_children()[0]
            out_dir = os.path.join(_acquisition(), 'c327')
            os.makedirs(out_dir, exist_ok=True)

            def gate(text):
                _probe_gate(self, text)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before C327 %s' % text)
                button = find_text(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                import io as _io
                out = _io.StringIO()
                created[0].print_inspect(out)
                return json.loads(out.getvalue())

            def markers():
                panel.update_idletasks()
                panel.update()
                return list(getattr(panel, 'journey_markers', ()))

            def exit_combo():
                def walk(widget):
                    for child in widget.winfo_children():
                        yield child
                        yield from walk(child)
                return next((child for child in walk(panel)
                             if child.winfo_class() == 'TCombobox'
                             and any('executable exit-select' in str(value)
                                     for value in child['values'])), None)

            def offsets():
                return (max(0, (label.winfo_width() - label.image.width()) // 2),
                        max(0, (label.winfo_height() - label.image.height()) // 2))

            def click_point(point, button=1):
                ox, oy = offsets()
                gate('before C327 caption button%d click' % button)
                label.event_generate('<Button-%d>' % button,
                                     x=ox + point[0], y=oy + point[1])
                panel.update()

            def caption_point(marker, current):
                boxes = [item['box'] for item in current]
                labels = [item['label_box'] for item in current]
                candidates = []
                box = marker['label_box']
                for x in range(box[0], box[2] + 1):
                    for y in range(box[1], box[3] + 1):
                        if not (0 <= x < label.image.width()
                                and 0 <= y < label.image.height()):
                            continue
                        if any(b[0] <= x <= b[2] and b[1] <= y <= b[3]
                               for b in boxes):
                            continue
                        covering = [i for i, b in enumerate(labels)
                                    if b[0] <= x <= b[2] and b[1] <= y <= b[3]]
                        if covering == [current.index(marker)]:
                            candidates.append((x, y))
                self.assertTrue(candidates, 'no caption-only pixel')
                cx = (box[0] + box[2]) // 2
                cy = (box[1] + box[3]) // 2
                return min(candidates,
                           key=lambda point: (point[0] - cx) ** 2
                           + (point[1] - cy) ** 2)

            def blank_point(current):
                boxes = [item['box'] for item in current]
                labels = [item['label_box'] for item in current]
                session = created[0]
                ox, oy = offsets()
                for y in range(0, label.image.height(), 2):
                    for x in range(0, label.image.width(), 2):
                        if any(b[0] <= x <= b[2] and b[1] <= y <= b[3]
                               for b in boxes):
                            continue
                        if any(b[0] <= x <= b[2] and b[1] <= y <= b[3]
                               for b in labels):
                            continue
                        tx = ((x * 5) // 12) * 12 + 6
                        ty = ((y * 5) // 9) * 9 + 4
                        if session.walker.blocked(tx, ty):
                            continue
                        if abs(tx - session.walker.x) + abs(ty - session.walker.y) < 24:
                            continue
                        return (x, y)
                self.fail('no blank ground pixel')

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_level(level, timeout=120.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if created[0].level == level:
                        return
                    time.sleep(0.02)
                self.fail('level %r not reached: %r' % (level, status()))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C327 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def shot(name):
                from PIL import ImageGrab
                time.sleep(0.15)
                gate('before C327 capture %s' % name)
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            self.assertEqual(created[0].level, 'l1_2')
            self.assertIsNone(created[0].view)
            before = progress()
            artifact = {'save_sha256':
                        __import__('hashlib').sha256(saved).hexdigest()}

            # Ordinary blank ground is the control for a point with no marker.
            current = markers()
            bx, by = blank_point(current)
            self.assertEqual(input_play.journey_map_marker_hit(
                current, bx, by), (None, None))
            click_point((bx, by))
            blank_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(blank_token)
            self.assertEqual(blank_token['kind'], 'ground')
            self.assertIsNone(created[0].view)
            artifact['blank_ground_started'] = True
            if blank_token.get('state') == 'MOVING':
                act('Stop')

            # Use a real two-caption overlap when the current layout has one.
            current = markers()
            ambiguous = None
            for left_index, left in enumerate(current):
                lb = left['label_box']
                for right in current[left_index + 1:]:
                    rb = right['label_box']
                    if min(lb[2], rb[2]) < max(lb[0], rb[0]) or \
                            min(lb[3], rb[3]) < max(lb[1], rb[1]):
                        continue
                    for x in range(max(lb[0], rb[0]), min(lb[2], rb[2]) + 1):
                        for y in range(max(lb[1], rb[1]), min(lb[3], rb[3]) + 1):
                            if not (0 <= x < label.image.width()
                                    and 0 <= y < label.image.height()):
                                continue
                            if any(item['box'][0] <= x <= item['box'][2]
                                   and item['box'][1] <= y <= item['box'][3]
                                   for item in current):
                                continue
                            ambiguous = (x, y)
                            break
                        if ambiguous is not None:
                            break
                    if ambiguous is not None:
                        break
                if ambiguous is not None:
                    break
            if ambiguous is not None:
                before_ambiguous = getattr(panel, 'journey_motion', None)
                click_point(ambiguous)
                self.assertIn('ambiguous marker labels', status())
                self.assertIs(getattr(panel, 'journey_motion', None),
                              before_ambiguous)
                self.assertIsNone(created[0].view)
                artifact['live_caption_ambiguity'] = list(ambiguous)
            else:
                artifact['live_caption_ambiguity'] = False

            # Left-click a current Priest caption pixel outside every icon.
            current = markers()
            priest = next(marker for marker in current
                          if marker.get('person_id') == 'L0.P741_priest1')
            point = caption_point(priest, current)
            marker_hit = input_play.journey_map_marker_hit(
                current, point[0], point[1])
            self.assertEqual(marker_hit, (priest, None))
            self.assertFalse(any(item['box'][0] <= point[0] <= item['box'][2]
                                 and item['box'][1] <= point[1] <= item['box'][3]
                                 for item in current))
            before_priest = progress()
            click_point(point)
            actor_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(actor_token)
            self.assertEqual(actor_token['kind'], 'actor')
            self.assertEqual(actor_token['person_id'], 'L0.P741_priest1')
            wait_page(5224)
            shot('01-priest-caption-page')
            pick(568)
            self.assertIsNone(created[0].view)
            after_priest = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_priest.get(key), before.get(key), key)
            rows = [(row['reference'], row['amount'])
                    for row in created[0]._inventory_rows()]
            self.assertIn((1019, 1), rows)
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)
            click_point(point, button=3)
            self.assertIn('marker is not an exit', status())
            self.assertIsNone(created[0].view)
            artifact.update({
                'priest_caption_right_click_refused': True,
                'priest_caption': list(point),
                'priest_icon_hit': False,
                'priest_page': 5224,
                'priest_reply': 568,
                'priest_token_kind': actor_token['kind'],
                'bracelet': [1019, 1],
                'diary_root': 482})

            # Right-click a unique l1_1 exit caption: select-only, no travel.
            current = markers()
            exit_marker = next(marker for marker in current
                               if marker.get('kind') == 'exit'
                               and marker.get('target') == 'L1_1')
            exit_point = caption_point(exit_marker, current)
            self.assertEqual(input_play.journey_map_marker_hit(
                current, exit_point[0], exit_point[1]),
                (exit_marker, None))
            level_before = created[0].level
            click_point(exit_point, button=3)
            choice = panel.journey_exit_choice
            self.assertEqual(choice['target'], 'L1_1')
            self.assertEqual(choice['script'], 'tg_exit_L1_1.scr')
            self.assertEqual(created[0].level, level_before)
            moving = getattr(panel, 'journey_motion', None)
            self.assertTrue(moving is None or moving.get('state') != 'MOVING')
            selector = exit_combo()
            self.assertIsNotNone(selector)
            values = [str(value) for value in selector['values']]
            self.assertTrue(any('L1_1' in value for value in values))
            self.assertIn('L1_1', str(selector.get()))
            artifact.update({
                'exit_caption': list(exit_point),
                'exit_icon_hit': False,
                'right_click_target': choice['target'],
                'right_click_walked': False})

            # Left-click the same caption: one packaged handoff and guardian.
            click_point(exit_point)
            exit_token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(exit_token)
            self.assertEqual(exit_token['kind'], 'exit')
            wait_level('l1_1')
            self.assertEqual(created[0].entry_point['name'],
                             'L1_1_e_L1_2')
            handoffs = [event for event in exit_token['events']
                        if event.get('event') == 'exit_handoff']
            self.assertEqual(len(handoffs), 1)
            self.assertEqual(handoffs[0]['target'], 'L1_1')
            self.assertEqual(handoffs[0]['level'], 'l1_1')
            gate('before C327 guardian selection')
            _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
            act('Go to selected actor')
            wait_page(2237)
            shot('02-guardian-page')
            pick(2238)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('CryindgGuard_povtor'),
                             3.0)
            artifact.update({
                'exit_left_handoffs': 1,
                'destination_level': 'l1_1',
                'destination_entry': 'L1_1_e_L1_2',
                'guardian_page': 2237,
                'guardian_reply': 2238,
                'guardian_povtor': 3.0})

            # Deterministic guard controls independent of current layout.
            icon = {'box': [0, 0, 4, 4], 'label_box': [100, 100, 110, 110],
                    'kind': 'actor', 'person_id': 'icon'}
            caption = {'box': [20, 20, 24, 24],
                       'label_box': [0, 0, 4, 4],
                       'kind': 'actor', 'person_id': 'caption'}
            second_caption = {'box': [30, 30, 34, 34],
                              'label_box': [0, 0, 4, 4],
                              'kind': 'actor', 'person_id': 'second'}
            second_icon = {'box': [1, 1, 3, 3],
                           'label_box': [200, 200, 210, 210],
                           'kind': 'actor', 'person_id': 'second-icon'}
            self.assertEqual(input_play.journey_map_marker_hit(
                [caption, icon], 2, 2), (icon, None))
            self.assertEqual(input_play.journey_map_marker_hit(
                [caption, second_caption, icon, second_icon], 2, 2),
                (None, 'icon'))
            self.assertEqual(input_play.journey_map_marker_hit(
                [caption, second_caption], 2, 2), (None, 'label'))
            self.assertEqual(input_play.journey_map_marker_hit(
                [caption], 50, 50), (None, None))
            artifact['icon_priority_and_caption_ambiguity'] = True

            with open(os.path.join(out_dir, 'c327-labels.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        original = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before C327 Toplevel creation')
            return real_toplevel(*args, **kwargs)

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture):
                            input_play.main([
                                '--play', 'l1_3',
                                '--resume-checkpoint', path])
        finally:
            tkinter.Tk.mainloop = original
    def test_zzzzzzzzzzzzzzzzz_c328_destination_ground(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C328_SAVE')
        if not path or not os.path.exists(path):
            self.skipTest('C328_SAVE is not set')
        mode = os.environ.get('C328_MODE', 'fixed')
        with open(path, 'rb') as stream:
            saved = stream.read()
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if child.winfo_class() == 'Button' and (
                            child.cget('text') == text):
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C328 journey open')
            find_text(root, 'Open calculated journey (PORT_ONLY shared session)').invoke()
            root.update()
            panel = [child for child in root.winfo_children()
                     if child.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None
            label = panel.winfo_children()[0]
            out_dir = os.path.join(_acquisition(), 'c328')
            os.makedirs(out_dir, exist_ok=True)

            def gate(text):
                _probe_gate(self, text)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before C328 %s' % text)
                button = find_text(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                import io as _io
                out = _io.StringIO()
                created[0].print_inspect(out)
                return json.loads(out.getvalue())

            def markers():
                panel.update_idletasks()
                panel.update()
                return list(getattr(panel, 'journey_markers', ()))

            def offsets():
                return (max(0, (label.winfo_width() - label.image.width()) // 2),
                        max(0, (label.winfo_height() - label.image.height()) // 2))

            def click_image(point, button=1):
                ox, oy = offsets()
                gate('before C328 map button%d click %r' % (button, point))
                label.event_generate('<Button-%d>' % button,
                                     x=ox + point[0], y=oy + point[1])
                panel.update()

            def wait_level(level, timeout=120.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if created[0].level == level:
                        return
                    time.sleep(0.02)
                self.fail('level %r not reached: %r' % (level, status()))

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_reached(token, timeout=420.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if token.get('state') == 'REACHED':
                        return
                    time.sleep(0.02)
                self.fail('ground not reached: %r' % (token.get('state'),))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C328 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def endpoint_for(image_x, image_y):
                from scene_render import Player
                session = created[0]
                cell = (int(image_x) * 5 // 12, int(image_y) * 5 // 9)

                def lattice(index, size, clicked, current):
                    low = index * size
                    high = low + size - 1
                    mod = current % Player.STEP
                    choices = [value for value in range(low, high + 1)
                               if (value - mod) % Player.STEP == 0]
                    if not choices:
                        return None
                    return min(choices, key=lambda value: abs(value - clicked))
                x = lattice(cell[0], 12, image_x * 5, session.walker.x)
                y = lattice(cell[1], 9, image_y * 5, session.walker.y)
                if x is None or y is None:
                    return None
                if session.walker.blocked(x, y):
                    return None
                if [x, y] == [session.walker.x, session.walker.y]:
                    return None
                try:
                    plan = session._walk_plan_goal(
                        lambda px, py: (px, py) == (x, y),
                        'c328:%d,%d' % cell, tuple(cell))
                except Exception:
                    return None
                if (plan['level'] != session.level
                        or list(plan['endpoint']) != [x, y]
                        or not plan['steps']):
                    return None
                return [x, y]

            # Take the authored l1_3 -> l1_2 handoff in the same panel.
            self.assertEqual(created[0].level, 'l1_3')
            old_markers = markers()
            old_boxes = [dict(marker) for marker in old_markers]
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].entry_point['name'],
                             'L1_2_e_L1_3')
            arrival_xy = [created[0].walker.x, created[0].walker.y]
            self.assertIsNone(created[0].view)
            current = markers()
            current_boxes = [item['box'] for item in current]
            current_labels = [item['label_box'] for item in current]
            artifact = {
                'save_sha256': __import__('hashlib').sha256(saved).hexdigest(),
                'old_markers': [[item.get('kind'), item.get('script'),
                                 item.get('person_id'), list(item['box'])]
                                for item in old_boxes],
                'arrival_xy': list(arrival_xy),
                'arrival_entry': created[0].entry_point['name'],
            }

            # Find a current blank point inside an old icon box.
            candidates = []
            for old in old_boxes:
                box = old['box']
                for x in range(box[0], box[2] + 1):
                    for y in range(box[1], box[3] + 1):
                        if not (0 <= x < label.image.width()
                                and 0 <= y < label.image.height()):
                            continue
                        if any(b[0] <= x <= b[2] and b[1] <= y <= b[3]
                               for b in current_boxes):
                            continue
                        if any(b[0] <= x <= b[2] and b[1] <= y <= b[3]
                               for b in current_labels):
                            continue
                        endpoint = endpoint_for(x, y)
                        if endpoint is None:
                            continue
                        candidates.append({'point': [x, y],
                                           'old_kind': old.get('kind'),
                                           'old_script': old.get('script'),
                                           'old_person': old.get('person_id'),
                                           'endpoint': endpoint})
                if candidates:
                    break
            self.assertTrue(candidates,
                            'no old-icon/current-blank reachable point')
            chosen = candidates[0]
            point = chosen['point']
            self.assertEqual(input_play.journey_map_marker_hit(
                current, point[0], point[1]), (None, None))
            artifact['chosen'] = chosen

            # Right-click the stale/blank coordinate: select-only refusal.
            click_image(point, button=3)
            self.assertIn('no current exit marker', status())
            self.assertIsNone(created[0].view)
            motion_after_select = getattr(panel, 'journey_motion', None)
            self.assertTrue(motion_after_select is None
                            or motion_after_select.get('state') != 'MOVING')
            self.assertEqual(created[0].level, 'l1_2')
            artifact['blank_right_click_refused'] = True

            before_ground = progress()
            click_image(point)
            if mode == 'prefix':
                self.assertIn('selected exit is no longer in the current scene',
                              status())
                self.assertIsNone(getattr(panel, 'journey_motion', None))
                self.assertEqual([created[0].walker.x, created[0].walker.y],
                                 arrival_xy)
                artifact['prefix_status'] = status()
                with open(os.path.join(out_dir, 'c328-destination.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(artifact, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            token = getattr(panel, 'journey_motion', None)
            self.assertIsNotNone(token)
            self.assertEqual(token['kind'], 'ground')
            self.assertEqual(token['endpoint'], chosen['endpoint'])
            self.assertEqual(token['source'], arrival_xy)
            self.assertNotEqual(token['endpoint'], arrival_xy)
            wait_reached(token)
            final_xy = [created[0].walker.x, created[0].walker.y]
            self.assertEqual(final_xy, chosen['endpoint'])
            self.assertNotEqual(final_xy, arrival_xy)
            self.assertEqual(created[0].level, 'l1_2')
            self.assertIsNone(created[0].view)
            reached = [event for event in token['events']
                       if event.get('event') == 'reached']
            handoffs = [event for event in token['events']
                        if event.get('event') == 'exit_handoff']
            self.assertEqual(len(reached), 1)
            self.assertEqual(handoffs, [])
            after_ground = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(after_ground.get(key),
                                 before_ground.get(key), key)
            rows = [(row['reference'], row['amount'])
                    for row in created[0]._inventory_rows()]
            self.assertIn((1019, 1), rows)
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)

            # A current actor marker still reaches the destination offer.
            priest = next(marker for marker in markers()
                          if marker.get('person_id') == 'L0.P741_priest1')
            box = priest['box']
            click_image([(box[0] + box[2]) // 2,
                         (box[1] + box[3]) // 2])
            wait_page(5224)
            pick(568)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('Kotar_povtor'), 1.0)
            artifact.update({
                'mode': 'fixed',
                'ground_start': arrival_xy,
                'ground_final': final_xy,
                'ground_endpoint': chosen['endpoint'],
                'reached_events': 1,
                'level_after_ground': 'l1_2',
                'priest_page': 5224,
                'priest_reply': 568,
                'bracelet': [1019, 1],
                'diary_root': 482,
                'progress_keys_unchanged': True})
            with open(os.path.join(out_dir, 'c328-destination.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False,
                          sort_keys=True, indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        original = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before C328 Toplevel creation')
            return real_toplevel(*args, **kwargs)

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture):
                            input_play.main([
                                '--play', 'l1_3',
                                '--resume-checkpoint', path])
        finally:
            tkinter.Tk.mainloop = original
    def test_zzzzzzzzzzzzzzzzzz_c329_exit_redirect(self):
        from unittest import mock
        import tkinter
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import placed_terminal

        path = os.environ.get('C329_SAVE')
        if not path or not os.path.exists(path):
            self.skipTest('C329_SAVE is not set')
        mode = os.environ.get('C329_MODE', 'fixed')
        with open(path, 'rb') as stream:
            saved = stream.read()
        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if child.winfo_class() == 'Button' and (
                            child.cget('text') == text):
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def reply_buttons(panel):
            frames = [child for child in panel.winfo_children()
                      if child.winfo_class() == 'Frame']
            return [child for child in frames[-1].winfo_children()
                    if child.winfo_class() == 'Button']

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            _probe_gate(self, 'before C329 journey open')
            find_text(root, 'Open calculated journey (PORT_ONLY shared session)').invoke()
            root.update()
            panel = [child for child in root.winfo_children()
                     if child.winfo_class() == 'Toplevel'][0]
            panel.test_hooks['audio_backend'] = None
            label = panel.winfo_children()[0]
            out_dir = os.path.join(_acquisition(), 'c329')
            os.makedirs(out_dir, exist_ok=True)

            def gate(text):
                _probe_gate(self, text)
                panel.focus_force()
                root.update()
                panel.update()

            def act(text):
                gate('before C329 %s' % text)
                button = find_text(panel, text)
                self.assertIsNotNone(button, text)
                button.invoke()
                panel.update()

            def status():
                return _journey_status(panel)

            def progress():
                import io as _io
                out = _io.StringIO()
                created[0].print_inspect(out)
                return json.loads(out.getvalue())

            def markers():
                panel.update_idletasks()
                panel.update()
                return list(getattr(panel, 'journey_markers', ()))

            def offsets():
                return (max(0, (label.winfo_width() - label.image.width()) // 2),
                        max(0, (label.winfo_height() - label.image.height()) // 2))

            def click_image(point, button=1, pump=True):
                ox, oy = offsets()
                gate('before C329 map button%d click %r' % (button, point))
                label.event_generate('<Button-%d>' % button,
                                     x=ox + point[0], y=oy + point[1])
                if pump:
                    panel.update()

            def exit_combo():
                def walk(widget):
                    for child in widget.winfo_children():
                        yield child
                        yield from walk(child)
                return next((child for child in walk(panel)
                             if child.winfo_class() == 'TCombobox'
                             and any('executable exit-select' in str(value)
                                     for value in child['values'])), None)

            def selector_state():
                combo = exit_combo()
                return {
                    'values': tuple(str(value) for value in combo['values']),
                    'index': combo.current(),
                    'value': combo.get(),
                    'choice': getattr(panel, 'journey_exit_choice', None),
                }

            def wait_level(level, timeout=150.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if created[0].level == level:
                        return
                    time.sleep(0.02)
                self.fail('level %r not reached: %r' % (level, status()))

            def wait_page(page, timeout=90.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (created[0].view is not None
                            and created[0].view['phrase_key'] == page):
                        return
                    time.sleep(0.02)
                self.fail('page %r not reached: %r' % (page, status()))

            def wait_step(token, minimum=1, timeout=60.0):
                deadline = time.monotonic() + timeout
                while time.monotonic() < deadline:
                    panel.update()
                    if (token.get('state') == 'MOVING'
                            and token.get('index', 0) >= minimum):
                        return
                    if token.get('state') == 'REACHED':
                        return
                    time.sleep(0.02)
                self.fail('ground did not advance: %r' % (token.get('state'),))

            def pick(key):
                keys = list(created[0].view['selectable_keys'])
                self.assertIn(key, keys)
                gate('before C329 reply %d' % key)
                reply_buttons(panel)[keys.index(key)].invoke()
                panel.update()

            def exit_marker():
                current = markers()
                item = next(marker for marker in current
                            if marker.get('kind') == 'exit'
                            and marker.get('target') == 'L1_1')
                box = item['box']
                return item, [(box[0] + box[2]) // 2,
                              (box[1] + box[3]) // 2]

            def ground_start(distance=4):
                session = created[0]
                image = label.image
                ox, oy = offsets()
                boxes = [item['box'] for item in markers()]
                labels = [item['label_box'] for item in markers()]
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    tx = session.walker.x + dx * 12 * distance
                    ty = session.walker.y + dy * 12 * distance
                    if session.walker.blocked(tx, ty):
                        continue
                    ix = ((tx // 12) * 12 + 6) // 5
                    iy = ((ty // 9) * 9 + 4) // 5
                    if not (0 <= ix < image.width() and 0 <= iy < image.height()):
                        continue
                    if any(b[0] <= ix <= b[2] and b[1] <= iy <= b[3]
                           for b in boxes + labels):
                        continue
                    click_image([ix, iy])
                    token = getattr(panel, 'journey_motion', None)
                    if token is not None and token.get('kind') == 'ground':
                        wait_step(token)
                        return token
                self.fail('no ground route started: %r' % (status(),))

            # Same-panel packaged l1_3 -> l1_2.
            self.assertEqual(created[0].level, 'l1_3')
            _choose_exit(panel, 'tg_exit_L1_2.scr')
            act('Take selected exit')
            wait_level('l1_2')
            self.assertEqual(created[0].entry_point['name'], 'L1_2_e_L1_3')
            before_progress = progress()
            artifact = {'save_sha256':
                        __import__('hashlib').sha256(saved).hexdigest(),
                        'arrival_xy': [created[0].walker.x, created[0].walker.y],
                        'mode': mode}

            # Old build: right-click selects, left-click remains refused.
            ground = ground_start()
            _, point = exit_marker()
            click_image(point, button=3)
            self.assertIs(panel.journey_motion, ground)
            self.assertEqual(ground['state'], 'MOVING')
            self.assertEqual(created[0].level, 'l1_2')
            artifact['right_click_ground_kept'] = True
            click_image(point, pump=False)
            if mode == 'prefix':
                self.assertIn('stop the active ground route first', status())
                self.assertIs(panel.journey_motion, ground)
                self.assertEqual(ground['state'], 'MOVING')
                self.assertEqual(created[0].level, 'l1_2')
                artifact['prefix_status'] = status()
                with open(os.path.join(out_dir, 'c329-redirect.json'), 'w',
                          encoding='utf-8') as stream:
                    json.dump(artifact, stream, ensure_ascii=False,
                              sort_keys=True, indent=2)
                    stream.write('\n')
                panel.destroy()
                root.destroy()
                return
            # Fixed right-click kept the route; stop this preparatory walk.
            act('Stop')

            # Timer-registration refusal from a visibly different exit.
            _choose_exit(panel, 'tg_exit_L1_3.scr')
            self.assertEqual(panel.journey_exit_choice['target'], 'L1_3')
            ground = ground_start()
            point_marker, point = exit_marker()
            before_selector = selector_state()
            self.assertEqual(before_selector['choice']['target'], 'L1_3')
            before_ground = ground
            presented = ground['index']
            presented_xy = [created[0].walker.x, created[0].walker.y]
            before_goal = panel.ground_goal
            old_after = ground.get('after_id')
            self.assertIsNotNone(old_after)
            real_after = panel.after

            def fail_after(delay, callback, *args):
                if delay == 1200:
                    panel.after = real_after
                    raise RuntimeError('injected C329 exit timer refusal')
                return real_after(delay, callback, *args)

            panel.after = fail_after
            try:
                click_image(point, pump=False)
            finally:
                panel.after = real_after
            self.assertIn('refused scheduling', status())
            self.assertIn('injected C329 exit timer refusal', status())
            self.assertIs(panel.journey_motion, before_ground)
            self.assertEqual(before_ground['state'], 'MOVING')
            self.assertEqual(before_ground.get('after_id'), old_after)
            after_selector = selector_state()
            self.assertEqual(after_selector, before_selector)
            self.assertEqual(after_selector['choice']['target'], 'L1_3')
            self.assertEqual(panel.ground_goal, before_goal)
            self.assertEqual([created[0].walker.x, created[0].walker.y],
                             presented_xy)
            self.assertIsNone(created[0].view)
            artifact['refusal'] = {
                'status': status(),
                'token_same': True,
                'after_same': True,
                'selector_before': before_selector,
                'selector_after': after_selector,
                'goal': before_goal,
                'presented_xy': presented_xy,
                'after_id': old_after,
                'pumped_before_assert': False}
            # The old callback is live and ground takes another step.
            panel.update()
            wait_step(before_ground, minimum=presented + 1)
            self.assertEqual(before_ground['state'], 'MOVING')

            # Retry the same map click without Stop or selector change.
            retry_xy = [created[0].walker.x, created[0].walker.y]
            retry_goal = panel.ground_goal
            click_image(point, pump=False)
            exit_token = panel.journey_motion
            self.assertIsNot(exit_token, before_ground)
            self.assertEqual(exit_token['kind'], 'exit')
            self.assertEqual(before_ground['state'], 'STOPPED')
            self.assertEqual(before_ground['reason'], 'retargeted')
            self.assertIsNone(panel.ground_goal)
            self.assertEqual(exit_token['source'], retry_xy)
            self.assertGreater(len(exit_token['steps']), 0)
            self.assertEqual(
                len([event for event in before_ground['events']
                     if event.get('event') == 'stop'
                     and event.get('reason') == 'retargeted']), 1)
            artifact.update({'retry_xy': retry_xy,
                             'exit_source': exit_token['source'],
                             'ground_goal_cleared': True,
                             'exit_steps': len(exit_token['steps'])})

            wait_level('l1_1')
            self.assertEqual(created[0].entry_point['name'], 'L1_1_e_L1_2')
            handoffs = [event for event in exit_token['events']
                        if event.get('event') == 'exit_handoff']
            self.assertEqual(len(handoffs), 1)
            self.assertEqual(handoffs[0]['target'], 'L1_1')
            self.assertEqual(handoffs[0]['level'], 'l1_1')
            self.assertEqual(before_ground['index'], presented + 1)
            arrival_progress = progress()
            for key in ('current_owner', 'committed_overrides',
                        'quest_requests', 'calculated_diary',
                        'calculated_diary_rows'):
                self.assertEqual(arrival_progress.get(key),
                                 before_progress.get(key), key)

            gate('before C329 guardian')
            _choose_actor(panel, 'L1_1.P389_Crying_Guardian')
            act('Go to selected actor')
            wait_page(2237)
            pick(2238)
            self.assertIsNone(created[0].view)
            self.assertEqual(created[0].committed.get('CryindgGuard_povtor'),
                             3.0)
            rows = [(row['reference'], row['amount'])
                    for row in created[0]._inventory_rows()]
            self.assertIn((1019, 1), rows)
            self.assertEqual(created[0].calculated_diary.roots[0].key, 482)
            artifact.update({
                'mode': 'fixed',
                'refusal_ground_advanced': True,
                'handoffs': 1,
                'destination_level': 'l1_1',
                'destination_entry': 'L1_1_e_L1_2',
                'guardian_page': 2237,
                'guardian_reply': 2238,
                'guardian_povtor': 3.0,
                'bracelet': [1019, 1],
                'diary_root': 482,
                'progress_keys_unchanged': True})
            with open(os.path.join(out_dir, 'c329-redirect.json'), 'w',
                      encoding='utf-8') as stream:
                json.dump(artifact, stream, ensure_ascii=False, sort_keys=True,
                          indent=2)
                stream.write('\n')
            panel.destroy()
            root.destroy()

        original = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated = _make_gated_tk(self, lambda label: _probe_gate(self, label),
                               record, tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before C329 Toplevel creation')
            return real_toplevel(*args, **kwargs)

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture):
                            input_play.main([
                                '--play', 'l1_3',
                                '--resume-checkpoint', path])
        finally:
            tkinter.Tk.mainloop = original
class TestJourneyExitPlanner(unittest.TestCase):
    def _session(self, blocked, x=0, y=0):
        from placed_session import PlacedSession

        class Walker:
            pass
        walker = Walker()
        walker.x, walker.y = x, y
        walker.blocked = blocked

        class Session(PlacedSession):
            view = None
            level = 'l1_2'
        session = Session()
        session.walker = walker
        return session

    def test_best_ranked_single_traversal(self):
        from placed_session import PlacedSessionRefused
        from placed_terminal import PlacedTerminalSession
        from scene_render import Player

        open_session = self._session(lambda x, y: False)
        plan = PlacedTerminalSession._walk_plan_candidates(
            open_session, [(0, 48), (0, 12)], 'exit:test')
        self.assertEqual(plan['endpoint'], [0, 48])
        self.assertEqual(plan['search_invocations'], 1)
        self.assertEqual(plan['search_best_rank'], 0)
        self.assertEqual([item[0] for item in plan['search_reached']], [1, 0])
        self.assertEqual(plan['runs'], [[0, 1, 4]])
        self.assertFalse(plan['search_limit_reached'])

        wall_session = self._session(
            lambda x, y: (x, y) == (0, 48))
        walled = PlacedTerminalSession._walk_plan_candidates(
            wall_session, [(0, 48), (0, 12), (0, 24)], 'exit:test')
        self.assertEqual(walled['search_eligible_rank'], 1)
        self.assertEqual(walled['search_best_rank'], 1)
        self.assertEqual(walled['endpoint'], [0, 12])
        self.assertEqual([item[0] for item in walled['search_reached']], [1])

        bounded = self._session(
            lambda x, y: not (0 <= x <= 24 and 0 <= y <= 24))
        with self.assertRaises(PlacedSessionRefused) as caught:
            PlacedTerminalSession._walk_plan_candidates(
                bounded, [(0, 48)], 'exit:test')
        self.assertIn('no cardinal route', str(caught.exception))

        unbounded = self._session(lambda x, y: False)
        with self.assertRaises(PlacedSessionRefused) as caught:
            PlacedTerminalSession._walk_plan_candidates(
                unbounded, [(0, 65536 * Player.STEP)], 'exit:test')
        self.assertIn('65536-anchor limit', str(caught.exception))

        def failing_blocked(x, y):
            if (x, y) == (Player.STEP, 0):
                raise OSError('injected C314 source read failure')
            return False
        failing = self._session(failing_blocked)
        with self.assertRaises(OSError):
            PlacedTerminalSession._walk_plan_candidates(
                failing, [(0, 48)], 'exit:test')


if __name__ == '__main__':
    unittest.main()
