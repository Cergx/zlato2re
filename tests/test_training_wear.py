"""Training wear: the adapter, its gates, the composition and the decision.

The adapter is exercised on the verified fixture save and the real wear.pak;
the composition uses the real RL_5 scene/movement/presentation builders the
Viewer uses (no second Tk window is opened here).
"""
import sys
import unittest
from collections import OrderedDict
from pathlib import Path
from unittest import mock

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

FIXTURES = HERE / 'fixtures' / 'skirmish'
RL5_SAVE = FIXTURES / 'rl5-viewer-slot1.sav'
RL5_SHA = 'a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c'
OTHER_SHA = '52ab4d398e9826a368e36b9e652d3e32429f55598ff2a4a31e0d6bdcd2f5ca6b'
REFERENCE_FRAME = ROOT / 'runs' / 'wear-static-20261218' / 'cell-r1-c1.png'


def resources_available():
    try:
        from host_data import pak_data_dir
        pak_data_dir()
    except Exception:
        return False
    return RL5_SAVE.exists()


def saved_state():
    from input_play import read_save_state
    return read_save_state(RL5_SAVE)


@unittest.skipUnless(resources_available(), 'local wear resources absent')
class TrainingWearAdapterTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import training_wear
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        cls.tw = training_wear
        cls.saved = saved_state()
        cls.wear = training_wear.wear_pak()
        cls.entries = training_wear.worn_layer_set(
            cls.saved['saved_worn'], load_item_labels(), load_wear_slots(),
            resource_directories(cls.wear))

    def test_pose_geometry_and_pixel_count(self):
        assembly, base_rect, bbox = self.tw.assemble_pose(
            self.wear, worn_entries=self.entries)
        self.assertEqual(assembly.status, 'EXACT')
        self.assertEqual(assembly.orders, 8)
        self.assertEqual(assembly.canvas, (211, 233))
        self.assertEqual(base_rect, (157, 131, 54, 102))
        self.assertEqual(bbox, (167, 146, 207, 227))
        self.assertEqual(len(assembly.colours), 1454)
        # right/bottom edges are exclusive
        for (x, y) in assembly.colours:
            self.assertTrue(157 <= x < 157 + 54 and 131 <= y < 131 + 102)
        resolved = self.tw.training_wear_frame(
            self.saved['saved_save_sha256'], self.saved['saved_worn'])
        sprite = np.asarray(resolved['sprite'])
        self.assertEqual(resolved['sprite'].size, (54, 102))
        self.assertEqual(int((sprite[..., 3] > 0).sum()), 1454)

    def test_admissible_orders_match_the_pixel_reference(self):
        # Reference: independent brute force over the two saved frames
        # (the diagnostic tool's own enumeration), not this module.
        import wear_static_report as report
        data = report.load_conditional_set()
        from PIL import Image
        import os
        exact = []
        for name, pose in report.FRAMES:
            screen = np.asarray(Image.open(os.path.join(
                report.ROOT, 'runs', 'movement-slot1-timing', 'screenshots',
                name)).convert('RGB')).astype(int)
            placed = report.cell_layers(data['descriptors'], *pose)
            found, _errors, _pixels = report.brute_exact_orders(
                placed, data['origin'], screen)
            exact.append(set(tuple(o) for o in found))
        reference = set.intersection(*exact)
        mine = set(self.tw.admissible_orders(
            ['base', 'armor', 'elbarms', 'helmet', 'weapon']))
        self.assertEqual(mine, reference)
        self.assertEqual(len(reference), 8)

    def test_sprite_matches_the_established_reference_frame(self):
        if not REFERENCE_FRAME.exists():
            self.skipTest('reference frame from the previous report is absent')
        from PIL import Image
        resolved = self.tw.training_wear_frame(
            self.saved['saved_save_sha256'], self.saved['saved_worn'])
        reference = np.asarray(Image.open(REFERENCE_FRAME).convert('RGBA'))
        bx, by, bw, bh = resolved['base_rect']
        np.testing.assert_array_equal(
            np.asarray(resolved['sprite']),
            reference[by:by + bh, bx:bx + bw])

    def test_activation_gate(self):
        sha = self.saved['saved_save_sha256']
        worn = self.saved['saved_worn']
        self.assertEqual(self.tw.training_wear_presentation(
            False, True, sha, worn), (None, None))
        self.assertEqual(self.tw.training_wear_presentation(
            True, False, sha, worn), (None, None))
        frame, detail = self.tw.training_wear_presentation(
            True, True, sha, worn)
        self.assertIsNotNone(frame)
        self.assertIn('Training wear ON', detail)
        for needle in ('xbows_guns/rt_stay r1c1', 'CANDIDATE', 'RGB565',
                       'bottom-centre'):
            self.assertIn(needle, detail)
        refusal, detail = self.tw.training_wear_presentation(
            True, True, OTHER_SHA, worn)
        self.assertIsNone(refusal)
        self.assertIn('previous appearance kept', detail)
        self.assertIn('not the verified', detail)

    def test_worn_set_gate_under_the_same_sha(self):
        sha = self.saved['saved_save_sha256']
        worn = self.saved['saved_worn']
        class _Record(object):
            def __init__(self, uid):
                self.item_reference = uid
                self.kind = 0
        duplicated = list(worn) + [_Record(worn[0].item_reference)]
        frame, detail = self.tw.training_wear_presentation(
            True, True, sha, duplicated)
        self.assertIsNone(frame)
        self.assertIn('worn set differs', detail)

    def test_cache_identity_and_invalidation(self):
        sha = self.saved['saved_save_sha256']
        worn = self.saved['saved_worn']
        first = self.tw.training_wear_frame(sha, worn)
        second = self.tw.training_wear_frame(sha, worn)
        self.assertIs(first, second)
        other = self.tw.training_wear_frame(OTHER_SHA, worn)
        self.assertIsNot(first, other)
        self.assertIsNone(other['sprite'])

    def test_ambiguous_assembly_is_refused_before_a_frame(self):
        assembly, base_rect, bbox = self.tw.assemble_pose(
            self.wear, cell=(4, 3), worn_entries=self.entries)
        self.assertEqual(assembly.status, 'AMBIGUOUS')
        self.assertEqual(len(assembly.ambiguous), 1)
        # frame() keeps its diagnostic meaning: disputed pixel skipped.
        frame = np.asarray(assembly.frame())
        self.assertEqual(int((frame[..., 3] > 0).sum()), 1621)
        self.assertEqual(len(assembly.colours), 1621)
        disputed = tuple(assembly.ambiguous[0]['canvas'])
        self.assertEqual(int(frame[disputed[1], disputed[0], 3]), 0)
        from unittest import mock
        from wear_static import WearStaticError
        with mock.patch.object(self.tw, 'assemble_cycle',
                               side_effect=WearStaticError('no cycle')), \
                mock.patch.object(self.tw, '_DIRECTIONS', {}), \
                mock.patch.object(self.tw, 'assemble_pose',
                                  return_value=(assembly, base_rect, bbox)):
            result = self.tw._resolve(self.saved['saved_save_sha256'],
                                      self.saved['saved_worn'])
        self.assertIsNone(result['sprite'])
        self.assertIn('ambiguous', result['details'])

    def test_known_refusals(self):
        from wear_static import WearStaticError
        with self.assertRaises(WearStaticError) as caught:
            self.tw.assemble_pose(self.wear, cell=(9, 9),
                                  worn_entries=self.entries)
        self.assertEqual(caught.exception.reason, 'cell index out of range')
        with self.assertRaises(WearStaticError) as caught:
            self.tw.layer_kind_for_group({}, 'Nowhere')
        self.assertEqual(caught.exception.reason, 'missing resource')
        with self.assertRaises(WearStaticError) as caught:
            self.tw._tiling(_Sheet(5, 5), 2, 1, 'x')
        self.assertEqual(caught.exception.reason, 'sheet does not tile')
        with self.assertRaises(WearStaticError) as caught:
            self.tw._record_block([], 1, 'x')
        self.assertEqual(caught.exception.reason, 'missing record')


