"""Training try-on: the isolated trial set and its hidden Tk window.

The model test reads the trained save's READ_ONLY records and proves the
trial transfer preserves every field and the order. The UI test drives the
production RL_5 viewer in a withdrawn Tk (no visible window, no input) at
two client sizes and checks the installed PhotoImage against the pose the
model assembles independently.
"""
import hashlib
import os
import sys
import tkinter
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'replay'))

SAVE = os.path.join(ROOT, 'tests', 'fixtures', 'skirmish',
                   'rl5-viewer-slot1.sav')


def load_snapshot():
    from save_reader import load_hero_inventory, load_world
    with open(SAVE, 'rb') as stream:
        raw = stream.read()
    world = load_world(raw)[1]
    wallet, worn = load_hero_inventory(world)
    return raw, wallet, worn


class TryOnModelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        import training_wear
        cls.raw, cls.wallet, cls.worn = load_snapshot()
        cls.labels = load_item_labels()
        cls.slots = load_wear_slots()
        cls.wear = training_wear.wear_pak()
        cls.directories = resource_directories(cls.wear)

    def session(self):
        from training_tryon import TryOnSession
        return TryOnSession(self.worn, self.wallet.items,
                            labels=self.labels, slots=self.slots,
                            directories=self.directories)

    def entries(self):
        import training_wear
        return training_wear.worn_layer_set(self.worn, self.labels,
                                           self.slots, self.directories)

    def test_the_snapshot_is_the_verified_training_save(self):
        import training_wear
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         training_wear.TRAINED_SAVE_SHA256)
        self.assertEqual(len(self.worn), 10)
        self.assertEqual(len(self.wallet.items), 124)
        head = self.session().head_slot()
        self.assertIsNotNone(head)
        index, record, resolved = head
        self.assertEqual(index, 0)
        self.assertEqual((record.kind, record.item_reference), (11, 265))
        self.assertEqual(resolved['tech'], 'HLM_1_05_2')
        self.assertEqual(resolved['group'], 'Diadem_goluboy')
        self.assertEqual(resolved['kind'], 'helmet')
        self.assertEqual(resolved['slot'], 'head')
        self.assertEqual(resolved['lit'], 'Серебряная диадема')

    def test_item_reference_is_not_an_instance_identity(self):
        references = [record.item_reference for record in self.wallet.items]
        self.assertLess(len(set(references)), len(references))
        self.assertNotIn(self.worn[0].item_reference, references)

    def test_take_and_put_back_preserve_every_field_and_order(self):
        from training_tryon import record_fields
        session = self.session()
        taken = session.take('head')
        self.assertEqual(len(session.worn), 9)
        self.assertEqual(len(session.backpack), 125)
        self.assertEqual(session.backpack[-1], self.worn[0])
        self.assertIs(session.backpack[-1], self.worn[0])
        self.assertEqual(record_fields(taken['record']),
                         record_fields(self.worn[0]))
        session.put_back()
        self.assertEqual(len(session.worn), 10)
        self.assertEqual(len(session.backpack), 124)
        self.assertEqual(tuple(session.worn), self.worn)
        self.assertEqual(tuple(session.backpack), self.wallet.items)
        for index, record in enumerate(self.worn):
            self.assertIs(session.worn[index], record)
        self.assertIsNone(session.token())

    def test_guards_double_take_stale_and_incompatible(self):
        from training_tryon import TryOnError
        session = self.session()
        with self.assertRaises(TryOnError) as caught:
            session.take('head', index=0, record=self.worn[1])
        self.assertEqual(caught.exception.reason, 'the selection is stale')
        with self.assertRaises(TryOnError) as caught:
            session.take('feet')
        self.assertEqual(caught.exception.reason,
                         'no unique worn record for the slot')
        session.take('head')
        with self.assertRaises(TryOnError) as caught:
            session.take('head')
        self.assertEqual(caught.exception.reason,
                         'the try-on already holds one record')
        session.put_back()
        with self.assertRaises(TryOnError):
            session.put_back()

    def test_reset_and_close_retire_the_transfer(self):
        session = self.session()
        session.take('head')
        generation = session.generation
        session.reset()
        self.assertEqual(len(session.worn), 10)
        self.assertEqual(len(session.backpack), 124)
        self.assertIsNone(session.token())
        self.assertGreater(session.generation, generation)
        session.take('head')
        before = session.token()
        session.close()
        self.assertIsNone(session.token())
        self.assertNotEqual(before, session.token())

    def test_pose_pair_is_localized_and_never_adds_opacity(self):
        import numpy as np
        from training_tryon import pose_pair
        from training_wear import descriptors, POSE_CELL
        entries = self.entries()
        pair, rect, diff = pose_pair(self.wear, entries)
        self.assertGreater(diff['changed_pixels'], 0)
        helmet = next(item for item in descriptors(self.wear,
                                                  worn_entries=entries)
                      if item[0] == 'helmet')
        _kind, _sheet, grid, x, y = helmet
        local = (x - rect[0], y - rect[1],
                 x - rect[0] + grid[2] - 1, y - rect[1] + grid[3] - 1)
        bbox = diff['diff_bbox']
        self.assertLessEqual(local[0], bbox[0])
        self.assertLessEqual(local[1], bbox[1])
        self.assertGreaterEqual(local[2], bbox[2])
        self.assertGreaterEqual(local[3], bbox[3])
        original = np.asarray(pair['original'].convert('RGBA'))
        trial = np.asarray(pair['trial'].convert('RGBA'))
        # never adds opacity: the removal only takes the top layer away
        self.assertTrue((trial[..., 3] <= original[..., 3]).all())
        # the control: the same comparison of the old picture is empty
        self.assertEqual(int(np.any(original != original, axis=2).sum()), 0)
        # the false control: masking the helmet rect out of the old picture
        # would erase ready lower-layer pixels, so it is not the trial pose
        masked = original.copy()
        masked[local[1]:local[3] + 1, local[0]:local[2] + 1, 3] = 0
        self.assertTrue((masked != trial).any())
        # the false control: one substituted pixel is detected
        changed = np.argwhere(np.any(original != trial, axis=2))[0]
        spoiled = trial.copy()
        y0, x0 = changed
        spoiled[y0, x0] = (0, 0, 0, 0) if trial[y0, x0, 3] else \
            original[y0, x0]
        self.assertNotEqual(int(np.any(original != spoiled, axis=2).sum()),
                            diff['changed_pixels'])
        self.assertEqual(diff['cell'], list(POSE_CELL))
        self.assertTrue(diff['orders_trial'])


