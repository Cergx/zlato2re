"""Native-supported RL_5 direct movement; GUI observation is recorded separately."""
import json
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(_ROOT, 'replay'))
from ground_movement import Entity, GroundMovement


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

    def test_unsupported_terrain_and_hud_do_not_issue_world_commands(self):
        world = GroundMovement()
        for x, y in ((0, 0), (1024, 331), (514, 720), (-1, 331)):
            with self.subTest(point=(x, y)):
                self.assertFalse(world.command_screen(x, y, 0))
                self.assertIsNone(world.destination)
                self.assertFalse(world.moving)
                self.assertEqual(world.controlled.world_position, (882, 733))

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


if __name__ == '__main__':
    unittest.main()