class _Sheet(object):
    def __init__(self, width, height):
        self.width = width
        self.height = height


class _Sentinel(object):
    """Presentation stand-in drawing one unmistakable opaque frame."""

    def __init__(self, size):
        self.size = size
        self.calls = 0

    def frame(self):
        self.calls += 1
        from PIL import Image
        return Image.new('RGBA', self.size, (255, 0, 255, 255))


@unittest.skipUnless(resources_available(), 'local wear resources absent')
class TrainingWearCompositionTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.saved = saved_state()
        cls.resolved = None

    def _world(self):
        from host_data import pak_data_dir
        from pak_reader import Pak
        from scene_render import load_scene
        import input_play
        if getattr(self, '_cached', None) is not None:
            return self._cached
        data = pak_data_dir()
        import os
        levels = Pak(os.path.join(data, 'levels.pak'))
        scripts = Pak(os.path.join(data, 'scripts.pak'))
        persons = Pak(os.path.join(data, 'persons.pak'))
        scene = load_scene(levels, 'rl_5', levels, scripts_pak=scripts,
                           persons_pak=persons)
        movement = input_play._new_rl5_movement(None)
        presentation = input_play._prepare_rl5_entity_presentation(
            input_play.CONTROLLED_ACTOR_BINDING, persons, scripts, movement)
        self._cached = (scene, movement, presentation)
        return self._cached

    def _compose(self, presentation, bodies=()):
        from input_play import compose_movement_view
        scene, movement, _ = self._world()
        return compose_movement_view(
            scene, movement, None, 1, presentation=presentation,
            participant_bodies=bodies, debug=False), movement

    def _wear_sprite(self):
        import training_wear
        return training_wear.training_wear_frame(
            self.saved['saved_save_sha256'],
            self.saved['saved_worn'])['sprite']

    def test_no_second_hero_and_no_previous_silhouette(self):
        from training_wear import StaticFrame
        _scene, movement, presentation = self._world()
        sentinel = _Sentinel(presentation.frame().size)
        before, _m = self._compose(sentinel)
        self.assertEqual(sentinel.calls, 1)
        magenta = (np.asarray(before).astype(int) == [255, 0, 255]).all(-1)
        self.assertTrue(magenta.any())
        after, _m = self._compose(StaticFrame(self._wear_sprite()))
        magenta_after = (np.asarray(after).astype(int) == [255, 0, 255]).all(-1)
        self.assertFalse(magenta_after.any())
        self.assertNotEqual(np.asarray(before).tobytes(),
                            np.asarray(after).tobytes())

    def test_sprite_placed_at_the_base_rect_feet_anchor(self):
        from training_wear import StaticFrame
        sprite = np.asarray(self._wear_sprite())
        image, movement = self._compose(StaticFrame(self._wear_sprite()))
        frame = np.asarray(image).astype(int)
        x, y = movement.controlled.x, movement.controlled.y
        camera = tuple(movement.camera)
        left, top = x - sprite.shape[1] // 2 - camera[0], y - sprite.shape[0] - camera[1]
        for sy, sx in zip(*np.nonzero(sprite[..., 3] > 0)):
            self.assertEqual(tuple(frame[top + sy, left + sx]),
                             tuple(int(v) for v in sprite[sy, sx, :3]))
        self.assertEqual((movement.controlled.x, movement.controlled.y),
                         (x, y))

    def test_had_anchor_deltas(self):
        from training_wear import StaticFrame, stance_anchor
        sprite = self._wear_sprite()
        _default, movement = self._compose(StaticFrame(sprite))
        x, y = movement.controlled.x, movement.controlled.y
        camera = tuple(movement.camera)
        straight = stance_anchor(sprite.width, False)
        mirrored = stance_anchor(sprite.width, True)
        # the current convention is (width//2, height): the HAD anchor moves
        # the sprite by exactly these deltas
        self.assertEqual((sprite.width // 2 - straight[0],
                          sprite.height - straight[1]), (2, 14))
        self.assertEqual((sprite.width // 2 - mirrored[0],
                          sprite.height - mirrored[1]), (-2, 14))
        opaque = np.argwhere(np.asarray(sprite)[..., 3] > 0)[0]
        sy, sx = int(opaque[0]), int(opaque[1])
        colour = tuple(int(v) for v in np.asarray(sprite)[sy, sx, :3])
        for anchor in (straight, mirrored):
            image, _m = self._compose(StaticFrame(sprite, anchor=anchor))
            frame = np.asarray(image).astype(int)
            self.assertEqual(
                tuple(frame[y + sy - anchor[1] - camera[1],
                            x + sx - anchor[0] - camera[0]]), colour)

    def test_shared_world_y_order_with_a_participant_body(self):
        from PIL import Image
        from training_wear import StaticFrame
        sprite = np.asarray(self._wear_sprite())
        _scene, movement, _presentation = self._world()
        x, y = movement.controlled.x, movement.controlled.y
        green = Image.new('RGBA', (10, 10), (0, 255, 0, 255))
        opaque = np.nonzero(sprite[..., 3] > 0)
        probe = (int(opaque[1][-1]), int(opaque[0][-1]))   # lowest row pixel
        for feet, expect_green in ((y + 10, True), (y - 40, False)):
            image, _m = self._compose(
                StaticFrame(self._wear_sprite()),
                bodies=[{'frame': green,
                         'world_position': (x + probe[0] - 27, feet),
                         'anchor': (5, 10)}])
            frame = np.asarray(image).astype(int)
            camera = tuple(movement.camera)
            fx = x + probe[0] - 27 - 5 - camera[0]
            fy = feet - 10 - camera[1]
            pixel = tuple(frame[fy + 5, fx + 5])
            self.assertEqual(pixel == (0, 255, 0), expect_green,
                             (feet, pixel))


