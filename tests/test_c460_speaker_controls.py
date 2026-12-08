import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

"""C460: the production Journey speaker row must be mapped and hittable."""
import os
import unittest

os.environ.setdefault('ZLATO2RE_TK_UI', '1')
os.environ.setdefault('ZLATO2RE_JOURNEY_AUDIO', '0')

from tests.test_c386_schema27_journey import run_viewer  # noqa: E402

DOC = 'runs/iteration2592-c458/branch7634/saved-as-terminal.journey'


def _all(widget):
    found = [widget]
    for child in widget.winfo_children():
        found.extend(_all(child))
    return found


def find_button(widget, text):
    for child in widget.winfo_children():
        try:
            if (child.winfo_class() == 'Button'
                    and text in child.cget('text')):
                return child
        except Exception:
            pass
        found = find_button(child, text)
        if found is not None:
            return found
    return None


def row_visible(widget):
    """The exact oracle the old unmatched frame failed."""
    return bool(widget.winfo_manager()) and bool(widget.winfo_ismapped()) \
        and widget.winfo_width() > 1 and widget.winfo_height() > 1


class C460SpeakerRowTest(unittest.TestCase):
    def test_speaker_controls_are_mapped_at_normal_and_constrained_sizes(self):
        seen = {}

        def actions(root, created):
            root.geometry('1000x990')
            root.update()
            panel = root
            launcher = find_button(panel, 'Open earned post-8390 reward journey')
            self.assertIsNotNone(launcher)
            launcher.invoke()
            root.update()
            go = find_button(panel, 'Go to selected actor')
            self.assertIsNotNone(go)
            controls = go.master
            self.assertIs(controls, go.master)
            self.assertTrue(row_visible(controls))
            self.assertGreater(controls.winfo_width(), 1)
            self.assertGreater(controls.winfo_height(), 1)
            self.assertTrue(go.winfo_ismapped())
            unmapped = controls.__class__(panel)
            self.assertFalse(row_visible(unmapped))
            root.geometry('640x480')
            root.update()
            self.assertTrue(row_visible(controls))
            seen['size'] = (controls.winfo_width(), controls.winfo_height())

        run_viewer(self, ['--play', 'l1_3', '--resume-checkpoint', DOC],
                   actions)
        self.assertIn('size', seen)


if __name__ == '__main__':
    unittest.main()
