"""Resource-backed locomotion presentation (RE-C027 / Iteration1009).

The RL_5 viewer no longer draws its controlled entity from the static
character-generator bitmap: it draws frames decoded from ONE admitted
`persons.pak` exemplar, selected by the mover's own calculated phase and
facing. This file pins the parts that must not drift:

  * the cached crop is pixel-identical to the established decoder
    (`scene_render.person_frame`) for the admitted resource, so "decode once"
    cannot silently change the art;
  * the producer only OBSERVES `GroundMovement` - driving it through the
    admitted command never changes world position, camera, heading, route or
    the mover's own processed clock;
  * a changed direction selects a different sheet row, and the phase restarts
    on an animation change but NOT on a row change;
  * a frozen producer is detectable (the unit mirror of the viewer ablation);
  * absent/invalid admitted inputs raise `PresentationResourceError` instead of
    substituting unrelated art or a success placeholder.

HONEST LIMITS: the heading->row mapping and the per-frame pacing it drives are
PORT_ONLY (no recovered compass-to-row table exists). The pixel-identity sweep
below samples 3 rows x 3 columns per animation, not the whole sheet - it pins
the decoder convention, not every cell.
"""
import io
import os
import sys
import hashlib
import unittest

_TEST_DIR = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_TEST_DIR)
sys.path.insert(0, os.path.join(_ROOT, 'replay'))

import scene_render as sr                                        # noqa: E402
from entity_presentation import (ANIM_IDLE, ANIM_WALK,            # noqa: E402
                                 AppearanceBinding,
                                 CONTROLLED_ACTOR_BINDING, IDLE_DIRECTIONS,
                                 WALK_DIRECTIONS, EntityPresentation,
                                 PresentationResourceError, direction_index,
                                 direction_row, resolve_appearance_binding,
                                 sheet_key)
from ground_movement import GroundMovement                        # noqa: E402
from input_play import compose_movement_view                      # noqa: E402

RES = CONTROLLED_ACTOR_BINDING.res_name
OTHER_RES = 'l0.p1045_bandits_male03'


