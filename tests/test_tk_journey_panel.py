"""RE-C254 gated real-Tk shared-session journey smoke."""
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

GATE = os.environ.get('ZLATO2RE_TK_UI') == '1'


@unittest.skipUnless(GATE, 'real-Tk journey smoke requires ZLATO2RE_TK_UI=1')
class TestTkJourneyPanel(unittest.TestCase):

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
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(last))
        idle = (ctypes.windll.kernel32.GetTickCount() - last.dwTime) / 1000.0
        if idle < 120.0:
            self.skipTest('operator-away idle gate refused: idle %.1fs' % idle)
        import tkinter
        from PIL import ImageGrab
        from pak_reader import Pak
        from scene_render import load_scene
        from automation.host_paths import resolve_host_path
        import input_play
        import travel
        import placed_terminal
        from unittest import mock

        base = os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
        levels = Pak(os.path.join(base, 'levels.pak'))
        scripts = Pak(os.path.join(base, 'scripts.pak'))
        persons = Pak(os.path.join(base, 'persons.pak'))
        sdb = Pak(os.path.join(base, 'sdb.pak'))
        scene = load_scene(levels, 'l1_3', levels, scripts, persons)
        out_dir = os.path.join(ROOT, 'runs', 'tk-journey-r1')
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
            find_text(root, 'Open calculated journey').invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if isinstance(w, tkinter.Toplevel)]
            self.assertEqual(len(tops), 1)
            panel = tops[0]
            panel.lift()
            panel.update()

            def status():
                labels = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Label']
                return labels[1].cget('text')

            def choices():
                frames = [c for c in panel.winfo_children()
                          if c.winfo_class() == 'Frame']
                frame = frames[1] if len(frames) > 1 else frames[0]
                return [c for c in frame.winfo_children()
                        if c.winfo_class() == 'Button']

            def shot(name):
                panel.update()
                x, y = panel.winfo_rootx(), panel.winfo_rooty()
                w, h = panel.winfo_width(), panel.winfo_height()
                ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(
                    os.path.join(out_dir, name + '.png'))

            panel.lift()
            panel.update_idletasks()
            panel.update()
            observed['fresh'] = status()
            self.assertIsNone(find_text(root, 'Start admitted Kotar'))
            self.assertEqual(find_text(root, 'Inventory is in the calculated '
                                             'journey panel').cget('state'),
                             'disabled')
            shot('01-fresh')
            for index in range(3):
                find_text(panel, 'Open / nearest speaker').invoke()
                panel.update()
                observed['farewell-%d' % (index + 1)] = status()
                shot('0%d-farewell' % (index + 2))
                buttons = choices()
                self.assertTrue(buttons)
                buttons[0].invoke()
                panel.update()
            observed['earned'] = snapshot()
            observed['pre_exit_state'] = snapshot()
            real_compose = input_play.compose
            fault = {'armed': True}

            def fail_compose(*args, **kwargs):
                if fault['armed']:
                    fault['armed'] = False
                    raise OSError('injected Tk presentation failure')
                return real_compose(*args, **kwargs)

            with mock.patch.object(input_play, 'compose',
                                   side_effect=fail_compose):
                find_text(panel, 'Take first emitted exit').invoke()
                panel.update()
            observed['refused'] = status()
            observed['refused_state'] = snapshot()
            shot('05-refused')
            self.assertIn('Journey exit refused: injected Tk presentation '
                          'failure', observed['refused'])
            find_text(panel, 'Take first emitted exit').invoke()
            panel.update()
            observed['arrival'] = status()
            observed['arrival_state'] = snapshot()
            shot('05-arrival')
            entry = find_class(panel, 'Entry')
            entry.delete(0, 'end')
            entry.insert(0, 'L0.P741_priest1')
            find_text(panel, 'Go to speaker id').invoke()
            panel.update()
            observed['priest'] = status()
            shot('06-priest')
            self.assertTrue(choices())
            choices()[0].invoke()
            panel.update()
            observed['priest_state'] = snapshot()
            find_text(panel, 'Inventory').invoke()
            panel.update()
            observed['inventory'] = status()
            shot('07-inventory')
            find_text(panel, 'Journal').invoke()
            panel.update()
            observed['journal'] = status()
            shot('08-journal')
            find_text(panel, 'Restart').invoke()
            panel.update()
            observed['restart'] = status()
            observed['restart_state'] = snapshot()
            shot('09-restart')
            self.assertNotIn('page=', observed['restart'])
            find_text(panel, 'Open / nearest speaker').invoke()
            panel.update()
            observed['fresh_play'] = status()
            shot('10-fresh-play')
            panel.destroy()
            root.destroy()

        pages = input_play._observed_kotar_pages(levels, sdb, 'l1_3')
        tkinter.Tk.mainloop = fake_mainloop
        try:
            with mock.patch.object(placed_terminal, 'PlacedTerminalSession',
                                   side_effect=capture_session):
                input_play.play(scene, scale=7, levels_pak=levels,
                                scripts_pak=scripts, persons_pak=persons,
                                sdb_pak=sdb, dialogue_pages=pages)
        finally:
            tkinter.Tk.mainloop = original_mainloop
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(last))
        final_idle = (ctypes.windll.kernel32.GetTickCount()
                      - last.dwTime) / 1000.0
        if final_idle < 5.0:
            self.fail('operator activity started during the Tk run; aborting')
        self.assertEqual(len(created), 1)
        self.assertEqual(created[0].level, 'l1_3')

        self.assertIn('cell=279,71', observed['fresh'])
        self.assertNotIn('page=', observed['fresh'])
        self.assertIn('page=16546', observed['farewell-1'])
        self.assertIn('page=12711', observed['farewell-2'])
        self.assertIn('page=15151', observed['farewell-3'])
        self.assertIn('x=3714 y=463 cell=309,51', observed['arrival'])
        self.assertIn('page=5224', observed['priest'])
        self.assertIn('Inventory: Hero (calculated owner; PORT_ONLY)',
                      observed['inventory'])
        self.assertIn('reference=1019', observed['inventory'])
        self.assertIn('root key=482 title=Дорога в Марвию',
                      observed['journal'])
        self.assertIn('child key=483', observed['journal'])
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


if __name__ == '__main__':
    unittest.main()
