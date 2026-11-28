"""C386: earn schema27 through real production Journey widgets (PORT_ONLY)."""
import ctypes
import hashlib
import io
import json
import os
import sys
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

from tests.test_tk_journey_panel import (  # noqa: E402
    GATE, _acquisition, _choose_actor, _choose_exit, _journey_status,
    _make_gated_tk, _probe_gate)
import input_play  # noqa: E402
import placed_checkpoint  # noqa: E402
import placed_terminal  # noqa: E402
import tkinter  # noqa: E402

PAID = ('runs/c255-acq-20261121T000948Z-13404-338000/'
        'c342-shots/c342-paid2.journey')


@unittest.skipUnless(GATE, 'C386 production widgets require ZLATO2RE_TK_UI=1')
class TestSchema27ProductionWidgets(unittest.TestCase):
    def _run_viewer(self, argv, actions):
        created = []
        real_session = placed_terminal.PlacedTerminalSession

        def capture(*args, **kwargs):
            session = real_session(*args, **kwargs)
            created.append(session)
            return session

        original_mainloop = tkinter.Tk.mainloop
        record = {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0}
        gated_tk = _make_gated_tk(
            self, lambda label: _probe_gate(self, label), record,
            tkinter.Tk)
        real_toplevel = tkinter.Toplevel

        def gated_toplevel(*args, **kwargs):
            _probe_gate(self, 'before C386 Toplevel')
            return real_toplevel(*args, **kwargs)

        def fake_mainloop(root, *args, **kwargs):
            root.update()
            actions(root, created)
            for window in list(root.winfo_children()):
                if window.winfo_class() == 'Toplevel':
                    window.destroy()
            root.destroy()

        try:
            with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                   side_effect=fake_mainloop):
                with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                    with mock.patch.object(tkinter, 'Toplevel',
                                           side_effect=gated_toplevel):
                        with mock.patch.object(
                                placed_terminal, 'PlacedTerminalSession',
                                side_effect=capture):
                            input_play.main(argv)
        finally:
            tkinter.Tk.mainloop = original_mainloop
        return created

    @staticmethod
    def _panel_tools(root, panel, created):
        user32 = ctypes.windll.user32

        def gate(label):
            panel.lift()
            panel.focus_force()
            root.update()
            panel.update()
            hwnd = user32.GetAncestor(panel.winfo_id(), 2)
            if user32.GetForegroundWindow() != hwnd:
                tid = user32.GetWindowThreadProcessId(
                    user32.GetForegroundWindow(), None)
                current = ctypes.windll.kernel32.GetCurrentThreadId()
                user32.AttachThreadInput(current, tid, True)
                try:
                    user32.BringWindowToTop(hwnd)
                    user32.SetForegroundWindow(hwnd)
                    user32.SetFocus(hwnd)
                finally:
                    user32.AttachThreadInput(current, tid, False)
            _probe_gate(TEST_CASE[0], label)
            assert user32.GetForegroundWindow() == hwnd, label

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

        def find_button(widget, text):
            for child in widget.winfo_children():
                if (child.winfo_class() == 'Button'
                        and child.cget('text') == text):
                    return child
                found = find_button(child, text)
                if found is not None:
                    return found
            return None

        def entries():
            found = []

            def walk(widget):
                for child in widget.winfo_children():
                    if child.winfo_class() == 'Entry':
                        found.append(child)
                    walk(child)
            walk(panel)
            return found

        def press(text):
            gate('before %s' % text)
            button = find_button(panel, text)
            assert button is not None, text
            button.invoke()
            panel.update()

        def choose(key):
            frames = [c for c in panel.winfo_children()
                      if c.winfo_class() == 'Frame']
            buttons = [c for c in frames[-1].winfo_children()
                       if c.winfo_class() == 'Button']
            keys = list(created[0].view['selectable_keys'])
            gate('before reply %s' % key)
            buttons[keys.index(key)].invoke()
            panel.update()

        def wait_page(page, label='', timeout=60.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                panel.update()
                view = created[0].view
                if page is None and view is None:
                    return
                if view is not None and view['phrase_key'] == page:
                    return
                time.sleep(0.02)
            raise AssertionError('page %r not reached: %r'
                                 % (page, _journey_status(panel)))

        def wait_level(level, entry, label='', timeout=60.0):
            deadline = time.monotonic() + timeout
            while time.monotonic() < deadline:
                panel.update()
                session = created[0]
                if (session.level == level and session.entry_point
                        and session.entry_point.get('name') == entry):
                    return
                time.sleep(0.02)
            raise AssertionError('%s/%s not reached: %r'
                                 % (level, entry, _journey_status(panel)))

        def snapshot():
            buf = io.StringIO()
            created[0].print_inspect(buf)
            return json.loads(buf.getvalue())

        return {'gate': gate, 'find_text': find_text,
                'find_button': find_button, 'entries': entries,
                'press': press, 'choose': choose, 'wait_page': wait_page,
                'wait_level': wait_level, 'snapshot': snapshot,
                'status': lambda: _journey_status(panel)}

    def test_c386_schema27_earn_save_refuse_retry_and_reopen(self):
        out_dir = os.path.join(_acquisition(), 'c386-schema27-widget')
        os.makedirs(out_dir, exist_ok=True)
        saved = os.path.join(out_dir, 'earned-schema27.journey')
        invalid = os.path.join(out_dir, 'altered-l11.journey')
        for path in (saved, invalid):
            if os.path.exists(path):
                os.remove(path)
        events = []
        TEST_CASE[0] = self

        def sha(path):
            with open(path, 'rb') as stream:
                return hashlib.sha256(stream.read()).hexdigest()

        with open(os.path.join(ROOT, PAID), 'rb') as stream:
            self.assertEqual(hashlib.sha256(stream.read()).hexdigest(),
                             '81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1'
                             'd055ec8dd483ba2cb47192d')

        def producer_actions(root, created):
            tools = self._panel_tools(root, root, created)
            launcher = tools['find_text'](root, 'commander payment journey')
            self.assertIsNotNone(launcher)
            tools['gate']('before paid2 launcher')
            launcher.invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            panel = tops[0]
            tools = self._panel_tools(root, panel, created)
            path_entry = tools['entries']()[0]
            _choose_exit(panel, 'tg_exit_L10_2.scr')
            tools['press']('Take selected exit')
            tools['wait_level']('l10_2', 'L10_2_e_L10_1', 'palace approach')
            _choose_exit(panel, 'tg_exit_L10_2_1.scr')
            tools['press']('Take selected exit')
            tools['wait_level']('l10_2_1', 'L10_2_1_e_L10_2', 'palace arrival')
            _choose_actor(panel, 'L10_2_1.P251_King')
            tools['press']('Go to selected actor')
            tools['wait_page'](13482, 'opening')
            for key, page in ((13483, 9042), (13485, 14946),
                              (13488, 9014), (13490, 15102),
                              (13493, 13494), (13496, 13498),
                              (13497, 9015), (13499, None)):
                tools['choose'](key)
                tools['wait_page'](page, 'first audience %s' % key)
            _choose_actor(panel, 'L10_2_1.P251_King')
            tools['press']('Go to selected actor')
            tools['wait_page'](13503, 'reopened audience')
            for key, page in ((13504, 13506), (13507, None)):
                tools['choose'](key)
                tools['wait_page'](page, 'second audience %s' % key)
            self.assertEqual(created[0].committed[
                'L11_Turbern_King_povtor'], 2.0)
            _choose_actor(panel, 'L10_2_1.P251_King')
            tools['press']('Go to selected actor')
            tools['wait_page'](13510, 'final audience')
            tools['choose'](12873)
            tools['wait_page'](None, 'reply 12873 close')
            _choose_exit(panel, 'tg_exit_L21_2.scr')
            tools['press']('Take selected exit')
            tools['wait_level']('l21_2', 'L21_2_e_L10_2_1', 'cave arrival')
            before = [created[0].walker.x, created[0].walker.y]
            for label in ('Step down', 'Step up', 'Step left', 'Step right'):
                tools['press'](label)
                if [created[0].walker.x, created[0].walker.y] != before:
                    break
            self.assertNotEqual([created[0].walker.x, created[0].walker.y],
                                before)
            path_entry.delete(0, 'end')
            path_entry.insert(0, saved)
            tools['press']('Save journey')
            self.assertIn('Journey saved', tools['status']())
            with open(saved, 'rb') as stream:
                payload = stream.read()
            self.assertEqual(placed_checkpoint.document_profile(payload),
                             placed_checkpoint.POST_AUDIENCE_PROFILE)
            document = json.loads(payload)
            self.assertEqual(document['committed'][
                'L11_Turbern_King_povtor'], 2.0)
            self.assertEqual(document['walker']['x'], created[0].walker.x)
            self.assertEqual(document['walker']['y'], created[0].walker.y)
            events.append(('saved', tools['snapshot'](), tools['status']()))
            bad = json.loads(payload)
            bad['committed']['L11_Turbern_King_povtor'] = 1.0
            with open(invalid, 'wb') as stream:
                stream.write(json.dumps(
                    bad, sort_keys=True, ensure_ascii=False).encode('utf-8'))
            held = tools['snapshot']()
            invalid_hash = sha(invalid)
            selections = [str(c.get()) for c in panel.winfo_children()
                          if c.winfo_class() == 'TCombobox']
            path_entry.delete(0, 'end')
            path_entry.insert(0, invalid)
            tools['press']('Load journey')
            self.assertIn('post-audience committed state is not the exact '
                          'closed P251 palace progress', tools['status']())
            self.assertEqual(tools['snapshot'](), held)
            self.assertEqual([str(c.get()) for c in panel.winfo_children()
                              if c.winfo_class() == 'TCombobox'], selections)
            self.assertEqual(sha(invalid), invalid_hash)
            events.append(('refused', tools['snapshot'](), tools['status']()))
            path_entry.delete(0, 'end')
            path_entry.insert(0, saved)
            tools['press']('Load journey')
            self.assertIn('Journey loaded from', tools['status']())
            self.assertEqual(tools['snapshot'](), held)
            events.append(('retried', tools['snapshot'](), tools['status']()))
            before_continuation = tools['snapshot']()
            _choose_exit(panel, 'tg_exit_L10_5.scr')
            tools['press']('Take selected exit')
            tools['wait_level']('l10_5', 'L10_5_e_L21_2', 'held road return')
            _choose_exit(panel, 'tg_exit_L10_1.scr')
            tools['press']('Take selected exit')
            tools['wait_level']('l10_1', 'L10_1_e_L10_5', 'held capital return')
            _choose_actor(panel, 'L10.P540_Turbernian_Commander')
            tools['press']('Go to selected actor')
            tools['wait_page'](7649, 'held Commander continuation')
            self.assertEqual(created[0].view['selectable_keys'], [7650, 7651])
            before_reply = tools['snapshot']()
            tools['choose'](7651)
            tools['wait_page'](None, 'held reply 7651')
            after_continuation = tools['snapshot']()
            expected_committed = dict(
                before_reply['committed_overrides'])
            expected_committed['L12_Colonel_povtor'] = 1.0
            self.assertEqual(after_continuation['committed_overrides'],
                             expected_committed)
            for key in ('current_owner', 'quest_requests', 'script_owners',
                        'party', 'party_result', 'calculated_diary',
                        'calculated_diary_rows', 'walker'):
                self.assertEqual(after_continuation[key],
                                 before_reply[key])
            events.append(('held-7651', after_continuation,
                           tools['status']()))
            panel.destroy()

        self._run_viewer(
            ['--play', 'l1_3', '--resume-checkpoint', os.path.join(ROOT, PAID)],
            producer_actions)

        def fresh_actions(root, created):
            tools = self._panel_tools(root, root, created)
            launcher = tools['find_text'](root, 'post-audience cave journey')
            self.assertIsNotNone(launcher)
            tools['gate']('before schema27 launcher')
            launcher.invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][0]
            tools = self._panel_tools(root, panel, created)
            _choose_exit(panel, 'tg_exit_L10_5.scr')
            tools['press']('Take selected exit')
            tools['wait_level']('l10_5', 'L10_5_e_L21_2', 'road return')
            _choose_exit(panel, 'tg_exit_L10_1.scr')
            tools['press']('Take selected exit')
            tools['wait_level']('l10_1', 'L10_1_e_L10_5', 'capital return')
            _choose_actor(panel, 'L10.P540_Turbernian_Commander')
            tools['press']('Go to selected actor')
            tools['wait_page'](7649, 'Commander continuation')
            self.assertEqual(list(created[0].view['selectable_keys']),
                             [7650, 7651])
            events.append(('fresh-page7649', tools['snapshot'](),
                           tools['status']()))
            panel.destroy()

        self._run_viewer(
            ['--play', 'l1_3', '--resume-checkpoint', saved], fresh_actions)
        saved_hash = sha(saved)
        manifest = {
            'pid': os.getpid(),
            'saved_sha256': saved_hash,
            'source_sha256': {
                'test': sha(os.path.abspath(__file__)),
                'input_play': sha(os.path.join(ROOT, 'replay',
                                               'input_play.py')),
            },
            'events': [{'name': name, 'snapshot': state, 'status': status}
                       for name, state, status in events],
        }
        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


TEST_CASE = [None]


if __name__ == '__main__':
    unittest.main()