def _heading_for_row(rows, span, row):
    """A native heading whose PORT_ONLY bucket lands on `row`."""
    for index in range(span):
        if min((index * rows) // span, rows - 1) == row:
            return (10 + index) if span == WALK_DIRECTIONS else index
    raise AssertionError('no heading maps onto row %r' % row)


class _EmptyPak:
    by_name = {}

    def read(self, key):
        raise KeyError(key)


class _NoScriptPak:
    """A scripts archive without the bound person script."""

    by_name = {}

    def read(self, key):
        raise KeyError(key)


class _PadOnlyPak:
    """The `.pad` descriptor is present, the animation sheets are not."""

    def __init__(self, pak):
        self._pak = pak
        self.by_name = {_pad_key(RES): 1}

    def read(self, key):
        return self._pak.read(key)


class _SheetOnlyPak:
    """Both admitted sheets present, but no `.pad` action record."""

    def __init__(self, pak):
        self._pak = pak
        self.by_name = {sheet_key(RES, ANIM_IDLE): 1,
                        sheet_key(RES, ANIM_WALK): 1}

    def read(self, key):
        return self._pak.read(key)


class _SwappedSheetPak:
    """Another person's sheets under the admitted resource's keys.

    The `.pad` key stays present, so this reaches the geometry cross-check
    rather than the missing-record guard.
    """

    def __init__(self, pak, other_res):
        self._pak = pak
        self.by_name = {sheet_key(RES, ANIM_IDLE): 1,
                        sheet_key(RES, ANIM_WALK): 1,
                        _pad_key(RES): 1}
        self._bytes = {anim: pak.read(sheet_key(other_res, anim))
                       for anim in (ANIM_IDLE, ANIM_WALK)}

    def read(self, key):
        for anim, blob in self._bytes.items():
            if key == sheet_key(RES, anim):
                return blob
        return self._pak.read(key)


def _png_bytes(width, height, colour):
    from PIL import Image
    buffer = io.BytesIO()
    Image.new('RGB', (width, height), colour).save(buffer, format='PNG')
    return buffer.getvalue()


def _pad_key(res_name):
    back = chr(92)
    return 'persons' + back + res_name + back + res_name + '.pad'


def _occupancy_records(world):
    """Deterministic cell -> occupant records, VALUES included.

    `tuple(occupancy)` keeps only the dictionary keys, so a changed occupant of
    an existing cell would compare equal (r3 review item 3).
    """
    route_world = getattr(world, 'route_world', None)
    occupancy = getattr(route_world, 'occupancy', None)
    if occupancy is None:
        return None
    if isinstance(occupancy, dict):
        return tuple(sorted((tuple(cell), occupant)
                            for cell, occupant in occupancy.items()))
    return tuple(sorted(tuple(item) for item in occupancy))


def _mover_state(world):
    """Everything the presentation must never touch."""
    return (world.controlled.world_position, world.controlled.float_world,
            world.camera, world.moving, world.turning, world.heading,
            world.destination, world.route_index, world.tick_clock,
            _occupancy_records(world))


class _StubPlayer:
    def __init__(self, x, y):
        self.x, self.y = x, y

    @property
    def world_position(self):
        return (self.x, self.y)


class _StubRouteWorld:
    frozen_occupancy_enabled = False
    occupancy = ()


class _StubMovement:
    """Only the surface `compose_movement_view` reads."""

    def __init__(self, player):
        self.controlled = player
        self.scenario = {'viewport_extent': (128, 96), 'frame_size': (128, 96)}
        self.camera = (0, 0)
        self.supported_cells = ()
        self.route_world = _StubRouteWorld()
        self.route = ()
        self.route_index = 0
        self.destination = None


class _StubScene:
    def __init__(self):
        self.persons = []
        self.width, self.height = 128, 96
        self.lightmap_bytes = _png_bytes(128, 96, (16, 24, 32))


class TestPresentation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scripts, cls.pak = sr._appearance_paks()

    def setUp(self):
        # One fresh producer per test. The phase epoch is presentation state: an
        # epoch left behind by an earlier test silently clamps a later, smaller
        # clock to frame 0, which is a test artefact and not producer behaviour.
        self.presentation = self._producer()

    def _producer(self, binding=None):
        return EntityPresentation(
            binding or CONTROLLED_ACTOR_BINDING).load(self.pak, self.scripts)

    # -- pure direction vocabulary ----------------------------------------
    def test_heading_vocabularies_are_the_movers_own(self):
        self.assertEqual(direction_index(0), (0, IDLE_DIRECTIONS))
        self.assertEqual(direction_index(7), (7, IDLE_DIRECTIONS))
        self.assertEqual(direction_index(10), (0, WALK_DIRECTIONS))
        self.assertEqual(direction_index(25), (15, WALK_DIRECTIONS))
        for bad in (None, -1, 8, 9, 26, 100):
            with self.assertRaises(PresentationResourceError):
                direction_index(bad)

    def test_direction_row_is_a_monotone_bucket(self):
        rows = 5
        picked = [direction_row(h, rows) for h in range(0, 8)]
        self.assertEqual(picked, sorted(picked))
        self.assertEqual(picked[0], 0)
        self.assertEqual(picked[-1], rows - 1)
        walked = [direction_row(h, 9) for h in range(10, 26)]
        self.assertEqual(walked, sorted(walked))
        self.assertEqual((walked[0], walked[-1]), (0, 8))
        with self.assertRaises(PresentationResourceError):
            direction_row(0, 0)
        with self.assertRaises(PresentationResourceError):
            direction_row(9, 9)   # 9 is in neither heading vocabulary

    # -- decoder identity --------------------------------------------------
    def test_cached_frames_match_the_established_decoder(self):
        """Sampled 3x3 per animation; pins the convention, not every cell."""
        for anim, moving in ((ANIM_IDLE, False), (ANIM_WALK, True)):
            record = self.presentation.geometry(anim)
            rows, cols, pace = record['rows'], record['cols'], record['duration_ms']
            probe_rows = sorted({0, rows // 2, rows - 1})
            probe_cols = sorted({0, 1, cols - 1})
            base = 1000
            for row in probe_rows:
                heading = _heading_for_row(rows, WALK_DIRECTIONS if moving
                                           else IDLE_DIRECTIONS, row)
                for col in probe_cols:
                    # Fresh producer per probe; native strict gate
                    # advances one frame per pace+1 step.
                    presentation = self._producer()
                    presentation.update(moving, False, heading, base)
                    for step in range(1, col + 1):
                        presentation.update(moving, False, heading,
                                            base + step * (pace + 1))
                    state = presentation.state()
                    self.assertEqual(state['anim'], anim)
                    self.assertEqual(state['row'], row)
                    self.assertEqual(state['col'], col)
                    self.assertEqual(state['cell'], row * cols + col)
                    want = sr.person_frame(self.pak, RES, anim=anim,
                                           cell=state['cell'])
                    self.assertIsNotNone(want)
                    got = presentation.frame()
                    self.assertEqual((got.width, got.height), (want.width, want.height))
                    self.assertEqual(got.tobytes(), want.tobytes(),
                                     '%s cell %d drifted from person_frame'
                                     % (anim, state['cell']))

    # -- real mover integration --------------------------------------------
    def test_presentation_tracks_the_real_mover_and_never_writes_back(self):
        world = GroundMovement()
        geometry_idle = self.presentation.geometry(ANIM_IDLE)
        geometry_walk = self.presentation.geometry(ANIM_WALK)
        self.presentation.update(world.moving, world.turning, world.heading,
                                 0 if world.tick_clock is None else world.tick_clock)
        self.assertEqual(self.presentation.state()['anim'], ANIM_IDLE)
        self.assertEqual(self.presentation.state()['row'],
                         direction_row(world.heading, geometry_idle['rows']))
        self.assertFalse(world.moving)

        self.assertTrue(world.command_screen(514, 331, 0))
        self.presentation.update(world.moving, world.turning, world.heading,
                                 world.tick_clock)
        self.assertEqual(self.presentation.state()['anim'], ANIM_WALK)
        self.assertEqual(self.presentation.state()['tick_ms'], world.tick_clock)

        for step in (53, 54, 69, 121, 122):
            world.advance(step)
            # Snapshot AFTER the mover's own update and before the presentation
            # sees it: only the presentation is run in between, so any change
            # here is a write-back by the producer.
            before = _mover_state(world)
            self.presentation.update(world.moving, world.turning, world.heading,
                                     world.tick_clock)
            self.presentation.frame()
            self.assertEqual(_mover_state(world), before,
                             'the presentation must not write back to the mover')
        self.assertIn(self.presentation.state()['heading'], range(10, 26))
        self.assertEqual(self.presentation.state()['rows'], geometry_walk['rows'])

        world.advance(2200)
        self.presentation.update(world.moving, world.turning, world.heading,
                                 world.tick_clock)
        self.assertFalse(world.moving)
        self.assertEqual(world.controlled.world_position, (690, 625))
        self.assertEqual(self.presentation.state()['anim'], ANIM_IDLE)
        self.assertEqual(self.presentation.state()['rows'],
                         geometry_idle['rows'])

    def test_stationary_idle_advances_on_the_movers_own_clock(self):
        world = GroundMovement()
        world.command_screen(514, 331, 0)
        # advance() takes an ABSOLUTE clock, so walk it forward instead of
        # passing a small value after a large one.
        now = 0
        while world.moving:
            now += 53
            world.advance(now)
            self.assertLess(now, 100000, 'the admitted command must arrive')
        self.assertFalse(world.moving)
        self.presentation.update(world.moving, world.turning, world.heading,
                                 world.tick_clock)
        geometry = self.presentation.geometry(ANIM_IDLE)
        clock0 = world.tick_clock
        col0 = self.presentation.state()['col']
        position0 = world.controlled.world_position
        guard = 0
        while world.tick_clock - clock0 <= geometry['duration_ms']:
            now += 71
            world.advance(now)
            guard += 1
            self.assertLess(guard, 100,
                            "the mover's idle clock must keep advancing")
        clock1 = world.tick_clock
        self.assertGreater(clock1, clock0)
        self.presentation.update(world.moving, world.turning, world.heading,
                                 clock1)
        state = self.presentation.state()
        self.assertEqual(state['anim'], ANIM_IDLE)
        self.assertEqual(world.controlled.world_position, position0)
        self.assertNotEqual(state['col'], col0,
                            'a stationary idle must advance its own frames')

    # -- phase rules --------------------------------------------------------
    def test_anim_change_restarts_the_phase_and_row_change_does_not(self):
        idle_pace = self.presentation.geometry(ANIM_IDLE)['duration_ms']
        walk_pace = self.presentation.geometry(ANIM_WALK)['duration_ms']
        idle_rows = self.presentation.geometry(ANIM_IDLE)['rows']

        self.assertTrue(self.presentation.update(False, False, 1, 1000))
        self.assertEqual(self.presentation.state()['col'], 0)
        self.assertFalse(self.presentation.update(False, False, 1, 1000))
        # Native gate is strict: elapsed == pace does not advance.
        self.assertFalse(self.presentation.update(False, False, 1,
                                                 1000 + idle_pace))
        self.assertEqual(self.presentation.state()['col'], 0)
        self.assertTrue(self.presentation.update(False, False, 1,
                                                1000 + idle_pace + 1))
        self.assertEqual(self.presentation.state()['col'], 1)

        # turning counts as the movement state: tb_go while it is true
        self.assertTrue(self.presentation.update(False, True, 18, 2000))
        self.assertEqual(self.presentation.state()['anim'], ANIM_WALK)
        self.assertEqual(self.presentation.state()['epoch_ms'], 2000)

        row_a = self.presentation.state()['row']
        self.presentation.update(True, False, 22, 2000 + 2 * walk_pace)
        # Native gate advances ONE frame and discards the remainder
        # (epoch restamps to now), never a carried multi-frame jump.
        self.assertEqual(self.presentation.state()['col'], 1)
        row_b = self.presentation.state()['row']
        self.assertNotEqual(row_a, row_b)
        self.assertEqual(self.presentation.state()['epoch_ms'],
                         2000 + 2 * walk_pace,
                         'advance restamps the epoch; row change alone '
                         'does not restart the phase')
        self.assertEqual(self.presentation.state()['col'], 1)

        # arriving back on the idle rows restarts from the mapped direction
        self.assertTrue(self.presentation.update(False, False,
                                                 row_a, 4000))
        self.assertEqual(self.presentation.state()['anim'], ANIM_IDLE)
        self.assertEqual(self.presentation.state()['epoch_ms'], 4000)
        self.assertLess(self.presentation.state()['row'], idle_rows)
        self.assertEqual(self.presentation.state()['rows'], idle_rows)
        self.assertEqual(self.presentation.state()['col'], 0)

    def test_changed_direction_selects_a_different_row_and_frame(self):
        walk_rows = self.presentation.geometry(ANIM_WALK)['rows']
        north = _heading_for_row(walk_rows, WALK_DIRECTIONS, 0)
        east = _heading_for_row(walk_rows, WALK_DIRECTIONS, walk_rows - 1)
        self.presentation.update(True, False, north, 500)
        north_frame = self.presentation.frame()
        north_state = self.presentation.state()
        self.assertTrue(self.presentation.update(True, False, east, 500))
        east_state = self.presentation.state()
        self.assertEqual(east_state['col'], north_state['col'])
        self.assertNotEqual(east_state['row'], north_state['row'])
        self.assertNotEqual(east_state['cell'], north_state['cell'])
        self.assertNotEqual(self.presentation.frame().tobytes(),
                            north_frame.tobytes())

    def test_idle_cycle_fun_transition(self):
        # FUN_1207dc60 idle cycle: wrap increments the loop counter;
        # past 3 loops a passing <0.7 roll switches stay -> fun
        # (sticky, counter reset); missing roll refuses.
        pace = self.presentation.geometry(ANIM_IDLE)['duration_ms']
        cols = self.presentation.geometry(ANIM_IDLE)['cols']
        tick = 1000
        self.presentation.update(False, False, 1, tick)

        def step(roll=None):
            nonlocal tick
            tick += pace + 1
            return self.presentation.update(False, False, 1, tick,
                                            idle_roll=roll)

        for _ in range(3 * cols):  # 3 wraps, no roll needed yet
            self.assertTrue(step())
        self.assertEqual(self.presentation.state()['idle_loops'], 3)
        for _ in range(cols - 1):
            step()
        with self.assertRaises(Exception):
            step()  # 4th wrap: roll required, none passed
        # The refused wrap still advanced the frame/counter in this
        # port; supply a failing roll on the next wrap: stays on
        # tb_stay, counter keeps counting.
        for _ in range(cols):
            step(roll=0.9)
        self.assertEqual(self.presentation.state()['anim'], ANIM_IDLE)
        for _ in range(cols):
            step(roll=0.5)
        state = self.presentation.state()
        self.assertEqual(state['anim'], 'tb_fun')
        self.assertTrue(state['fun_active'])
        self.assertEqual(state['idle_loops'], 0)
        self.assertEqual(state['col'], 0)
        # Moving clears the cycle; return-to-idle restarts at stay.
        self.presentation.update(True, False, 18, tick + 1000)
        self.assertFalse(self.presentation.state()['fun_active'])
        self.presentation.update(False, False, 1, tick + 2000)
        self.assertEqual(self.presentation.state()['anim'], ANIM_IDLE)

    def test_frozen_producer_is_detectable(self):
        """Unit mirror of the viewer ablation: a frozen producer stops moving."""
        self.presentation.update(True, False, 10, 7000)
        frozen = self.presentation.frame().tobytes()
        pace = self.presentation.geometry(ANIM_WALK)['duration_ms']
        cols = self.presentation.geometry(ANIM_WALK)['cols']
        changed = False
        for step in range(1, cols):
            live = self._producer()
            live.update(True, False, 10, 7000)
            self.assertTrue(live.update(True, False, 10,
                                        7000 + step * pace + 1))
            if live.frame().tobytes() != frozen:
                changed = True
        self.assertTrue(changed, 'a live producer must advance visibly')
        self.assertEqual(self.presentation.frame().tobytes(), frozen,
                         'a frozen producer repeats one frame')

    def test_active_vs_inactive_producer_under_identical_ticks(self):
        """Identical command + identical tick schedule, producer active vs not.

        The mover is deterministic given one admitted command and one absolute
        clock, so driving the real producer between advances must not change a
        single controller field, including the occupancy cell -> occupant
        VALUES (the earlier tuple-of-keys snapshot missed a changed occupant).
        Only the presentation output may differ: the active side feeds many
        distinct frames while the never-updated side keeps one. Mirrors the
        differential run and the viewer ablation.
        """
        schedule = list(range(1, 1501)) + [1500 + 71 * k for k in range(1, 61)]

        def drive(active):
            world = GroundMovement(use_native_occupancy=True,
                                   native_snapshot_id='iteration1006-northeast-detour-command')
            pres = self._producer()
            pres.update(world.moving, world.turning, world.heading, 0)
            # NE_CELL (76,77) screen point at the admitted camera origin.
            self.assertTrue(world.command_screen(742, 403, 0))
            states = [_mover_state(world)]
            frames = [hashlib.sha256(pres.frame().tobytes()).hexdigest()]
            turn_positions, turn_rows = set(), set()
            for now in schedule:
                world.advance(now)
                if active:
                    pres.update(world.moving, world.turning, world.heading,
                                world.tick_clock if world.tick_clock is not None else 0)
                    frames.append(hashlib.sha256(pres.frame().tobytes()).hexdigest())
                    if world.turning:
                        turn_positions.add(world.controlled.world_position)
                        turn_rows.add(pres.state()['row'])
                states.append(_mover_state(world))
            return states, frames, turn_positions, turn_rows

        active_states, active_frames, turn_positions, turn_rows = drive(True)
        inactive_states, inactive_frames, _, _ = drive(False)

        self.assertEqual(active_states, inactive_states,
                         'the producer must be observation-only on every tick')
        self.assertGreaterEqual(len(set(active_frames)), 2,
                                'a driven producer must feed many frames')
        self.assertEqual(len(set(inactive_frames)), 1,
                         'a never-updated producer keeps one frame')
        self.assertEqual(len(turn_positions), 1,
                         'turn-in-place must hold the world position')
        self.assertIn(8, turn_rows, 'the turn must reach the target facing row')

    # -- fail-explicit policy ---------------------------------------------
    def test_missing_or_invalid_resources_fail_explicitly(self):
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(CONTROLLED_ACTOR_BINDING).load(None, None)
        self.assertIn('needs both the scripts and the persons archive',
                      str(ctx.exception))
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(CONTROLLED_ACTOR_BINDING).load(self.pak,
                                                              _NoScriptPak())
        self.assertIn('person script', str(ctx.exception))
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(CONTROLLED_ACTOR_BINDING).load(_EmptyPak(),
                                                              self.scripts)
        self.assertIn('missing .pad descriptor', str(ctx.exception))
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(CONTROLLED_ACTOR_BINDING).load(_PadOnlyPak(self.pak),
                                                              self.scripts)
        self.assertIn('missing idle animation sheet', str(ctx.exception))
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(CONTROLLED_ACTOR_BINDING).load(_SwappedSheetPak(self.pak, OTHER_RES),
                                                              self.scripts)
        self.assertIn('geometry disagrees', str(ctx.exception))

        fresh = EntityPresentation(CONTROLLED_ACTOR_BINDING)
        with self.assertRaises(PresentationResourceError):
            fresh.update(False, False, 1, 0)
        with self.assertRaises(PresentationResourceError):
            fresh.frame()
        self.assertIn('no state yet', fresh.describe())

    # -- the binding itself ------------------------------------------------
    def test_the_producer_refuses_a_bare_resource_name(self):
        """The module no longer associates a family with the controlled entity."""
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(RES)
        self.assertIn('AppearanceBinding is required', str(ctx.exception))
        with self.assertRaises(PresentationResourceError):
            EntityPresentation(None)

    def test_the_binding_resolves_through_the_native_chain(self):
        resolved = resolve_appearance_binding(CONTROLLED_ACTOR_BINDING,
                                              self.scripts, self.pak)
        self.assertEqual(resolved['person_script'],
                         'scripts\\persons\\l0.p142_siger.scr')
        self.assertEqual(resolved['res_name'], 'L0.P1035_Siger')
        self.assertEqual(resolved['family'], RES)
        self.assertEqual(resolved['members']['pad']['member'],
                         'persons\\l0.p1035_siger\\l0.p1035_siger.pad')
        self.assertEqual(resolved['members']['idle']['member'],
                         'persons\\l0.p1035_siger\\animation\\tb_stay.csx')
        self.assertEqual(resolved['members']['walk']['member'],
                         'persons\\l0.p1035_siger\\animation\\tb_go.csx')
        for role in ('pad', 'idle', 'walk'):
            self.assertEqual(len(resolved['members'][role]['sha256']), 64)
            self.assertGreater(resolved['members'][role]['size'], 0)

    def test_a_mismatched_binding_is_rejected(self):
        """A binding whose chain resolves elsewhere is refused, not repaired."""
        wrong = AppearanceBinding(person_id=CONTROLLED_ACTOR_BINDING.person_id,
                                  res_name=OTHER_RES)
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(wrong).load(self.pak, self.scripts)
        self.assertIn('binding mismatch', str(ctx.exception))

    def test_an_absent_person_id_is_rejected(self):
        absent = AppearanceBinding(person_id='l0.p999_not_a_person',
                                   res_name=RES)
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(absent).load(self.pak, self.scripts)
        self.assertIn('person script', str(ctx.exception))

    def test_a_state_without_a_pad_record_is_rejected(self):
        """An anim with no sheet and no .pad record is rejected at load.

        (`cast` previously served here under the false premise that it
        carries no .pad record; flag 0x40 proven 2026-12-14 and `cast`
        now resolves — see test_cast_state_resolves_its_pad_record.)
        """
        bad = AppearanceBinding(person_id=CONTROLLED_ACTOR_BINDING.person_id,
                                res_name=RES, walk_state='bogus_anim')
        with self.assertRaises(PresentationResourceError) as ctx:
            EntityPresentation(bad).load(self.pak, self.scripts)
        self.assertIn('missing walk animation sheet', str(ctx.exception))

    def test_cast_state_resolves_its_pad_record(self):
        cast = AppearanceBinding(person_id=CONTROLLED_ACTOR_BINDING.person_id,
                                 res_name=RES, walk_state='cast')
        pres = EntityPresentation(cast).load(self.pak, self.scripts)
        self.assertEqual(pres.geometry('cast')['cols'], 12)
        self.assertEqual(pres.geometry('cast')['frame_w'], 80)

    def test_combat_sheets_preloaded_for_family(self):
        have = set(self.presentation.geometry())
        self.assertTrue({'cast', 'die', 'suffer', 'hits1'} <= have, have)

    def test_update_action_selects_combat_sheet(self):
        self.presentation.update(False, False, 1, 100, action='cast')
        self.assertEqual(self.presentation.state()['anim'], 'cast')
        with self.assertRaises(PresentationResourceError):
            self.presentation.update(False, False, 1, 200, action='hits0')

    def test_the_producer_publishes_its_binding_provenance(self):
        provenance = self.presentation.binding_provenance()
        self.assertTrue(provenance['resolved'])
        self.assertEqual(provenance['person_id'], 'l0.p142_siger')
        self.assertEqual(provenance['res_name'], 'L0.P1035_Siger')
        self.assertEqual(provenance['classification'], 'PORT_ONLY')
        self.assertEqual(len(provenance['chain']), 5)
        self.assertEqual(self.presentation.state()['binding']['family'], RES)

    # -- viewer composition ------------------------------------------------
    def test_movement_view_draws_the_presentation_frame_not_a_static_cutout(self):
        from PIL import Image
        player = _StubPlayer(60, 90)
        movement = _StubMovement(player)
        scene = _StubScene()
        static = Image.new('RGBA', (12, 12), (255, 0, 255, 255))

        self.presentation.update(False, False, 1, 900)
        sprite = self.presentation.frame()

        with_presentation = compose_movement_view(scene, movement, None,
                                                  scale=1,
                                                  presentation=self.presentation)
        # the sprite argument is ignored once a presentation is supplied
        self.assertEqual(
            compose_movement_view(scene, movement, static, scale=1,
                                  presentation=self.presentation).tobytes(),
            with_presentation.tobytes())
        without = compose_movement_view(scene, movement, static, scale=1)

        ax, ay = 60 - sprite.width // 2, 90 - sprite.height
        pixels = sprite.load()
        for y in range(sprite.height):
            for x in range(sprite.width):
                red, green, blue, alpha = pixels[x, y]
                if alpha == 0:
                    continue
                self.assertEqual(with_presentation.getpixel((ax + x, ay + y)),
                                 (red, green, blue),
                                 'presentation pixel %r not drawn at its '
                                 'feet anchor' % ((x, y),))
        sx, sy = 60 - static.width // 2, 90 - static.height
        self.assertEqual(without.getpixel((sx + 6, sy + 6)), (255, 0, 255),
                         'the static cutout path must be the one it replaces')
        self.assertNotEqual(with_presentation.tobytes(), without.tobytes())

        # a changed facing changes the composed frame
        rows = self.presentation.geometry(ANIM_WALK)['rows']
        self.presentation.update(True, False,
                                 _heading_for_row(rows, WALK_DIRECTIONS,
                                                  rows - 1), 900)
        self.assertNotEqual(
            compose_movement_view(scene, movement, None, scale=1,
                                  presentation=self.presentation).tobytes(),
            with_presentation.tobytes())


if __name__ == '__main__':
    unittest.main(verbosity=2)