@unittest.skipUnless(resources_available(), 'local wear resources absent')
class StanceDirectionTest(unittest.TestCase):
    """The verified heading table, the HAD anchor and the direction switch."""

    @classmethod
    def setUpClass(cls):
        import training_wear
        cls.tw = training_wear
        cls.saved = saved_state()

    def _phase(self, directions=None, frames=None):
        from unittest import mock
        phase = self.tw.StancePhase()
        frames = frames if frames is not None else tuple(
            'f%d' % i for i in range(12))
        fake = {'cycle': frames, 'cycle_detail': 'fake cycle'}
        if directions is not None:
            fake['directions'] = directions
        with mock.patch.object(self.tw, 'training_wear_frame',
                               return_value=fake):
            phase.activate('sha', ())
        return phase, frames

    def test_stance_cell_table(self):
        expected = {0: (0, False), 1: (1, False), 2: (2, False),
                    3: (3, False), 4: (4, False), 5: (3, True),
                    6: (2, True), 7: (1, True)}
        for heading, cell in expected.items():
            self.assertEqual(self.tw.stance_cell(heading), cell)
        for heading in (None, -1, 8, 9, 10, 13, 21, 25, 26):
            self.assertIsNone(self.tw.stance_cell(heading),
                              'walk/turn/unknown heading must not use the '
                              'stance table: %r' % (heading,))

    def test_anchor_mirror_keeps_the_axis_pixel(self):
        self.assertEqual(self.tw.HAD_SUPPORT_LOCAL, (25, 88))
        self.assertEqual(self.tw.stance_anchor(54, False), (25, 88))
        # 54 - 25 = 29, not 54 - 1 - 25 = 28: the pixel at P is the
        # mirror of the support (canvas 181), not the support itself
        self.assertEqual(self.tw.stance_anchor(54, True), (29, 88))
        self.assertEqual(54 - 1 - (181 - 157), 29)

    def test_direction_change_keeps_the_column(self):
        first = tuple('a%d' % i for i in range(12))
        mirrored = tuple('m%d' % i for i in range(12))
        phase, _ = self._phase(directions={(1, False): first,
                                          (3, True): mirrored},
                              frames=first)
        phase.update(0, True, 1)
        phase.update(71 * 2, True, 1)
        column = phase.column
        self.assertIs(phase.frame(), first[column])
        phase.update(71 * 2, True, 5)
        self.assertEqual(phase.column, column)
        self.assertIs(phase.frame(), mirrored[column])
        self.assertEqual(phase.direction, (3, True))

    def test_walking_heading_keeps_the_last_stance(self):
        phase, frames = self._phase()
        phase.update(0, True, 3)
        self.assertEqual(phase.direction, (3, False))
        phase.update(71, True, 13)          # walk heading 10..25
        self.assertEqual(phase.direction, (3, False))
        phase.update(142, True, None)       # unknown
        self.assertEqual(phase.direction, (3, False))
        fresh, _ = self._phase()
        fresh.update(0, True, 13)           # no valid stance yet
        self.assertEqual(fresh.direction, (1, False))   # explicit fallback

    def test_off_and_save_change_reset_the_direction(self):
        phase, _ = self._phase()
        phase.update(0, True, 5)
        self.assertEqual(phase.direction, (3, True))
        phase.update(100, False)
        self.assertEqual(phase.direction, (1, False))

    def test_transfer_hypothesis_keeps_five_orders_and_every_cell_exact(self):
        import training_wear
        from wear_static import assemble, cut_layer
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        wear = training_wear.wear_pak()
        entries = training_wear.worn_layer_set(
            self.saved['saved_worn'], load_item_labels(),
            load_wear_slots(), resource_directories(wear))
        placed = training_wear.descriptors(wear, worn_entries=entries)
        kinds = [entry[0] for entry in placed]
        baseline = training_wear.admissible_orders(kinds)
        self.assertEqual(len(baseline), 8)     # the original diagnostics
        orders = training_wear.stance_orders(kinds)
        self.assertEqual(len(orders), 5)       # the labelled transfer only
        self.assertTrue(all(o.index('weapon') > o.index('helmet')
                            for o in orders))
        for row in range(5):
            for column in range(12):
                layers = [cut_layer(sheet, grid, kind, row, column, x, y)
                          for kind, sheet, grid, x, y in placed]
                assembly = assemble(layers, orders)
                self.assertEqual(assembly.status, 'EXACT', (row, column,
                                                            assembly.status))

    def test_reaction_sheets_census_in_one_command(self):
        # The reproducible 120-cell check of the reaction model: both
        # actions, every row/column, both admissible orders. suffer is
        # EXACT everywhere (60/60); die is EXACT except r4c7 (59/60),
        # whose four disputed points are the only pixels where the two
        # orders disagree. Either extra relation removed loosens the set
        # to 3 orders, so both constraints are active - and the orders are
        # conditionally unique in the model, not a proven native order.
        import training_wear
        from wear_static import assemble, cut_layer
        wear = training_wear.wear_pak()
        entries = self._entries()
        extra = (('elbarms', 'below', 'weapon'),
                 ('armor', 'below', 'helmet'))
        for action, count in (('suffer', 60), ('die', 59)):
            placed = training_wear.descriptors(
                wear, action=action, worn_entries=entries)
            kinds = [entry[0] for entry in placed]
            self.assertEqual(len(training_wear.stance_orders(kinds)), 5)
            orders = training_wear.reaction_orders(kinds)
            self.assertEqual(len(orders), 2)
            for constraint in extra:
                self.assertEqual(len(training_wear.stance_orders(
                    kinds, training_wear.ORDER_TRANSFER + (constraint,))), 3)
            exact = []
            for row in range(5):
                for column in range(12):
                    assembly, base_rect, bbox = \
                        training_wear._assemble_placed(
                            placed, (row, column),
                            training_wear.REACTION_ORDER_CONSTRAINTS,
                            diagnose=False)
                    if assembly.status == 'EXACT':
                        exact.append((row, column))
                        # silhouette inside the base rect, binary alpha
                        training_wear._pose_frame(assembly, base_rect, bbox)
                    else:
                        self.assertEqual((action, row, column,
                                          assembly.status),
                                         ('die', 4, 7, 'AMBIGUOUS'))
            self.assertEqual(len(exact), count)
        placed = training_wear.descriptors(wear, action='die',
                                          worn_entries=entries)
        orders = training_wear.reaction_orders([e[0] for e in placed])
        layers = [cut_layer(sheet, grid, kind, 4, 7, x, y)
                  for kind, sheet, grid, x, y in placed]
        both = assemble(layers, orders)
        disputed = sorted(tuple(a['canvas']) for a in both.ambiguous)
        self.assertEqual(disputed, [(188, 228), (189, 227),
                                    (190, 225), (190, 226)])
        solos = [assemble(layers, [order]) for order in orders]
        self.assertEqual([solo.status for solo in solos],
                         ['EXACT', 'EXACT'])
        differ = sorted(p for p in set(solos[0].colours)
                        | set(solos[1].colours)
                        if solos[0].colours.get(p) != solos[1].colours.get(p))
        self.assertEqual(differ, disputed)

    def test_reaction_frames_freeze_the_stance_direction(self):
        # The direction is the stance's frozen fold, the anchor is the
        # action's own HAD support (never the stance's), mirrored once,
        # and an invalid heading refuses the whole reaction.
        import training_wear
        from PIL import Image
        from wear_static import WearStaticError
        wear = training_wear.wear_pak()
        entries = self._entries()
        for action, size, support in (
                ('suffer', (63, 97), (37, 82)),
                ('die', (136, 126), (87, 77))):
            frame, anchor = training_wear.reaction_frame(
                wear, action, 3, 0, entries)
            self.assertEqual(frame.size, size)
            self.assertEqual(anchor, support)
            self.assertTrue(0 <= anchor[0] < size[0]
                            and 0 <= anchor[1] < size[1])
        straight, anchor = training_wear.reaction_frame(
            wear, 'suffer', 3, 3, entries)
        mirrored, mirror_anchor = training_wear.reaction_frame(
            wear, 'suffer', 5, 3, entries)
        self.assertEqual(mirrored.tobytes(),
                         straight.transpose(Image.FLIP_LEFT_RIGHT).tobytes())
        self.assertEqual(mirror_anchor,
                         (straight.size[0] - anchor[0], anchor[1]))
        for heading in (None, 8, 10):
            with self.assertRaises(WearStaticError):
                training_wear.reaction_frame(wear, 'suffer', heading, 0,
                                             entries)
        entry = training_wear._DIRECTIONS[training_wear._row_key(
            wear, entries, 'suffer', 3)]
        again, _ = training_wear.reaction_frame(wear, 'suffer', 3, 5,
                                               entries)
        self.assertIs(again, entry['straight'][0][5])

    def test_reaction_refusal_recovers_after_a_temporary_error(self):
        # A missing sheet refuses the whole reaction with its reason, and
        # a temporary read error is not cached: the retry on the same
        # archive succeeds instead of staying refused.
        import training_wear
        from wear_static import WearStaticError
        wear = training_wear.wear_pak()
        entries = self._entries()

        class Missing(object):
            by_name = wear.by_name

            def read(self, member):
                if 'die.csx' in member:
                    raise WearStaticError('missing resource', member=member)
                return wear.read(member)

        with self.assertRaises(WearStaticError):
            training_wear.reaction_frame(Missing(), 'die', 3, 0, entries)

        class Flaky(object):
            by_name = wear.by_name
            failed = []

            def read(self, member):
                if 'suffer.csx' in member and not self.failed:
                    self.failed.append(member)
                    raise IOError('temporary read error')
                return wear.read(member)

        flaky = Flaky()
        with self.assertRaises(IOError):
            training_wear.reaction_frame(flaky, 'suffer', 3, 0, entries)
        frame, anchor = training_wear.reaction_frame(flaky, 'suffer', 3, 0,
                                                    entries)
        self.assertEqual((frame.size, anchor), ((63, 97), (37, 82)))

    def test_rows_have_twelve_distinct_frames_inside_the_base_rect(self):
        expected_bounds = {0: (167, 145, 204, 227), 1: (167, 146, 207, 227),
                           2: (161, 141, 203, 229), 3: (162, 138, 197, 231),
                           4: (160, 137, 197, 229)}
        for row in range(5):
            frames, rect = self.tw.assemble_cycle(
                self.tw.wear_pak(), worn_entries=self._entries(), row=row,
                order_constraints=self.tw.ORDER_TRANSFER)
            self.assertEqual(len({f.tobytes() for f in frames}), 12)
            bx, by, bw, bh = rect
            visible = np.zeros((102, 54), dtype=bool)
            for frame in frames:
                alpha = np.asarray(frame)[..., 3] > 0
                visible |= alpha
            ys, xs = np.nonzero(visible)
            self.assertTrue(xs.min() >= 0 and ys.min() >= 0
                            and xs.max() < bw and ys.max() < bh)
            self.assertEqual((bx + xs.min(), by + ys.min(),
                              bx + xs.max(), by + ys.max()),
                             expected_bounds[row], row)

    def _entries(self):
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        wear = self.tw.wear_pak()
        return self.tw.worn_layer_set(
            self.saved['saved_worn'], load_item_labels(),
            load_wear_slots(), resource_directories(wear))

    def test_all_directions_match_the_independent_assembly(self):
        from PIL import Image
        import training_wear
        wear = training_wear.wear_pak()
        entries = self._entries()
        for heading in range(8):
            row, mirrored = training_wear.stance_cell(heading)
            frames, rect = training_wear.stance_cycle(
                self.saved['saved_save_sha256'], self.saved['saved_worn'],
                heading)
            self.assertEqual(len(frames), 12)
            for column, frame in enumerate(frames):
                # independent assembly under the SAME labelled transfer:
                # with the eight base orders some cells are AMBIGUOUS, which
                # is exactly why the transfer hypothesis is stated
                assembly, base_rect, bbox = training_wear.assemble_pose(
                    wear, cell=(row, column), worn_entries=entries,
                    order_constraints=training_wear.ORDER_TRANSFER)
                self.assertEqual(assembly.status, 'EXACT')
                bx, by, bw, bh = base_rect
                reference = Image.fromarray(
                    assembly.frame()[by:by + bh, bx:bx + bw], 'RGBA')
                if mirrored:
                    reference = reference.transpose(Image.FLIP_LEFT_RIGHT)
                np.testing.assert_array_equal(np.asarray(frame),
                                              np.asarray(reference),
                                              (heading, column))


