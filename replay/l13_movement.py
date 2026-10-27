"""Bounded L1_3 movement on the native-proven traversed domain (RE-C062).

PORT_ONLY calculated mover: executes direct single-cell steps between cells the
native engine demonstrably traversed in Iteration1262/1263's bounded slot0 runs
(entity 22: [279,71] <-> ... <-> [287,80], 14 distinct cells). No NativeRouteWorld
reuse (RL_5 provenance), no planner, no occupancy model: the domain IS the proof.
Anything outside fails closed without mutating session state.

Step arithmetic reuses the proven per-tick segment constants from
evidence/scenarios/slot1-rl5-movement.json (profile step, tick cadence,
direction thresholds); cell geometry is the shared 12x9 mapping.
"""
from dataclasses import dataclass
import json
import math
from pathlib import Path

CELL_SIZE = (12, 9)

# Native-traversed cells, Iteration1263 live-run samples.json (38 rows), in order:
# (282,76)->(283,77)->(284,78)->(285,78)->(285,79)->(286,79)->(287,80) and
# (282,76)->(281,76)->(281,75)->(280,75)->(279,74)->(279,73)->(278,72)->(278,71),
# plus commanded starts (279,71),(280,71),(279,72) joined in both runs.
PROVEN_CELLS = frozenset({
    (279, 71), (280, 71), (279, 72),
    (282, 76), (283, 77), (284, 78), (285, 78), (285, 79), (286, 79), (287, 80),
    (281, 76), (281, 75), (280, 75), (279, 74), (279, 73), (278, 72), (278, 71),
})

# Step adjacency observed natively (8-neighborhood moves seen in traversal).
PROVEN_EDGES = frozenset({
    ((279, 71), (282, 76)), ((282, 76), (279, 71)),  # command/return pairing
    ((282, 76), (283, 77)), ((283, 77), (284, 78)),
    ((284, 78), (285, 78)), ((285, 78), (285, 79)),
    ((285, 79), (286, 79)), ((286, 79), (287, 80)),
    ((282, 76), (281, 76)), ((281, 76), (281, 75)),
    ((281, 75), (280, 75)), ((280, 75), (279, 74)),
    ((279, 74), (279, 73)), ((279, 73), (278, 72)),
    ((278, 72), (278, 71)),
    ((279, 71), (280, 71)), ((280, 71), (279, 71)),
    ((279, 71), (279, 72)), ((279, 72), (279, 71)),
    ((287, 80), (278, 71)), ((278, 71), (287, 80)),  # accepted long legs, both runs
})


def _load_timing():
    path = (Path(__file__).resolve().parents[1] / 'evidence' / 'scenarios'
            / 'slot1-rl5-movement.json')
    scenario = json.loads(path.read_text(encoding='utf-8'))['movement']
    return scenario


@dataclass
class L13Entity:
    entity_id: int
    float_world: tuple

    @property
    def world_position(self):
        return int(self.float_world[0]), int(self.float_world[1])


class L13Movement:
    """Minimal bounded stepper on the native-proven L1_3 domain.

    Contract: command(cell) accepts only proven cells reachable by a proven
    edge from the current cell; advance(now_ms) walks one accepted leg with
    the shared tick cadence; arrival clears state. Anything else fails closed
    (returns False, sets route_error, preserves prior motion/session).
    """

    def __init__(self, start_cell=(279, 71)):
        if start_cell not in PROVEN_CELLS:
            raise ValueError('start cell outside native-proven L1_3 domain')
        timing = _load_timing()
        self.walk_tick_ms = timing['tick_ms']
        self.idle_tick_ms = timing['command_timing']['idle_tick_ms']
        self.turn_tick_ms = timing['command_timing']['turn_tick_ms']
        self.tick_ms = self.idle_tick_ms
        self.profile_step = tuple(timing['profile_xy_step'])
        self.entity = L13Entity(
            22, (float(start_cell[0] * 12 + 6), float(start_cell[1] * 9 + 4)))
        self.current_cell = tuple(start_cell)
        self.destination = None
        self.route = ()
        self.route_index = 0
        self.moving = False
        self.velocity = (0.0, 0.0)
        self.route_error = None
        self._last_tick = None
        self._next_world = self.entity.float_world

    @property
    def controlled(self):
        return self.entity

    def command(self, cell, now_ms=0):
        cell = tuple(cell)
        if cell == self.current_cell:
            return True
        if cell not in PROVEN_CELLS:
            self.route_error = 'Target lies outside the native-proven L1_3 domain'
            return False
        if (self.current_cell, cell) not in PROVEN_EDGES:
            self.route_error = 'No natively traversed edge to this destination'
            return False
        leg = self._interpolate(self.current_cell, cell)
        if not leg:
            self.route_error = 'Degenerate leg with no displacement'
            return False
        if self._last_tick is None:
            self._last_tick = now_ms
        self.destination = cell
        self.route = tuple(leg)
        self.route_index = 0
        self.route_error = None
        self.moving = True
        self.tick_ms = self.walk_tick_ms
        self._step_velocity(cell)
        return True

    def _interpolate(self, src, dst):
        sx, sy = src[0] * 12 + 6, src[1] * 9 + 4
        dx, dy = dst[0] * 12 + 6 - sx, dst[1] * 9 + 4 - sy
        if not (dx or dy):
            return []
        steps = max(abs(dx), abs(dy))
        return [src, dst] if steps else []

    def _step_velocity(self, cell):
        tx, ty = cell[0] * 12 + 6, cell[1] * 9 + 4
        dx, dy = tx - self.entity.float_world[0], ty - self.entity.float_world[1]
        dist = math.hypot(dx, dy)
        if dist == 0:
            self.velocity = (0.0, 0.0)
            return
        step_x, step_y = self.profile_step
        speed = (abs(step_x) + abs(step_y)) / 2.0
        self.velocity = (dx / dist * speed, dy / dist * speed)
        self._next_world = (self.entity.float_world[0] + self.velocity[0],
                            self.entity.float_world[1] + self.velocity[1])

    def advance(self, now_ms):
        if not self.moving or self._last_tick is None:
            if self._last_tick is None:
                self._last_tick = now_ms
            return False
        changed = False
        while now_ms - self._last_tick > self.tick_ms:
            self._last_tick += self.tick_ms
            self.entity.float_world = self._next_world
            if self.destination is None:
                self.moving = False
                self.velocity = (0.0, 0.0)
                self.tick_ms = self.idle_tick_ms
                changed = True
                continue
            self._step_velocity(self.destination)
            arrived = (tuple(int(v // s) for v, s in
                             zip(self.entity.float_world, CELL_SIZE))
                       == self.destination)
            if arrived:
                self.entity.float_world = (
                    float(self.destination[0] * 12 + 6),
                    float(self.destination[1] * 9 + 4))
                self.current_cell = self.destination
                self.destination = None
                self.route = ()
                self.moving = False
                self.velocity = (0.0, 0.0)
                self.tick_ms = self.idle_tick_ms
            changed = True
        return changed

    @property
    def settled(self):
        return not self.moving and self.destination is None
