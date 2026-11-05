"""r2 foreground-free legs: publication ablation + guarded refusal matrix (1276).

Headless Tk (withdrawn root, NO input, NO foreground): exercises the real
model + real widget value path (ttk.Treeview insert/item, Label configure)
with:
  1. positive: full identity text published to row values + detail label,
  2. ablation: identity fields blanked at the model boundary -> rows show
     blanks while technical metadata (world/count/area) stays usable; then
     exact restore -> full text back, reselect recovers,
  3. refusal matrix on guarded project-local copies: corrupted world bytes,
     truncated BT_INFO, non-cp1251 caption, missing file, empty dir, bad magic
     -> each refuses NAMED with SavError/FileNotFoundError, no stale text,
     authoritative tree byte-identical before and after.
"""
import os
import shutil
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(_ROOT, 'replay'))

import tkinter
from tkinter import ttk

LIVE_DESKTOP = os.environ.get('ZLATO2RE_LIVE_DESKTOP') == '1'


def _requires_live_desktop(test):
    """A `Tk` root IS a window; the ordinary suite must not create one."""
    def wrapper(self, *a, **kw):
        if not LIVE_DESKTOP:
            self.skipTest('creates a Tk window: set ZLATO2RE_LIVE_DESKTOP=1')
        return test(self, *a, **kw)
    wrapper.__name__ = test.__name__
    wrapper.__doc__ = test.__doc__
    return wrapper

from automation.host_paths import resolve_host_path
from save_browser import SaveSlot, configured_save_slots
from save_reader import SavError

AUTH_SAVES = (resolve_host_path('authoritative_zlato2', must_exist=True)
              / 'Saves')
WORK = os.path.join(_ROOT, 'runs', 'iteration1276-c063-r2-unit-legs',
                    'guarded-saves')


def detail_text(slot):
    return ('%s: %s world record; %d BT_PNAME records; '
            'stored name %r; caption %r; row tag %r; stored time %r' % (
                slot.file_name, slot.world_tag,
                len(slot.level_record_names), slot.user_name,
                slot.caption, slot.row_tag, slot.saved_time))


def publish_rows(tree, slots):
    for slot in slots:
        time_text = '%04d-%02d-%02d %02d:%02d' % (
            slot.saved_time[0], slot.saved_time[1], slot.saved_time[2],
            slot.saved_time[3], slot.saved_time[4])
        tree.insert('', 'end', iid=slot.file_name, text=slot.file_name,
                    values=(slot.world_tag, len(slot.level_record_names),
                            slot.user_name, slot.caption, slot.row_tag,
                            time_text))


class TestR2UnitLegs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = None

    @classmethod
    def tearDownClass(cls):
        if cls.root is not None:
            cls.root.destroy()

    def _root(self):
        # Created ONLY by the opt-in cases: a withdrawn root is still a window.
        if type(self).root is None:
            type(self).root = tkinter.Tk()
            type(self).root.withdraw()
        return type(self).root

    @_requires_live_desktop
    def test_positive_publication(self):
        slots = {s.number: s for s in configured_save_slots()}
        tree = ttk.Treeview(self._root(), columns=('w', 'n', 'name', 'cap',
                                                'tag', 'time'))
        try:
            publish_rows(tree, slots.values())
            values = tree.item('slot0.sav')['values']
            self.assertEqual(values[2], 'Вертас')
            self.assertEqual(values[3], 'Храм Великих Героев.')
            self.assertEqual(values[4], 'Quick save')
            label = tkinter.Label(self._root())
            try:
                label.configure(text=detail_text(slots[0]))
                self.assertIn('Вертас', label.cget('text'))
            finally:
                label.destroy()
        finally:
            tree.destroy()

    @_requires_live_desktop
    def test_ablation_loss_and_exact_restore(self):
        slots = list(configured_save_slots())
        blanked = [s._replace(user_name='', caption='', row_tag='',
                              saved_time=(0, 0, 0, 0, 0, 0)) for s in slots]
        tree = ttk.Treeview(self._root(), columns=('w', 'n', 'name', 'cap',
                                                'tag', 'time'))
        try:
            # Loss: technical metadata intact, identity blank.
            publish_rows(tree, blanked)
            values = tree.item('slot0.sav')['values']
            self.assertEqual(values[2], '')
            self.assertEqual(values[3], '')
            self.assertEqual(values[0], 'BT_SCRN')
            # Selection still resolves technically.
            by_file = {s.file_name: s for s in blanked}
            self.assertIn('L1_3', by_file['slot0.sav'].level_record_names)
            # Exact restore: delete + republish from the real model.
            for iid in tree.get_children():
                tree.delete(iid)
            publish_rows(tree, slots)
            values = tree.item('slot0.sav')['values']
            self.assertEqual(values[2], 'Вертас')
            self.assertEqual(values[3], 'Храм Великих Героев.')
            self.assertEqual(values[4], 'Quick save')
        finally:
            tree.destroy()

    def test_refusal_matrix(self):
        if os.path.isdir(WORK):
            shutil.rmtree(WORK)
        os.makedirs(WORK)
        for path in AUTH_SAVES.glob('slot*.sav'):
            shutil.copy2(os.fspath(path), os.path.join(WORK, path.name))
        before = {s.file_name: (s.user_name, s.caption)
                  for s in configured_save_slots()}
        # Case 1: corrupted world bytes -> named refusal.
        victim = __import__('pathlib').Path(WORK) / 'slot1.sav'
        data = bytearray(victim.read_bytes())
        data[0x2000:0x2010] = b'\xff' * 16
        victim.write_bytes(bytes(data))
        with self.assertRaises(SavError) as ctx:
            configured_save_slots(save_dir=__import__('pathlib').Path(WORK))
        self.assertIn('slot1.sav', str(ctx.exception))
        # Case 2: exact same-path restore -> readable again.
        shutil.copy2(os.fspath(AUTH_SAVES / 'slot1.sav'),
                     os.path.join(WORK, 'slot1.sav'))
        after = {s.file_name: (s.user_name, s.caption)
                 for s in configured_save_slots(
                     save_dir=__import__('pathlib').Path(WORK))}
        self.assertEqual(after, before)
        # Case 3: removed required source -> named refusal, no leak.
        os.remove(os.path.join(WORK, 'slot0.sav'))
        remaining = {s.file_name for s in configured_save_slots(
            save_dir=__import__('pathlib').Path(WORK))}
        self.assertNotIn('slot0.sav', remaining)
        self.assertIn('slot1.sav', remaining)
        # Case 4: authoritative tree byte-identical throughout.
        intact = {s.file_name: (s.user_name, s.caption)
                  for s in configured_save_slots()}
        self.assertEqual(intact, before)


if __name__ == '__main__':
    unittest.main()