class DirectionRowCacheTest(unittest.TestCase):
    """The canonical row cache: one assembly per row, shared by directions."""

    @classmethod
    def setUpClass(cls):
        import training_wear
        cls.tw = training_wear
        cls.saved = saved_state()
        cls.sha = cls.saved['saved_save_sha256']
        cls.worn = cls.saved['saved_worn']

    def setUp(self):
        from unittest import mock
        self.patcher = mock.patch.object(self.tw, '_DIRECTIONS',
                                         OrderedDict())
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def _count(self):
        from unittest import mock
        calls = []
        real = self.tw.assemble_cycle

        def counting(*a, **k):
            calls.append((k.get('action', 'rt_stay'), k.get('row')))
            return real(*a, **k)
        patcher = mock.patch.object(self.tw, 'assemble_cycle', counting)
        patcher.start()
        self.addCleanup(patcher.stop)
        return calls

    def test_both_full_passes_assemble_fourteen_rows_and_the_second_none(self):
        calls = self._count()
        for heading in range(10, 26):
            self.tw.walk_cycle(self.sha, self.worn, heading)
        for heading in range(0, 8):
            self.tw.stance_cycle(self.sha, self.worn, heading)
        first = len(calls)
        self.assertEqual(first, 14, calls)
        self.assertEqual(len(set(calls)), 14)
        calls.clear()
        for heading in range(10, 26):
            self.tw.walk_cycle(self.sha, self.worn, heading)
        for heading in range(0, 8):
            self.tw.stance_cycle(self.sha, self.worn, heading)
        self.assertEqual(calls, [])

    def test_mirrored_direction_first_reuses_the_straight_row(self):
        calls = self._count()
        from PIL import Image
        frames7, rect7 = self.tw.stance_cycle(self.sha, self.worn, 7)
        self.assertEqual(len(calls), 1)
        frames1, rect1 = self.tw.stance_cycle(self.sha, self.worn, 1)
        self.assertEqual(len(calls), 1)
        self.assertEqual(rect1, rect7)
        resolved = self.tw.training_wear_frame(self.sha, self.worn)
        straight, _rect = self.tw.assemble_cycle(
            resolved['_wear'], resolved['_entries'],
            row=1, order_constraints=self.tw.ORDER_TRANSFER)
        for got, want in zip(frames1, straight):
            self.assertEqual(got.tobytes(), want.tobytes())
        for got, want in zip(frames7, straight):
            self.assertEqual(got.tobytes(),
                             want.transpose(Image.FLIP_LEFT_RIGHT).tobytes())
        self.assertEqual(self.tw.stance_anchor(54, True),
                         (54 - 25, 88))

    def test_two_sessions_share_frames_but_keep_their_own_phase(self):
        one = self.tw.StancePhase()
        two = self.tw.StancePhase()
        one.activate(self.sha, self.worn)
        two.activate(self.sha, self.worn)
        one.update(1000, True, 3)
        two.update(1000, True, 3)
        self.assertIs(one.frame(), two.frame())
        one.update(1000 + 2 * self.tw.STANCE_TICK_MS, True, 3)
        two.update(1000 + 2 * self.tw.STANCE_TICK_MS, True, 3)
        self.assertEqual(one.column, two.column)
        self.assertIs(one.frame(), two.frame())
        one.update(1000 + 3 * self.tw.STANCE_TICK_MS, True, 3)
        self.assertNotEqual(one.column, two.column)

    def test_a_changed_set_or_archive_never_reuses_a_row(self):
        calls = self._count()
        self.tw.stance_cycle(self.sha, self.worn, 3)
        before = len(calls)
        self.tw.stance_cycle(self.sha, self.worn, 3)
        self.assertEqual(len(calls), before)
        from wear_static import WearStaticError
        with self.assertRaises(WearStaticError):
            self.tw.stance_cycle('0' * 64, self.worn, 3)
        self.assertEqual(len(calls), before)
        resolved = self.tw.training_wear_frame(self.sha, self.worn)
        self.assertNotEqual(
            self.tw._row_key(resolved['_wear'], self.worn, 'rt_stay', 3),
            self.tw._row_key(resolved['_wear'], self.worn[:-1], 'rt_stay', 3))
        archive_a, archive_b = object(), object()
        self.assertNotEqual(
            self.tw._row_key(archive_a, self.worn, 'rt_stay', 3),
            self.tw._row_key(archive_b, self.worn, 'rt_stay', 3))

    def test_storage_is_bounded_without_clearing_the_used_set(self):
        cache = OrderedDict()
        for index in range(self.tw._DIRECTIONS_LIMIT + 5):
            self.tw._lru_put(cache, index, index, self.tw._DIRECTIONS_LIMIT)
        self.assertEqual(len(cache), self.tw._DIRECTIONS_LIMIT)
        self.assertIn(self.tw._DIRECTIONS_LIMIT - 1, cache)
        self.assertNotIn(0, cache)
        for heading in range(10, 26):
            self.tw.walk_cycle(self.sha, self.worn, heading)
        self.assertEqual(len(self.tw._DIRECTIONS), 9)

    def test_a_refusal_is_retried_and_neighbours_do_not_hide_it(self):
        from unittest import mock
        from wear_static import WearStaticError
        real = self.tw.assemble_cycle
        state = {'fail': True}

        def failing(*a, **k):
            if k.get('row') == 3 and state['fail']:
                state['fail'] = False
                raise WearStaticError('temporary archive refusal',
                                      member='x.iad')
            return real(*a, **k)
        with mock.patch.object(self.tw, 'assemble_cycle', failing):
            self.tw.stance_cycle(self.sha, self.worn, 2)
            with self.assertRaises(WearStaticError) as caught:
                self.tw.stance_cycle(self.sha, self.worn, 3)
            self.assertEqual(caught.exception.reason,
                             'temporary archive refusal')
            self.tw.stance_cycle(self.sha, self.worn, 4)
        frames, _rect = self.tw.stance_cycle(self.sha, self.worn, 3)
        self.assertEqual(len(frames), 12)

    def test_the_stance_never_reads_the_walk_sheet(self):
        from unittest import mock
        actions = []
        real = self.tw.descriptors

        def counting(*a, **k):
            actions.append(k.get('action', 'rt_stay'))
            return real(*a, **k)
        with mock.patch.object(self.tw, 'descriptors', counting):
            for heading in range(0, 8):
                self.tw.stance_cycle(self.sha, self.worn, heading)
        self.assertNotIn('rt_go', actions)

    def test_every_heading_matches_the_canonical_row(self):
        from PIL import Image
        resolved = self.tw.training_wear_frame(self.sha, self.worn)
        for heading in range(0, 8):
            row, mirror = self.tw.stance_cell(heading)
            frames, rect = self.tw.stance_cycle(self.sha, self.worn, heading)
            self.assertEqual(rect, tuple(resolved['base_rect']))
            canonical = self.tw.assemble_cycle(
                resolved['_wear'], resolved['_entries'], row=row,
                order_constraints=self.tw.ORDER_TRANSFER)[0]
            for got, want in zip(frames, canonical):
                expected = (want.transpose(Image.FLIP_LEFT_RIGHT)
                            if mirror else want)
                self.assertEqual(got.tobytes(), expected.tobytes())
                self.assertEqual(got.getchannel('A').getextrema(), (0, 255))
        for heading in range(10, 26):
            row, mirror = self.tw.walk_cell(heading)
            frames, _rect = self.tw.walk_cycle(self.sha, self.worn, heading)
            canonical = self.tw.assemble_cycle(
                resolved['_wear'], resolved['_entries'], row=row,
                columns=self.tw.WALK_COLUMNS,
                order_constraints=self.tw.ORDER_TRANSFER,
                action=self.tw.WALK_ACTION)[0]
            self.assertEqual(len(frames), 12)
            for got, want in zip(frames, canonical):
                expected = (want.transpose(Image.FLIP_LEFT_RIGHT)
                            if mirror else want)
                self.assertEqual(got.tobytes(), expected.tobytes())


