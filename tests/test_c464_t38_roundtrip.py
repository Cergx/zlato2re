import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

"""C464: fresh L3_1 Journey -> T38 -> P344 -> reverse -> L3_1, one panel."""
import os
import time
import unittest

os.environ.setdefault('ZLATO2RE_TK_UI', '1')
os.environ.setdefault('ZLATO2RE_JOURNEY_AUDIO', '0')

from tests.test_c386_schema27_journey import run_viewer  # noqa: E402
from tests.test_c462_l31_route import find, widgets  # noqa: E402


def pick(combo, needle):
    values = [str(v) for v in combo.cget('values')]
    combo.current([i for i, v in enumerate(values) if needle in v][0])
    combo.event_generate('<<ComboboxSelected>>')


class C464T38RoundTripTest(unittest.TestCase):
    def test_t38_p344_reverse_same_panel(self):
        seen = {}

        def actions(root, created):
            find(root, 'Button',
                 lambda w: 'Open calculated L3_1 journey'
                 in w.cget('text')).invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'
                     and 'calculated journey' in w.wm_title()][-1]
            panel.update()
            session = panel.test_hooks['session']
            exit_combo = find(panel, 'TCombobox',
                              lambda w: any('tg_exit_L3_2.scr' in str(v)
                                            for v in w.cget('values')))
            pick(exit_combo, 'tg_exit_L3_2.scr')
            take = find(panel, 'Button',
                        lambda w: w.cget('text') == 'Take selected exit')
            take.invoke()
            panel.update()
            self.assertEqual(session.level, 'l3_1')
            self.assertIn('use Approach', panel.journey_status.cget('text'))

            approach = find(panel, 'Button',
                            lambda w: 'Approach selected exit' in w.cget('text'))
            approach.invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if session.level == 'l3_2':
                    break
                time.sleep(0.2)
            self.assertEqual(session.level, 'l3_2',
                             panel.journey_status.cget('text'))
            self.assertEqual(session.entry_point['name'], 'L3_2_e_L3_1')
            self.assertEqual([session.entry_point['x'],
                              session.entry_point['y'],
                              session.entry_point['direction']],
                             [24, 154, 7])
            seen['forward_xy'] = [session.walker.x, session.walker.y]

            actor = find(panel, 'TCombobox',
                         lambda w: any('P344_Marvian_Podstrekatel' in str(v)
                                       for v in w.cget('values')))
            pick(actor, 'P344_Marvian_Podstrekatel')
            find(panel, 'Button',
                 lambda w: 'Go to selected actor' in w.cget('text')).invoke()
            deadline = time.time() + 120
            while time.time() < deadline:
                panel.update()
                if session.view is not None:
                    break
                time.sleep(0.2)
            self.assertEqual(session.view['phrase_key'], 16871)
            self.assertEqual(list(session.view['selectable_keys']), [2803])
            buttons = [w for w in widgets(panel)
                       if w.winfo_class() == 'Button'
                       and w.cget('text').startswith('1.')]
            buttons[0].invoke()
            panel.update()
            self.assertIsNone(session.view)
            self.assertEqual(session.committed.get('podstrekatel_povtor'), 3.0)
            seen['close_xy'] = [session.walker.x, session.walker.y]

            reverse = find(panel, 'TCombobox',
                           lambda w: any('tg_exit_L3_1.scr' in str(v)
                                         for v in w.cget('values')))
            pick(reverse, 'tg_exit_L3_1.scr')
            take.invoke()
            panel.update()
            self.assertEqual(session.level, 'l3_2')
            self.assertIn('use Approach', panel.journey_status.cget('text'))
            real_point = session.exit_point

            def fault(*args, **kwargs):
                raise RuntimeError('C464 reverse arrival mask refused')

            session.exit_point = fault
            approach.invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if 'arrival mask read refused' in \
                        panel.journey_status.cget('text'):
                    break
                time.sleep(0.2)
            self.assertIn('arrival mask read refused',
                          panel.journey_status.cget('text'))
            self.assertEqual(session.level, 'l3_2')
            self.assertEqual(session.committed.get('podstrekatel_povtor'), 3.0)
            seen['reverse_fault_xy'] = [session.walker.x, session.walker.y]
            session.exit_point = real_point
            approach.invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if session.level == 'l3_1':
                    break
                time.sleep(0.2)
            self.assertEqual(session.level, 'l3_1',
                             panel.journey_status.cget('text'))
            self.assertEqual(session.entry_point['name'], 'L3_1_e_L3_2')
            self.assertEqual([session.entry_point['x'],
                              session.entry_point['y'],
                              session.entry_point['direction']],
                             [194, 64, 3])
            seen['return_xy'] = [session.walker.x, session.walker.y]
            self.assertEqual(session.committed.get('podstrekatel_povtor'), 3.0)
            step = find(panel, 'Button',
                        lambda w: w.cget('text') == 'Step left')
            before = [session.walker.x, session.walker.y]
            step.invoke()
            panel.update()
            self.assertNotEqual([session.walker.x, session.walker.y], before)
            seen['step_xy'] = [session.walker.x, session.walker.y]
            self.assertEqual(session.committed.get('podstrekatel_povtor'), 3.0)

            l33 = find(panel, 'TCombobox',
                       lambda w: any('tg_exit_L3_3.scr' in str(v)
                                     for v in w.cget('values')))
            pick(l33, 'tg_exit_L3_3.scr')
            approach.invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if session.level == 'l3_3':
                    break
                time.sleep(0.2)
            self.assertEqual(session.level, 'l3_3',
                             panel.journey_status.cget('text'))
            self.assertEqual(session.committed.get('podstrekatel_povtor'), 3.0)

            rows = session.speaker_rows()
            index = [i for i, row in enumerate(rows)
                     if row['person_id'] == 'L3_1.P333_Shantagist1'][0]
            actors = [w for w in widgets(panel)
                      if w.winfo_class() == 'TCombobox'
                      and not any('tg_exit' in str(v)
                                  for v in w.cget('values'))][0]
            actors.current(index)
            actors.event_generate('<<ComboboxSelected>>')
            panel.update()
            find(panel, 'Button',
                 lambda w: 'Go to selected actor' in w.cget('text')).invoke()
            deadline = time.time() + 120
            while time.time() < deadline:
                panel.update()
                if session.view is not None:
                    break
                time.sleep(0.2)
            self.assertEqual(session.view['phrase_key'], 1283)
            for index in (1, 0):
                buttons = [w for w in widgets(panel)
                           if w.winfo_class() == 'Button'
                           and w.cget('text').startswith(('1.', '2.'))]
                buttons[index].invoke()
                panel.update()
            self.assertIsNone(session.view)
            self.assertEqual(session.committed.get('podstrekatel_povtor'), 3.0)
            self.assertEqual(session.committed.get('shantazhist_povtor'), 3.0)
            save_path = os.path.abspath(
                'runs/iteration2615-c469/pending.journey')
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            if os.path.exists(save_path):
                os.remove(save_path)
            entry = find(panel, 'Entry', lambda w: True)
            entry.delete(0, 'end')
            entry.insert(0, save_path)
            find(panel, 'Button',
                 lambda w: 'Save journey' in w.cget('text')).invoke()
            panel.update()
            seen['composed_save_status'] = panel.journey_status.cget('text')
            self.assertIn('Journey saved', seen['composed_save_status'])
            self.assertTrue(os.path.exists(save_path))
            import json
            payload = json.load(open(save_path, encoding='utf-8'))
            self.assertEqual(payload['schema'], 31)
            self.assertEqual(payload['committed'], {
                'podstrekatel_povtor': 3.0,
                'shantazhist_povtor': 3.0,
                'result': 0.0})
            self.assertEqual(payload['continuation'], {
                'person_id': 'L3_2.P344_Marvian_Podstrekatel',
                'dialogue_member': 'scripts\\dialogs\\l3_1\\l3_2.p344_marvian_podstrekatel.d344.age.cs',
                'position': [110, 85],
                'context': {'LastPhrase': 16871.0, 'LastAnswer': 2803.0,
                            'item': 1.0},
                'armed': True})
            seen['composed_sha'] = __import__('hashlib').sha256(
                open(save_path, 'rb').read()).hexdigest()

            find(panel, 'Button',
                 lambda w: 'Open / nearest speaker' in w.cget('text')).invoke()
            deadline = time.time() + 120
            while time.time() < deadline:
                panel.update()
                if session.view is not None:
                    break
                time.sleep(0.2)
            self.assertIsNotNone(session.view)
            self.assertEqual(session.view['phrase_key'], 4648)
            buttons = [w for w in widgets(panel)
                       if w.winfo_class() == 'Button'
                       and w.cget('text').startswith('1.')]
            buttons[0].invoke()
            panel.update()
            self.assertIsNone(session.view)
            self.assertEqual(session.committed.get('podstrekatel_povtor'), 3.0)
            self.assertEqual(
                1 if 'set-tribes-relation' in str(session.closed_view) else 0,
                1)
            seen['final_committed'] = dict(session.committed)

            combo = find(panel, 'TCombobox',
                         lambda w: any('tg_exit_L3_1.scr' in str(v)
                                       for v in w.cget('values')))
            pick(combo, 'tg_exit_L3_1.scr')
            find(panel, 'Button',
                 lambda w: w.cget('text') == 'Take selected exit').invoke()
            panel.update()
            self.assertIn('use Approach', panel.journey_status.cget('text'))
            find(panel, 'Button',
                 lambda w: 'Approach selected exit'
                 in w.cget('text')).invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if session.level == 'l3_1':
                    break
                time.sleep(0.2)
            self.assertEqual(session.level, 'l3_1')

            combo = find(panel, 'TCombobox',
                         lambda w: any('tg_exit_L3_2.scr' in str(v)
                                       for v in w.cget('values')))
            pick(combo, 'tg_exit_L3_2.scr')
            find(panel, 'Button',
                 lambda w: 'Approach selected exit'
                 in w.cget('text')).invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if session.level == 'l3_2':
                    break
                time.sleep(0.2)
            self.assertEqual(session.level, 'l3_2')
            actor = find(panel, 'TCombobox',
                         lambda w: any('P344_Marvian_Podstrekatel' in str(v)
                                       for v in w.cget('values')))
            pick(actor, 'P344_Marvian_Podstrekatel')
            find(panel, 'Button',
                 lambda w: 'Go to selected actor' in w.cget('text')).invoke()
            deadline = time.time() + 120
            while time.time() < deadline:
                panel.update()
                if session.walker.x // 32 == 110 and session.walker.y // 32 == 85:
                    break
                time.sleep(0.2)
            find(panel, 'Button',
                 lambda w: 'Open / nearest speaker'
                 in w.cget('text')).invoke()
            deadline = time.time() + 120
            while time.time() < deadline:
                panel.update()
                if (session.committed.get('podstrekatel_povtor') == 4.0
                        or session.view is not None):
                    break
                time.sleep(0.2)
            if session.view is not None:
                seen['repeat_page'] = session.view['phrase_key']
                self.assertEqual(session.view['phrase_key'], 4714)
                self.assertEqual(list(session.view['selectable_keys']), [4456])
                buttons = [w for w in widgets(panel)
                           if w.winfo_class() == 'Button'
                           and w.cget('text').startswith('1.')]
                buttons[0].invoke()
                deadline = time.time() + 120
                while time.time() < deadline:
                    panel.update()
                    if session.committed.get('podstrekatel_povtor') == 4.0:
                        break
                    time.sleep(0.2)
            self.assertEqual(session.committed.get('podstrekatel_povtor'), 4.0,
                             panel.journey_status.cget('text'))
            self.assertEqual(session.committed.get('shantazhist_povtor'), 3.0)
            self.assertEqual(session.committed.get('result'), 0.0)
            self.assertEqual(session.last_reply, 4456)
            self.assertIsNone(session.view, 'repeat close must stay page-free')
            seen['repeat_committed'] = dict(session.committed)

        run_viewer(self, ['--play', 'l3_1'], actions)


if __name__ == '__main__':
    unittest.main()
