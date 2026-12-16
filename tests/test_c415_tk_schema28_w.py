"""C415: gated production Journey widget consumer for schema28 (PORT_ONLY)."""
import hashlib
import io
import json
import os
import sys
import unittest
import re
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay'), os.path.join(ROOT, 'tests')):
    if path not in sys.path:
        sys.path.insert(0, path)

from test_tk_journey_panel import (GATE, _choose_actor, _journey_status,
                                  _make_gated_tk, _probe_gate)

CHECKPOINT = os.path.join(ROOT, 'runs', 'iteration2456-c414', 'closed.json')


@unittest.skipUnless(GATE, 'real-Tk schema28 consumer requires ZLATO2RE_TK_UI=1')
class TestC415TkSchema28(unittest.TestCase):
    def test_journey_save_load_and_fresh_widget_reader(self):
        import tkinter
        import input_play
        import placed_checkpoint
        import placed_terminal
        import placed_session

        out_dir = os.environ.get('ZLATO2RE_C422_OUT') or os.environ.get('ZLATO2RE_C421_OUT') or os.path.join(
            ROOT, 'runs', 'iteration2465-c417')
        os.makedirs(out_dir, exist_ok=True)
        saved = os.path.join(out_dir, 'widget-saved.journey')
        for path in (CHECKPOINT, saved):
            if os.path.exists(path):
                os.remove(path) if path == saved else None
        with open(CHECKPOINT, 'rb') as stream:
            source = stream.read()
        source_sha = hashlib.sha256(source).hexdigest()

        events = []
        choose_calls = []
        captured_close = []
        real_choose = placed_session.PlacedSession.choose

        def counted_choose(session_self, *args, **kwargs):
            result = real_choose(session_self, *args, **kwargs)
            choose_calls.append((args, result))
            return result

        def find_text(widget, text):
            for child in widget.winfo_children():
                try:
                    if text.lower() in str(child.cget('text')).lower():
                        return child
                except Exception:
                    pass
                found = find_text(child, text)
                if found is not None:
                    return found
            return None

        def find_button(widget, text):
            for child in widget.winfo_children():
                if child.winfo_class() == 'Button' and child.cget('text') == text:
                    return child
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
        def _all_children(widget):
            children = list(widget.winfo_children())
            for child in list(children):
                children.extend(_all_children(child))
            return children

        def run_viewer(argv, actions):
            created = []
            real_session = placed_terminal.PlacedTerminalSession

            def capture(*args, **kwargs):
                session = real_session(*args, **kwargs)
                created.append(session)
                return session

            def snapshot():
                buf = io.StringIO()
                created[0].print_inspect(buf)
                return json.loads(buf.getvalue())

            original_mainloop = tkinter.Tk.mainloop
            gated_tk = _make_gated_tk(
                self, lambda label: _probe_gate(self, label),
                {'root_requests': 0, 'roots': [], 'focus': 0, 'state': 0},
                tkinter.Tk)

            def fake_mainloop(root, *args, **kwargs):
                root.update()
                actions(root, created, snapshot)
                for window in list(root.winfo_children()):
                    if window.winfo_class() == 'Toplevel':
                        window.destroy()
                root.destroy()

            try:
                with mock.patch.object(tkinter.Tk, 'mainloop', autospec=True,
                                       side_effect=fake_mainloop):
                    with mock.patch.object(tkinter, 'Tk', side_effect=gated_tk):
                        with mock.patch.object(placed_terminal,
                                               'PlacedTerminalSession',
                                               side_effect=capture):
                            with mock.patch.object(
                                    placed_session.PlacedSession, 'choose',
                                    autospec=True, side_effect=counted_choose):
                                input_play.main(argv)
            finally:
                tkinter.Tk.mainloop = original_mainloop
            return created, snapshot


        def actions(root, created, snapshot):
            _probe_gate(self, 'before schema28 launcher')
            launcher = find_button(
                root, 'Open earned L3_3 P333 journey (PORT_ONLY)')
            self.assertIsNotNone(launcher)
            launcher.invoke()
            root.update()
            tops = [w for w in root.winfo_children()
                    if w.winfo_class() == 'Toplevel']
            self.assertEqual(len(tops), 1, str(
                [child.cget('text') for child in root.winfo_children()
                 if child.winfo_class() == 'Label']))
            panel = tops[0]
            before = snapshot()
            self.assertEqual(before['page'], None)
            entry = find_entries(panel)[0]
            entry.delete(0, 'end')
            entry.insert(0, saved)
            find_button(panel, 'Save journey').invoke()
            panel.update()
            self.assertIn('Journey saved', _journey_status(panel))
            self.assertEqual(placed_checkpoint.document_profile(
                placed_checkpoint.read_payload(saved)),
                placed_checkpoint.L33_P333_PROFILE)
            saved_state = snapshot()
            events.append(('saved', saved_state, _journey_status(panel)))
            find_button(panel, 'Step right').invoke()
            panel.update()
            mutated = snapshot()
            self.assertNotEqual(mutated['walker']['x'],
                                saved_state['walker']['x'])
            events.append(('mutated', mutated, _journey_status(panel)))
            wrong_path = os.path.join(out_dir, 'missing.journey')
            entry.delete(0, 'end')
            entry.insert(0, wrong_path)
            find_button(panel, 'Load journey').invoke()
            panel.update()
            self.assertIn('refused', _journey_status(panel).lower())
            self.assertEqual(entry.get(), wrong_path)
            self.assertEqual(snapshot(), mutated)
            events.append(('wrong_path', snapshot(), _journey_status(panel)))
            entry.delete(0, 'end')
            entry.insert(0, saved)
            find_button(panel, 'Load journey').invoke()
            panel.update()
            self.assertIn('Journey loaded from', _journey_status(panel))
            self.assertEqual(snapshot(), saved_state)
            events.append(('loaded', snapshot(), _journey_status(panel)))
            _choose_actor(panel, 'L3_1.P333_Shantagist1')
            find_button(panel, 'Go to selected actor').invoke()
            panel.update()
            deadline = __import__('time').monotonic() + 30.0
            while __import__('time').monotonic() < deadline:
                panel.update()
                if created[0].view is not None:
                    break
                __import__('time').sleep(0.02)
            self.assertIsNotNone(created[0].view)
            self.assertEqual(created[0].view['phrase_key'], 4648)
            events.append(('opened', snapshot(), _journey_status(panel)))
            find_button(panel, 'Inventory').invoke()
            root.update()
            find_button(panel, 'Recipient owners').invoke()
            root.update()
            ownership_windows = [
                widget for widget in [root] + _all_children(root)
                if widget.winfo_class() == 'Toplevel'
                and hasattr(widget, 'title')
                and 'inventory' in str(widget.title()).casefold()]
            self.assertEqual(len(ownership_windows), 1, [
                (w.winfo_class(), str(w.title()))
                for w in root.winfo_children()
                if w.winfo_class() == 'Toplevel' and hasattr(w, 'title')])
            lists = []
            for child in ownership_windows[0].winfo_children():
                for candidate in [child] + _all_children(child):
                    if candidate.winfo_class() == 'Listbox':
                        lists.append(candidate)
            bodies = [list(entry.get(0, 'end')) for entry in lists]
            joined_bodies = [line for body in bodies for line in body]
            self.assertTrue(any('Inventory ' in line for line in joined_bodies))
            self.assertTrue(any('Script owners:' in line
                                for line in joined_bodies))
            self.assertFalse(any('refused' in line.casefold()
                                 for line in joined_bodies))
            recipient_list = next(
                entry for entry in lists
                if any('Script owners:' in line
                       for line in entry.get(0, 'end')))
            recipient_list.selection_set(0)
            recipient_list.event_generate('<<ListboxSelect>>')
            root.update()
            detail_texts = [
                child.get('1.0', 'end') for child in _all_children(
                    ownership_windows[0]) if child.winfo_class() == 'Text']
            self.assertTrue(any(
                str(recipient_list.get(0)) in text for text in detail_texts))
            ownership_windows[0].destroy()
            root.update()
            emitted = list(created[0].view['reply_keys'])
            self.assertEqual(emitted[0], 4649)
            reply_button = None
            for widget in [panel] + _all_children(panel):
                if (widget.winfo_class() == 'Button'
                        and str(widget.cget('text')).startswith('1. ')):
                    reply_button = widget
                    break
            self.assertIsNotNone(reply_button)
            before_fault = snapshot()
            os.environ['ZLATO2RE_TEST_JOURNEY_PREPARE_FAULT'] = 'frame'
            reply_button.invoke()
            panel.update()
            self.assertIn('same offer is retained', _journey_status(panel))
            self.assertEqual(snapshot(), before_fault)
            self.assertIsNotNone(created[0].view)
            events.append(('prepare_refused', snapshot(),
                           _journey_status(panel)))
            os.environ.pop('ZLATO2RE_TEST_JOURNEY_PREPARE_FAULT', None)
            retry_button = None
            for widget in [panel] + _all_children(panel):
                if (widget.winfo_class() == 'Button'
                        and str(widget.cget('text')).startswith('1. ')):
                    retry_button = widget
                    break
            self.assertIsNotNone(retry_button)
            retry_button.invoke()
            panel.update()
            self.assertIsNone(created[0].view, 'status=' + _journey_status(panel))
            continued = snapshot()
            self.assertEqual(continued['last_reply'], 4649)
            for key in ('committed_overrides', 'current_owner',
                        'script_owners', 'quest_requests', 'party'):
                self.assertEqual(continued[key], saved_state[key], key)
            events.append(('continued', continued, _journey_status(panel)))
            relation = list(
                (created[0].closed_view or {}).get('tribe_relations') or [])
            self.assertEqual(len(relation), 1)
            self.assertEqual(relation[0]['command_id'], 0x03000002)
            self.assertEqual(relation[0]['effect'], 'set-tribes-relation')
            self.assertIn('1 set-tribes-relation effect(s)',
                          _journey_status(panel))
            captured_close.append(created[0].closed_view)
            _choose_actor(panel, 'L3_1.P333_Shantagist1')
            find_button(panel, 'Go to selected actor').invoke()
            panel.update()
            deadline = __import__('time').monotonic() + 30.0
            while __import__('time').monotonic() < deadline:
                panel.update()
                if created[0].view is not None:
                    break
                __import__('time').sleep(0.02)
            self.assertIsNotNone(created[0].view)
            self.assertEqual(created[0].view['phrase_key'], 4648)
            reopened = snapshot()
            self.assertNotIn('set-tribes-relation', _journey_status(panel))
            for key in ('committed_overrides', 'current_owner',
                        'script_owners', 'quest_requests', 'party'):
                self.assertEqual(reopened[key], saved_state[key], key)
            events.append(('reopened', reopened, _journey_status(panel)))
            panel.destroy()

        created, snapshot = run_viewer(
            ['--play', 'l1_3', '--resume-checkpoint', CHECKPOINT], actions)
        self.assertEqual(len(choose_calls), 2)
        self.assertEqual(choose_calls[1][0], (4649,))
        self.assertEqual(choose_calls[1][1], captured_close[0])

        def fresh_actions(root, created, snapshot):
            launcher = find_button(
                root, 'Open earned L3_3 P333 journey (PORT_ONLY)')
            self.assertIsNotNone(launcher)
            launcher.invoke()
            root.update()
            state = snapshot()
            self.assertEqual(state['page'], None)
            self.assertEqual(state['walker']['x'], 2094)  # native 8-dir approach
            self.assertEqual(state['walker']['y'], 1408)  # native 8-dir approach
            events.append(('fresh', state, root.title()))

        run_viewer(['--play', 'l1_3', '--resume-checkpoint', saved],
                   fresh_actions)
        import subprocess
        import sys
        os_child = subprocess.run(
            [sys.executable, '-m', 'replay.placed_terminal',
             '--level', 'l3_3', '--x', '173', '--y', '152',
             '--area-key', 'L3_1', '--walk',
             '--resume-checkpoint', saved],
            cwd=ROOT, text=True, input='inspect\nquit\n',
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        self.assertEqual(os_child.returncode, 0, os_child.stderr)
        self.assertNotIn('Refused', os_child.stdout)
        self.assertIn('"page": null', os_child.stdout)
        self.assertIn('x=2094 y=1408', os_child.stdout)  # native 8-dir approach
        os_pid = int(re.search(r'pid=(\d+)', os_child.stdout).group(1))
        self.assertNotEqual(os_pid, os.getpid())
        events.append(('os_child', {'pid': os_pid,
                                    'returncode': os_child.returncode},
                       os_child.stdout))
        with open(CHECKPOINT, 'rb') as stream:
            self.assertEqual(stream.read(), source)
        with open(saved, 'rb') as stream:
            saved_sha = hashlib.sha256(stream.read()).hexdigest()
        product_hashes = {}
        for relative in ('replay/input_play.py', 'replay/placed_terminal.py',
                         'replay/placed_checkpoint.py',
                         __file__.replace(ROOT + os.sep, '')):
            with open(os.path.join(ROOT, relative), 'rb') as stream:
                product_hashes[relative] = hashlib.sha256(
                    stream.read()).hexdigest()
        manifest = {
            'pid': os.getpid(), 'os_child_pid': os_pid,
            'source_sha256': source_sha, 'saved_sha256': saved_sha,
            'argv': {'first': ['--play', 'l1_3',
                               '--resume-checkpoint', CHECKPOINT],
                     'same_pid_second': ['--play', 'l1_3',
                                         '--resume-checkpoint', saved],
                     'os_child': ['--level', 'l3_3', '--x', '173', '--y', '152',
                                  '--area-key', 'L3_1', '--walk',
                                  '--resume-checkpoint', saved]},
            'returncodes': {'viewer': 0, 'os_child': os_child.returncode},
            'streams': {'os_child_stdout': os_child.stdout,
                        'os_child_stderr': os_child.stderr},
            'source_hashes': product_hashes,
            'document_hashes': {'source': source_sha, 'saved': saved_sha},
            'widget_actions': ['launcher', 'save', 'step-right',
                               'wrong-path-load', 'retry-load',
                               'actor-go', 'rendered-reply', 'no-reply-reopen'],
            'events': [{'name': name, 'snapshot': state, 'status': status}
                       for name, state, status in events],
            'claim': 'PORT_ONLY gated Tk schema28 relation and reopen consumer',
        }

        with open(os.path.join(out_dir, 'manifest.json'), 'w',
                  encoding='utf-8') as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    unittest.main()