class WearAccessFailureTest(unittest.TestCase):
    """An unreadable wear.pak keeps the previous appearance and is retried."""

    def setUp(self):
        from unittest import mock
        import training_wear
        self.training_wear = training_wear
        # Isolated caches: no result depends on test order.
        for name, value in (('_CACHE', {}), ('_WEAR_PAK', []),
                            ('_PLACED', {}), ('_DIRECTIONS', {})):
            patcher = mock.patch.object(training_wear, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    @staticmethod
    def _present(save):
        import training_wear
        return training_wear.training_wear_presentation(
            True, True, save['saved_save_sha256'], save['saved_worn'])

    def test_unreadable_archive_is_reported_and_retried(self):
        from unittest import mock
        save = saved_state()
        with mock.patch('pak_reader.Pak',
                        side_effect=FileNotFoundError('wear.pak')):
            frame, detail = self._present(save)
        self.assertIsNone(frame)
        self.assertIn('previous appearance kept', detail)
        self.assertIn('FileNotFoundError', detail)
        self.assertIn('wear.pak', detail)
        # The temporary failure is not pinned: the same save and worn set
        # resolve once the archive is readable again.
        frame, detail = self._present(save)
        self.assertIsNotNone(frame)
        self.assertIn('Training wear ON', detail)

    def test_permission_denied_is_reported(self):
        from unittest import mock
        save = saved_state()
        with mock.patch('pak_reader.Pak',
                        side_effect=PermissionError('wear.pak')):
            frame, detail = self._present(save)
        self.assertIsNone(frame)
        self.assertIn('PermissionError', detail)

    def test_programming_errors_are_not_hidden(self):
        from unittest import mock
        save = saved_state()
        with mock.patch('pak_reader.Pak',
                        side_effect=ValueError('bug in the reader')):
            with self.assertRaises(ValueError):
                self._present(save)

    def test_successful_assembly_is_not_redecoded(self):
        from unittest import mock
        save = saved_state()
        first, _detail = self._present(save)
        self.assertIsNotNone(first)
        calls = []
        real = self.training_wear.wear_pak

        def counting():
            calls.append(1)
            return real()
        with mock.patch.object(self.training_wear, 'wear_pak', counting):
            again, _detail = self._present(save)
        self.assertEqual(calls, [])
        self.assertIs(first.frame(), again.frame())


@unittest.skipUnless(resources_available(), 'local wear resources absent')
class StanceCycleTest(unittest.TestCase):
    """The 12-column stance cycle and the one-clock phase over it."""

    @classmethod
    def setUpClass(cls):
        import training_wear
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        cls.tw = training_wear
        cls.saved = saved_state()
        cls.sha = cls.saved['saved_save_sha256']
        cls.worn = cls.saved['saved_worn']
        cls.resolved = training_wear.training_wear_frame(cls.sha, cls.worn)
        cls.entries = training_wear.worn_layer_set(
            cls.worn, load_item_labels(), load_wear_slots(),
            resource_directories(training_wear.wear_pak()))

    def _phase(self, frames=None, detail='fake cycle'):
        from unittest import mock
        phase = self.tw.StancePhase()
        fake = {'cycle': frames if frames is not None
                else tuple('frame%d' % i for i in range(12)),
                'cycle_detail': detail}
        with mock.patch.object(self.tw, 'training_wear_frame',
                               return_value=fake):
            phase.activate('sha', ())
        return phase

    def test_every_column_is_a_full_exact_pose_in_the_same_base_rect(self):
        cycle = self.resolved['cycle']
        self.assertEqual(len(cycle), 12)
        self.assertEqual(len({frame.tobytes() for frame in cycle}), 12)
        for column, frame in enumerate(cycle):
            self.assertEqual(frame.size, (54, 102))
            alpha = np.asarray(frame)[..., 3]
            self.assertTrue(set(np.unique(alpha)) <= {0, 255})
            self.assertTrue((alpha > 0).any())
            # the independent product assembly of that column
            assembly, base_rect, bbox = self.tw.assemble_pose(
                self.tw.wear_pak(), cell=(self.tw.STANCE_ROW, column),
                worn_entries=self.entries)
            self.assertEqual(assembly.status, 'EXACT')
            bx, by, bw, bh = base_rect
            reference = assembly.frame()[by:by + bh, bx:bx + bw]
            np.testing.assert_array_equal(np.asarray(frame), reference)

    def test_two_exact_poses_match_the_independent_saved_references(self):
        from PIL import Image
        cycle = self.resolved['cycle']
        bx, by, bw, bh = self.resolved['base_rect']
        for column, name in ((1, 'cell-r1-c1.png'), (10, 'cell-r1-c10.png')):
            path = ROOT / 'runs' / 'wear-static-20261218' / name
            if not path.exists():
                self.skipTest('saved reference %s is absent' % name)
            reference = np.asarray(Image.open(path).convert('RGBA'))
            np.testing.assert_array_equal(
                np.asarray(cycle[column]),
                reference[by:by + bh, bx:bx + bw], name)

    def test_steps_before_on_and_after_the_boundary(self):
        phase = self._phase()
        self.assertFalse(phase.update(1000, True))   # base captured at r1c1
        self.assertEqual(phase.column, 1)
        self.assertFalse(phase.update(1000 + 70, True))
        self.assertEqual(phase.column, 1)
        self.assertTrue(phase.update(1000 + 71, True))  # exact boundary
        self.assertEqual(phase.column, 2)
        self.assertTrue(phase.update(1000 + 142, True))
        self.assertEqual(phase.column, 3)
        self.assertFalse(phase.update(1000 + 142, True))

    def test_full_cycle_returns_to_the_first_column(self):
        phase = self._phase()
        phase.update(0, True)
        self.assertTrue(phase.update(71 * 11, True))
        self.assertEqual(phase.column, 0)
        self.assertTrue(phase.update(71 * 12, True))
        self.assertEqual(phase.column, 1)

    def test_skipped_ticks_do_not_drift(self):
        one = self._phase()
        two = self._phase()
        one.update(0, True)
        two.update(0, True)
        one.update(71 * 6, True)          # one jump of six ticks
        two.update(71 * 3, True)          # two jumps of three
        two.update(71 * 6, True)
        self.assertEqual(one.column, two.column)
        # a long jump equals the modular count of all elapsed ticks
        one.update(71 * (12 * 5 + 4), True)
        self.assertEqual(one.column, (1 + 12 * 5 + 4) % 12)

    def test_two_sessions_share_frames_but_not_phase(self):
        frames = tuple('frame%d' % i for i in range(12))
        first = self._phase(frames)
        second = self._phase(frames)
        self.assertIs(first.frames, second.frames)
        first.update(0, True)
        second.update(0, True)
        first.update(71 * 3, True)
        self.assertEqual(second.column, 1)
        second.update(71 * 3, True)
        self.assertEqual(first.column, second.column)

    def test_repeated_refresh_and_frame_calls_do_not_advance(self):
        phase = self._phase()
        phase.update(0, True)
        phase.update(71 * 2, True)
        column, frame = phase.column, phase.frame()
        for _ in range(100):
            self.assertIs(phase.frame(), frame)
        self.assertEqual(phase.column, column)
        self.assertFalse(phase.update(71 * 2, True))

    def test_pause_and_resume(self):
        phase = self._phase()
        phase.update(1000, True)
        phase.update(1000 + 71 * 4, True)
        paused = phase.column
        self.assertFalse(phase.update(1000 + 71 * 4, True))  # clock stopped
        self.assertEqual(phase.column, paused)
        self.assertTrue(phase.update(1000 + 71 * 5, True))  # resumed
        self.assertEqual(phase.column, paused % 12 + 1)

    def test_off_death_and_save_change_reset_to_the_first_pose(self):
        phase = self._phase()
        phase.update(1000, True)
        phase.update(1000 + 71 * 5, True)
        self.assertNotEqual(phase.column, 1)
        self.assertTrue(phase.update(1000 + 71 * 5, False))  # OFF or death
        self.assertEqual(phase.column, 1)
        phase.update(9000, True)                             # ON again
        self.assertEqual(phase.column, 1)
        self.assertFalse(phase.update(9000 + 70, True))
        # a wallet replacement binds a different save: restart at r1c1
        from unittest import mock
        other = {'cycle': phase.frames, 'cycle_detail': 'other'}
        with mock.patch.object(self.tw, 'training_wear_frame',
                               return_value=other):
            phase.activate('other-sha', ())
        self.assertFalse(phase.update(9000, True))
        self.assertEqual(phase.column, 1)

    def test_descriptors_are_decoded_once(self):
        wear = self.tw.wear_pak()
        first = self.tw.descriptors(wear, worn_entries=None)
        second = self.tw.descriptors(wear, worn_entries=None)
        self.assertIs(first, second)

    def test_unavailable_cycle_keeps_the_static_pose_with_its_reason(self):
        from unittest import mock
        from wear_static import WearStaticError
        with mock.patch.object(self.tw, 'assemble_cycle',
                               side_effect=WearStaticError('no cycle')):
            with mock.patch.object(self.tw, '_CACHE', {}), \
                    mock.patch.object(self.tw, '_DIRECTIONS', {}):
                resolved = self.tw.training_wear_frame(self.sha, self.worn)
        self.assertIsNotNone(resolved['sprite'])
        self.assertEqual(resolved['cycle'], ())
        self.assertIn('stance cycle unavailable: no cycle',
                      resolved['cycle_detail'])
        # deterministic refusal: cached, not retried forever as transient
        self.assertFalse(resolved.get('transient'))


class _Label(object):
    def __init__(self):
        self.texts = []

    def configure(self, **kwargs):
        self.texts.append(kwargs.get('text'))

    @property
    def text(self):
        return self.texts[-1] if self.texts else ''


class _Button(_Label):
    pass


@unittest.skipUnless(resources_available(), 'local wear resources absent')
class TrainingLifecycleTest(unittest.TestCase):
    def _ui(self, enabled):
        from ground_movement import GroundMovement
        from skirmish_ui import SkirmishUI
        from training_wear import training_wear_presentation
        state = saved_state()
        state['skirmish_report_label'] = _Label()
        movement = GroundMovement(use_native_occupancy=True)
        label, button = _Label(), _Button()
        refreshes = []

        def refresh():
            frame, detail = training_wear_presentation(
                enabled, bool(state.get('skirmish_training')),
                state.get('saved_save_sha256'), state.get('saved_worn'))
            state['training_wear_detail'] = detail
            refreshes.append((frame, detail))
        ui = SkirmishUI(state, movement, label=label,
                        training_button=button, refresh=refresh)
        return ui, state, movement, refreshes, label

    @staticmethod
    def _snapshot(state, movement):
        world = movement.route_world
        return {'saved_cast': state.get('saved_cast'),
                'skirmish': state.get('skirmish'),
                'cast_index': state.get('cast_index'),
                'hero_cell': tuple(movement.current_cell),
                'hero_float': movement.controlled.float_world,
                'camera': tuple(movement.camera),
                'occupancy': dict(world.occupancy),
                'ap': (movement.combat.ap if movement.combat else None)}

    @staticmethod
    def _image(state):
        from training_wear import training_wear_presentation
        frame, _detail = training_wear_presentation(
            True, bool(state.get('skirmish_training')),
            state.get('saved_save_sha256'), state.get('saved_worn'))
        return frame.frame() if frame is not None else None

    def test_training_lifecycle_shows_wear_and_restores_the_old_picture(self):
        ui, state, movement, refreshes, label = self._ui(True)
        before = self._snapshot(state, movement)
        picture_before = self._image(state)
        self.assertIsNone(picture_before)
        self.assertTrue(ui.toggle_training())
        self.assertTrue(state['skirmish_training'])
        self.assertIsNotNone(refreshes[-1][0])
        self.assertIn('Training wear ON', refreshes[-1][1])
        self.assertIn('Training wear ON',
                      state['skirmish_report_label'].text)
        sprite_first = refreshes[-1][0].frame()
        ui.end_turn()
        self.assertIs(refreshes[-1][0].frame(), sprite_first)
        ui.toggle_training()
        self.assertFalse(state['skirmish_training'])
        self.assertEqual(self._snapshot(state, movement), before)
        self.assertIsNone(self._image(state))
        self.assertIsNone(state.get('training_wear_detail'))

    @staticmethod
    def _project(sk):
        if sk is None:
            return None
        state = sk['state']
        return {'round': sk.get('round'), 'current': sk.get('current'),
                'life': dict(state['life']), 'pools': dict(state['pools']),
                'positions': dict(state.get('positions') or {}),
                'alive': dict(state['alive']),
                'ammo': dict(state['ammo']) if state.get('ammo') else None}

    def test_flag_does_not_change_battle_state_or_events(self):
        runs = []
        for enabled in (False, True):
            ui, state, movement, refreshes, label = self._ui(enabled)
            ui.toggle_training()
            sk_on = self._project(state['skirmish'])
            hero_before = (movement.controlled.x, movement.controlled.y)
            ui.end_turn()
            sk_end = self._project(state['skirmish'])
            ui.attack()
            runs.append({'on': sk_on, 'after_end_turn': sk_end,
                         'final': self._project(state['skirmish']),
                         'hero_moved': (movement.controlled.x,
                                        movement.controlled.y) != hero_before,
                         'main_lines': [t.split('\n')[0]
                                        for t in label.texts]})
            ui.toggle_training()
        self.assertEqual(runs[0], runs[1])
        self.assertFalse(runs[0]['hero_moved'])

    def test_refusal_keeps_training_working(self):
        from skirmish_ui import SkirmishUI
        from training_wear import training_wear_presentation
        ui, state, movement, refreshes, label = self._ui(True)
        # Same save and worn set, forged sha: only the wear gate refuses.
        state['saved_save_sha256'] = OTHER_SHA
        self.assertTrue(ui.toggle_training())
        self.assertTrue(state['skirmish_training'])
        self.assertIsNotNone(state['skirmish'])
        self.assertIsNone(refreshes[-1][0])
        self.assertIn('previous appearance kept', refreshes[-1][1])
        self.assertIn('not the verified', refreshes[-1][1])


@unittest.skipUnless(resources_available(), 'local wear resources absent')
class TrainingWalkSheetTest(unittest.TestCase):
    """rt_go: the walk sheet of the same set, its pair and its model."""

    @classmethod
    def setUpClass(cls):
        import training_wear
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        cls.tw = training_wear
        cls.saved = saved_state()
        cls.wear = training_wear.wear_pak()
        cls.entries = training_wear.worn_layer_set(
            cls.saved['saved_worn'], load_item_labels(), load_wear_slots(),
            resource_directories(cls.wear))

    def test_action_and_tag_are_one_pair(self):
        self.assertEqual(self.tw.action_tag('rt_stay'), 0x1)
        self.assertEqual(self.tw.action_tag('rt_go'), 0x20)
        from wear_static import WearStaticError
        with self.assertRaises(WearStaticError):
            self.tw.action_tag('rt_none')

    def test_the_wear_tags_agree_with_the_pad_action_flags(self):
        # Two independent tables: the .pad action-flag map (scene_render)
        # and the HAD/IAD record tags (training_wear) name the same bits.
        from scene_render import ANIM_ACTION
        for action in ('rt_stay', 'rt_go', 'tb_go'):
            self.assertEqual(ANIM_ACTION[action],
                             self.tw.POSE_TAGS.get(action, 0x10))

    def test_walk_sheet_geometry_matches_the_control_numbers(self):
        placed = self.tw.descriptors(self.wear, action='rt_go',
                                    worn_entries=self.entries)
        kind, sheet, grid, x, y = placed[0]
        self.assertEqual(kind, 'base')
        self.assertEqual((grid[0], grid[1]), (12, 9))
        self.assertEqual((sheet.width // grid[0], sheet.height // grid[1]),
                         (57, 106))
        self.assertEqual((x, y), (154, 130))
        # the support is the HAD local point; overall = origin + support
        self.assertEqual(self.tw.WALK_SUPPORT_LOCAL, (28, 89))
        self.assertEqual((x + 28, y + 89), (182, 219))
        # straight keeps it, the one whole-frame mirror reflects it
        self.assertEqual(self.tw.walk_anchor(57, False), (28, 89))
        self.assertEqual(self.tw.walk_anchor(57, True), (29, 89))
        # the sheet's frame clock: word0 70 minus the 17 ms base
        self.assertEqual(self.tw.WALK_TICK_MS, 70 - 17)
        self.assertEqual(self.tw.WALK_STEP, (5.83333349, 5.0))

    def test_walk_cell_folds_the_sixteen_walk_headings_only(self):
        rows = {h: self.tw.walk_cell(h) for h in range(10, 26)}
        self.assertEqual(rows[10], (0, False))
        self.assertEqual(rows[14], (4, False))
        self.assertEqual(rows[18], (8, False))
        self.assertEqual(rows[19], (7, True))
        self.assertEqual(rows[25], (1, True))
        for h in list(range(0, 10)) + [26, 27, None]:
            self.assertIsNone(self.tw.walk_cell(h), h)
        # symmetric fold with a single mirror switch
        for h in range(10, 26):
            k = h - 10
            self.assertEqual(rows[h][0], min(k, 16 - k))
            self.assertEqual(rows[h][1], k > 8)

    def test_every_direction_and_column_resolves_inside_the_sheet(self):
        # 16 headings x 12 columns: each selects an existing sheet cell
        for h in range(10, 26):
            row, mirrored = self.tw.walk_cell(h)
            self.assertTrue(0 <= row < self.tw.WALK_ROWS)
            for column in range(self.tw.WALK_COLUMNS):
                self.assertTrue(0 <= column < 12)
        self.assertEqual(16 * 12, 192)

    def test_the_five_transferred_orders_are_exact_on_every_walk_cell(self):
        # The stance's five admissible orders applied to the whole rt_go
        # row: every one of the 9 rows x 12 columns assembles EXACT.
        exact = 0
        for row in range(self.tw.WALK_ROWS):
            frames, rect = self.tw.assemble_cycle(
                self.wear, self.entries, row=row,
                columns=self.tw.WALK_COLUMNS,
                order_constraints=self.tw.ORDER_TRANSFER,
                action=self.tw.WALK_ACTION)
            self.assertEqual(len(frames), 12)
            self.assertEqual(len(frames),
                             len(set(f.tobytes() for f in frames)))
            exact += len(frames)
        self.assertEqual(exact, 108)

    def test_the_walk_phase_reads_the_published_steps(self):
        # PORT_ONLY rule: the argument is the number of PUBLISHED walking
        # steps; the first step shows `first`, each further step advances.
        phase = self.tw.WalkPhase()
        phase.activate(self.saved['saved_save_sha256'],
                       self.saved['saved_worn'], 10)
        self.assertEqual(phase.update(0, True, 10), False)
        self.assertEqual(phase.column, 0)
        self.assertEqual(phase.update(1, True, 10), False)  # first step
        self.assertEqual(phase.column, 0)
        self.assertTrue(phase.update(5, True, 10))
        self.assertEqual(phase.column, 4)
        # a frozen step count keeps the column
        self.assertFalse(phase.update(5, True, 10))
        self.assertEqual(phase.column, 4)
        # the column wraps every 12 steps
        self.assertTrue(phase.update(13, True, 10))
        self.assertEqual(phase.column, 0)
        self.assertFalse(phase.update(13 + 12, True, 10))
        # a stance heading never selects a walk direction
        direction = phase.direction
        phase.update(14, True, 3)
        self.assertEqual(phase.direction, direction)
        # the support of the current direction
        self.assertEqual(phase.anchor(),
                         self.tw.walk_anchor(phase.frames[0].width,
                                             direction[1]))

    def test_every_walk_direction_is_cached_before_the_first_frame(self):
        phase = self.tw.WalkPhase()
        phase.activate(self.saved['saved_save_sha256'],
                       self.saved['saved_worn'], 10)
        calls = []
        real = self.tw.walk_cycle

        def counting(*a, **k):
            calls.append(1)
            return real(*a, **k)
        with mock.patch.object(self.tw, 'walk_cycle', counting):
            for heading in range(10, 26):
                phase.update(2, True, heading)
        self.assertEqual(calls, [])
        self.assertGreaterEqual(len(phase._directions), 8)

    def test_the_action_change_moves_the_support_not_the_actor(self):
        # The stance support is the HAD rt_stay point, the walk support the
        # HAD rt_go point: the frame's top-left is P - support, so the
        # support always lands on P and the actor never shifts.
        from training_wear import HAD_SUPPORT_LOCAL
        self.assertEqual(HAD_SUPPORT_LOCAL, (25, 88))
        self.assertEqual(self.tw.walk_anchor(57, False), (28, 89))
        self.assertNotEqual(HAD_SUPPORT_LOCAL,
                            self.tw.walk_anchor(57, False))
        p = (300, 400)
        for anchor in (HAD_SUPPORT_LOCAL, self.tw.walk_anchor(57, False),
                       self.tw.walk_anchor(57, True)):
            top_left = (p[0] - anchor[0], p[1] - anchor[1])
            self.assertEqual((top_left[0] + anchor[0],
                              top_left[1] + anchor[1]), p)
        # For the record only: the walk row fold and the native walk->idle
        # table answer different questions, so the agreement count is NOT
        # evidence for or against the row formula (PORT_ONLY either way).
        idle = (0, 1, 1, 1, 2, 3, 3, 3, 4, 5, 5, 5, 6, 7, 7, 7)
        agree = sum(1 for h in range(10, 26)
                    if self.tw.walk_cell(h)[0]
                    == min(idle[h - 10], 8 - idle[h - 10]))
        self.assertEqual(agree, 3)

    def test_a_walk_direction_is_decoded_once(self):
        first = self.tw.walk_cycle(self.saved['saved_save_sha256'],
                                   self.saved['saved_worn'], 12)
        again = self.tw.walk_cycle(self.saved['saved_save_sha256'],
                                   self.saved['saved_worn'], 12)
        self.assertIs(first[0], again[0])
        # the mirror is the whole frame reflected, decoded once per side:
        # h24 folds to the same row 2 as h12, mirrored
        mirrored = self.tw.walk_cycle(self.saved['saved_save_sha256'],
                                      self.saved['saved_worn'], 24)
        self.assertEqual(self.tw.walk_cell(24), (2, True))
        self.assertIsNot(first[0], mirrored[0])
        # the mirrored frame really is the straight one reflected
        self.assertEqual(mirrored[0][0].tobytes(),
                         first[0][0].transpose(
                             __import__('PIL.Image', fromlist=['Image'])
                             .FLIP_LEFT_RIGHT).tobytes())


@unittest.skipUnless(resources_available(), 'local wear resources absent')
class HeroAttackSheetTest(unittest.TestCase):
    """The ss_attack row: raw records, worn layers, the conditional model.

    The counts are the model's own: how many of the 12x5 cells are EXACT
    (the visible colour agrees under EVERY admissible order) for a given
    order set. Two orders is the reaction model, five is the transfer
    hypothesis alone, eight one single relation - the weaker the model,
    the fewer cells it may claim.
    """

    @classmethod
    def setUpClass(cls):
        import training_wear
        from item_labels import load_item_labels
        from wear_resource import resource_directories
        from wear_slots import load_wear_slots
        cls.tw = training_wear
        cls.saved = saved_state()
        cls.sha = cls.saved['saved_save_sha256']
        cls.worn = cls.saved['saved_worn']
        cls.entries = training_wear.worn_layer_set(
            cls.worn, load_item_labels(), load_wear_slots(),
            resource_directories(training_wear.wear_pak()))

    def _orders(self):
        kinds = ['base'] + [kind for kind, _g, _t in self.entries]
        return {
            2: self.tw.stance_orders(kinds, self.tw.REACTION_ORDER_CONSTRAINTS),
            5: self.tw.stance_orders(kinds, self.tw.ORDER_TRANSFER),
            8: self.tw.stance_orders(kinds,
                                     (('armor', 'below', 'elbarms'),)),
        }

    def test_raw_records_and_the_four_worn_layers(self):
        from wear_formats import had_blocks, parse_had
        wear = self.tw.wear_pak()
        had = parse_had(wear.read('wear\\xbows_guns\\xbows_guns.had'))
        record = next(r for r in had.records
                      if r.tag == self.tw.action_tag('ss_attack'))
        (h1, t1), _ = had_blocks(record)
        self.assertEqual(tuple(h1), (85, 12, 142, 121, 69, 113, 40, 98,
                                     0, 0, 480))
        self.assertEqual(len(t1) // h1[1], 5)
        # the support local to the base rect and the global one
        self.assertEqual(self.tw.reaction_support_local(wear, 'ss_attack'),
                         (40, 98))
        placed = self.tw.descriptors(wear, action='ss_attack',
                                    worn_entries=self.entries)
        self.assertEqual([kind for kind, _s, _g, _x, _y in placed],
                         ['base', 'armor', 'elbarms', 'helmet', 'weapon'])
        self.assertEqual((placed[0][3], placed[0][4]), (142, 121))
        self.assertEqual((placed[0][3] + 40, placed[0][4] + 98), (182, 219))
        for kind, sheet, grid, _x, _y in placed:
            self.assertEqual(grid[:2], (12, 5), kind)
            self.assertEqual((sheet.width, sheet.height),
                             (grid[2] * 12, grid[3] * 5), kind)
        # the mirror is once, over the frame's own width
        self.assertEqual(placed[0][2][2] - 40, 29)

    def test_the_conditional_model_counts(self):
        wear = self.tw.wear_pak()
        placed = self.tw.descriptors(wear, action='ss_attack',
                                    worn_entries=self.entries)
        orders = self._orders()
        counts = {}
        for size, admissible in orders.items():
            exact = 0
            for row in range(5):
                for column in range(12):
                    layers = [self.tw.cut_layer(sheet, grid, kind, row,
                                                column, x, y)
                              for kind, sheet, grid, x, y in placed]
                    assembly = self.tw.assemble(layers, admissible,
                                                diagnose=False)
                    exact += assembly.status == 'EXACT'
            counts[size] = exact
        self.assertEqual(counts, {2: 60, 5: 32, 8: 21})

    def test_every_column_is_binary_and_inside_its_base_rect(self):
        # The published frames: 12 EXACT columns of the mirrored r1, binary
        # alpha, the whole silhouette inside the base rectangle - the
        # checks refuse instead of cropping or blending.
        from PIL import Image
        frames, rect = self.tw.attack_cycle(self.sha, self.worn, 1, True)
        self.assertEqual(len(frames), 12)
        self.assertEqual(rect[2], 69)
        for column, frame in enumerate(frames):
            self.assertEqual(frame.size, (69, 113), column)
            alpha = np.asarray(frame)[..., 3]
            self.assertTrue(set(np.unique(alpha)) <= {0, 255})
            self.assertTrue((alpha > 0).any())
        # the whole row is the reflection of the straight row
        straight, _rect = self.tw.attack_cycle(self.sha, self.worn, 1, False)
        for column in range(12):
            self.assertEqual(
                np.asarray(frames[column]).tobytes(),
                np.asarray(straight[column].transpose(
                    Image.FLIP_LEFT_RIGHT)).tobytes())
        # the frame's anchor: the mirrored support, the straight one
        _frame, anchor = self.tw.attack_frame(self.sha, self.worn, 1, True, 0)
        self.assertEqual(anchor, (29, 98))
        _frame, anchor = self.tw.attack_frame(self.sha, self.worn, 1, False, 0)
        self.assertEqual(anchor, (40, 98))

    def test_the_save_gate_still_refuses_and_the_row_is_cached(self):
        # The worn set is part of the cache key (the adapter's own
        # worn-set gate covers a changed set), and the same archive, worn
        # set, action and row decode ONCE - a refresh never re-reads.
        from wear_static import WearStaticError
        with self.assertRaises(WearStaticError):
            self.tw.attack_cycle(OTHER_SHA, self.worn, 1, True)
        first, rect = self.tw.attack_cycle(self.sha, self.worn, 1, True)
        again, rect2 = self.tw.attack_cycle(self.sha, self.worn, 1, True)
        self.assertIs(first, again)
        self.assertEqual(rect, rect2)


if __name__ == '__main__':
    unittest.main()
