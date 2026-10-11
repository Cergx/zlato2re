"""Native-supported RL_5 direct movement; GUI observation is recorded separately."""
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
                # Align processed actor ticks, not asynchronous input/frame latency.
                world.advance(sample['processed_clock_since_command_ms'] + 1)
                self.assertEqual(list(world.controlled.world_position), sample['world'])
                self.assertEqual(list(world.controlled.float_world), sample['float_world'])
        self.assertFalse(world.moving)
        self.assertEqual(world.controlled.world_position, (690, 625))


if __name__ == '__main__':
    unittest.main()