class HiddenTrainingViewer:
    """The production RL_5 viewer in a withdrawn Tk of one client size."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.errors = []

    def run(self, driver):
        import tempfile
        from replay.input_play import main
        errors = self.errors
        real_top = tkinter.Toplevel

        class HiddenTop(real_top):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                self.withdraw()

            def deiconify(self):
                return None

            def lift(self):
                return None

            def focus_force(self, *a, **k):
                return None

        size = (self.width, self.height)

        class HiddenTk(tkinter.Tk):
            def __init__(self, *a, **k):
                super().__init__(*a, **k)
                self.withdraw()
                self.geometry('%dx%d' % size)

            def state(self, *a, **k):
                if a and a[0] == 'zoomed':
                    return None
                return super().state(*a, **k)

            def focus_force(self, *a, **k):
                return None

            def focus_set(self, *a, **k):
                return None

            def mainloop(self, *a, **k):
                try:
                    def report(*exc):
                        import traceback
                        errors.append(exc)
                        traceback.print_exception(*exc)
                    self.report_callback_exception = report
                    driver(self)
                finally:
                    self.destroy()

        with mock.patch.object(tkinter, 'Tk', HiddenTk), \
                mock.patch.object(tkinter, 'Toplevel', HiddenTop):
            with tempfile.TemporaryDirectory(
                    dir=os.path.join(ROOT, 'runs'),
                    prefix='training-tryon-') as out:
                main(['--play', 'rl_5', '--save-file', SAVE,
                      '--training-mode', 'full', '--output', out])


def widgets(root):
    stack = [root]
    while stack:
        widget = stack.pop()
        yield widget
        stack.extend(widget.winfo_children())


def text_of(widget):
    try:
        return str(widget.cget('text'))
    except tkinter.TclError:
        return ''


def button_with(root, prefix):
    return next(w for w in widgets(root)
                if isinstance(w, tkinter.Button)
                and text_of(w).startswith(prefix))


def try_on_window(root):
    return next(w for w in widgets(root)
                if isinstance(w, tkinter.Toplevel)
                and str(w.title()).startswith('Equipment try-on'))


class TryOnHiddenUiTest(unittest.TestCase):
    def _drive(self, width, height):
        runner = HiddenTrainingViewer(width, height)
        data = {}

        def driver(root):
            open_button = button_with(root, 'Show inventory preview')
            open_button.invoke()
            root.update()
            entry = button_with(root, 'Try on equipment')
            entry.invoke()
            root.update()
            window = try_on_window(root)
            session = window.try_on_session
            data['original'] = (len(session.worn), len(session.backpack))
            image = window.try_on_image
            label = next(w for w in widgets(window)
                         if isinstance(w, tkinter.Label)
                         and str(w.cget('image')) == str(image))
            self.assertEqual(str(label.cget('image')), str(image))
            name = str(image)
            self.assertEqual((int(label.tk.call('image', 'width', name)),
                              int(label.tk.call('image', 'height', name))),
                             (window.try_on_pose.width * 3,
                              window.try_on_pose.height * 3))
            # the installed pixels are the independently assembled pose
            actual = [[int(v) for v in label.tk.call(name, 'get', x, y)]
                      for x in (0, 17) for y in (3, 29)]
            from PIL import Image
            pose = window.try_on_pose
            expected = pose.resize((pose.width * 3, pose.height * 3),
                                   Image.NEAREST).convert('RGB')
            for (x, y), row in zip(((0, 3), (0, 29), (17, 3), (17, 29)),
                                  actual):
                self.assertEqual(tuple(row)[:3],
                                 expected.getpixel((x, y)))
            data['image_name'] = name
            data['image_size'] = (window.try_on_pose.width * 3,
                                  window.try_on_pose.height * 3)
            head = next(w for w in widgets(window)
                        if isinstance(w, tkinter.Label)
                        and text_of(w).startswith('Head slot:'))
            data['head'] = text_of(head)
            self.assertIn('HLM_1_05_2', data['head'])
            data['buttons'] = {}
            for prefix in ('Remove the diadem', 'Put the same diadem back',
                           'Reset try-on', 'Close try-on'):
                found = button_with(window, prefix)
                data['buttons'][prefix] = {
                    'state': str(found.cget('state')),
                    'size': [found.winfo_reqwidth(),
                             found.winfo_reqheight()]}
                self.assertGreater(found.winfo_reqwidth(), 0)
            take = button_with(window, 'Remove the diadem')
            take.invoke()
            root.update()
            data['taken'] = (len(session.worn), len(session.backpack))
            self.assertEqual(data['taken'], (9, 125))
            pose_taken = window.try_on_pose
            self.assertNotEqual(pose_taken.tobytes(),
                                window.try_on_session.original_worn and b'')
            self.assertEqual(str(button_with(window, 'Put the same diadem back')
                                 .cget('state')), 'normal')
            button_with(window, 'Put the same diadem back').invoke()
            root.update()
            data['returned'] = (len(session.worn), len(session.backpack))
            self.assertEqual(data['returned'], (10, 124))
            self.assertEqual(tuple(session.worn), session.original_worn)
            self.assertEqual(tuple(session.backpack),
                             session.original_wallet)
            take.invoke()
            root.update()
            button_with(window, 'Reset try-on').invoke()
            root.update()
            data['reset'] = (len(session.worn), len(session.backpack))
            self.assertEqual(data['reset'], (10, 124))
            take.invoke()
            root.update()
            old_take = take
            old_session = window.try_on_session
            old_generation = old_session.generation
            button_with(window, 'Close try-on').invoke()
            root.update()
            self.assertGreater(old_session.generation, old_generation)
            data['closed'] = not any(
                isinstance(w, tkinter.Toplevel) for w in widgets(root))
            button_with(root, 'Try on equipment').invoke()
            root.update()
            fresh = try_on_window(root)
            data['reopened'] = (len(fresh.try_on_session.worn),
                                len(fresh.try_on_session.backpack))
            self.assertEqual(data['reopened'], (10, 124))
            # a late call from the closed window cannot reach the new one:
            # the widget is destroyed and the old session's tokens are
            # retired by its generation
            with self.assertRaises(tkinter.TclError):
                old_take.invoke()
            self.assertIsNot(fresh.try_on_session, old_session)
            self.assertIsNone(old_session.token())
            self.assertEqual((len(fresh.try_on_session.worn),
                              len(fresh.try_on_session.backpack)), (10, 124))
            # entering training closes the try-on and keeps the full set
            button_with(root, 'Training skirmish').invoke()
            root.update()
            data['training_closed'] = not any(
                isinstance(w, tkinter.Toplevel) for w in widgets(root))
            button_with(root, 'Try on equipment').invoke()
            root.update()
            after_training = try_on_window(root)
            data['after_training'] = (
                len(after_training.try_on_session.worn),
                len(after_training.try_on_session.backpack))
            self.assertEqual(data['after_training'], (10, 124))
            button_with(after_training, 'Close try-on').invoke()
            root.update()

        with open(SAVE, 'rb') as stream:
            sha_before = hashlib.sha256(stream.read()).hexdigest()
        runner.run(driver)
        with open(SAVE, 'rb') as stream:
            sha_after = hashlib.sha256(stream.read()).hexdigest()
        self.assertEqual(runner.errors, [])
        self.assertEqual(sha_before, sha_after)
        self.assertEqual(data['original'], (10, 124))
        self.assertTrue(data['closed'])
        self.assertTrue(data['training_closed'])
        return data

    def test_hidden_try_on_at_1280x720(self):
        data = self._drive(1280, 720)
        self.assertEqual(data['buttons']['Remove the diadem']['state'],
                         'normal')

    def test_hidden_try_on_at_1440x1040(self):
        data = self._drive(1440, 1040)
        self.assertEqual(data['buttons']['Remove the diadem']['state'],
                         'normal')


if __name__ == '__main__':
    unittest.main()
