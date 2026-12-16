import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

"""C461: Journey dialogue/reply controls must stay reachable at 640x480."""
import os
import time
import unittest

os.environ.setdefault('ZLATO2RE_TK_UI', '1')
os.environ.setdefault('ZLATO2RE_JOURNEY_AUDIO', '0')

from tests.test_c386_schema27_journey import run_viewer  # noqa: E402

DOC = 'runs/iteration2561-c447/gui-good.journey'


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


class C461ResizeTest(unittest.TestCase):
    def test_reply_reachable_on_actual_resized_toplevel(self):
        out = {}

        def actions(root, created):
            launcher = find(root, 'Button',
                            lambda w: 'Open earned post-7651 '
                            'Commander journey' in w.cget('text'))
            self.assertIsNotNone(launcher)
            launcher.invoke()
            root.update()
            panel = [w for w in root.winfo_children()
                     if w.winfo_class() == 'Toplevel'][-1]
            panel.deiconify()
            panel.update()
            self.assertEqual((panel.winfo_width(), panel.winfo_height()),
                             (1000, 990))
            combo = find(panel, 'TCombobox',
                         lambda w: any('P540_Turbernian_Commander'
                                       in str(v) for v in w.cget('values')))
            self.assertIsNotNone(combo)
            index = [i for i, value in enumerate(combo.cget('values'))
                     if 'P540_Turbernian_Commander' in str(value)][0]
            combo.current(index)
            combo.event_generate('<<ComboboxSelected>>')
            panel.update()
            go = find(panel, 'Button',
                      lambda w: 'Go to selected actor' in w.cget('text'))
            self.assertIsNotNone(go)
            go.invoke()
            deadline = time.time() + 20
            while time.time() < deadline:
                panel.update()
                if panel.test_hooks['session'].view is not None:
                    break
                time.sleep(0.1)
            view = panel.test_hooks['session'].view
            self.assertIsNotNone(view)
            self.assertEqual(view['phrase_key'], 7644)
            self.assertEqual(list(view['reply_keys']), [7645, 7646])
            replies = [w for w in widgets(panel)
                       if w.winfo_class() == 'Button'
                       and w.cget('text').startswith(('1.', '2.'))]
            self.assertEqual(len(replies), 2)
            out['normal'] = [
                [w.cget('text')[:30], w.winfo_rootx(), w.winfo_rooty(),
                 w.winfo_width(), w.winfo_height(), w.winfo_ismapped()]
                for w in replies]
            for button in replies:
                self.assertTrue(button.winfo_ismapped())
                self.assertGreater(button.winfo_width(), 1)
            panel.geometry('640x480')
            panel.update()
            self.assertEqual((panel.winfo_width(), panel.winfo_height()),
                             (640, 480))
            canvas = panel.journey_controls_canvas
            canvas.yview_moveto(1.0)
            panel.update()
            out['canvas'] = [canvas.winfo_rootx(), canvas.winfo_rooty(),
                             canvas.winfo_width(), canvas.winfo_height(),
                             canvas.bbox('all'), canvas.yview()]
            replies = [w for w in widgets(panel)
                       if w.winfo_class() == 'Button'
                       and w.cget('text').startswith(('1.', '2.'))]
            bounds = (panel.winfo_rootx(), panel.winfo_rooty(),
                      panel.winfo_width(), panel.winfo_height())
            out['bounds'] = bounds
            out['replies'] = [
                [w.cget('text')[:40], w.winfo_rootx(), w.winfo_rooty(),
                 w.winfo_width(), w.winfo_height(),
                 w.winfo_ismapped()] for w in replies]
            # OS-level hit-testing (winfo_containing) is unavailable in
            # non-interactive sessions: it returns None even for the
            # panel centre (proven with a minimal canvas repro, and
            # c461 fails identically at the pre-integration parent).
            # There, reachability is pinned by mapped/size geometry
            # inside BOTH the panel and the canvas viewport plus the
            # real invoke/state assertions below; where the OS does
            # hit-test, the containing widget must be the button.
            px = panel.winfo_rootx() + panel.winfo_width() // 2
            py = panel.winfo_rooty() + panel.winfo_height() // 2
            os_hit_ok = panel.winfo_containing(px, py) is not None
            out['os_hit_ok'] = os_hit_ok
            crect = (canvas.winfo_rootx(), canvas.winfo_rooty(),
                     canvas.winfo_width(), canvas.winfo_height())
            for button in replies:
                x = button.winfo_rootx() + button.winfo_width() // 2
                y = button.winfo_rooty() + button.winfo_height() // 2
                self.assertTrue(bounds[0] <= x < bounds[0] + bounds[2],
                                'reply x outside client: %r %r'
                                % (x, out['replies']))
                self.assertTrue(bounds[1] <= y < bounds[1] + bounds[3],
                                'reply y outside client: %r %r'
                                % (y, out['replies']))
                self.assertTrue(crect[0] <= x < crect[0] + crect[2],
                                'reply x outside canvas viewport: %r %r'
                                % (x, out['replies']))
                self.assertTrue(crect[1] <= y < crect[1] + crect[3],
                                'reply y outside canvas viewport: %r %r'
                                % (y, out['replies']))
                if os_hit_ok:
                    hit = panel.winfo_containing(x, y)
                    self.assertIs(hit, button)
            before = panel.test_hooks['session']
            import hashlib
            before_sha = hashlib.sha256(open(DOC, 'rb').read()).hexdigest()
            snap = {k: getattr(before, k) for k in
                    ('hero_owner', 'committed', 'quest_requests',
                     'script_owners', 'walker')}
            replies[0].invoke()
            panel.update()
            self.assertIsNone(panel.test_hooks['session'].view)
            self.assertEqual(
                [w for w in widgets(panel)
                 if w.winfo_class() == 'Button'
                 and w.cget('text').startswith(('1.', '2.'))], [])
            self.assertEqual(
                hashlib.sha256(open(DOC, 'rb').read()).hexdigest(),
                before_sha)
            after = panel.test_hooks['session']
            self.assertEqual(after.committed.get(
                'L12_Colonel_povtor'), 2)
            for key, value in snap.items():
                if key == 'committed':
                    changed = {k: (value.get(k), after.committed.get(k))
                               for k in set(value) | set(after.committed)
                               if value.get(k) != after.committed.get(k)}
                    self.assertEqual(changed,
                                     {'L12_Colonel_povtor': (1, 2)})
                else:
                    self.assertEqual(getattr(after, key), value, key)
            panel.geometry('1000x990')
            panel.update()
            go = find(panel, 'Button',
                      lambda w: 'Go to selected actor' in w.cget('text'))
            self.assertTrue(go.winfo_ismapped())
            self.assertGreater(go.winfo_width(), 1)

        run_viewer(self, ['--play', 'l1_3', '--resume-checkpoint', DOC],
                   actions)


if __name__ == '__main__':
    unittest.main()
