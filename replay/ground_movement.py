"""Executable slot1/RL_5 direct-segment movement, not the debug Player.

The scenario pins the native player-record/entity-ID join. Only captured
traversed cells are admitted as targets; no pathfinding, collision avoidance,
formation, actor animation or automatic camera following is implemented.
The 53ms clock, anisotropic profile, float32 steps and nearest segment-stop
rule come from the native action-4 consumer and controlled memory observation.
"""
from dataclasses import dataclass
import json
import math
from pathlib import Path
import struct


CELL_SIZE = (12, 9)


def _float32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


def load_scenario():
    path = Path(__file__).resolve().parents[1] / 'evidence' / 'scenarios' / 'slot1-rl5-movement.json'
    scenario = json.loads(path.read_text(encoding='utf-8'))['movement']
    reference = scenario['native_entity_reference']
    if (scenario['status'] != 'PROVEN_RUNTIME'
            or not scenario['cleanup_verified']
            or not scenario['protected_input_signatures_unchanged']
            or reference['player_index'] != scenario['party_slot']
            or reference['entity_id'] != scenario['controlled_entity_id']
            or scenario['client_selected_entity_id'] != scenario['controlled_entity_id']
            or scenario['native_command']['path_count'] != 1):
        raise ValueError('movement scenario lacks the verified native identity/direct-path contract')
    return scenario


@dataclass
class Entity:
    entity_id: int
    float_world: tuple

    @property
    def x(self):
        return int(self.float_world[0])

    @property
    def y(self):
        return int(self.float_world[1])

    @property
    def world_position(self):
        return self.x, self.y


class GroundMovement:
    """One registered controlled entity with an independent view origin."""

    def __init__(self):
        self.scenario = load_scenario()
        entity_id = self.scenario['controlled_entity_id']
        self.party = {self.scenario['party_slot']: entity_id}
        self.entities = {entity_id: Entity(entity_id, tuple(self.scenario['initial_world']))}
        self.selected_slot = self.scenario['party_slot']
        self.camera = tuple(self.scenario['camera_origin'])
        self.supported_cells = frozenset(map(tuple, self.scenario['supported_target_cells']))
        self.tick_ms = self.scenario['tick_ms']
        self.destination = None
        self.velocity = (0.0, 0.0)
        self.moving = False
        self._last_tick = 0
        self._next_world = self.controlled.float_world
        self._stop_world = self.controlled.world_position

    @property
    def controlled(self):
        # Native command dispatch resolves the player record's entity ID,
        # not the first actor, its appearance, or its order in a renderer list.
        return self.entities[self.party[self.selected_slot]]

    def screen_to_world(self, x, y):
        return x + self.camera[0], y + self.camera[1]

    def pan_camera(self, dx, dy):
        width, height = self.scenario['scene_size']
        view_width, view_height = self.scenario['viewport_extent']
        self.camera = (
            min(max(self.camera[0] + dx, 0), width - view_width),
            min(max(self.camera[1] + dy, 0), height - view_height))

    def command_screen(self, x, y, now_ms):
        width, height = self.scenario['viewport_extent']
        if not (0 <= x < width and 0 <= y < height):
            return False
        world_x, world_y = self.screen_to_world(x, y)
        target = world_x // CELL_SIZE[0], world_y // CELL_SIZE[1]
        if target not in self.supported_cells:
            return False
        self.advance(now_ms)
        entity = self.controlled
        self.destination = target
        target_world = target[0] * 12 + 6, target[1] * 9 + 4
        dx, dy = target_world[0] - entity.x, target_world[1] - entity.y
        if dx == 0 and dy == 0:
            self.moving = False
            self.velocity = (0.0, 0.0)
            return True
        # 14020444: normalized direction and the entity profile's weighted
        # horizontal/vertical per-tick step, stored through native float slots.
        weight_x = _float32(1 / (1 + dy * dy / (dx * dx))) if dx else 0.0
        weight_y = 1 - weight_x
        step_x, step_y = self.scenario['profile_xy_step']
        speed = _float32(step_x * weight_x + step_y * weight_y)
        self.velocity = (
            _float32(math.copysign(_float32(math.sqrt(weight_x)), dx) * speed),
            _float32(math.copysign(_float32(math.sqrt(weight_y)), dy) * speed))
        start = entity.float_world
        stop = []
        for origin, delta, velocity in zip(start, (dx, dy), self.velocity):
            if not delta:
                stop.append(int(origin))
            else:
                ratio = _float32(delta / velocity)
                steps = int(ratio + (0.5 if ratio > 0 else -0.5))  # 1400619C
                stop.append(int(origin + steps * velocity))
        self._stop_world = tuple(stop)
        self._next_world = tuple(_float32(p + v) for p, v in zip(start, self.velocity))
        self._last_tick = now_ms
        self.moving = True
        return True

    def advance(self, now_ms):
        changed = False
        # 14021060 uses a strict elapsed > interval test. Publish the old
        # float accumulator before adding another velocity step (14020260).
        while self.moving and now_ms - self._last_tick > self.tick_ms:
            self._last_tick += self.tick_ms
            previous = self.controlled.float_world
            before = sum((target - value) ** 2 for target, value in zip(self._stop_world, previous))
            after = sum((target - value) ** 2 for target, value in zip(self._stop_world, self._next_world))
            if before < after:
                # Native idle reset restores the previous float, rather than
                # snapping the accumulator to an invented exact cell center.
                self.moving = False
                self.velocity = (0.0, 0.0)
            else:
                self.controlled.float_world = self._next_world
                self._next_world = tuple(
                    _float32(p + v) for p, v in zip(self._next_world, self.velocity))
            changed = True
        return changed

    def status(self):
        return ('RL_5 controlled entity %d: world %s; destination %s; %s; '
                'camera %s (independent). Click an outlined captured-corridor cell. '
                'No pathfinding/collision/formation or automatic camera following.' % (
                    self.controlled.entity_id, self.controlled.world_position,
                    self.destination, 'moving' if self.moving else 'idle', self.camera))
