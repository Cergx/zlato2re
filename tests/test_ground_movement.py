"""Native-supported RL_5 movement and routes; actual GUI observation is separate."""
import json
import math
import os
import struct
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, 'replay'))
from ground_movement import (CombatMoveState, Entity, GroundMovement,
                             ParticipantWalker, drain_ap, load_scenario,
                             reach_limit, reach_status)
from ground_routes import NativeRouteWorld, UnsupportedRoute


class TestGroundMovement(unittest.TestCase):
    def test_command_moves_registered_entity_not_first_actor_and_arrives(self):
        world = GroundMovement()
        unrelated = Entity(2, (852.0, 635.0))
        world.entities = {2: unrelated, **world.entities}
        self.assertTrue(world.command_screen(514, 331, 0))
        self.assertEqual(world.destination, (57, 69))
        world.advance(53)
        self.assertEqual(world.controlled.world_position, (882, 733))
        world.advance(54)
        self.assertEqual(world.controlled.world_position, (882, 733))
        self.assertTrue(world.turning)
        world.advance(69)
        self.assertFalse(world.turning)
        world.advance(121)  # Two34ms turn ticks, then strict53ms walking.
        self.assertEqual(world.controlled.world_position, (882, 733))
        world.advance(122)
        self.assertEqual(world.controlled.world_position, (877, 730))
        world.advance(2200)
        self.assertEqual(world.controlled.entity_id, 1)
        self.assertEqual(world.controlled.world_position, (690, 625))
        self.assertEqual(world.controlled.float_world, (690.5253295898438, 625.2953491210938))
        self.assertFalse(world.moving)
        self.assertEqual(unrelated.world_position, (852, 635))
        self.assertEqual(world.camera, (176, 294))
        world.advance(10000)
        self.assertEqual(world.controlled.world_position, (690, 625))

    def test_camera_pan_changes_target_transform_not_entity_position(self):
        world = GroundMovement()
        initial = world.controlled.float_world
        world.pan_camera(0, 32)
        self.assertEqual(world.camera, (176, 326))
        self.assertEqual(world.controlled.float_world, initial)
        self.assertEqual(world.screen_to_world(514, 299), (690, 625))
        self.assertTrue(world.command_screen(514, 299, 0))
        world.advance(2200)
        self.assertEqual(world.controlled.world_position, (690, 625))
        self.assertEqual(world.camera, (176, 326))


    def test_port_only_camera_follow_clamps_and_preserves_movement_contract(self):
        with open(os.path.join(
                _ROOT, 'evidence', 'scenarios',
                'slot1-rl5-terrain-detours.json'), encoding='utf-8') as stream:
            capture = json.load(stream)
        sample = next(row for row in capture['route_observations']
                      if row['label'] == 'iteration759-occupancy-driven-detour')
        self.assertEqual(sample['occupancy_snapshot_id'],
                         'movement759-distinct-detour-command')
        followed = GroundMovement(use_native_occupancy=True)
        manual = GroundMovement(use_native_occupancy=True)
        target = tuple(sample['target_cell'])
        initial_pose = followed.controlled.float_world
        self.assertTrue(followed.set_camera_follow(True, 630))
        self.assertEqual(followed.camera, (176, 342))
        self.assertEqual(followed.controlled.float_world, initial_pose)
        self.assertTrue(followed.camera_follow_enabled)

        for movement in (followed, manual):
            wx, wy = target[0] * 12 + 6, target[1] * 9 + 4
            self.assertTrue(movement.command_screen(
                wx - movement.camera[0], wy - movement.camera[1], 0))
        self.assertEqual(
            [list(cell) for cell in followed.route],
            sample['native_route_buffer'])


        def movement_contract(movement):
            route_world = movement.route_world
            return (
                movement.controlled.float_world,
                movement.controlled.world_position,
                movement.current_cell, movement.next_cell,
                movement.destination, movement.velocity, movement.heading,
                movement.tick_ms, movement.moving, movement.turning,
                movement._turn_target, movement._turn_sign,
                movement._last_tick, movement._next_world, movement._stop_world,
                movement.route, movement.route_index,
                movement.intermediate_target, movement.route_retry,
                movement._cell_pending, movement.route_error,
                tuple(sorted(route_world.occupancy.items())),
                route_world.terrain, route_world.footprint,
                route_world.control_cell, route_world.ignored_entity_id,
                route_world.native_occupancy_enabled,
                route_world.frozen_occupancy_enabled)

        for now_ms in range(0, 8000, 16):
            followed.advance(now_ms)
            manual.advance(now_ms)
            followed.update_camera_follow(630)
            self.assertEqual(movement_contract(followed),
                             movement_contract(manual))
            if now_ms and not followed.moving and not manual.moving:
                break
        self.assertEqual(followed.destination, target)
        self.assertEqual(followed.current_cell, target)
        self.assertFalse(followed.moving)
        self.assertEqual(followed.controlled.float_world,
                         tuple(sample['native_arrival']['float_world']))
        self.assertEqual(followed.camera, (156, 321))
        self.assertEqual(manual.camera, (176, 294))
        self.assertEqual(followed.route_world.occupancy,
                         manual.route_world.occupancy)

        arrived_pose = followed.controlled.float_world
        followed.pan_camera(0, 16)
        self.assertFalse(followed.camera_follow_enabled)
        self.assertEqual(followed.controlled.float_world, arrived_pose)
        self.assertEqual(followed.camera, (156, 337))
        self.assertTrue(followed.set_camera_follow(True, 630))
        self.assertTrue(followed.camera_follow_enabled)
        self.assertEqual(followed.camera, (156, 321))

        edge = GroundMovement()
        edge.controlled.float_world = (10.0, 10.0)
        self.assertTrue(edge.set_camera_follow(True, 630))
        self.assertEqual(edge.camera, (0, 0))
        with self.assertRaises(ValueError):
            edge.update_camera_follow(721)

    def test_checkpoint_restore_preserves_idle_heading_and_camera_follow(self):
        snapshot = 'iteration1046-southwest-detour-command'
        movement = GroundMovement(
            use_native_occupancy=True, native_snapshot_id=snapshot)
        self.assertTrue(movement.set_camera_follow(True, 630))
        target = (59, 83)
        world_x, world_y = target[0] * 12 + 6, target[1] * 9 + 4
        self.assertTrue(movement.command_screen(
            world_x - movement.camera[0], world_y - movement.camera[1], 0))
        for now_ms in range(0, 8000, 16):
            movement.advance(now_ms)
            movement.update_camera_follow(630)
            if now_ms and not movement.moving and not movement.turning:
                break
        self.assertEqual(movement.current_cell, target)
        self.assertEqual(movement.heading, 4)
        self.assertTrue(movement.camera_follow_enabled)
        self.assertIn(movement.current_cell, movement.supported_cells)

        restored = GroundMovement(
            use_native_occupancy=True, native_snapshot_id=snapshot)
        restored.restore_position(
            movement.controlled.world_position, movement.controlled.float_world,
            movement.camera, movement.heading, movement.camera_follow_enabled)
        self.assertEqual(restored.controlled.world_position,
                         movement.controlled.world_position)
        self.assertEqual(restored.current_cell, target)
        self.assertEqual(restored.camera, movement.camera)
        self.assertEqual(restored.heading, 4)
        self.assertTrue(restored.camera_follow_enabled)
        self.assertFalse(restored.moving)
        self.assertFalse(restored.turning)

    def test_checkpoint_restore_rejects_unsupported_state_before_mutation(self):
        movement = GroundMovement()

        def live_state():
            return (movement.controlled.float_world, movement.camera,
                    movement.heading, movement.camera_follow_enabled,
                    movement.current_cell, movement.destination, movement.route,
                    movement.moving, movement.turning)

        initial = live_state()
        scene_width = movement.scenario['scene_size'][0]
        invalid_states = (
            ((0, 0), (0.0, 0.0), movement.camera, 1, False),
            (movement.controlled.world_position,
             movement.controlled.float_world, (scene_width, 0), 1, False),
            (movement.controlled.world_position,
             movement.controlled.float_world, movement.camera, 8, False),
            (movement.controlled.world_position,
             movement.controlled.float_world, movement.camera, 1, 1),
        )
        for args in invalid_states:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    movement.restore_position(*args)
                self.assertEqual(live_state(), initial)

    def test_unsupported_terrain_and_hud_do_not_issue_world_commands(self):
        world = GroundMovement()
        for x, y in ((0, 0), (1024, 331), (514, 720), (-1, 331)):
            with self.subTest(point=(x, y)):
                self.assertFalse(world.command_screen(x, y, 0))
                self.assertIsNone(world.destination)
                self.assertFalse(world.moving)
                self.assertEqual(world.controlled.world_position, (882, 733))


    def test_native_terrain_patch_calculates_direct_routes_and_arrivals(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-terrain-routing.json'), encoding='utf-8') as stream:
            native = json.load(stream)
        world = GroundMovement()
        for sample in native['direct_route_samples']:
            with self.subTest(sample=sample['label']):
                route = world.route_world.direct_route(
                    tuple(sample['start_cell']), tuple(sample['target_cell']))
                self.assertEqual([list(cell) for cell in route],
                                 sample['route_buffer'])

        for sample in native['direct_route_samples']:
            if 'arrived_float' not in sample or sample.get('retargeted_while_moving'):
                continue
            movement = GroundMovement()
            movement.controlled.float_world = tuple(sample['start_float'])
            movement._next_world = tuple(sample['start_float'])
            movement.current_cell = tuple(sample['start_cell'])
            movement.next_cell = tuple(sample['start_cell'])
            movement._stop_world = movement.controlled.world_position
            x, y = sample['target_cell']
            self.assertTrue(movement.command_screen(
                x * 12 + 6 - movement.camera[0],
                y * 9 + 4 - movement.camera[1], 0))
            movement.advance(30000)
            self.assertEqual(
                list(movement.controlled.float_world), sample['arrived_float'])
            self.assertEqual(
                list(movement.controlled.world_position), sample['arrived_position'])
            self.assertEqual(movement.camera, (176, 294))

        retarget = native['direct_route_samples'][1]
        moving = GroundMovement()
        moving.controlled.float_world = tuple(retarget['start_float'])
        moving._next_world = tuple(retarget['start_float'])
        moving.current_cell = tuple(retarget['start_cell'])
        moving.next_cell = tuple(retarget['start_cell'])
        moving._stop_world = moving.controlled.world_position
        moving.route = ((76, 84), (76, 84))
        moving.route_index = 1
        moving.destination = (76, 84)
        moving.heading = 20
        moving.tick_ms = moving.walk_tick_ms
        moving._last_tick = 100
        moving.moving = True
        before = moving.controlled.float_world, moving.tick_clock
        x, y = retarget['target_cell']
        self.assertTrue(moving.command_screen(
            x * 12 + 6 - moving.camera[0],
            y * 9 + 4 - moving.camera[1], 1000))
        self.assertEqual(moving.destination, tuple(retarget['target_cell']))
        self.assertEqual([list(cell) for cell in moving.route], retarget['route_buffer'])
        self.assertEqual((moving.controlled.float_world, moving.tick_clock), before)

    def test_native_terrain_rejects_blocked_destinations_and_unmatched_detours(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-terrain-routing.json'), encoding='utf-8') as stream:
            native = json.load(stream)
        blocked = GroundMovement()
        blocked_target = tuple(native['blocked_destination_control']['target_cell'])
        x, y = blocked_target
        self.assertFalse(blocked.command_screen(
            x * 12 + 6 - blocked.camera[0],
            y * 9 + 4 - blocked.camera[1], 0))
        self.assertIsNone(blocked.destination)
        self.assertFalse(blocked.moving)
        self.assertEqual(blocked.controlled.world_position, (882, 733))

        detour = GroundMovement()
        sample = native['observed_but_unsupported_detour']
        start, target = tuple(sample['start_cell']), tuple(sample['target_cell'])
        self.assertTrue(detour.route_world.terrain_clear(target))
        self.assertFalse(detour.route_world.visible(start, target, conservative=False))
        x, y = target
        self.assertFalse(detour.command_screen(
            x * 12 + 6 - detour.camera[0],
            y * 9 + 4 - detour.camera[1], 0))
        self.assertIsNone(detour.destination)
        self.assertFalse(detour.moving)
        self.assertEqual(detour.controlled.world_position, (882, 733))

    def test_normal_terrain_routing_excludes_frozen_occupancy_control(self):
        normal = GroundMovement()
        self.assertFalse(normal.route_world.frozen_occupancy_enabled)
        self.assertEqual(normal.route_world.occupancy, {})
        target = (58, 69)
        self.assertTrue(normal.command_screen(
            target[0] * 12 + 6 - normal.camera[0],
            target[1] * 9 + 4 - normal.camera[1], 0))
        self.assertEqual(list(normal.route), [(58, 69), (58, 69)])

        control = GroundMovement()
        self.assertTrue(control.set_route_control(True))
        self.assertTrue(control.route_world.frozen_occupancy_enabled)
        self.assertEqual(control.route_world.occupancy[control.route_world.control_cell], 3)

    def test_native_four_slice_route_is_observed_but_port_rejects_it(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-terrain-detours.json'), encoding='utf-8') as stream:
            evidence = json.load(stream)
        sample = next(
            item for item in evidence['route_observations']
            if item['label'] == (
                'iteration1131-north-monotone-single-axis-reversal'))
        self.assertEqual(
            sample['port_support'], 'UNSUPPORTED_BOUNDED_ROUTE_CLASS')
        start = tuple(sample['start_cell'])
        target = tuple(sample['target_cell'])
        world = NativeRouteWorld.load_native_occupancy(
            sample['occupancy_snapshot_id'])
        self.assertEqual(world.control_cell, start)
        self.assertIsNone(world.direct_route(start, target))
        native_route = world.plan(start, target)
        self.assertEqual([list(cell) for cell in native_route],
                         sample['native_route_buffer'])
        quadrants = (
            all(x <= start[0] and y <= start[1] for x, y in native_route),
            all(x >= start[0] and y <= start[1] for x, y in native_route),
            all(x <= start[0] and y >= start[1] for x, y in native_route),
            all(x >= start[0] and y >= start[1] for x, y in native_route),
        )
        self.assertFalse(any(quadrants))
        # Iteration1133's diagnostic consumer trace entered captured-occupied
        # [66,79] after the clear compression sample [66,80]. It is not native
        # collision evidence; this ordinary path must remain bounded below.
        self.assertTrue(world.visible(start, tuple(native_route[0]), conservative=False))
        self.assertEqual(world.obstacle((66, 80)), -1)
        self.assertEqual(world.obstacle((66, 79)), 2)
        with self.assertRaises(UnsupportedRoute):
            world.plan_bounded(start, target)

        movement = GroundMovement(
            use_native_occupancy=True,
            native_snapshot_id=sample['occupancy_snapshot_id'])
        # Restore the captured pose/timing and route buffer into represented fields.
        # Native path_count/path_cells has no GroundMovement counterpart.
        native_before = sample['native_precommand']
        start_world = tuple(native_before['position'])
        start_float = tuple(native_before['float_world'])
        movement.restore_position(
            start_world, start_float, movement.camera,
            native_before['heading'], False)
        movement.tick_ms = native_before['tick_ms']
        movement._last_tick = native_before['tick_clock']
        movement.destination = tuple(native_before['destination'])
        movement.velocity = tuple(native_before['velocity'])
        movement._next_world = tuple(native_before['next_float'])
        movement.route = tuple(tuple(cell) for cell in native_before['route_cells'])
        movement.route_index = native_before['route_remaining_index']
        movement.route_retry = native_before['route_retry']
        movement._cell_pending = bool(native_before['route_cell_transition_pending'])
        before = (
            movement.controlled.float_world, movement.controlled.world_position,
            movement.current_cell, movement.next_cell, movement.destination,
            movement.velocity, movement.tick_ms, movement.tick_clock,
            movement.heading, movement.moving, movement.turning,
            movement._turn_target, movement._turn_sign, movement._stop_world,
            movement._next_world, movement.route, movement.route_index,
            movement.intermediate_target, movement.route_retry,
            movement._cell_pending)
        self.assertFalse(movement.command_screen(
            target[0] * 12 + 6 - movement.camera[0],
            target[1] * 9 + 4 - movement.camera[1],
            native_before['global_clock']))
        self.assertEqual(before, (
            movement.controlled.float_world, movement.controlled.world_position,
            movement.current_cell, movement.next_cell, movement.destination,
            movement.velocity, movement.tick_ms, movement.tick_clock,
            movement.heading, movement.moving, movement.turning,
            movement._turn_target, movement._turn_sign, movement._stop_world,
            movement._next_world, movement.route, movement.route_index,
            movement.intermediate_target, movement.route_retry,
            movement._cell_pending))
        self.assertEqual(movement.controlled.world_position, start_world)

    def test_native_indirect_routes_use_captured_occupancy_and_calculate_arrivals(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-terrain-detours.json'), encoding='utf-8') as stream:
            evidence = json.load(stream)
        snapshots = {item['id']: item for item in evidence['occupancy_snapshots']}
        samples = [
            item for item in evidence['route_observations']
            if item.get('native_arrival')
            and snapshots[item['occupancy_snapshot_id']]['confidence'] == 'PROVEN_RUNTIME'
            and item.get('port_support') != 'UNSUPPORTED_BOUNDED_ROUTE_CLASS'
        ]
        for sample in samples:
            with self.subTest(route=sample['label']):
                native_world = NativeRouteWorld.load_native_occupancy(
                    sample['occupancy_snapshot_id'])
                self.assertTrue(native_world.native_occupancy_enabled)
                self.assertFalse(native_world.frozen_occupancy_enabled)
                start = tuple(sample['start_cell'])
                target = tuple(sample['target_cell'])
                route = native_world.plan_bounded(start, target)
                self.assertEqual([list(cell) for cell in route],
                                 sample['native_route_buffer'])

                movement = GroundMovement(use_native_occupancy=True)
                movement.route_world = native_world
                movement.supported_cells = native_world.target_cells
                movement.controlled.float_world = (
                    start[0] * 12 + 6, start[1] * 9 + 4)
                movement._next_world = movement.controlled.float_world
                movement.current_cell = start
                movement.next_cell = start
                movement._stop_world = movement.controlled.world_position
                self.assertEqual(native_world.control_cell, start)
                x, y = sample['target_cell']
                self.assertTrue(movement.command_screen(
                    x * 12 + 6 - movement.camera[0],
                    y * 9 + 4 - movement.camera[1], 0))
                self.assertEqual([list(cell) for cell in movement.route],
                                 sample['native_route_buffer'])
                intermediate_targets = [movement.intermediate_target]
                now = 0
                for _ in range(300):
                    now += movement.tick_ms + 1
                    movement.advance(now)
                    if movement.intermediate_target != intermediate_targets[-1]:
                        intermediate_targets.append(movement.intermediate_target)
                    if not movement.moving:
                        break
                self.assertFalse(movement.moving)
                self.assertEqual(intermediate_targets,
                                 [tuple(cell) for cell in sample['native_route_buffer'][:-1]])
                arrival = sample['native_arrival']
                self.assertEqual(list(movement.controlled.world_position),
                                 arrival['position'])
                self.assertEqual(list(movement.controlled.float_world),
                                 arrival['float_world'])
                self.assertEqual(movement.destination, tuple(sample['target_cell']))
                self.assertEqual(movement.camera, (176, 294))

        native_world = NativeRouteWorld.load_native_occupancy()
        with self.assertRaises(UnsupportedRoute):
            native_world.plan_bounded((73, 81), (53, 81))

    def test_native_northeast_indirect_detour_and_occupied_destination_control(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-terrain-detours.json'), encoding='utf-8') as stream:
            evidence = json.load(stream)
        sample = next(item for item in evidence['route_observations']
                      if item['label'] == 'iteration1006-northeast-indirect-detour')
        # One admitted captured frame, selected by explicit snapshot id.
        world = NativeRouteWorld.load_native_occupancy(sample['occupancy_snapshot_id'])
        start, target = tuple(sample['start_cell']), tuple(sample['target_cell'])
        self.assertTrue(target[0] > start[0] and target[1] < start[1])
        self.assertIsNone(world.direct_route(start, target))
        self.assertEqual([list(cell) for cell in world.plan_bounded(start, target)],
                         sample['native_route_buffer'])

        movement = GroundMovement(use_native_occupancy=True,
                                  native_snapshot_id=sample['occupancy_snapshot_id'])
        self.assertEqual(movement.route_world.control_cell, start)
        wx, wy = target[0] * 12 + 6, target[1] * 9 + 4
        self.assertTrue(movement.command_screen(
            wx - movement.camera[0], wy - movement.camera[1], 0))
        self.assertEqual([list(cell) for cell in movement.route],
                         sample['native_route_buffer'])
        now = 0
        for _ in range(3000):
            now += movement.tick_ms + 1
            movement.advance(now)
            if not movement.moving:
                break
        self.assertFalse(movement.moving)
        self.assertIsNone(movement.route_error)
        self.assertEqual(list(movement.controlled.world_position),
                         sample['native_arrival']['position'])
        self.assertEqual(list(movement.controlled.float_world),
                         sample['native_arrival']['float_world'])
        self.assertEqual(movement.heading, sample['native_arrival']['heading'])

        # A still-unknown occupied destination is rejected without moving.
        occupied = GroundMovement(
            use_native_occupancy=True,
            native_snapshot_id=sample['occupancy_snapshot_id'])
        occ_target = (77, 80)
        self.assertFalse(occupied.command_screen(
            occ_target[0] * 12 + 6 - occupied.camera[0],
            occ_target[1] * 9 + 4 - occupied.camera[1], 0))
        self.assertIsNone(occupied.destination)
        self.assertFalse(occupied.moving)

    def test_native_southwest_indirect_route_uses_exact_admitted_snapshot(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-terrain-detours.json'), encoding='utf-8') as stream:
            evidence = json.load(stream)
        sample = next(item for item in evidence['route_observations']
                      if item['label'] == 'iteration1046-southwest-indirect-detour')
        snapshot_id = sample['occupancy_snapshot_id']
        world = NativeRouteWorld.load_native_occupancy(snapshot_id)
        start, target = tuple(sample['start_cell']), tuple(sample['target_cell'])
        self.assertLess(target[0], start[0])
        self.assertGreater(target[1], start[1])
        self.assertIsNone(world.direct_route(start, target))
        self.assertEqual([list(cell) for cell in world.plan_bounded(start, target)],
                         sample['native_route_buffer'])

        movement = GroundMovement(use_native_occupancy=True,
                                  native_snapshot_id=snapshot_id)
        wx, wy = target[0] * 12 + 6, target[1] * 9 + 4
        self.assertTrue(movement.command_screen(
            wx - movement.camera[0], wy - movement.camera[1], 0))
        self.assertEqual([list(cell) for cell in movement.route],
                         sample['native_route_buffer'])
        intermediate_targets = [movement.intermediate_target]
        now = 0
        for _ in range(3000):
            now += movement.tick_ms + 1
            movement.advance(now)
            if movement.intermediate_target != intermediate_targets[-1]:
                intermediate_targets.append(movement.intermediate_target)
            if not movement.moving:
                break
        self.assertFalse(movement.moving)
        self.assertEqual(intermediate_targets,
                         [tuple(cell) for cell in sample['native_route_buffer'][:-1]])
        arrival = sample['native_arrival']
        self.assertEqual(list(movement.controlled.world_position),
                         arrival['position'])
        self.assertEqual(list(movement.controlled.float_world),
                         arrival['float_world'])
        self.assertEqual(movement.heading, arrival['heading'])


        rejected = GroundMovement(use_native_occupancy=True,
                                  native_snapshot_id=snapshot_id)
        before = (
            rejected.destination, rejected.route, rejected.route_index,
            rejected.route_retry, rejected.controlled.float_world,
            rejected.velocity, rejected.tick_clock, rejected.heading,
            rejected.moving, rejected.turning, rejected.intermediate_target,
            rejected.current_cell, rejected.next_cell, rejected._cell_pending,
            rejected.tick_ms, rejected.camera,
        )
        # A captured occupied destination rejects at the caller without mutation.
        unsupported = (61, 83)
        self.assertFalse(rejected.command_screen(
            unsupported[0] * 12 + 6 - rejected.camera[0],
            unsupported[1] * 9 + 4 - rejected.camera[1], 0))
        self.assertEqual((
            rejected.destination, rejected.route, rejected.route_index,
            rejected.route_retry, rejected.controlled.float_world,
            rejected.velocity, rejected.tick_clock, rejected.heading,
            rejected.moving, rejected.turning, rejected.intermediate_target,
            rejected.current_cell, rejected.next_cell, rejected._cell_pending,
            rejected.tick_ms, rejected.camera,
        ), before)

    def test_native_southeast_indirect_route_uses_exact_admitted_snapshot(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-terrain-detours.json'), encoding='utf-8') as stream:
            evidence = json.load(stream)
        sample = next(item for item in evidence['route_observations']
                      if item['label'] == 'iteration1123-southeast-indirect-detour')
        snapshot_id = sample['occupancy_snapshot_id']
        start, target = tuple(sample['start_cell']), tuple(sample['target_cell'])
        self.assertGreater(target[0], start[0])
        self.assertGreater(target[1], start[1])

        with self.assertRaisesRegex(ValueError, 'not unique'):
            NativeRouteWorld.load_native_occupancy(snapshot_id + '-missing')

        world = NativeRouteWorld.load_native_occupancy(snapshot_id)
        self.assertTrue(world.native_occupancy_enabled)
        self.assertEqual(world.control_cell, start)
        self.assertIsNone(world.direct_route(start, target))
        self.assertEqual([list(cell) for cell in world.plan_bounded(start, target)],
                         sample['native_route_buffer'])

        movement = GroundMovement(use_native_occupancy=True,
                                  native_snapshot_id=snapshot_id)
        self.assertEqual(movement.route_world.control_cell, start)
        self.assertIsNone(movement.route_world.direct_route(start, target))
        wx, wy = target[0] * 12 + 6, target[1] * 9 + 4
        self.assertTrue(movement.command_screen(
            wx - movement.camera[0], wy - movement.camera[1], 0))
        self.assertIsNone(movement.route_error)
        self.assertEqual([list(cell) for cell in movement.route],
                         sample['native_route_buffer'])
        intermediate_targets = [movement.intermediate_target]
        now = 0
        for _ in range(3000):
            now += movement.tick_ms + 1
            movement.advance(now)
            if movement.intermediate_target != intermediate_targets[-1]:
                intermediate_targets.append(movement.intermediate_target)
            if not movement.moving:
                break
        self.assertFalse(movement.moving)
        self.assertIsNone(movement.route_error)
        self.assertEqual(intermediate_targets,
                         [tuple(cell) for cell in sample['native_route_buffer'][:-1]])
        arrival = sample['native_arrival']
        self.assertEqual(list(movement.controlled.world_position),
                         arrival['position'])
        self.assertEqual(list(movement.controlled.float_world),
                         arrival['float_world'])
        self.assertEqual(movement.destination, tuple(sample['target_cell']))
        self.assertEqual(movement.heading, arrival['heading'])

    def test_native_bounded_planner_rejects_nonmonotonic_route(self):
        data = {
            'terrain_patch': {
                'bounds': [0, 0, 30, 30],
                'blocked_cells': [[12, y] for y in range(4, 30)],
            },
            'native_dimensions': [40, 40],
            'controlled_entity_id': 1,
        }
        world = NativeRouteWorld(data)
        start, target = (11, 10), (13, 11)
        route = world.plan(start, target)
        self.assertIsNotNone(route)
        self.assertTrue(any(y < start[1] for _, y in route))
        self.assertTrue(any(y > start[1] for _, y in route))
        with self.assertRaises(UnsupportedRoute):
            world.plan_bounded(start, target)

    def test_admitted_native_snapshot_default_is_the_retained_viewer_frame(self):
        default = GroundMovement(use_native_occupancy=True)
        self.assertIsNone(default.native_snapshot_id)
        self.assertEqual(default.route_world.control_cell, (73, 81))
        self.assertEqual(len(default.route_world.occupancy), 27)

        admitted = GroundMovement(
            use_native_occupancy=True,
            native_snapshot_id='iteration1006-northeast-detour-command')
        self.assertEqual(admitted.route_world.control_cell, (73, 81))
        self.assertEqual(len(admitted.route_world.occupancy), 18)
        self.assertTrue(admitted.set_route_control(True))
        self.assertTrue(admitted.route_world.frozen_occupancy_enabled)
        self.assertTrue(admitted.set_route_control(False))
        self.assertTrue(admitted.route_world.native_occupancy_enabled)
        self.assertEqual(len(admitted.route_world.occupancy), 18)

        with self.assertRaises(ValueError):
            GroundMovement(use_native_occupancy=True,
                           native_snapshot_id='not-a-captured-snapshot')

    def test_captured_native_occupancy_rejects_occupied_target_and_keeps_synthetic_control_separate(self):
        movement = GroundMovement(use_native_occupancy=True)
        self.assertTrue(movement.route_world.native_occupancy_enabled)
        self.assertFalse(movement.route_world.frozen_occupancy_enabled)
        occupied = (76, 69)
        self.assertFalse(movement.command_screen(
            occupied[0] * 12 + 6 - movement.camera[0],
            occupied[1] * 9 + 4 - movement.camera[1], 0))
        self.assertIsNone(movement.destination)
        self.assertFalse(movement.moving)
        self.assertTrue(movement.set_route_control(True))
        self.assertTrue(movement.route_world.frozen_occupancy_enabled)
        self.assertFalse(movement.route_world.native_occupancy_enabled)
        self.assertTrue(movement.set_route_control(False))
        self.assertTrue(movement.route_world.native_occupancy_enabled)

    def test_requested_short_destination_stops_before_captured_route_arrival(self):
        short = GroundMovement()
        captured = GroundMovement()
        # A different admitted cell exercises destination-derived velocity
        # and arrival; replaying the captured (57,69) route cannot satisfy it.
        self.assertTrue(short.command_screen(694, 430, 0))
        self.assertEqual(short.destination, (72, 80))
        self.assertTrue(captured.command_screen(514, 331, 0))
        now = short.tick_ms * 10 + 1
        short.advance(now)
        captured.advance(now)
        self.assertFalse(short.moving)
        self.assertEqual((short.controlled.x // 12, short.controlled.y // 9), (72, 80))
        self.assertTrue(captured.moving)
        self.assertNotEqual(short.controlled.world_position, captured.controlled.world_position)
        arrived = short.controlled.float_world
        short.advance(10000)
        self.assertEqual(short.controlled.float_world, arrived)

    def test_native_processed_ticks_match_world_and_float_positions(self):
        world = GroundMovement()
        self.assertTrue(world.command_screen(514, 331, 0))
        for sample in world.scenario['native_samples']:
            with self.subTest(native_clock=sample['processed_clock_since_command_ms']):
                # The old observation begins after the initial two34ms turn
                # ticks; align processed walking ticks, not input latency.
                world.advance(68 + sample['processed_clock_since_command_ms'] + 1)
                self.assertEqual(list(world.controlled.world_position), sample['world'])
                self.assertEqual(list(world.controlled.float_world), sample['float_world'])
        self.assertFalse(world.moving)
        self.assertEqual(world.controlled.world_position, (690, 625))

    def test_native_retarget_and_post_arrival_return_match_complete_direct_windows(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-repeated-movement.json'), encoding='utf-8') as stream:
            native = json.load(stream)
        for segment in native['segments']:
            world = GroundMovement()
            before = segment['before']
            # Seed one independent native checkpoint, not each captured step.
            world.controlled.float_world = tuple(before['float_world'])
            world.heading = before['heading']
            world.moving = before['action'] == 4
            world.tick_ms = before['tick_ms']
            world.destination = tuple(before['destination'])
            world.velocity = tuple(before['velocity'])
            world._next_world = tuple(before['next_float'])
            world._last_tick = before['tick_clock']
            x, y = segment['target']
            self.assertTrue(world.command_screen(
                x * 12 + 6 - world.camera[0], y * 9 + 4 - world.camera[1],
                segment['command_global_clock']))
            self.assertEqual(world.controlled.float_world, tuple(before['float_world']))
            self.assertEqual(world.tick_clock, before['tick_clock'])
            for sample in segment['samples']:
                with self.subTest(segment=segment['label'], clock=sample['tick_clock']):
                    world.advance(sample['tick_clock'] + 1)
                    self.assertEqual(list(world.controlled.world_position), sample['world'])
                    self.assertEqual(list(world.controlled.float_world), sample['float_world'])
                    self.assertEqual(list(world._next_world), sample['next_float'])
                    self.assertEqual(list(world.velocity), sample['velocity'])
                    self.assertEqual(world.heading, sample['heading'])
                    self.assertEqual(world.turning, sample['animation'] == 255)
                    self.assertEqual(world.moving, sample['action'] == 4)
                    self.assertEqual(world.tick_ms, sample['tick_ms'])
                    self.assertEqual(world.tick_clock, sample['tick_clock'])
                    self.assertEqual(list(world.destination), sample['destination'])
                    self.assertEqual(list(world._stop_world), sample['stop'])
            self.assertFalse(world.moving)
            self.assertEqual(world.camera, (176, 294))

    def test_idle_clock_phase_is_preserved_on_command_acceptance(self):
        world = GroundMovement()
        world.advance(0)
        world.advance(197)
        self.assertEqual(world.tick_clock, 142)
        self.assertTrue(world.command_screen(514, 331, 197))
        self.assertEqual(world.tick_clock, 142)
        world.advance(211)
        self.assertFalse(world.turning)
        self.assertEqual(world.controlled.world_position, (882, 733))
        world.advance(263)
        self.assertEqual(world.controlled.world_position, (882, 733))
        world.advance(264)
        self.assertEqual(world.controlled.world_position, (877, 730))

    def test_rejected_retarget_preserves_active_destination_and_motion(self):
        world = GroundMovement()
        world.command_screen(514, 331, 0)
        world.advance(300)
        before = (world.destination, world.controlled.float_world, world.velocity,
                  world.tick_clock, world.heading, world.moving)
        self.assertFalse(world.command_screen(0, 0, 430))
        self.assertEqual((world.destination, world.controlled.float_world, world.velocity,
                          world.tick_clock, world.heading, world.moving), before)
        world.advance(2500)
        self.assertEqual(world.controlled.world_position, (690, 625))

    def test_continuous_retarget_arrival_new_command_and_return_without_sample_replay(self):
        world = GroundMovement()
        world.scenario.pop('native_samples')
        world.scenario.pop('native_arrival')
        world.command_screen(514, 331, 0)
        world.advance(400)
        self.assertTrue(world.moving)
        intermediate = world.controlled.float_world
        clock = world.tick_clock
        self.assertTrue(world.command_screen(706, 439, 430))  #73,81
        self.assertEqual(world.controlled.float_world, intermediate)
        self.assertEqual(world.tick_clock, clock)
        world.advance(1400)
        self.assertFalse(world.moving)
        self.assertEqual((world.controlled.x // 12, world.controlled.y // 9), (73, 81))
        self.assertTrue(world.command_screen(646, 403, 1401))  #68,77
        world.advance(2500)
        self.assertFalse(world.moving)
        self.assertEqual((world.controlled.x // 12, world.controlled.y // 9), (68, 77))
        outward = world.controlled.float_world
        self.assertTrue(world.command_screen(706, 439, 2501))
        world.advance(4000)
        self.assertFalse(world.moving)
        self.assertEqual((world.controlled.x // 12, world.controlled.y // 9), (73, 81))
        self.assertNotEqual(world.controlled.float_world, outward)
        self.assertEqual(world.camera, (176, 294))

    def test_native_replan_and_cleared_return_match_independent_complete_windows(self):
        with open(os.path.join(_ROOT, 'evidence', 'scenarios',
                               'slot1-rl5-route-comparison.json'), encoding='utf-8') as stream:
            native = json.load(stream)
        for segment in native['segments']:
            world = GroundMovement()
            before = segment['before']
            world.controlled.float_world = tuple(before['float_world'])
            world.heading = before['heading']
            world.tick_ms = before['tick_ms']
            world._last_tick = before['tick_clock']
            self.assertTrue(world.set_route_control(segment['occupancy_control_enabled']))
            # One independent initial native checkpoint. Subsequent native
            # routes, positions and velocities are EXPECTED values only.
            x, y = segment['target']
            self.assertTrue(world.command_screen(
                x * 12 + 6 - world.camera[0], y * 9 + 4 - world.camera[1],
                segment['command_global_clock']))
            for sample in segment['samples']:
                with self.subTest(segment=segment['label'], clock=sample['tick_clock']):
                    world.advance(sample['tick_clock'] + 1)
                    self.assertEqual(list(world.controlled.world_position), sample['world'])
                    self.assertEqual(list(world.controlled.float_world), sample['float_world'])
                    self.assertEqual(list(world._next_world), sample['next_float'])
                    self.assertEqual(list(world.velocity), sample['velocity'])
                    self.assertEqual(list(world._stop_world), sample['stop'])
                    self.assertEqual(world.heading, sample['heading'])
                    self.assertEqual(world.tick_ms, sample['tick_ms'])
                    self.assertEqual(world.tick_clock, sample['tick_clock'])
                    self.assertEqual(world.turning, sample['animation'] == 255)
                    self.assertEqual(world.moving, sample['action'] == 4)
                    self.assertEqual(list(world.destination), sample['destination'])
                    self.assertEqual(list(world.current_cell), sample['current_cell'])
                    self.assertEqual(list(world.next_cell), sample['next_cell'])
                    self.assertEqual(world._cell_pending, sample['pending'])
                    self.assertEqual([list(cell) for cell in world.route], sample['route_cells'])
                    self.assertEqual(len(world.route) - 1, sample['last_index'])
                    self.assertEqual(len(world.route) - 1 - world.route_index,
                                     sample['remaining_index'])
                    self.assertEqual(world.route_retry, sample['retry'])
            self.assertFalse(world.moving)
            self.assertIsNone(world.route_error)
            self.assertEqual(world.camera, (176, 294))

    def test_native_occupancy_changes_computed_route_and_ignores_controlled_id(self):
        blocked, self_occupied = GroundMovement(), GroundMovement()
        for world in (blocked, self_occupied):
            # Removing legacy expected-position data cannot affect executable
            # route search, segment arithmetic or tick integration.
            world.scenario.pop('native_samples')
            world.scenario.pop('native_arrival')
            self.assertTrue(world.set_route_control(True))
        self_occupied.route_world.occupancy[self_occupied.route_world.control_cell] = 1
        for world in (blocked, self_occupied):
            self.assertTrue(world.command_screen(658, 412, 0))
            world.advance(122)
        self.assertEqual(blocked.destination, self_occupied.destination)
        self.assertEqual(blocked.intermediate_target, (72, 81))
        self.assertEqual(blocked.route_retry, 1)
        self.assertEqual(self_occupied.intermediate_target, (69, 78))
        self.assertEqual(self_occupied.route_retry, 0)
        self.assertNotEqual(blocked.controlled.float_world, self_occupied.controlled.float_world)
        blocked.advance(1000)
        self_occupied.advance(1000)
        self.assertFalse(blocked.moving)
        self.assertFalse(self_occupied.moving)
        self.assertEqual(blocked.current_cell, (69, 78))
        self.assertEqual(self_occupied.current_cell, (69, 78))

    def test_route_scope_rejects_unknown_world_and_unsafe_controls_without_moving_camera(self):
        world = GroundMovement()
        self.assertTrue(world.set_route_control(True))
        with self.assertRaises(UnsupportedRoute):
            world.route_world.clear((40, 50))  # Outside captured terrain and occupancy data.
        self.assertTrue(world.command_screen(658, 412, 0))
        world.advance(122)
        before = (world.destination, world.controlled.float_world, world.tick_clock)
        self.assertFalse(world.set_route_control(False))
        # (72,80)'s 3x3 footprint overlaps the occupied control cell.
        self.assertFalse(world.command_screen(694, 430, 123))
        self.assertEqual((world.destination, world.controlled.float_world, world.tick_clock), before)
        world.pan_camera(0, 32)
        self.assertEqual(world.controlled.float_world, before[1])
        world.advance(1000)
        arrived = world.controlled.float_world
        self.assertFalse(world.command_screen(706, 407, 1001))  # NE conservative route unsupported.
        self.assertEqual(world.controlled.float_world, arrived)
        self.assertTrue(world.set_route_control(False))
        self.assertTrue(world.command_screen(706, 407, 1001))
        world.advance(2500)
        self.assertFalse(world.moving)
        self.assertEqual(world.current_cell, (73, 81))
        self.assertNotEqual(world.controlled.float_world, arrived)
        self.assertEqual(world.camera, (176, 326))

    def test_follow_camera_moves_and_supports_a_post_movement_world_correct_command(self):
        """The Iteration1008 acceptance: follow moves the camera, then commands
        from the moved camera still resolve to the intended world cell."""
        def settle(movement, limit=8000):
            now = 0
            while movement.moving and now < limit:
                now += 16
                movement.advance(now)
                movement.update_camera_follow(630)
            self.assertFalse(movement.moving)
            return now

        def click_cell(movement, cell):
            wx, wy = cell[0] * 12 + 6, cell[1] * 9 + 4
            return movement.command_screen(
                wx - movement.camera[0], wy - movement.camera[1], 0)

        movement = GroundMovement(
            use_native_occupancy=True,
            native_snapshot_id='iteration1006-northeast-detour-command')
        self.assertFalse(movement.camera_follow_enabled)
        self.assertEqual(movement.camera, (176, 294))

        self.assertTrue(movement.set_camera_follow(True, 630))
        self.assertEqual(movement.camera, (176, 342))

        # The admitted north/east detour ends north of the scene clamp, so the
        # camera cannot move yet: that was the Iteration1007 limit.
        self.assertTrue(click_cell(movement, (76, 77)))
        self.assertEqual([list(cell) for cell in movement.route],
                         [[74, 78], [75, 77], [76, 77], [76, 77]])
        settle(movement)
        self.assertEqual(movement.current_cell, (76, 77))
        self.assertEqual(movement.camera, (176, 342))

        # A supported direct extension north drives the follow camera.
        self.assertTrue(click_cell(movement, (76, 68)))
        settle(movement)
        self.assertEqual(movement.current_cell, (76, 68))
        self.assertEqual(list(movement.controlled.float_world),
                         [918.70947265625, 617.557861328125])
        self.assertEqual(movement.camera, (176, 303))
        self.assertTrue(movement.camera_follow_enabled)

        # Same displayed screen point: the moved camera resolves the intended
        # world cell, while the stale pre-movement camera resolves another one.
        px = 78 * 12 + 6 - movement.camera[0]
        py = 68 * 9 + 4 - movement.camera[1]
        self.assertEqual(((px + movement.camera[0]) // 12,
                          (py + movement.camera[1]) // 9), (78, 68))
        self.assertEqual(((px + 176) // 12, (py + 342) // 9), (78, 72))

        self.assertTrue(movement.command_screen(px, py, 0))
        self.assertEqual(movement.destination, (78, 68))
        settle(movement)
        self.assertEqual(movement.current_cell, (78, 68))
        self.assertEqual(list(movement.controlled.world_position), [942, 616])
        self.assertEqual(movement.route_error, None)

        # Manual pan still disables the follow policy without moving the entity.
        pose = movement.controlled.float_world
        movement.pan_camera(0, 16)
        self.assertFalse(movement.camera_follow_enabled)
        self.assertEqual(movement.controlled.float_world, pose)


    def test_return_to_the_reached_destination_cell_stays_live_and_replans_nothing(self):
        """The retained C028 failure, exercised through the real producer chain.

        runs/iteration1009-presentation/observed-mover-assertion.txt records the
        south return (76,68)->(76,77) reaching world (918,697) = cell (76,77)
        and then raising a bare AssertionError out of the Tk movement tick,
        which left the world frozen with moving=True. The actor had already
        reached its destination cell, so the blocked prospective cell (76,78)
        lies beyond the destination: replanning there asks the planner for a
        route from the destination cell to itself, which has no walkable
        waypoint.

        This regression drives the same admitted snapshot and the same three
        commands, and requires:
          * the NE detour and north extension keep their native-backed results;
          * the return command completes with an honest arrival, no exception
            escaping into the consumer and no frozen moving=True world;
          * a subsequent valid command still moves and settles.
        """
        movement = GroundMovement(
            use_native_occupancy=True,
            native_snapshot_id='iteration1006-northeast-detour-command')
        now = 0

        def click(cell):
            nonlocal now
            wx, wy = cell[0] * 12 + 6, cell[1] * 9 + 4
            accepted = movement.command_screen(
                wx - movement.camera[0], wy - movement.camera[1], now)
            self.assertTrue(accepted, (cell, movement.route_error))
            while movement.moving and now < 20000:
                now += 16
                movement.advance(now)
                movement.update_camera_follow(630)
            self.assertFalse(movement.moving, (cell, movement.route_error))

        # (1) The already-supported north/east detour keeps its native oracle.
        click([76, 77])
        self.assertEqual(list(movement.controlled.float_world),
                         [915.74755859375, 697.521728515625])
        self.assertEqual(movement.heading, 6)
        self.assertIsNone(movement.route_error)

        # (2) The already-supported north extension keeps its native oracle.
        click([76, 68])
        self.assertEqual(list(movement.controlled.float_world),
                         [918.70947265625, 617.557861328125])
        self.assertIsNone(movement.route_error)

        # (3) The retained failing return: the actor reaches its destination
        # cell, whose prospective neighbour is occupied by another actor.
        # Nothing may escape into the consumer and the world must not freeze.
        click([76, 77])
        self.assertEqual(movement.current_cell, (76, 77))
        self.assertEqual(movement.next_cell, (76, 77))
        self.assertEqual(movement.destination, (76, 77))
        self.assertFalse(movement.moving)
        self.assertIsNone(movement.route_error)
        self.assertEqual(list(movement.controlled.world_position), [918, 697])

        # (4) A subsequent valid command is still usable, not merely free of
        # an exception: the actor moves again and settles.
        moved_from = movement.controlled.float_world
        click([76, 68])
        self.assertNotEqual(movement.controlled.float_world, moved_from)
        self.assertEqual(movement.current_cell, (76, 68))
        self.assertIsNone(movement.route_error)

    def test_a_route_from_a_cell_to_itself_has_no_walkable_waypoint(self):
        """The producer must not answer a self-route with a one-cell route."""
        world = NativeRouteWorld.load_native_occupancy(
            'iteration1006-northeast-detour-command')
        self.assertIsNone(world.plan((76, 77), (76, 77)))
        self.assertIsNone(world.plan_bounded((76, 77), (76, 77)))

    def test_a_zero_displacement_waypoint_fails_closed_as_an_unsupported_route(self):
        """A degenerate waypoint must fail closed, never abort the consumer."""
        movement = GroundMovement(
            use_native_occupancy=True,
            native_snapshot_id='iteration1006-northeast-detour-command')
        # The waypoint's cell centre is the entity's own integer position, so
        # the segment would have no displacement to walk.
        movement.route = (tuple(movement.current_cell),)
        movement.route_index = 0
        with self.assertRaises(UnsupportedRoute):
            movement._select_segment()
        self.assertIsNone(movement.route_error)

    def test_a_rejected_command_keeps_the_active_destination_float_and_clock(self):
        """A rejected retarget during active movement changes nothing."""
        movement = GroundMovement(
            use_native_occupancy=True,
            native_snapshot_id='iteration1006-northeast-detour-command')
        self.assertTrue(movement.command_screen(706, 439, 0))  # (73,81)
        movement.advance(300)
        before = (movement.destination, movement.controlled.float_world,
                  movement.velocity, movement.tick_clock, movement.heading,
                  movement.moving)
        self.assertFalse(movement.command_screen(0, 0, 430))
        self.assertEqual((movement.destination, movement.controlled.float_world,
                          movement.velocity, movement.tick_clock, movement.heading,
                          movement.moving), before)
        self.assertIsNotNone(movement.route_error)


    def test_native_occupied_retarget_refusal_preserves_active_route_and_allows_direct_retry(self):
        movement = GroundMovement(
            use_native_occupancy=True,
            native_snapshot_id='movement759-original-raw-command')

        def command(cell, now_ms):
            return movement.command_screen(
                cell[0] * 12 + 6 - movement.camera[0],
                cell[1] * 9 + 4 - movement.camera[1], now_ms)

        old_target = (57, 69)
        blocked_target = (76, 76)
        retry_target = (73, 81)
        self.assertEqual(movement.route_world.obstacle(blocked_target), 2)
        self.assertIsNone(movement.route_world.direct_route(
            movement.current_cell, blocked_target))

        self.assertTrue(command(old_target, 0))
        movement.advance(300)
        self.assertTrue(movement.moving)
        self.assertEqual(movement.destination, old_target)
        self.assertIsNone(movement.route_error)
        before = (
            movement.destination, movement.route, movement.route_index,
            movement.route_retry, movement.controlled.float_world,
            movement.velocity, movement.tick_clock, movement.heading,
            movement.moving, movement.turning, movement.intermediate_target,
            movement._turn_target, movement._turn_sign, movement.current_cell,
            movement.next_cell, movement._cell_pending, movement.tick_ms,
            movement.camera, movement.camera_follow_enabled,
            movement.controlled.world_position,
        )

        self.assertFalse(command(blocked_target, 300))
        after = (
            movement.destination, movement.route, movement.route_index,
            movement.route_retry, movement.controlled.float_world,
            movement.velocity, movement.tick_clock, movement.heading,
            movement.moving, movement.turning, movement.intermediate_target,
            movement._turn_target, movement._turn_sign, movement.current_cell,
            movement.next_cell, movement._cell_pending, movement.tick_ms,
            movement.camera, movement.camera_follow_enabled,
            movement.controlled.world_position,
        )
        self.assertEqual(after, before)
        self.assertIsNotNone(movement.route_error)

        movement.advance(353)
        self.assertTrue(movement.moving)
        self.assertEqual(movement.destination, old_target)
        self.assertEqual(movement.route, before[1])
        self.assertNotEqual(movement.controlled.float_world, before[4])
        retry_route = movement.route_world.direct_route(
            movement.current_cell, retry_target)
        self.assertIsNotNone(retry_route)
        before_retry = (
            movement.route, movement.controlled.float_world,
            movement.tick_clock)
        self.assertTrue(command(retry_target, 353))
        self.assertEqual(movement.destination, retry_target)
        self.assertNotEqual(movement.route, before_retry[0])
        self.assertEqual(movement.controlled.float_world, before_retry[1])
        self.assertEqual(movement.tick_clock, before_retry[2])
        self.assertIsNone(movement.route_error)

        now = 353
        for _ in range(3000):
            now += movement.tick_ms + 1
            movement.advance(now)
            if not movement.moving:
                break
        self.assertFalse(movement.moving)
        self.assertEqual(movement.destination, retry_target)
        self.assertEqual(movement.current_cell, retry_target)

class TestMoveApBudget(unittest.TestCase):
    """AP reach limit and drain (FUN_14021754 / FUN_1401b66c)."""

    def test_reach_limit_is_eight_ap_plus_eight(self):
        # asm 140217a6: leal 0x8(,%eax,8) with a nonzero budget flag;
        # the 500 default otherwise.
        self.assertEqual(reach_limit(15), 128)
        self.assertEqual(reach_limit(38), 312)
        self.assertEqual(reach_limit(0), 8)
        self.assertEqual(reach_limit(15, budgeted=False), 500)

    def test_drain_carries_remainder_between_commands(self):
        # live-run20: accumulator (+0x614) read before and after every
        # command; per-tick charge +0x618 = 5, so a diagonal step (3
        # executor ticks) charges 15 and a cardinal step (2 ticks) 10.
        # AP readouts 38 -> 37 -> [same-cell click] -> 33 -> 29 -> 25 ->
        # 22 -> 18 (evidence/combat-move-ap-20261216.json).
        ap, acc = 38, 0
        observed = []
        for charge in (15, 30, 30, 30, 30, 30):
            ap, acc, debit = drain_ap(ap, acc + charge)
            observed.append((ap, acc, debit))
        self.assertEqual(observed, [(37, 7, 1), (33, 5, 4), (29, 3, 4),
                                    (25, 1, 4), (22, 7, 3), (18, 5, 4)])

    def test_drain_clamps_at_zero_and_keeps_remainder(self):
        self.assertEqual(drain_ap(3, 44), (0, 4, 5))
        self.assertEqual(drain_ap(0, 7), (0, 7, 0))

    def test_native_ap_exhaustion_timeline(self):
        # live-run26 (drive26 = the exact live-run18 command sequence with
        # the AP/acc poller): the over-budget click ran from AP 15, acc 6
        # with +0x618 = 5 per tick and drained to AP 0, acc 1 after 23
        # charge events; the walk stopped there, the target became the stop
        # cell and the next turn restored AP 38, acc 0. 23 ticks cover 11.5
        # cardinal cells, so the 11 observed transitions never equal 11
        # charged cells - the exhaustion arithmetic needs the ticks.
        ap, acc = 15, 6
        events = 0
        while ap > 0:
            ap, acc, _ = drain_ap(ap, acc + 5)
            events += 1
        self.assertEqual((ap, acc, events), (0, 1, 23))

    def test_reach_readout_flags_only_routes_past_the_limit(self):
        self.assertEqual(reach_status(127, 15), 'ok')
        self.assertEqual(reach_status(129, 15), 'limit')
        self.assertEqual(reach_status(501, 15, budgeted=False), 'limit')

    @staticmethod
    def _run(world, ms=8000):
        for now_ms in range(0, ms, 16):
            world.advance(now_ms)
            if now_ms and not world.moving and not world.turning:
                return now_ms

    def test_combat_executor_charges_the_truncated_speed_two_ticks_per_cell(self):
        # Port executor on the supported RL_5 scenario. The charge per
        # published tick is trunc(f32(|velocity|)) (native +0x618);
        # a cardinal cell is two ticks, the drain keeps acc & 7. The scenario
        # profile step is 5.833 horizontal: the native charge is
        # trunc(f32(5.833)) = 5, which is what the native combat session read.
        world = GroundMovement()
        world.combat = CombatMoveState(ap=38, max_ap=38)
        self.assertTrue(world.command_screen(
            69 * 12 + 6 - world.camera[0], 81 * 9 + 4 - world.camera[1], 0))
        events = []
        previous = (world.combat.ap, world.combat.accumulator)
        for now_ms in range(0, 3000, 16):
            world.advance(now_ms)
            current = (world.combat.ap, world.combat.accumulator)
            if current != previous:
                events.append(current)
                previous = current
        self.assertEqual(events, [(38, 5), (37, 2), (37, 7), (36, 4),
                                  (35, 1), (35, 6), (34, 3), (33, 0)])
        self.assertEqual(world.current_cell, (69, 81))

    def test_combat_remainder_carries_into_the_next_command(self):
        world = GroundMovement()
        world.combat = CombatMoveState(ap=38, max_ap=38)
        self.assertTrue(world.command_screen(718, 448, 0))  # diagonal to (74,82)
        self._run(world)
        self.assertEqual((world.combat.ap, world.combat.accumulator), (37, 7))
        self.assertTrue(world.command_screen(694, 430, 0))  # diagonal back to (72,80)
        previous = (world.combat.ap, world.combat.accumulator)
        first = None
        for now_ms in range(0, 3000, 16):
            world.advance(now_ms)
            current = (world.combat.ap, world.combat.accumulator)
            if current != previous and first is None:
                first = current
                break
            previous = current
        self.assertEqual(first, (36, 4))  # 7 + 5 = 12 -> one debit, remainder 4

    def test_combat_ap_exhaustion_ends_turn_and_route_is_not_resumed(self):
        world = GroundMovement()
        world.combat = CombatMoveState(ap=1, max_ap=38)
        self.assertTrue(world.command_screen(718, 448, 0))  # diagonal to (74,82)
        self._run(world)
        self.assertEqual(world.combat.ap, 0)
        self.assertFalse(world.combat.turn_active)
        self.assertEqual(world.combat.stopped, 'ap-exhausted')
        self.assertEqual(world.destination, world.current_cell)
        self.assertFalse(world.moving)
        pose = world.controlled.float_world
        self.assertTrue(world.start_turn())
        self.assertEqual((world.combat.ap, world.combat.accumulator), (38, 0))
        self.assertIsNone(world.combat.stopped)
        world.advance(20000)
        self.assertEqual(world.controlled.float_world, pose)

    def test_combat_reach_readout_does_not_truncate_the_route(self):
        # live-run24 hit the 0x3d return four times mid-walk and live-run26
        # walked past the limit; the executed route is not cut by it.
        world = GroundMovement()
        world.combat = CombatMoveState(ap=15, max_ap=38, turn_active=False)
        self.assertTrue(world.command_screen(514, 331, 0))
        self.assertEqual(world.combat.reach, 'limit')
        self._run(world)
        self.assertEqual(world.current_cell, (57, 69))
        self.assertEqual(world.destination, (57, 69))
        # The gate is off: AP is not drained, but the charge still
        # accumulates (live-run37: acc grows while the gate is 0).
        self.assertEqual(world.combat.ap, 15)
        self.assertGreater(world.combat.accumulator, 0)

    def test_combat_refusal_keeps_state_and_retry_is_accepted(self):
        world = GroundMovement()
        world.combat = CombatMoveState(ap=20, max_ap=38)
        state = (world.controlled.float_world, world.destination, world.route,
                 world.combat.ap, world.combat.accumulator)
        self.assertFalse(world.command_screen(0, 0, 0))
        self.assertIsNotNone(world.route_error)
        self.assertEqual(state, (world.controlled.float_world,
                                  world.destination, world.route,
                                  world.combat.ap, world.combat.accumulator))
        self.assertTrue(world.command_screen(514, 331, 0))
        self.assertEqual(world.destination, (57, 69))

    def test_ordinary_walk_carries_no_combat_ap_state(self):
        # Primary live observation: ordinary-mode movement debits no AP; the
        # port's ordinary path has no AP bookkeeping at all.
        world = GroundMovement()
        self.assertIsNone(world.combat)
        self.assertTrue(world.command_screen(514, 331, 0))
        self._run(world)
        self.assertIsNone(world.combat)
        self.assertEqual(world.current_cell, (57, 69))


class TestIsolatedActorView(unittest.TestCase):
    """Per-actor map identity: one ignored id, isolated views, no mutation."""

    def test_snapshot_ignores_exactly_one_registered_actor(self):
        world = NativeRouteWorld.load_native_occupancy()
        # movement759: entity 1 is the capture's controlled actor at (73,81),
        # entity 3 stands at (65,74). The world ignores only id 1.
        self.assertEqual(world.ignored_entity_id, 1)
        self.assertTrue(world.clear((73, 81)))   # own footprint ignored
        self.assertFalse(world.clear((65, 74)))  # entity 3 blocks
        view = world.isolated_view({3: (65, 74)}, 3)
        self.assertFalse(view.clear((73, 81)))   # entity 1 blocks now
        self.assertTrue(view.clear((65, 74)))
        # A single ignored id cannot make both actors consistent: the
        # request to an occupied cell needs the destination admission.
        self.assertIsNone(world.plan_bounded((65, 74), (73, 81)))
        self.assertIsNone(view.plan_bounded((65, 74), (73, 81)))
        self.assertIsNone(world.plan((65, 74), (73, 81)))
        self.assertIsNotNone(view.plan_approach((65, 74), (73, 81)))

    def test_view_is_isolated_and_never_mutates_the_snapshot(self):
        world = NativeRouteWorld.load_native_occupancy()
        before = dict(world.occupancy)
        view = world.isolated_view({1: (63, 79), 3: (73, 81)}, 3)
        self.assertEqual(world.occupancy, before)
        self.assertEqual(world.ignored_entity_id, 1)
        self.assertEqual(view.ignored_entity_id, 3)
        self.assertEqual(view.occupancy[73, 81], 3)   # relocated, no duplicate
        self.assertEqual(view.occupancy[63, 78], 1)
        self.assertNotIn((73, 81), [cell for cell, eid in world.occupancy.items()
                                   if eid == 3])
        # Two views are independent of each other and of the base.
        other = world.isolated_view({1: (63, 79), 3: (73, 81)}, 1)
        self.assertEqual(other.ignored_entity_id, 1)
        self.assertEqual(view.ignored_entity_id, 3)
        self.assertEqual(world.occupancy, before)

    def test_relocated_footprint_may_not_duplicate_an_occupant(self):
        world = NativeRouteWorld.load_native_occupancy()
        # Entity 2 stands at (76,69); placing a participant on its footprint
        # is an explicit conflict, never a silent overwrite.
        with self.assertRaises(ValueError):
            world.isolated_view({1: (75, 70)}, 1)
        with self.assertRaises(ValueError):
            world.isolated_view({1: (73, 81)}, 2)  # ignored id not relocated

    def test_approach_admits_only_the_destination_occupant(self):
        world = NativeRouteWorld.load_native_occupancy()
        view = world.isolated_view({1: (63, 79), 3: (73, 81)}, 3)
        # plan keeps the hero-command refusal; plan_approach is the native
        # request to the target cell with its occupant admitted.
        self.assertIsNone(view.plan((73, 81), (63, 79)))
        route = view.plan_approach((73, 81), (63, 79))
        self.assertEqual(route[-1], (63, 79))
        # A terrain-blocked destination is refused (None); a cell outside
        # the captured patch is unknown, never a proven no-route.
        blocked = sorted(world.terrain)[0]
        self.assertIsNone(view.plan_approach((73, 81), blocked))
        with self.assertRaises(UnsupportedRoute):
            view.plan_approach((73, 81), (40, 40))


class TestParticipantWalker(unittest.TestCase):
    """The walker reuses GroundMovement's confirmed per-tick arithmetic."""

    def _walk(self, walker, limit=5000):
        cells = [tuple(walker.cell)]
        now = 0
        for _ in range(limit):
            now += walker.tick_ms + 1
            walker.advance(now)
            if tuple(walker.cell) != cells[-1]:
                cells.append(tuple(walker.cell))
            if not walker.moving and not getattr(walker, 'turning', False):
                break
        return cells

    def test_same_route_and_profile_publishes_the_hero_cell_sequence(self):
        scenario = load_scenario()
        movement = GroundMovement(use_native_occupancy=True)
        self.assertTrue(movement.command_cell((63, 79), 0))
        hero_cells = [tuple(movement.current_cell)]
        now = 0
        for _ in range(5000):
            now += movement.tick_ms + 1
            movement.advance(now)
            if tuple(movement.current_cell) != hero_cells[-1]:
                hero_cells.append(tuple(movement.current_cell))
            if not movement.moving and not movement.turning:
                break
        self.assertEqual(hero_cells[-1], (63, 79))
        walker = ParticipantWalker.at_cell(
            3, (73, 81),
            profile_xy_step=scenario['profile_xy_step'],
            walk_tick_ms=scenario['tick_ms'],
            idle_tick_ms=scenario['command_timing']['idle_tick_ms'],
            ap=20, max_ap=20)
        walker.command(movement.route, 0)
        self.assertEqual(self._walk(walker), hero_cells)
        self.assertEqual(walker.stopped, 'route-complete')
        self.assertLess(walker.ap, 20)  # ticks drained AP

    def test_explicit_profile_changes_the_pace_not_the_route(self):
        scenario = load_scenario()
        movement = GroundMovement(use_native_occupancy=True)
        self.assertTrue(movement.command_cell((63, 79), 0))
        hero_ticks = 0
        now = 0
        while movement.moving or movement.turning:
            now += movement.tick_ms + 1
            movement.advance(now)
            hero_ticks += 1
        walker = ParticipantWalker.at_cell(
            3, (73, 81), profile_xy_step=(1.0, 1.0), walk_tick_ms=53,
            idle_tick_ms=71, ap=20, max_ap=20)
        walker.command(movement.route, 0)
        cells = self._walk(walker)
        self.assertEqual(cells[-1], (63, 79))
        self.assertGreater(walker.steps, hero_ticks)  # slower explicit profile

    def test_ap_exhaustion_drops_the_route(self):
        walker = ParticipantWalker.at_cell(
            3, (73, 81), profile_xy_step=(5.0, 4.0), walk_tick_ms=53,
            idle_tick_ms=71, ap=1, max_ap=20)
        walker.command([(63, 79), (63, 79)], 0)
        self._walk(walker)
        self.assertEqual(walker.stopped, 'ap-exhausted')
        self.assertEqual(walker.ap, 0)
        self.assertFalse(walker.moving)

    def test_non_positive_intervals_are_refused_before_movement(self):
        # advance()'s loop advances last_tick by tick_ms: a zero or
        # negative interval never progresses (proven to hang under a
        # hard timeout in runs/main-integration-20261217/hang_repro.py).
        for walk, idle in ((0, 0), (53, 0), (0, 53), (-5, 53), (53, -5)):
            with self.assertRaises(ValueError):
                ParticipantWalker.at_cell(
                    3, (73, 81), profile_xy_step=(6.0, 4.0),
                    walk_tick_ms=walk, idle_tick_ms=idle, ap=20, max_ap=20)

    def test_begin_turn_resets_the_accumulator_once(self):
        # 140182c0 turn start: the carried remainder is zeroed and the AP
        # comes from the restored pool, whatever the walk did last turn.
        walker = ParticipantWalker.at_cell(
            3, (73, 81), profile_xy_step=(4.0, 3.0), walk_tick_ms=53,
            idle_tick_ms=53, ap=20, max_ap=20)
        walker.accumulator = 4
        walker.begin_turn(17)
        self.assertEqual(walker.accumulator, 0)
        self.assertEqual(walker.ap, 17)

    def test_command_restores_the_walk_tick_and_counts_its_ticks(self):
        walker = ParticipantWalker.at_cell(
            3, (73, 81), profile_xy_step=(4.0, 3.0), walk_tick_ms=53,
            idle_tick_ms=71, ap=20, max_ap=20)
        walker.command([(63, 79), (63, 79)], 0)
        walker.stop('in-range')
        self.assertEqual(walker.tick_ms, 71)
        walker.command([(63, 79), (63, 79)], walker.last_tick)
        self.assertEqual(walker.tick_ms, 53)   # the walk rate, not idle
        self.assertEqual(walker.command_steps, 0)
        now = walker.last_tick
        for _ in range(2):
            now += walker.tick_ms + 1
            walker.advance(now)
        self.assertEqual(walker.command_steps, 2)
        self.assertEqual(walker.steps, 2)

    def test_carried_remainder_changes_the_debit(self):
        # acc >> 3 is the AP debit: the same step costs one more AP when
        # the previous command left a remainder of 4.
        def one_tick(accumulator):
            walker = ParticipantWalker.at_cell(
                3, (73, 81), profile_xy_step=(4.0, 3.0), walk_tick_ms=53,
                idle_tick_ms=53, ap=20, max_ap=20)
            walker.accumulator = accumulator
            walker.command([(63, 79), (63, 79)], 0)
            length = struct.unpack(
                'f', struct.pack('f', math.hypot(*walker.velocity)))[0]
            cost = int(length)
            walker.advance(walker.tick_ms + 1)
            return cost, walker.ap, walker.accumulator

        cost, fresh_ap, fresh_acc = one_tick(0)
        _, carried_ap, carried_acc = one_tick(4)
        self.assertEqual(fresh_ap - carried_ap,
                         (4 + cost) // 8 - cost // 8)
        self.assertEqual(carried_acc, (4 + cost) % 8)
        self.assertEqual(fresh_acc, cost % 8)


class TestNativeMoveCost(unittest.TestCase):
    """The per-tick charge is the native arithmetic, not rounding.

    1401ff10-1401ff16 (FUN_1401fef8): the length is sqrt(vx^2+vy^2) in
    x87 and is STORED as binary32 at +0x158. 14020773-1402079b
    (FUN_14020444): the stored f32 is converted with RC=truncate
    (fldcw 0xc00, fistpll) and written to +0x618, which the tick adds to
    the accumulator (+0x614). So the port must truncate the
    binary32-rounded length; round-half-away differs whenever the
    fractional part is >= 0.5.
    """

    def test_horizontal_step_truncates(self):
        # The hero's own horizontal walk speed: round gives 6, the
        # native instruction sequence gives 5.
        from ground_movement import native_move_cost
        self.assertEqual(native_move_cost((5.833333492279053, 0.0)), 5)

    def test_axis_integer_velocities(self):
        from ground_movement import native_move_cost
        self.assertEqual(native_move_cost((6.0, 0.0)), 6)
        self.assertEqual(native_move_cost((0.0, 4.0)), 4)
        self.assertEqual(native_move_cost((0.0, 0.0)), 0)

    def test_diagonal_fractional_values(self):
        from ground_movement import native_move_cost
        # 45-degree syntheses of the two measured profiles: the (4,3)
        # profile gives 3.49999994 -> f32 3.5 -> 3, the (6,4) profile
        # gives 4.99999991 -> f32 5.0 -> 5.
        self.assertEqual(native_move_cost((2.47487377, 2.47487377)), 3)
        self.assertEqual(native_move_cost((3.53553388, 3.53553388)), 5)

    def test_integer_boundary_after_the_binary32_store(self):
        # vx is the largest f32 below 3: the double hypot is 4.99999986
        # (trunc 4) but the native stores it as f32 first, and 5.0f
        # truncates to 5. A port that truncates the double disagrees.
        from ground_movement import native_move_cost
        vx = struct.unpack('f', struct.pack('I', 0x403FFFFF))[0]
        self.assertLess(math.hypot(vx, 4.0), 5.0)
        self.assertEqual(native_move_cost((vx, 4.0)), 5)

    def test_one_walker_tick_charges_the_truncated_cost(self):
        walker = ParticipantWalker.at_cell(
            3, (73, 81), profile_xy_step=(5.833333492279053, 5.0),
            walk_tick_ms=53, idle_tick_ms=53, ap=20, max_ap=20)
        walker.command([(63, 81)], 0)   # horizontal: dy == 0
        walker.advance(walker.tick_ms + 1)
        self.assertEqual(math.hypot(*walker.velocity), 5.833333492279053)
        self.assertEqual(walker.accumulator, 5)

    def test_walker_sequence_debits_and_carries_the_remainder(self):
        walker = ParticipantWalker.at_cell(
            3, (73, 81), profile_xy_step=(5.833333492279053, 5.0),
            walk_tick_ms=53, idle_tick_ms=53, ap=20, max_ap=20)
        walker.command([(63, 81)], 0)
        trail = []
        now = 0
        for _ in range(3):
            now += walker.tick_ms + 1
            walker.advance(now)
            trail.append((walker.ap, walker.accumulator))
        # costs 5,5,5: accumulators 5,10,7 -> debits 0,1,0
        self.assertEqual(trail, [(20, 5), (19, 2), (19, 7)])

    def test_trajectory_is_independent_of_the_ap_when_sufficient(self):
        def cells(ap):
            walker = ParticipantWalker.at_cell(
                3, (73, 81), profile_xy_step=(6.0, 4.0), walk_tick_ms=53,
                idle_tick_ms=53, ap=ap, max_ap=ap)
            walker.command([(63, 79), (63, 79)], 0)
            out = [tuple(walker.cell)]
            now = 0
            for _ in range(5000):
                now += walker.tick_ms + 1
                walker.advance(now)
                if tuple(walker.cell) != out[-1]:
                    out.append(tuple(walker.cell))
                if not walker.moving:
                    break
            return out, walker.steps
        rich, rich_steps = cells(1_000_000)
        # The exact minimum AP for this route: the total native cost
        # (trunc(f32(length)) per tick) debits cost // 8.
        walker = ParticipantWalker.at_cell(
            3, (73, 81), profile_xy_step=(6.0, 4.0), walk_tick_ms=53,
            idle_tick_ms=53, ap=1_000_000, max_ap=1_000_000)
        walker.command([(63, 79), (63, 79)], 0)
        from ground_movement import native_move_cost
        total = 0
        now = 0
        while walker.moving:
            now += walker.tick_ms + 1
            walker.advance(now)
            total += native_move_cost(walker.velocity)
        tight, tight_steps = cells(total // 8)
        self.assertEqual(tight, rich)
        self.assertEqual(tight_steps, rich_steps)


class TestParticipantOccupancySync(unittest.TestCase):
    """The one current arrangement: save-bound participants in the world."""

    def test_sync_relocates_bound_footprints_and_keeps_other_occupants(self):
        world = GroundMovement(use_native_occupancy=True)
        route = world.route_world
        # A registered occupant outside the ternary participant domain.
        route.occupancy[(54, 64)] = 7
        placed = world.sync_participants(
            {'hero': (73, 81), 'zem': (70, 81), 'ilon': (73, 78)})
        self.assertEqual(placed, {'hero': (73, 81), 'zem': (70, 81),
                                  'ilon': (73, 78)})
        self.assertEqual(route.control_cell, (73, 81))
        per_id = {}
        for cell, occupant in route.occupancy.items():
            per_id.setdefault(occupant, []).append(cell)
        self.assertEqual(len(per_id[1]), 9)
        self.assertEqual(len(per_id[2]), 9)
        self.assertEqual(len(per_id[3]), 9)
        self.assertEqual(per_id[7], [(54, 64)])
        self.assertEqual(set(per_id[3]), {(73 + dx, 78 + dy)
                                          for dx in (-1, 0, 1)
                                          for dy in (-1, 0, 1)})
        # No stale cell of the captured frame survives for a participant.
        self.assertNotIn((76, 69), route.occupancy)
        self.assertNotIn((65, 74), route.occupancy)

    def test_sync_follows_the_executor_after_it_moved(self):
        world = GroundMovement(use_native_occupancy=True)
        self.assertTrue(world.command_cell((69, 86), 0))
        now = 0
        while world.moving or world.turning:
            now += 17
            world.advance(now)
        self.assertEqual(world.current_cell, (69, 86))
        world.sync_participants({'hero': (73, 81), 'zem': (70, 81),
                                 'ilon': (73, 78)})
        # The executor's actual cell wins over the saved start.
        self.assertEqual(world.route_world.control_cell, (69, 86))

    def test_sync_refusal_leaves_the_captured_occupancy_untouched(self):
        world = GroundMovement(use_native_occupancy=True)
        route = world.route_world
        before = dict(route.occupancy)
        control = route.control_cell
        with self.assertRaises(UnsupportedRoute):
            world.sync_participants({'hero': (73, 81), 'ilon': (53, 97)})
        self.assertEqual(route.occupancy, before)
        self.assertEqual(route.control_cell, control)
        # Overlap: Zemfira's footprint over Ilon's captured cells.
        with self.assertRaises(ValueError):
            world.sync_participants({'hero': (73, 81), 'zem': (65, 74),
                                     'ilon': (65, 74)})
        self.assertEqual(route.occupancy, before)
        with self.assertRaises(ValueError):
            world.sync_participants({'zem': (70.5, 81)})
        self.assertEqual(route.occupancy, before)


class TestRouteNativeCost(unittest.TestCase):
    def test_cost_matches_the_executed_walker_total(self):
        from ground_movement import route_native_cost
        start, route = (73, 78), ((72, 80), (71, 81))
        cost = route_native_cost(start, route, profile_xy_step=(3.0, 2.0),
                                 walk_tick_ms=53)
        walker = ParticipantWalker.at_cell(
            3, start, profile_xy_step=(3.0, 2.0), walk_tick_ms=53,
            idle_tick_ms=53, ap=1_000_000, max_ap=1_000_000)
        walker.command(route, 0)
        now = 0
        while walker.moving:
            now += walker.tick_ms + 1
            walker.advance(now)
        self.assertEqual(cost, walker.total_cost)
        self.assertGreater(cost, 0)
        # The AP debit of the same walk is the cost in drain units.
        self.assertEqual(walker.ap + (cost >> 3), 1_000_000)

if __name__ == '__main__':
    unittest.main()
