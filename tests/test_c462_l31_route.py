import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

"""C462: fresh L3_1 Journey walks the exact edge and installs L3_3 entry."""
import os
import time
import unittest

os.environ.setdefault('ZLATO2RE_TK_UI', '1')
os.environ.setdefault('ZLATO2RE_JOURNEY_AUDIO', '0')

from tests.test_c386_schema27_journey import run_viewer  # noqa: E402


def widgets(widget):
    found = [widget]
    for child in widget.winfo_children():
        found.extend(widgets(child))
    return found


def find(widget, cls, predicate):
    for child in widgets(widget):
        if child.winfo_class() == cls:
            try:
                if predicate(child):
                    return child
            except Exception:
                pass
    return None


class C462FreshL31Test(unittest.TestCase):
    def test_fresh_l31_journey_reaches_l33_entry(self):
        seen = {}

        def actions(root, created):
            launcher = find(root, 'Button',
                            lambda w: 'Open calculated L3_1 journey'
                            in w.cget('text'))
            self.assertIsNotNone(launcher)
            launcher.invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'
                     and 'calculated journey' in w.wm_title()][-1]
            panel.update()
            self.assertTrue(hasattr(panel, 'test_hooks'))
            session = panel.test_hooks['session']
            self.assertEqual(session.level, 'l3_1')
            self.assertEqual((session.walker.x, session.walker.y),
                             (2208, 576))
            rows = session.exit_rows()
            row = [r for r in rows
                   if r['script'] == 'tg_exit_L3_3.scr'
                   and r['target'] == 'L3_3'][0]
            self.assertTrue(row['executable'])
            combo = find(panel, 'TCombobox',
                         lambda w: any('tg_exit_L3_3.scr' in str(v)
                                       for v in w.cget('values')))
            self.assertIsNotNone(combo)
            values = [str(value) for value in combo.cget('values')]
            index = [i for i, value in enumerate(values)
                     if 'tg_exit_L3_3.scr' in value][0]
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()
            approach = find(panel, 'Button',
                            lambda w: 'Approach selected exit' in w.cget('text'))
            self.assertIsNotNone(approach)
            real_exit_point = session.exit_point

            def flaky_point(*args, **kwargs):
                raise RuntimeError('C462 arrival mask read refused')

            session.exit_point = flaky_point
            approach.invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if 'arrival mask read refused' in panel.journey_status.cget('text'):
                    break
                time.sleep(0.2)
            seen['fault_status'] = panel.journey_status.cget('text')
            self.assertIn('arrival mask read refused', seen['fault_status'])
            self.assertEqual(session.level, 'l3_1')
            reached = (session.walker.x, session.walker.y)
            session.exit_point = real_exit_point
            approach.invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if session.level == 'l3_3':
                    break
                if 'refused' in panel.journey_status.cget('text'):
                    break
                time.sleep(0.2)
            seen['status'] = panel.journey_status.cget('text')
            self.assertEqual(session.level, 'l3_3', seen['status'])
            self.assertEqual((session.walker.x, session.walker.y),
                             (157 * 12 + 6, 38 * 9 + 4))
            seen['reached_before_retry'] = list(reached)
            self.assertEqual(session.identity()['target'], [157, 38])
            self.assertEqual(session.entry_point['name'], 'L3_3_e_L3_1')
            self.assertEqual([session.entry_point['x'],
                              session.entry_point['y'],
                              session.entry_point['direction']],
                             [157, 38, 5])
            seen['xy'] = [session.walker.x, session.walker.y]

            combo = find(panel, 'TCombobox',
                         lambda w: any('P333_Shantagist1' in str(v)
                                       for v in w.cget('values')))
            self.assertIsNotNone(combo)
            values = [str(value) for value in combo.cget('values')]
            index = [i for i, value in enumerate(values)
                     if 'P333_Shantagist1' in value][0]
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()
            go = find(panel, 'Button',
                      lambda w: 'Go to selected actor' in w.cget('text'))
            go.invoke()
            deadline = time.time() + 120
            while time.time() < deadline:
                panel.update()
                if session.view is not None:
                    break
                time.sleep(0.2)
            self.assertIsNotNone(session.view)
            self.assertEqual(session.view['phrase_key'], 1283)
            before = dict(session.committed)
            seen['p333_pages'] = [session.view['phrase_key']]
            for expected_page, index in ((544, 1), (None, 0)):
                buttons = [w for w in widgets(panel)
                           if w.winfo_class() == 'Button'
                           and w.cget('text').startswith(('1.', '2.'))]
                seen['p333_buttons'] = [w.cget('text')[:40] for w in buttons]
                self.assertTrue(len(buttons) > index)
                buttons[index].invoke()
                panel.update()
                seen['p333_pages'].append(
                    None if session.view is None
                    else session.view['phrase_key'])
                if expected_page is None:
                    self.assertIsNone(session.view)
                else:
                    self.assertEqual(session.view['phrase_key'], expected_page)
            self.assertIsNone(session.view)
            self.assertEqual(session.committed.get('shantazhist_povtor'), 3.0)
            self.assertEqual(session.committed.get('result'), 0.0)
            seen['p333_committed'] = dict(session.committed)
            seen['p333_before'] = before

        run_viewer(self, ['--play', 'l3_1'], actions)


if __name__ == '__main__':
    unittest.main()
