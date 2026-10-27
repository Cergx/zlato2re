"""Bounded L1_3 movement on the natively sampled traversal domain (RE-C062).

PORT_ONLY calculated mover: executes direct single-cell steps between cells the
native engine demonstrably occupied in adjacent samples in Iteration1262/1263's
bounded slot0 runs (entity 22). No NativeRouteWorld reuse (RL_5 provenance), no
planner, no occupancy model. Anything outside the sampled adjacency fails closed
without mutating session state.

Step arithmetic reuses the per-tick segment constants from
evidence/scenarios/slot1-rl5-movement.json as explicit PORT_ONLY cadence policy
(RL_5 provenance; L1_3 cadence unmeasured); cell geometry is the shared 12x9
mapping, verified exact for actor 22 ([3354,643] at [279,71]).
"""
from dataclasses import dataclass
import json
import math
from pathlib import Path

CELL_SIZE = (12, 9)

# Cells occupied in adjacent native samples, Iteration1262 (8 distinct) and
# Iteration1263 (15 distinct, 38 rows) live-run samples.json. Commanded-only
# starts (279,71),(280,71),(279,72) are joined actor positions, not traversed
# cells; they are ADMITTED entry points, explicitly labelled as such below.
SAMPLED_CELLS = frozenset({
    (282, 76), (283, 77), (284, 78), (285, 78), (285, 79), (286, 79), (287, 80),
    (281, 76), (281, 75), (280, 75), (279, 74), (279, 73), (278, 72), (278, 71),
    (280, 72),
    # Iteration1270 adaptive run: rally-continuation transit plus two
    # commanded+accepted returns. Entry into (291,86) unobserved (gap).
    (291, 86), (292, 86), (292, 87), (293, 88), (294, 88), (294, 89),
    (293, 89), (292, 89),
})
ADMITTED_ENTRY_CELLS = frozenset({
    (279, 71), (280, 71), (279, 72),
})
PROVEN_CELLS = SAMPLED_CELLS | ADMITTED_ENTRY_CELLS

# Adjacent-cell transitions observed in consecutive distinct native samples.
# Reverse directions are NOT claimed: the engine traversed each leg once, in the
# sampled direction. The (287,80)->(282,76) sample gap is a repositioning blind
# spot, not a traversed edge. Commanded-but-unrouted pairs are excluded.
SAMPLED_EDGES = frozenset({
    ((282, 76), (283, 77)), ((283, 77), (284, 78)),
    ((284, 78), (285, 78)), ((285, 78), (285, 79)),
    ((285, 79), (286, 79)), ((286, 79), (287, 80)),
    ((282, 76), (281, 76)), ((281, 76), (281, 75)),
    ((281, 75), (280, 75)), ((280, 75), (279, 74)),
    ((279, 74), (279, 73)), ((279, 73), (278, 72)),
    ((278, 72), (278, 71)),
    ((279, 73), (280, 72)), ((280, 72), (280, 71)),
    # Iteration1270: adjacent consecutive samples under live destinations.
    # (287,80)->(291,86) entry is an unsampled gap and is NOT claimed.
    ((291, 86), (292, 86)), ((292, 86), (292, 87)),
    ((292, 87), (293, 88)), ((293, 88), (294, 88)),
    ((294, 88), (294, 89)),
    ((294, 89), (293, 89)), ((293, 89), (292, 89)),
})
# Admitted command pairings: commanded in 1262/1263 with destination acceptance
# observed at least once ((278,71) accepted post-arrival; (280,71) accepted in
# 1262 retry). These are explicitly ADMITTED, not sampled traversals.
ADMITTED_EDGES = frozenset({
    ((279, 71), (280, 71)),
    ((287, 80), (278, 71)),
})
PROVEN_EDGES = SAMPLED_EDGES | ADMITTED_EDGES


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
