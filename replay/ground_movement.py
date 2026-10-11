"""Executable slot1/RL_5 direct-segment movement, not the debug Player.

The scenario pins the native player-record/entity-ID join. Only captured
traversed cells are admitted as targets; no pathfinding, collision avoidance,
formation, actor animation or automatic camera following is implemented.
The native clock, turn-before-walk phase, anisotropic profile, float32 steps
and nearest segment-stop rule come from the action-4 consumer and observation.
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
            or scenario['native_command']['path_count'] != 1
            or scenario['native_command']['path_cells'] != [
                scenario['native_command']['destination_cell']]):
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
        timing = self.scenario['command_timing']
        self.walk_tick_ms = self.scenario['tick_ms']
        self.idle_tick_ms = timing['idle_tick_ms']
        self.turn_tick_ms = timing['turn_tick_ms']
        self.tick_ms = self.idle_tick_ms
        self.heading = timing['initial_idle_heading']
        self.destination = None
        self.velocity = (0.0, 0.0)
        self.moving = False
        self.turning = False
        self._turn_target = None
        self._turn_sign = 0
        self._last_tick = None
        self._next_world = self.controlled.float_world
        self._stop_world = self.controlled.world_position

    @property
    def controlled(self):
        # Native command dispatch resolves the player record's entity ID,
        # not the first actor, its appearance, or its order in a renderer list.
        return self.entities[self.party[self.selected_slot]]

    @property
    def tick_clock(self):
        return self._last_tick

    def _direction_heading(self, x, y):
        # Exact 1402085C thresholds, not an invented atan2/16-sector rule.
        a, b, c, d = self.scenario['command_timing']['direction_thresholds']
        magnitude = abs(x)
        if magnitude > d:
            return 14 if x < 0 else 22
        if magnitude > c:
            return (15 if y > 0 else 13) if x < 0 else (21 if y > 0 else 23)
        if magnitude > b:
            return (16 if y > 0 else 12) if x < 0 else (20 if y > 0 else 24)
        if magnitude > a:
            return (17 if y > 0 else 11) if x < 0 else (19 if y > 0 else 25)
        return 18 if y > 0 else 10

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
        # 1401B504 consumes commands BEFORE ticking. Acceptance retains the
        # published float and processed clock; it does not advance the old
        # segment to input time or restart the timer.
        if self._last_tick is None:
            self._last_tick = now_ms
        entity = self.controlled
        if target == (entity.x // 12, entity.y // 9):
            return True  # 1401FF50 leaves an already-current cell unchanged.
        if not self.moving:
            self.heading = 10 + 2 * self.heading  # 14020E14 idle -> walk
        self.destination = target
        target_world = target[0] * 12 + 6, target[1] * 9 + 4
        dx, dy = target_world[0] - entity.x, target_world[1] - entity.y
        assert dx or dy  # A different cell cannot have the same integer center.
        # 14020444: normalized direction and the entity profile's weighted
        # horizontal/vertical per-tick step, stored through native float slots.
        # Preserve the native instruction order and observed binary32
        # arithmetic, including reciprocal/multiply before the denominator.
        # Rounding only the final expression differs by one velocity ULP on
        # the independently captured retarget and return directions.
        weight_x = (_float32(1 / _float32(
            1 + _float32(_float32(1 / _float32(dx * dx)) * _float32(dy * dy))))
            if dx else 0.0)
        weight_y = _float32(1 - weight_x)
        step_x, step_y = self.scenario['profile_xy_step']
        speed = _float32(_float32(step_x * weight_x) + _float32(step_y * weight_y))
        direction = (
            math.copysign(_float32(math.sqrt(weight_x)), dx),
            math.copysign(_float32(math.sqrt(weight_y)), dy))
        self.velocity = tuple(_float32(component * speed) for component in direction)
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
        self._turn_target = self._direction_heading(*direction)
        delta = self._turn_target - self.heading
        self.turning = delta != 0
        # Action16 first selects the default movement profile, then scales
        # its53ms clock to34ms. Half-turn ties take the wrapped direction.
        self._turn_sign = 1 if (delta > 0) == (abs(delta) < 8) else -1
        self.tick_ms = self.turn_tick_ms if self.turning else self.walk_tick_ms
        self.moving = True
        return True

    def advance(self, now_ms):
        if self._last_tick is None:
            self._last_tick = now_ms
            return False
        changed = False
        # 14021060 retains clock phase in idle and uses strict elapsed > tick.
        while now_ms - self._last_tick > self.tick_ms:
            self._last_tick += self.tick_ms
            if self.turning:
                if self.heading != self._turn_target:
                    self.heading = 10 + (self.heading - 10 + self._turn_sign) % 16
                else:
                    # 140201EC needs a separate completion tick, with no
                    # position publication on that tick.
                    self.turning = False
                    self.tick_ms = self.walk_tick_ms
                changed = True
                continue
            if not self.moving:
                continue
            previous = self.controlled.float_world
            before = sum((target - value) ** 2 for target, value in zip(self._stop_world, previous))
            after = sum((target - value) ** 2 for target, value in zip(self._stop_world, self._next_world))
            if before < after:
                # Native idle reset restores the previous float, rather than
                # snapping the accumulator to an invented exact cell center.
                self.moving = False
                self.velocity = (0.0, 0.0)
                self._next_world = previous
                self.tick_ms = self.idle_tick_ms
                self.heading = (0, 1, 1, 1, 2, 3, 3, 3, 4, 5, 5, 5, 6, 7, 7, 7)[
                    self.heading - 10]  # 14020E64 walk -> idle
            else:
                self.controlled.float_world = self._next_world
                self._next_world = tuple(
                    _float32(p + v) for p, v in zip(self._next_world, self.velocity))
            changed = True
        return changed

    def status(self):
        return ('RL_5 controlled entity %d: world %s; destination %s; %s; '
                'camera %s (independent). Click a corridor cell again to retarget or return. '
                'No pathfinding/collision/formation or automatic camera following.' % (
                    self.controlled.entity_id, self.controlled.world_position,
                    self.destination, 'turning' if self.turning else
                    ('moving' if self.moving else 'idle'), self.camera))
