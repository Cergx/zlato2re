"""Training try-on: three independent slots and the hidden Tk window.

The model test reads the trained save's READ_ONLY records and proves the
trial transfers preserve every field, the instance identity, the order and
the eight-subset control table. The UI test drives the production RL_5
viewer in a withdrawn Tk (no visible window, no input) at two client sizes
through all eight subsets and checks the installed PhotoImage against the
pose assembled independently from the raw cells and the admissible orders.
The save-change test uses a temporary Saves directory of copies of the two
local fixtures and the real Preview wallet.
"""
import hashlib
import itertools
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
OTHER_SAVE = os.path.join(ROOT, 'tests', 'fixtures', 'skirmish',
                         'ilon-turn-slot1.sav')

# The worn slots this goal supports: index and uid in the trained save.
SUPPORT = {
    'head': (0, 265, 'HLM_1_05_2', 'Diadem_goluboy', 'helmet'),
    'body': (6, 297, 'ARM_1_05_2', 'Dospeh_serebro', 'armor'),
    'legs': (7, 381, 'ELB_1_06_1', 'Ponogi_platina', 'elbarms'),
}

# The eight-subset control table, obtained separately through descriptors ->
# cut_layer -> wear_static.assemble for r1c1: admissible orders, opaque
# pixels of the trial pose, changed pixels against the full set.
CONTROLS = {
    (): (8, 1454, 0),
    ('head',): (2, 1449, 22),
    ('body',): (6, 1398, 508),
    ('head', 'body'): (2, 1393, 530),
    ('legs',): (3, 1394, 534),
    ('head', 'legs'): (1, 1389, 556),
    ('body', 'legs'): (2, 1336, 1042),
    ('head', 'body', 'legs'): (1, 1331, 1064),
}


def load_snapshot(path=SAVE):
    from save_reader import load_hero_inventory, load_world
    with open(path, 'rb') as stream:
        raw = stream.read()
    world = load_world(raw)[1]
    wallet, worn = load_hero_inventory(world)
    return raw, wallet, worn


def spec_orders(kinds):
    """base below all; armor below elbarms; armor below weapon only when
    both ends of that relation are present - the documented constraints."""
    out = []
    for order in itertools.permutations(sorted(kinds)):
        rank = {kind: index for index, kind in enumerate(order)}
        if 'base' in rank and rank['base'] != 0:
            continue
        if 'armor' in rank and 'elbarms' in rank \
                and rank['armor'] > rank['elbarms']:
            continue
        if 'armor' in rank and 'weapon' in rank \
                and rank['armor'] > rank['weapon']:
            continue
        out.append(order)
    return out


class WearFixture:
    """The trained save's layer set, decoded once for the test classes."""

    wear = None

    @classmethod
    def setup(cls):
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        import training_wear
        cls.raw, cls.wallet, cls.worn = load_snapshot()
        cls.labels = load_item_labels()
        cls.slots = load_wear_slots()
        cls.wear = training_wear.wear_pak()
        cls.directories = resource_directories(cls.wear)
        cls.entries = training_wear.worn_layer_set(
            cls.worn, cls.labels, cls.slots, cls.directories)

    @classmethod
    def expected_pose(cls, removed=()):
        """Independent r1c1 pose: raw cells, every admissible order, EXACT.

        It repeats the publication rule of the model (base-rect crop,
        binary alpha) without importing the model's pose helpers.
        """
        import numpy as np
        from PIL import Image
        import training_wear
        from wear_static import assemble, cut_layer
        kinds = {kind for kind, slot in
                 (('helmet', 'head'), ('armor', 'body'), ('elbarms', 'legs'))
                 if slot in removed}
        kept = [entry for entry in cls.entries if entry[0] not in kinds]
        placed = training_wear.descriptors(cls.wear, worn_entries=tuple(kept))
        layers = [cut_layer(sheet, grid, kind, 1, 1, x, y)
                  for kind, sheet, grid, x, y in placed]
        orders = spec_orders([layer.kind for layer in layers])
        assembly = assemble(layers, orders, diagnose=True)
        assert assembly.status == 'EXACT', assembly.status
        base = [layer for layer in layers if layer.kind == 'base'][0]
        rect = (base.x, base.y, int(base.pixels.shape[1]),
                int(base.pixels.shape[0]))
        frame = assembly.frame()
        bx, by, bw, bh = rect
        crop = frame[by:by + bh, bx:bx + bw]
        alpha = crop[..., 3]
        assert ((alpha == 0) | (alpha == 255)).all()
        return Image.fromarray(crop, 'RGBA'), rect, orders


class TryOnModelTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        WearFixture.setup()

    def session(self):
        from training_tryon import TryOnSession
        return TryOnSession(WearFixture.worn, WearFixture.wallet.items,
                            labels=WearFixture.labels,
                            slots=WearFixture.slots,
                            directories=WearFixture.directories)

    def test_the_snapshot_is_the_verified_training_save(self):
        import training_wear
        self.assertEqual(hashlib.sha256(WearFixture.raw).hexdigest(),
                         training_wear.TRAINED_SAVE_SHA256)
        self.assertEqual(len(WearFixture.worn), 10)
        self.assertEqual(len(WearFixture.wallet.items), 124)
        self.assertEqual(WearFixture.wallet.money, 64846)
        session = self.session()
        for slot, (index, uid, tech, group, kind) in SUPPORT.items():
            row = session.slot_row(slot)
            self.assertIsNotNone(row, slot)
            got_index, record, resolved = row
            self.assertEqual(got_index, index, slot)
            self.assertEqual(record.item_reference, uid, slot)
            self.assertEqual((resolved['tech'], resolved['group'],
                              resolved['kind'], resolved['slot']),
                             (tech, group, kind, slot))
            # the label is the save record's own lit name, never a guess
            self.assertTrue(resolved['lit'], slot)
        self.assertEqual(session.slot_row('head')[2]['lit'],
                         'Серебряная диадема')
        self.assertEqual(session.slot_row('body')[2]['lit'],
                         'Серебряная кольчуга')
        # the elbarms label is the one lit_names gives for this record: the
        # group name Ponogi_platina is not "corrected" by a guess
        self.assertEqual(session.slot_row('legs')[2]['lit'],
                         'Облегченные золотые поножи')
        crossbow = WearFixture.worn[4]
        self.assertEqual((crossbow.item_reference, crossbow.kind),
                         (702, 4))
        self.assertEqual(session.describe(crossbow)['kind'], 'weapon')
        self.assertIsNone(session.describe(crossbow)['slot'])
        self.assertEqual(session.slots(), ('head', 'body', 'legs'))

    def test_item_reference_is_not_an_instance_identity(self):
        references = [record.item_reference
                      for record in WearFixture.wallet.items]
        self.assertLess(len(set(references)), len(references))
        for slot in SUPPORT:
            self.assertNotIn(
                self.session().slot_row(slot)[1].item_reference, references)

    def test_the_eight_subset_control_table(self):
        import numpy as np
        from training_tryon import pose_pair
        original_bytes = None
        for removed, (orders, opaque, changed) in CONTROLS.items():
            pair, rect, diff = pose_pair(WearFixture.wear,
                                         WearFixture.entries, removed)
            self.assertEqual((len(diff['orders_trial']),
                              diff['opaque_trial'],
                              diff['changed_pixels']),
                             (orders, opaque, changed), removed)
            self.assertEqual(diff['orders_trial'],
                             [list(order) for order in
                              spec_orders(['base'] + [
                                  entry[0] for entry in WearFixture.entries
                                  if entry[0] not in {
                                      {'head': 'helmet', 'body': 'armor',
                                       'legs': 'elbarms'}[slot]
                                      for slot in removed}])], removed)
            expected, expected_rect, _orders = WearFixture.expected_pose(
                removed)
            self.assertEqual(rect, expected_rect)
            self.assertEqual(pair['trial'].tobytes(),
                             expected.tobytes(), removed)
            if original_bytes is None:
                original_bytes = pair['original'].tobytes()
            # the support and the full-set pose never move between states
            self.assertEqual(pair['original'].tobytes(), original_bytes)
            a = np.asarray(pair['original'].convert('RGBA'))
            b = np.asarray(pair['trial'].convert('RGBA'))
            self.assertTrue((b[..., 3] <= a[..., 3]).all(), removed)
            # the difference stays inside the projection of the removed
            # layers - never a pixel outside their own footprints
            from training_wear import descriptors
            union = None
            for kind, _sheet, grid, x, y in descriptors(
                    WearFixture.wear, worn_entries=WearFixture.entries):
                if kind not in {'helmet', 'armor', 'elbarms'} or kind not in {
                        {'head': 'helmet', 'body': 'armor',
                         'legs': 'elbarms'}[slot] for slot in removed}:
                    continue
                box = (x - rect[0], y - rect[1],
                       x - rect[0] + grid[2] - 1, y - rect[1] + grid[3] - 1)
                union = box if union is None else (
                    min(union[0], box[0]), min(union[1], box[1]),
                    max(union[2], box[2]), max(union[3], box[3]))
            bbox = diff['diff_bbox']
            if bbox is not None:
                self.assertLessEqual(union[0], bbox[0])
                self.assertLessEqual(union[1], bbox[1])
                self.assertGreaterEqual(union[2], bbox[2])
                self.assertGreaterEqual(union[3], bbox[3])

    def test_every_admissible_order_is_pixel_equivalent(self):
        """The counted orders are diagnostic: all give the same image."""
        import numpy as np
        import training_wear
        from wear_static import assemble, cut_layer
        for removed in CONTROLS:
            kinds = {kind for kind, slot in
                     (('helmet', 'head'), ('armor', 'body'),
                      ('elbarms', 'legs')) if slot in removed}
            kept = [entry for entry in WearFixture.entries
                    if entry[0] not in kinds]
            placed = training_wear.descriptors(WearFixture.wear,
                                               worn_entries=tuple(kept))
            layers = [cut_layer(sheet, grid, kind, 1, 1, x, y)
                      for kind, sheet, grid, x, y in placed]
            orders = spec_orders([layer.kind for layer in layers])
            arrays = {assemble(layers, [order],
                               diagnose=True).frame().tobytes()
                      for order in orders}
            self.assertEqual(len(arrays), 1, removed)

    def test_all_six_removal_and_return_orders(self):
        from training_tryon import record_fields
        slots = ('head', 'body', 'legs')
        originals = {slot: self.session().slot_row(slot)[1]
                     for slot in slots}
        for removal in itertools.permutations(slots):
            for returning in itertools.permutations(slots):
                session = self.session()
                for slot in removal:
                    move = session.take(slot)
                    self.assertIs(move['record'], originals[slot])
                    self.assertEqual(
                        record_fields(move['record']),
                        record_fields(WearFixture.worn[move['origin']]))
                self.assertEqual(len(session.worn), 7)
                self.assertEqual(len(session.backpack), 127)
                for slot in returning:
                    session.put_back(slot)
                self.assertEqual(len(session.worn), 10)
                self.assertEqual(len(session.backpack), 124)
                for index, record in enumerate(WearFixture.worn):
                    self.assertIs(session.worn[index], record)
                for index, record in enumerate(WearFixture.wallet.items):
                    self.assertIs(session.backpack[index], record)
                self.assertEqual(session.active(), ())

    def test_alternating_operations_rebuild_by_origin(self):
        session = self.session()
        head = session.slot_row('head')[1]
        body = session.slot_row('body')[1]
        legs = session.slot_row('legs')[1]
        steps = [('take', 'head'), ('take', 'body'), ('put', 'head'),
                 ('take', 'legs'), ('take', 'head'), ('put', 'body'),
                 ('put', 'head'), ('put', 'legs'), ('take', 'body'),
                 ('take', 'head'), ('take', 'legs'), ('put', 'body'),
                 ('put', 'legs'), ('put', 'head')]
        for action, slot in steps:
            if action == 'take':
                session.take(slot)
            else:
                session.put_back(slot)
            taken = session.active()
            self.assertEqual(len(session.worn), 10 - len(taken))
            self.assertEqual(len(session.backpack), 124 + len(taken))
            kept = [record for record in WearFixture.worn
                    if all(record is not move['record']
                           for move in session.moves.values())]
            for index, record in enumerate(kept):
                self.assertIs(session.worn[index], record)
            for slot_taken in taken:
                self.assertIn(session.moves[slot_taken]['record'],
                              (head, body, legs))
        self.assertEqual(session.active(), ())

    def test_guards_refuse_repeat_foreign_stale_and_incompatible(self):
        from training_tryon import TryOnError
        session = self.session()
        worn = WearFixture.worn
        with self.assertRaises(TryOnError) as caught:
            session.take('head', index=0, record=worn[1])
        self.assertEqual(caught.exception.reason, 'the selection is stale')
        copy = type(worn[0])(*worn[0])
        self.assertEqual(copy, worn[0])
        self.assertIsNot(copy, worn[0])
        with self.assertRaises(TryOnError) as caught:
            session.take('head', record=copy)
        self.assertEqual(caught.exception.reason, 'the selection is stale')
        with self.assertRaises(TryOnError) as caught:
            session.take('feet')
        self.assertEqual(caught.exception.reason, 'the slot is not supported')
        with self.assertRaises(TryOnError) as caught:
            session.put_back('body')
        self.assertEqual(caught.exception.reason,
                         'the slot is not in the trial backpack')
        session.take('head')
        with self.assertRaises(TryOnError) as caught:
            session.take('head')
        self.assertEqual(caught.exception.reason,
                         'the slot is already in the trial backpack')
        # the body index moved after the head was removed: a stale index
        with self.assertRaises(TryOnError) as caught:
            session.take('body', index=6)
        self.assertEqual(caught.exception.reason, 'the selection is stale')
        # a record of another slot is not accepted as the head item
        with self.assertRaises(TryOnError):
            session.take('head', record=worn[6])
        # a replaced backpack entry breaks the transfer, nothing leaks
        session.backpack[-1] = copy
        with self.assertRaises(TryOnError) as caught:
            session.put_back('head')
        self.assertEqual(caught.exception.reason,
                         'the trial backpack changed')
        session.backpack[-1] = worn[0]
        session.put_back('head')
        session.close()
        with self.assertRaises(TryOnError) as caught:
            session.take('head')
        self.assertEqual(caught.exception.reason,
                         'the try-on session is closed')
        with self.assertRaises(TryOnError):
            session.put_back('head')

    def test_reset_and_close_retire_the_transfers(self):
        session = self.session()
        session.take('head')
        session.take('body')
        generation = session.generation
        tokens = [session.token('head'), session.token('body')]
        session.reset()
        self.assertEqual((len(session.worn), len(session.backpack)),
                         (10, 124))
        self.assertEqual(session.active(), ())
        self.assertIsNone(session.token('head'))
        self.assertGreater(session.generation, generation)
        session.take('head')
        before = session.token('head')
        session.close()
        self.assertIsNone(session.token('head'))
        self.assertNotEqual(before, tokens[0])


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
    @classmethod
    def setUpClass(cls):
        WearFixture.setup()

    def _check_state(self, root, window, data, removed, tag):
        """One published state: image, pixels, localization, buttons."""
        import numpy as np
        from PIL import Image
        from training_tryon import trial_entries
        session = window.try_on_session
        self.assertEqual(tuple(session.active()), tuple(
            slot for slot in ('head', 'body', 'legs') if slot in removed))
        self.assertEqual((len(session.worn), len(session.backpack)),
                         (10 - len(removed), 124 + len(removed)))
        expected, rect, orders = WearFixture.expected_pose(removed)
        self.assertEqual(window.try_on_pose.tobytes(), expected.tobytes(),
                         tag)
        self.assertEqual(window.try_on_diff['changed_pixels'],
                         int(np.any(
                             np.asarray(expected) != np.asarray(
                                 window.try_on_original), axis=2).sum()))
        self.assertEqual(window.try_on_diff['orders_trial'],
                         [list(order) for order in orders], tag)
        # the strict installed image name and the displayed pixels
        image = window.try_on_image
        label = next(w for w in widgets(window)
                     if isinstance(w, tkinter.Label)
                     and str(w.cget('image')) == str(image))
        name = str(image)
        zoom = expected.resize((expected.width * 3, expected.height * 3),
                               Image.NEAREST)
        self.assertEqual((int(label.tk.call('image', 'width', name)),
                          int(label.tk.call('image', 'height', name))),
                         (zoom.width, zoom.height))
        bbox = window.try_on_diff['diff_bbox']
        points = {(0, 0), (zoom.width - 1, zoom.height - 1),
                  (zoom.width // 2, zoom.height // 2)}
        if bbox is not None:
            for x in (bbox[0], bbox[2]):
                for y in (bbox[1], bbox[3]):
                    points.add((min(x * 3, zoom.width - 1),
                                min(y * 3, zoom.height - 1)))
        for x, y in sorted(points):
            row = tuple(int(v) for v in label.tk.call(name, 'get', x, y))
            self.assertEqual(row[:3], zoom.convert('RGB').getpixel((x, y)),
                             (tag, x, y))
            if len(row) == 4:
                self.assertEqual(row[3], zoom.getpixel((x, y))[3])
        data[tag] = {'removed': sorted(removed),
                     'changed': window.try_on_diff['changed_pixels'],
                     'opaque': window.try_on_diff['opaque_trial'],
                     'orders': len(orders),
                     'backpack': len(session.backpack),
                     'status': text_of(window.try_on_status)}

    def _drive(self, width, height):
        runner = HiddenTrainingViewer(width, height)
        data = {}
        sequence = [('head', {'head'}), ('body', {'head', 'body'}),
                    ('head', set(('body',))), ('legs', {'body', 'legs'}),
                    ('head', {'body', 'legs', 'head'}),
                    ('body', {'legs', 'head'}),
                    ('head', {'legs'}), ('legs', set())]
        visited = []

        def driver(root):
            open_button = button_with(root, 'Show inventory preview')
            open_button.invoke()
            root.update()
            button_with(root, 'Try on equipment').invoke()
            root.update()
            window = try_on_window(root)
            session = window.try_on_session
            buttons = window.try_on_buttons
            pre_battle_worn = session.original_worn
            pre_battle_wallet = session.original_wallet
            self.assertEqual((len(session.worn), len(session.backpack)),
                             (10, 124))
            visited.append(())
            self._check_state(root, window, data, (), 'state-0')
            cold = list(window.try_on_timings)
            self.assertEqual([entry['cached'] for entry in cold], [False])
            for step, (slot, removed) in enumerate(sequence, 1):
                buttons[slot].invoke()
                root.update()
                visited.append(tuple(sorted(removed)))
                self._check_state(root, window, data, removed,
                                  'state-%d' % step)
                # every slot button carries the action of its own state
                for other in ('head', 'body', 'legs'):
                    state = str(buttons[other].cget('state'))
                    self.assertEqual(state, 'normal', (step, other))
                    text = text_of(buttons[other])
                    if other in removed:
                        self.assertTrue(
                            text.startswith('Put the same %s item back'
                                            % other), (step, other, text))
                    elif session.slot_row(other) is not None:
                        self.assertTrue(text.startswith('Remove %s item'
                                                        % other),
                                        (step, other, text))
                    self.assertGreater(buttons[other].winfo_reqwidth(), 0)
                self.assertEqual(
                    str(buttons['reset'].cget('state')),
                    'normal' if removed else 'disabled')
            self.assertEqual(len(set(visited)), 8)
            timings = list(window.try_on_timings)
            data['timings'] = timings
            data['cold_seconds'] = cold[0]['seconds']
            repeats = [entry for entry in timings if entry['cached']]
            data['repeat_seconds'] = (min(entry['seconds']
                                          for entry in repeats)
                                      if repeats else None)
            fresh = [entry for entry in timings if not entry['cached']]
            data['fresh_seconds'] = (sum(entry['seconds']
                                         for entry in fresh) / len(fresh))
            # Reset from the empty set is a refusalless no-op refresh
            buttons['reset'].invoke()
            root.update()
            self.assertEqual((len(session.worn), len(session.backpack)),
                             (10, 124))
            # Reset from a partial set
            buttons['body'].invoke()
            buttons['legs'].invoke()
            root.update()
            self.assertEqual((len(session.worn), len(session.backpack)),
                             (8, 126))
            buttons['reset'].invoke()
            root.update()
            self.assertEqual((len(session.worn), len(session.backpack)),
                             (10, 124))
            self.assertEqual(tuple(session.worn), session.original_worn)
            self.assertEqual(tuple(session.backpack),
                             session.original_wallet)
            # a late callback of the closed window is refused by generation
            old_callback = window.try_on_callbacks['head']
            old_session = window.try_on_session
            button_with(window, 'Close try-on').invoke()
            root.update()
            self.assertTrue(old_session.closed)
            self.assertFalse(any(isinstance(w, tkinter.Toplevel)
                                 for w in widgets(root)))
            old_callback()
            root.update()
            data['late_status'] = text_of(
                next(w for w in widgets(root)
                     if isinstance(w, tkinter.Label)
                     and 'closed try-on session' in text_of(w)))
            # reopened: a fresh full set
            button_with(root, 'Try on equipment').invoke()
            root.update()
            fresh_window = try_on_window(root)
            self.assertIsNot(fresh_window.try_on_session, old_session)
            self.assertEqual((len(fresh_window.try_on_session.worn),
                              len(fresh_window.try_on_session.backpack)),
                             (10, 124))
            fresh_window.try_on_buttons['head'].invoke()
            root.update()
            data['reopened'] = (len(fresh_window.try_on_session.worn),
                                len(fresh_window.try_on_session.backpack))
            # Training start closes the try-on and keeps the full set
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
            # combat continuity (queue C6): the battle was entered and left;
            # the worn set and the try-on are the same afterwards
            training_button = button_with(root, 'Training skirmish')
            training_button.invoke()
            root.update()
            data['training_off'] = text_of(training_button).endswith('off')
            button_with(root, 'Try on equipment').invoke()
            root.update()
            post_battle = try_on_window(root)
            data['post_battle'] = (len(post_battle.try_on_session.worn),
                                   len(post_battle.try_on_session.backpack))
            self.assertEqual(data['post_battle'], (10, 124))
            # the whole trial state, not just counts: both owner lists of
            # the reopened session equal the pre-battle ones, element by
            # element, and keep their identity where the state was not
            # rebuilt by the battle
            self.assertEqual(
                tuple(post_battle.try_on_session.original_worn),
                tuple(pre_battle_worn))
            self.assertEqual(
                tuple(post_battle.try_on_session.original_wallet),
                tuple(pre_battle_wallet))
            data['post_battle_identity'] = (
                sum(a is b for a, b in zip(
                    post_battle.try_on_session.original_worn,
                    pre_battle_worn)),
                sum(a is b for a, b in zip(
                    post_battle.try_on_session.original_wallet,
                    pre_battle_wallet)))
            post_battle.try_on_buttons['head'].invoke()
            root.update()
            data['post_battle_taken'] = (
                len(post_battle.try_on_session.worn),
                len(post_battle.try_on_session.backpack))
            self.assertEqual(data['post_battle_taken'], (9, 125))
            button_with(post_battle, 'Close try-on').invoke()
            root.update()

        with open(SAVE, 'rb') as stream:
            sha_before = hashlib.sha256(stream.read()).hexdigest()
        runner.run(driver)
        with open(SAVE, 'rb') as stream:
            sha_after = hashlib.sha256(stream.read()).hexdigest()
        self.assertEqual(runner.errors, [])
        self.assertEqual(sha_before, sha_after)
        self.assertEqual(data['reopened'], (9, 125))
        self.assertTrue(data['training_closed'])
        self.assertTrue(data['training_off'])
        self.assertEqual(data['post_battle_taken'], (9, 125))
        # the battle neither rebuilt nor replaced one worn/backpack record
        self.assertEqual(data['post_battle_identity'], (10, 124))
        self.assertIn('closed try-on session', data['late_status'])
        return data

    def test_hidden_try_on_at_1280x720(self):
        self._drive(1280, 720)

    def test_hidden_try_on_at_1440x1040(self):
        self._drive(1440, 1040)


class TryOnSaveChangeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        WearFixture.setup()

    def _drive(self, width, height):
        import shutil
        import tempfile
        from pathlib import Path
        slots_root = Path(tempfile.mkdtemp(dir=os.path.join(ROOT, 'runs')))
        self.addCleanup(shutil.rmtree, slots_root, True)
        slots_dir = slots_root / 'Saves'
        slots_dir.mkdir()
        shas = {}
        for name, source in (('slot10.sav', SAVE),
                             ('slot11.sav', OTHER_SAVE)):
            shutil.copyfile(source, slots_dir / name)
            shas[name] = hashlib.sha256(
                (slots_dir / name).read_bytes()).hexdigest()
        self.assertNotEqual(shas['slot10.sav'], shas['slot11.sav'])
        other_raw = (slots_dir / 'slot11.sav').read_bytes()
        _raw, other_wallet, other_worn = load_snapshot(
            str(slots_dir / 'slot11.sav'))
        runner = HiddenTrainingViewer(width, height)
        data = {}

        def driver(root):
            import save_browser
            from automation import host_paths
            import replay.input_play as ip
            real_slots = save_browser.configured_save_slots
            real_resolve = host_paths.resolve_host_path
            real_read = ip.read_save_state
            seen = []

            def local_slots(*a, **k):
                return real_slots(slots_dir)

            def spy_read(path):
                parsed = real_read(path)
                seen.append(parsed)
                return parsed

            def browse():
                button_with(root, 'Browse save slots').invoke()
                root.update()
                return next(w for w in root.winfo_children()
                            if isinstance(w, tkinter.Toplevel)
                            and not str(w.title()).startswith(
                                'Equipment try-on'))

            def preview(top, name, read=spy_read):
                table = next(w for w in widgets(top)
                             if w.winfo_class() == 'Treeview')
                self.assertIn(name, table.get_children())
                table.selection_set(name)
                table.event_generate('<<TreeviewSelect>>')
                root.update()
                wallet = next(
                    w for w in widgets(top)
                    if isinstance(w, tkinter.Button)
                    and text_of(w).startswith('Preview wallet'))
                self.assertEqual(str(wallet.cget('state')), 'normal')
                redirect = [True]

                def once(name, *a, **k):
                    if name == 'authoritative_zlato2' and redirect[0]:
                        redirect[0] = False
                        return slots_root
                    return real_resolve(name, *a, **k)
                with mock.patch.object(host_paths, 'resolve_host_path', once), \
                        mock.patch.object(ip, 'read_save_state', read):
                    wallet.invoke()
                root.update()

            with mock.patch.object(save_browser, 'configured_save_slots',
                                   local_slots):
                button_with(root, 'Show inventory preview').invoke()
                root.update()
                button_with(root, 'Try on equipment').invoke()
                root.update()
                window = try_on_window(root)
                session = window.try_on_session
                callbacks = dict(window.try_on_callbacks)
                window.try_on_buttons['head'].invoke()
                window.try_on_buttons['body'].invoke()
                root.update()
                self.assertEqual((len(session.worn), len(session.backpack)),
                                 (8, 126))
                generation = session.generation
                top = browse()
                preview(top, 'slot11.sav')
                # the successful replacement closed and retired the session
                self.assertTrue(session.closed)
                self.assertGreater(session.generation, generation)
                self.assertFalse(any(
                    isinstance(w, tkinter.Toplevel)
                    and str(w.title()).startswith('Equipment try-on')
                    for w in widgets(root)))
                self.assertEqual(len(seen), 1)
                self.assertEqual(tuple(seen[0]['saved_worn']),
                                 tuple(other_worn))
                self.assertEqual(tuple(seen[0]['saved_wallet'].items),
                                 tuple(other_wallet.items))
                # the saved callback is real, not a destroyed Tcl command:
                # the generation guard refuses it and says why
                callbacks['head']()
                root.update()
                data['late_status'] = text_of(
                    next(w for w in widgets(root)
                         if isinstance(w, tkinter.Label)
                         and 'closed try-on session' in text_of(w)))
                # the incompatible set is refused, no item leaks into it
                button_with(root, 'Try on equipment').invoke()
                root.update()
                data['refused'] = text_of(
                    next(w for w in widgets(root)
                         if isinstance(w, tkinter.Label)
                         and 'Try-on refused' in text_of(w)))
                self.assertFalse(any(
                    isinstance(w, tkinter.Toplevel)
                    and str(w.title()).startswith('Equipment try-on')
                    for w in widgets(root)))
                # a read error keeps the loaded save and the refusal
                top = browse()
                with mock.patch.object(ip, 'read_save_state',
                                       side_effect=OSError('no such file')):
                    preview(top, 'slot10.sav',
                            read=ip.read_save_state)
                data['unreadable'] = text_of(
                    next(w for w in widgets(root)
                         if isinstance(w, tkinter.Label)
                         and 'preview failed' in text_of(w)))
                self.assertIn('no such file', data['unreadable'])
                # the original save returns: a new full try-on
                preview(browse(), 'slot10.sav')
                button_with(root, 'Try on equipment').invoke()
                root.update()
                back = try_on_window(root)
                data['back'] = (len(back.try_on_session.worn),
                                len(back.try_on_session.backpack))
                self.assertEqual(tuple(back.try_on_session.original_worn),
                                 tuple(WearFixture.worn))
                self.assertEqual(data['back'], (10, 124))
                back.try_on_buttons['legs'].invoke()
                root.update()
                self.assertEqual((len(back.try_on_session.worn),
                                  len(back.try_on_session.backpack)),
                                 (9, 125))
                button_with(back, 'Close try-on').invoke()
                root.update()

        runner.run(driver)
        self.assertEqual(runner.errors, [])
        self.assertIn('closed try-on session', data['late_status'])
        self.assertIn('not the verified training snapshot', data['refused'])
        return data

    def test_save_change_through_the_preview_wallet(self):
        self._drive(1280, 720)


if __name__ == '__main__':
    unittest.main()
