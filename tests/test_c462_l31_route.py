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
            self.assertEqual(session.identity()['target'], [157, 38])
            self.assertEqual(session.entry_point['name'], 'L3_3_e_L3_1')
            self.assertEqual([session.entry_point['x'],
                              session.entry_point['y'],
                              session.entry_point['direction']],
                             [157, 38, 5])
            seen['xy'] = [session.walker.x, session.walker.y]

        run_viewer(self, ['--play', 'l3_1'], actions)
        print('C462_ROUTE', seen)


if __name__ == '__main__':
    unittest.main()
