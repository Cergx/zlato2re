import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

"""C463: earn schema28 from fresh P333 close, Save, then held Load restores."""
import os
import time
import unittest

os.environ.setdefault('ZLATO2RE_TK_UI', '1')
os.environ.setdefault('ZLATO2RE_JOURNEY_AUDIO', '0')

from tests.test_c386_schema27_journey import run_viewer  # noqa: E402
from tests.test_c462_l31_route import find, widgets  # noqa: E402

OUT = os.path.abspath('runs/iteration2605-c463/earned.journey')


class C463PersistenceTest(unittest.TestCase):
    def test_take_refused_then_earn_save_and_held_load(self):
        seen = {}
        if os.path.exists(OUT):
            os.remove(OUT)

        def actions(root, created):
            launcher = find(root, 'Button',
                            lambda w: 'Open calculated L3_1 journey'
                            in w.cget('text'))
            launcher.invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'
                     and 'calculated journey' in w.wm_title()][-1]
            panel.update()
            session = panel.test_hooks['session']
            combo = find(panel, 'TCombobox',
                         lambda w: any('tg_exit_L3_3.scr' in str(v)
                                       for v in w.cget('values')))
            values = [str(v) for v in combo.cget('values')]
            combo.current([i for i, v in enumerate(values)
                           if 'tg_exit_L3_3.scr' in v][0])
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()
            take = find(panel, 'Button',
                        lambda w: w.cget('text') == 'Take selected exit')
            take.invoke()
            panel.update()
            self.assertEqual(session.level, 'l3_1')
            self.assertIn('use Approach', panel.journey_status.cget('text'))
            seen['take_refused'] = panel.journey_status.cget('text')

            approach = find(panel, 'Button',
                            lambda w: 'Approach selected exit' in w.cget('text'))
            approach.invoke()
            deadline = time.time() + 240
            while time.time() < deadline:
                panel.update()
                if session.level == 'l3_3':
                    break
                time.sleep(0.2)
            self.assertEqual(session.level, 'l3_3')

            combo = find(panel, 'TCombobox',
                         lambda w: any('P333_Shantagist1' in str(v)
                                       for v in w.cget('values')))
            values = [str(v) for v in combo.cget('values')]
            combo.current([i for i, v in enumerate(values)
                           if 'P333_Shantagist1' in v][0])
            combo.event_generate('<<ComboboxSelected>>')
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

            path = find(panel, 'Entry',
                        lambda w: True)
            path.delete(0, 'end')
            path.insert(0, OUT)
            save = find(panel, 'Button',
                        lambda w: 'Save journey' in w.cget('text'))
            save.invoke()
            panel.update()
            self.assertFalse(os.path.exists(OUT))
            self.assertIn('refused', panel.journey_status.cget('text'))

            for index in (1, 0):
                buttons = [w for w in widgets(panel)
                           if w.winfo_class() == 'Button'
                           and w.cget('text').startswith(('1.', '2.'))]
                buttons[index].invoke()
                panel.update()
            self.assertIsNone(session.view)
            self.assertEqual(session.committed.get('shantazhist_povtor'), 3.0)
            self.assertEqual(session.committed.get('result'), 0.0)
            seen['post_close_xy'] = [session.walker.x, session.walker.y]

            save.invoke()
            panel.update()
            self.assertTrue(os.path.exists(OUT))
            self.assertIn('Journey saved', panel.journey_status.cget('text'))
            import hashlib
            import json
            import sys
            raw = open(OUT, 'rb').read()
            seen['saved_sha'] = hashlib.sha256(raw).hexdigest()
            payload = json.loads(raw)
            self.assertEqual(payload['schema'], 28)
            self.assertEqual(payload['profile'],
                             'calculated-placed-closed-l3-3-p333-v1')
            sys.path[:0] = ['replay']
            import placed_checkpoint as pc
            ident = pc.read_l33_p333_identity(raw)
            self.assertEqual(ident['identity']['entry_point']['name'],
                             'L3_3_e_L3_1')
            self.assertEqual([ident['walker']['x'], ident['walker']['y']],
                             [2094, 1408])  # native 8-dir approach cell preserved
            self.assertEqual(payload['owner'], {})
            self.assertEqual(payload['script_owners'], {})
            self.assertEqual(payload['requests'], [])
            saved_xy = [session.walker.x, session.walker.y]

            step = find(panel, 'Button',
                        lambda w: w.cget('text') == 'Step left')
            self.assertIsNotNone(step)
            step.invoke()
            panel.update()
            self.assertNotEqual([session.walker.x, session.walker.y], saved_xy)
            path.delete(0, 'end')
            path.insert(0, OUT)
            find(panel, 'Button',
                 lambda w: 'Load journey' in w.cget('text')).invoke()
            panel.update()
            self.assertIn('Journey loaded from',
                          panel.journey_status.cget('text'))
            self.assertEqual([session.walker.x, session.walker.y], saved_xy)

        run_viewer(self, ['--play', 'l3_1'], actions)
        print('C463_PERSIST', seen)


if __name__ == '__main__':
    unittest.main()
