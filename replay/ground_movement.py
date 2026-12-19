"""Executable slot1/RL_5 movement with bounded native terrain/occupancy routes.

Normal gameplay uses a captured native occupancy snapshot and supports direct
routes plus the recovered north/west, north/east, south/west, and south/east
monotonic indirect-route slices. Frozen synthetic occupancy remains a separate
optional control.
"""
from dataclasses import dataclass
import copy
import json
import math
from pathlib import Path
from ground_routes import NativeRouteWorld, UnsupportedRoute, _float32

CELL_SIZE = (12, 9)
REACH_UNIT = 8



def native_move_cost(velocity):
    """The per-tick movement cost (+0x618), with the native arithmetic.

    1401ff10-1401ff16 (FUN_1401fef8) computes sqrt(vx^2+vy^2) in x87 and
    STORES it as binary32 at +0x158. 14020773-1402079b (FUN_14020444)
    reloads that f32, sets RC=truncate (fldcw 0xc00) and converts with
    fistpll into +0x618; the tick adds +0x618 to the accumulator
    (+0x614, 14020301). So: round the length to binary32 first, then
    truncate toward zero. Rounding the double instead differs whenever
    the fractional part is >= 0.5 or the f32 store crosses an integer.
    The x87 chain is 80-bit; the port's double hypot is the closest
    double approximation, and the f32 store it then rounds is exact for
    every case the tests pin.
    The +0x618 store is itself gated by the world query at 1402076f
    (DAT_14088dc4 vtable+0x14): when it returns 0 the store is
    skipped and the tick charges the STALE +0x618. That mode is not
    modeled here - offline its trigger is unknown (boundary).
    """
    length = _float32(math.hypot(*velocity))
    return int(length)   # fistpll with RC=truncate; length >= 0



def reach_limit(ap, budgeted=True):
    """Pre-move reach limit in world-distance units (FUN_14021754).

    The command-time simulation walks the planned route with the native
    velocity and a truncated running distance; when the distance reaches
    this limit the function returns 0x3d and stores it at actor+0x5a0.
    Assembly 140217a6: leal 0x8(,%eax,8) = 8*AP+8 when the caller passes a
    nonzero budget flag; the default is 500. The return is a READOUT: the
    executed route is not cut by it - live-run24 hit it four times while the
    far-east walk continued to AP exhaustion, and live-run26 walked past it
    (12 transitions at AP 15 = 144 units > 128). The executor stops on AP
    exhaustion or the end of the route, not on this value.
    """
    return REACH_UNIT * ap + REACH_UNIT if budgeted else 500


def reach_status(route_length, ap, budgeted=True):
    """Command-time reach readout for a planned route length (world units)."""
    return 'limit' if route_length > reach_limit(ap, budgeted) else 'ok'


@dataclass
class CombatMoveState:
    """Hero combat-turn AP state carried across movement commands.

    Charge: one event per executed movement tick (+0x614 += +0x618,
    +0x618 = trunc(f32(speed magnitude)), native_move_cost). Drain
    (FUN_1401b66c): AP -= acc >> 3 with
    the low three bits carried, only while the turn is active. AP 0 ends the
    turn: the route is dropped and the target becomes the current cell
    (FUN_14017298). ``reach`` records the command-time readout only.
    """
    ap: int
    max_ap: int
    accumulator: int = 0
    turn_active: bool = True
    reach: str = 'ok'
    stopped: str | None = None


@dataclass(frozen=True)
class SegmentStep:
    """One route segment's native 14020444 result."""
    velocity: tuple
    direction: tuple
    stop_world: tuple
    next_world: tuple
    next_cell: tuple


def segment_step(start_float, target, profile_xy_step):
    """Native 14020444 segment math, extracted from GroundMovement.

    Normalized direction and the entity profile's weighted horizontal/
    vertical per-tick step, the stop point (rounded steps at the native
    instruction order) and the next float/cell. The hero's heading/turn
    animation stays in GroundMovement; a non-hero participant reuses this
    with its own explicit profile.
    """
    target_world = (target[0] * CELL_SIZE[0] + 6, target[1] * CELL_SIZE[1] + 4)
    dx = target_world[0] - int(start_float[0])
    dy = target_world[1] - int(start_float[1])
    if not (dx or dy):
        # The waypoint's cell centre is the entity's own integer position,
        # so the segment has no displacement to walk. That is a degenerate
        # producer result, not a route to execute: it fails closed through
        # the module's explicit bounded error contract instead of aborting
        # the consumer with an internal assertion.
        raise UnsupportedRoute(
            'route waypoint has no displacement from the current cell')
    # Preserve the native instruction order and observed binary32
    # arithmetic, including reciprocal/multiply before the denominator.
    # Rounding only the final expression differs by one velocity ULP on
    # the independently captured retarget and return directions.
    weight_x = (_float32(1 / _float32(
        1 + _float32(_float32(1 / _float32(dx * dx)) * _float32(dy * dy))))
        if dx else 0.0)
    weight_y = _float32(1 - weight_x)
    step_x, step_y = profile_xy_step
    speed = _float32(_float32(step_x * weight_x) + _float32(step_y * weight_y))
    direction = (
        math.copysign(_float32(math.sqrt(weight_x)), dx),
        math.copysign(_float32(math.sqrt(weight_y)), dy))
    velocity = tuple(_float32(component * speed) for component in direction)
    stop = []
    for origin, delta, step in zip(start_float, (dx, dy), velocity):
        if not delta:
            stop.append(int(origin))
        else:
            ratio = _float32(delta / step)
            steps = int(ratio + (0.5 if ratio > 0 else -0.5))  # 1400619C
            stop.append(int(origin + steps * step))
    next_world = tuple(_float32(p + v) for p, v in zip(start_float, velocity))
    next_cell = tuple(int(v / s) for v, s in zip(next_world, CELL_SIZE))
    return SegmentStep(velocity, direction, tuple(stop), next_world, next_cell)


def drain_ap(ap, accumulator):
    """One native AP drain (FUN_1401b66c, called from the actor tick).

    The movement accumulator (+0x614) is fed by each executed step's
    path cost (+0x618, assigned in FUN_14020444); the tick debits
    accumulator>>3 from AP, clamps at zero and keeps the low three bits
    for the next drain. Returns (ap, accumulator, debit).
    """
    debit = accumulator >> 3
    return max(ap - debit, 0), accumulator - debit * 8, debit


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
            or scenario['native_command']['route_initialized'] != 1
            or scenario['native_command']['observed_route_prefix'] != [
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


def validate_arrangement(world, bound):
    """The ONE placement rule: (pending, placed, problem) for one arrangement.

    ``bound`` maps participant entity ids to grid cells (hero 1, zem 2,
    ilon 3). Every bound participant's whole footprint must stay on the
    captured patch and off terrain, and the bound footprints must not
    overlap any other registered occupant. The captured occupancy is never
    written here; ``problem`` carries the exact reason (kind patch/terrain/
    overlap) for both the raising sync and the read-only pre-checks, which
    reuse this rule with their own candidate arrangement.
    """
    for entity_id, cell in bound.items():
        if not world.known(cell):
            return None, None, {
                'kind': 'patch', 'participant': entity_id,
                'cell': tuple(cell), 'point': tuple(cell),
                'reason': 'participant %d cell %s is outside the captured '
                          'occupancy patch' % (entity_id, cell)}
        for dx, dy in world.footprint:
            point = (cell[0] + dx, cell[1] + dy)
            if not world.known(point):
                return None, None, {
                    'kind': 'patch', 'participant': entity_id,
                    'cell': tuple(cell), 'point': point,
                    'reason': 'participant %d footprint at %s leaves the '
                              'captured occupancy patch'
                              % (entity_id, cell)}
            if point in world.terrain:
                return None, None, {
                    'kind': 'terrain', 'participant': entity_id,
                    'cell': tuple(cell), 'point': point,
                    'reason': 'participant %d footprint at %s is blocked '
                              'terrain' % (entity_id, cell)}
    pending = {cell: occupant for cell, occupant in world.occupancy.items()
               if occupant not in bound}
    placed = {}
    for entity_id, cell in bound.items():
        for dx, dy in world.footprint:
            point = (cell[0] + dx, cell[1] + dy)
            other = pending.get(point)
            if other is not None:
                return None, None, {
                    'kind': 'overlap', 'participant': entity_id,
                    'cell': tuple(cell), 'point': point, 'other': other,
                    'reason': 'participant %d footprint at %s overlaps '
                              'occupant %d' % (entity_id, cell, other)}
            pending[point] = entity_id
        placed[entity_id] = cell
    return pending, placed, None


class GroundMovement:
    """One registered entity with a separate, optionally tracked view origin."""

    def __init__(self, use_native_occupancy=False, native_snapshot_id=None):
        self.scenario = load_scenario()
        self.use_native_occupancy = use_native_occupancy
        # None keeps the default admitted viewer occupancy; an explicit id
        # admits another raw captured command-time frame (e.g. Iteration1123's
        # southeast detour) with an explicit label.
        self.native_snapshot_id = native_snapshot_id
        entity_id = self.scenario['controlled_entity_id']
        self.party = {self.scenario['party_slot']: entity_id}
        self.entities = {entity_id: Entity(entity_id, tuple(self.scenario['initial_world']))}
        self.selected_slot = self.scenario['party_slot']
        self.camera = tuple(self.scenario['camera_origin'])
        self.camera_follow_enabled = False
        self.route_world = (
            NativeRouteWorld.load_native_occupancy(native_snapshot_id)
            if use_native_occupancy else NativeRouteWorld.load())
        self.supported_cells = self.route_world.target_cells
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
        # Pure counter of processed ticks (each while-loop turn of advance):
        # the walk presentation reads the executor's own tick count, never
        # refresh counts or wall-clock frame time.
        self.processed_ticks = 0
        # Published walking steps only: a turn tick and the turning-clear
        # tick advance processed_ticks but never publish a step.
        self.published_steps = 0
        self._next_world = self.controlled.float_world
        self._stop_world = self.controlled.world_position
        self.route = ()
        self.route_index = 0
        self.intermediate_target = None
        self.route_retry = 0
        self.current_cell = tuple(v // s for v, s in zip(
            self.controlled.world_position, CELL_SIZE))
        self.next_cell = self.current_cell
        self._cell_pending = False
        self.route_error = None
        self.combat = None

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
        self.camera_follow_enabled = False
        width, height = self.scenario['scene_size']
        view_width, view_height = self.scenario['viewport_extent']
        self.camera = (
            min(max(self.camera[0] + dx, 0), width - view_width),
            min(max(self.camera[1] + dy, 0), height - view_height))

    def restore_position(self, world_position, float_world, camera, heading,
                         camera_follow_enabled):
        """Restore one supported settled PORT_ONLY movement state.

        Validation precedes mutation. Position, fractional accumulator,
        admitted terrain and camera bounds must agree. Settled heading and
        camera-follow mode are preserved; pending movement is cleared, so
        ordinary commands resume normally.
        """
        if (not isinstance(world_position, (list, tuple))
                or len(world_position) != 2
                or any(type(value) is not int for value in world_position)):
            raise ValueError('restored world position must be an integer pair')
        if (not isinstance(float_world, (list, tuple))
                or len(float_world) != 2
                or any(type(value) not in (int, float)
                       or isinstance(value, float) and not math.isfinite(value)
                       for value in float_world)):
            raise ValueError('restored float world position must be a finite pair')
        if (not isinstance(camera, (list, tuple)) or len(camera) != 2
                or any(type(value) is not int for value in camera)):
            raise ValueError('restored camera must be an integer pair')
        if type(heading) is not int or not 0 <= heading <= 7:
            raise ValueError('restored heading must be a supported idle direction')
        if type(camera_follow_enabled) is not bool:
            raise ValueError('restored camera-follow mode must be a boolean')

        world_position = tuple(world_position)
        float_world = tuple(float(value) for value in float_world)
        camera = tuple(camera)
        if tuple(int(value) for value in float_world) != world_position:
            raise ValueError('restored float world position disagrees with world position')
        x, y = world_position
        scene_width, scene_height = self.scenario['scene_size']
        if not (0 <= x < scene_width and 0 <= y < scene_height
                and 0 <= float_world[0] < scene_width
                and 0 <= float_world[1] < scene_height):
            raise ValueError('restored world position is outside RL_5 scene bounds')
        cell = tuple(v // size for v, size in zip(world_position, CELL_SIZE))
        if cell not in self.supported_cells:
            raise ValueError('restored world position is outside supported RL_5 terrain')
        view_width, view_height = self.scenario['viewport_extent']
        if not (0 <= camera[0] <= scene_width - view_width
                and 0 <= camera[1] <= scene_height - view_height):
            raise ValueError('restored camera is outside RL_5 scene bounds')

        entity = self.controlled
        entity.float_world = float_world
        self.camera = camera
        self.camera_follow_enabled = camera_follow_enabled
        self.destination = None
        self.route = ()
        self.route_index = 0
        self.intermediate_target = None
        self.route_retry = 0
        self.route_error = None
        self.moving = False
        self.turning = False
        self._turn_target = None
        self._turn_sign = 0
        self.heading = heading
        self._stop_world = entity.world_position
        self._next_world = entity.float_world
        self.current_cell = cell
        self.next_cell = self.current_cell
        self._cell_pending = False
        return entity.world_position

    def set_camera_follow(self, enabled, ground_band_height):
        """Opt into PORT_ONLY tracking within the unobscured viewport band."""
        self.camera_follow_enabled = bool(enabled)
        if not self.camera_follow_enabled:
            return False
        return self.update_camera_follow(ground_band_height)

    def update_camera_follow(self, ground_band_height):
        """Center the selected entity in the ground band, clamped to the scene."""
        if not self.camera_follow_enabled:
            return False
        scene_width, scene_height = self.scenario['scene_size']
        view_width, view_height = self.scenario['viewport_extent']
        if not 0 < ground_band_height <= view_height:
            raise ValueError('ground band must fit inside the captured viewport')
        max_x, max_y = scene_width - view_width, scene_height - view_height
        anchor_x = view_width / 2
        anchor_y = ground_band_height / 2
        x, y = self.controlled.float_world
        next_camera = (
            min(max(int(round(x - anchor_x)), 0), max_x),
            min(max(int(round(y - anchor_y)), 0), max_y))
        changed = next_camera != self.camera
        self.camera = next_camera
        return changed

    def command_screen(self, x, y, now_ms):
        width, height = self.scenario['viewport_extent']
        if not (0 <= x < width and 0 <= y < height):
            return False
        world_x, world_y = self.screen_to_world(x, y)
        return self.command_cell((world_x // CELL_SIZE[0],
                                  world_y // CELL_SIZE[1]), now_ms)

    def command_cell(self, target, now_ms):
        """Ground command to a grid cell (shared entry for combat moves).

        The executor has no turn-ownership notion: it accepts a command
        whenever the terrain route is supported, even after AP exhaustion
        (the owner gate belongs to the combat layer, replay/combat_sim).
        """
        target = tuple(target)
        if target not in self.supported_cells:
            if not self.route_world.known(target):
                self.route_error = 'Target lies outside the captured terrain patch'
            elif target in self.route_world.terrain:
                self.route_error = 'Native terrain marks this destination blocked'
            else:
                self.route_error = 'Target is inside the terrain safety border'
            return False
        entity = self.controlled
        if not self.route:
            self.current_cell = entity.x // 12, entity.y // 9
        if target == self.current_cell:
            return True  # 1401FF50 leaves an already-current cell unchanged.
        try:
            if self.route_world.frozen_occupancy_enabled:
                if target[0] > self.current_cell[0] or target[1] > self.current_cell[1]:
                    raise UnsupportedRoute(
                        'frozen synthetic occupancy control accepts southwest targets only')
                route = self.route_world.plan(self.current_cell, target)
                if route is None:
                    self.route_error = 'Frozen synthetic world inputs reject this destination'
                    return False
            elif self.route_world.native_occupancy_enabled:
                route = self.route_world.direct_route(self.current_cell, target)
                if route is None:
                    route = self.route_world.plan_bounded(
                        self.current_cell, target)
                    if route is None:
                        self.route_error = (
                            'Captured native terrain and occupancy reject this destination')
                        return False
            else:
                route = self.route_world.direct_route(self.current_cell, target)
                if route is None:
                    self.route_error = (
                        'Native terrain requires an indirect route; route detours are unsupported')
                    return False
        except UnsupportedRoute as exc:
            self.route_error = str(exc)
            return False
        # 1401B504 consumes commands BEFORE ticking. Acceptance retains the
        # published float and processed clock, rather than advancing the old
        # segment to input time or restarting the timer.
        if self._last_tick is None:
            self._last_tick = now_ms
        previous = (self.destination, self.route, self.route_index,
                    self.route_retry, self.route_error, self.heading)
        if not self.moving:
            self.heading = 10 + 2 * self.heading
        self.destination = target
        self.route = tuple(route)
        self.route_index = 0
        self.route_retry = 0
        self.route_error = None
        try:
            self._turn_target = self._select_segment()
        except UnsupportedRoute as exc:
            # A waypoint with no displacement cannot be walked. The command is
            # rejected as a whole, so the active destination, float and clock
            # survive exactly as for any other rejected command.
            (self.destination, self.route, self.route_index, self.route_retry,
             self.route_error, self.heading) = previous
            self.route_error = str(exc)
            return False
        if self.combat is not None:
            self.combat.reach = reach_status(
                self._route_world_length(self.route), self.combat.ap)
        delta = self._turn_target - self.heading
        self.turning = delta != 0
        self._turn_sign = 1 if (delta > 0) == (abs(delta) < 8) else -1
        self.tick_ms = self.turn_tick_ms if self.turning else self.walk_tick_ms
        self.moving = True
        return True

    def _isolated_copy(self):
        """A private copy of the walk state for a forecast.

        Every field command_cell()/advance() can write is replaced by a
        copy: the entity records and the combat AP state. The shared
        fields (scenario, route world, party) are only read during a
        forecast - the occupancy arrangement is never written by the
        command or the tick.
        """
        sandbox = copy.copy(self)
        sandbox.entities = {
            entity_id: Entity(entity.entity_id, tuple(entity.float_world))
            for entity_id, entity in self.entities.items()}
        if self.combat is not None:
            sandbox.combat = copy.copy(self.combat)
        return sandbox

    def preview_command(self, target, now_ms, *, ap=None, max_ap=None,
                        max_ticks=10000):
        """Forecast one ground command on an isolated copy; writes nothing.

        Runs the executor's own command_cell/advance sequence on a private
        copy of the walk state with the same combat binding skirmish move
        begin performs (AP from the pool, turn active, cleared stop). The
        forecast is what the real command would execute from this state:
        the same route planner, segment math, tick clock, accumulated
        cost, partial step and AP-exhaustion stop - never a step count or
        a distance in place of the cost.

        ap/max_ap: combat AP inputs to bind (None keeps the copied state).
        Returns the target, acceptance/refusal, expected stop cell, whether
        the target is reached, the final float, AP before/after (cost =
        before - after), the accumulator, the stop reason and the ticks.
        """
        sandbox = self._isolated_copy()
        combat = sandbox.combat
        if combat is None and ap is not None:
            # The live begin would create the combat state now; the
            # forecast creates its own on the copy only.
            combat = sandbox.combat = CombatMoveState(
                ap=ap, max_ap=ap if max_ap is None else max_ap)
        if combat is not None:
            if ap is not None:
                combat.ap = ap
            if max_ap is not None:
                combat.max_ap = max_ap
            combat.turn_active = True
            combat.stopped = None
        ap_before = combat.ap if combat is not None else None
        acc_before = combat.accumulator if combat is not None else None
        target = tuple(target)
        accepted = sandbox.command_cell(target, now_ms)
        result = {
            'target': target,
            'accepted': accepted,
            'refusal': None if accepted else sandbox.route_error,
            'route': tuple(sandbox.route) if accepted else (),
            'cells': (),
            'cell': tuple(sandbox.current_cell),
            'target_reached': False,
            'float': tuple(sandbox.controlled.float_world),
            'ap_before': ap_before,
            'ap_after': ap_before,
            'cost': 0,
            'accumulator': acc_before,
            'stopped': None,
            'ticks': 0,
            'bounded': False,
        }
        if not accepted:
            return result
        # The walk clock continues from the executor's own last tick (the
        # command never restarts it): simulate from that phase so a jump
        # cannot burn a huge batch of no-op ticks. The executed state
        # sequence does not depend on the phase.
        cells = [sandbox.current_cell]
        ticks = 0
        while (sandbox.moving or sandbox.turning) and ticks < max_ticks:
            # Strict >, relative to the last processed tick, not to the
            # previous query. Never batch several publications into one.
            sandbox.advance(sandbox.tick_clock + sandbox.tick_ms + 1)
            ticks += 1
            if cells[-1] != sandbox.current_cell:
                cells.append(sandbox.current_cell)
        bounded = sandbox.moving or sandbox.turning
        combat = sandbox.combat
        ap_after = combat.ap if combat is not None else None
        result.update({
            'cell': tuple(sandbox.current_cell),
            'cells': () if bounded else tuple(cells),
            'target_reached': not bounded and sandbox.current_cell == target,
            'float': tuple(sandbox.controlled.float_world),
            'ap_after': ap_after,
            'cost': (ap_before - ap_after)
            if ap_before is not None and ap_after is not None else 0,
            'accumulator': (combat.accumulator
                            if combat is not None else None),
            'stopped': combat.stopped if combat is not None else None,
            'ticks': ticks,
            'bounded': bounded,
        })
        return result

    def _route_world_length(self, route):
        """Planned-route polyline length over the waypoint centres."""
        x, y = self.controlled.float_world
        total = 0.0
        for cell in route:
            nx = cell[0] * CELL_SIZE[0] + 6
            ny = cell[1] * CELL_SIZE[1] + 4
            total += math.hypot(nx - x, ny - y)
            x, y = nx, ny
        return total

    def _charge_combat(self):
        """One executed movement tick: charge, drain, and end the turn at AP 0.

        The charge (+0x614 += +0x618, the truncated stored speed) is NOT
        gated by the turn gate (world+0x605c): live-run37 shows acc_614
        growing 6 -> 255 while the gate is 0 and AP stays 27 (Zemfira
        walking after the turn cycle). Only the drain and the AP-0 turn end
        are gated.
        """
        combat = self.combat
        if combat is None:
            return
        combat.accumulator += native_move_cost(self.velocity)
        if not combat.turn_active:
            return
        combat.ap, combat.accumulator, _debit = drain_ap(
            combat.ap, combat.accumulator)
        if combat.ap <= 0:
            combat.stopped = 'ap-exhausted'
            self.end_turn()

    def end_turn(self):
        """Native turn end (FUN_14017298): target := current cell, route dropped."""
        self.route = ()
        self.route_index = 0
        self.intermediate_target = None
        self.moving = False
        self.turning = False
        self.velocity = (0.0, 0.0)
        self._next_world = self.controlled.float_world
        self.tick_ms = self.idle_tick_ms
        self.destination = tuple(
            v // size for v, size in zip(self.controlled.world_position, CELL_SIZE))
        self.current_cell = self.destination
        self.next_cell = self.destination
        self._cell_pending = False
        if self.combat is not None:
            self.combat.turn_active = False

    def cancel_route(self):
        """Drop the active command in place, keeping the last consistent state.

        The published position and float accumulator, occupancy and camera
        survive; the route, turn target, velocity, deferred step and walk
        clock do not, so a plain advance() cannot continue the old path.
        The heading leaves the walk range through the same 14020E64
        walk->idle map the native idle reset uses - no transitional turn
        heading is left behind. Unlike end_turn the combat turn stays
        active: a cancelled route is not an ended turn.
        """
        self.destination = tuple(self.current_cell)
        self.route = ()
        self.route_index = 0
        self.intermediate_target = None
        self.route_retry = 0
        self.route_error = None
        self.moving = False
        self.turning = False
        self._turn_target = None
        self._turn_sign = 0
        self.velocity = (0.0, 0.0)
        self._next_world = self.controlled.float_world
        self._stop_world = self.controlled.world_position
        self.next_cell = self.current_cell
        self._cell_pending = False
        self.tick_ms = self.idle_tick_ms
        if self.heading >= 10:
            self.heading = (0, 1, 1, 1, 2, 3, 3, 3, 4, 5, 5, 5, 6, 7, 7, 7)[
                self.heading - 10]

    def start_turn(self):
        """Native turn start (FUN_140182c0): AP := max, accumulator cleared.

        The dropped route is not resumed; the next command starts fresh.
        """
        if self.combat is None:
            return False
        self.combat.ap = self.combat.max_ap
        self.combat.accumulator = 0
        self.combat.turn_active = True
        self.combat.reach = 'ok'
        self.combat.stopped = None
        return True

    def set_route_control(self, enabled):
        """Idle-only synthetic occupancy control, separate from captured gameplay."""
        if self.moving:
            return False
        self.route_world = (
            NativeRouteWorld.load_frozen_occupancy() if enabled else
            NativeRouteWorld.load_native_occupancy(self.native_snapshot_id)
            if self.use_native_occupancy else
            NativeRouteWorld.load())
        self.route_error = None
        return True

    def sync_participants(self, cells):
        """Relocate the bound participant footprints to one current arrangement.

        ``cells`` maps participant names (hero/zem/ilon - the skirmish
        actor names, same entity ids as combat_sim._REPLAY_KEYS) to grid
        cells: the save's own placed-actor records joined by technical
        names, with the hero's cell taken from THIS executor (it may have
        left the start cell before the skirmish began). Every bound
        participant's captured footprint is removed and re-placed at its
        current cell, so no stale or duplicate cell survives; other
        registered occupants of the snapshot stay as captured. The hero's
        cell becomes the control cell and entity 1 stays the ignored
        actor for its own routing.

        This is the PORT_ONLY dynamic occupancy the captured command-time
        snapshot does not carry; call it again after every move with the
        executor's cells. Returns {name: cell} for the placed participants.
        """
        world = self.route_world
        if not (world.frozen_occupancy_enabled
                or world.native_occupancy_enabled):
            raise ValueError(
                'participant sync needs a captured occupancy snapshot')
        entity_of = {'hero': 1, 'zem': 2, 'ilon': 3}
        bound = self._bound_participants(cells)
        # Validate the whole arrangement on a copy: a refused placement
        # leaves the captured occupancy untouched.
        pending, placed, problem = self._validated_arrangement(bound)
        if problem is not None:
            if problem['kind'] == 'overlap':
                raise ValueError(problem['reason'])
            raise UnsupportedRoute(problem['reason'])
        world.occupancy = pending
        world.control_cell = bound[1]
        return {name: placed[entity_id]
                for name, entity_id in entity_of.items() if entity_id in placed}

    def _bound_participants(self, cells, hero_cell=None):
        """The arrangement's {entity_id: cell}; the hero takes hero_cell."""
        entity_of = {'hero': 1, 'zem': 2, 'ilon': 3}
        bound = {}
        for name, cell in cells.items():
            if name not in entity_of or cell is None:
                continue
            if (not isinstance(cell, (tuple, list)) or len(cell) != 2
                    or any(type(value) is not int for value in cell)):
                raise ValueError(
                    '%s cell must be an integer pair, got %r' % (name, cell))
            bound[entity_of[name]] = tuple(cell)
        bound[1] = (tuple(self.current_cell) if hero_cell is None
                    else tuple(hero_cell))
        return bound

    def _validated_arrangement(self, bound):
        """Validate one arrangement on a copy: (pending, placed, problem)."""
        return validate_arrangement(self.route_world, bound)

    def placement_problem(self, cells, *, hero_cell=None):
        """None or the refusal of the ONE placement rule, without mutation.

        The same arrangement rule sync_participants enforces, evaluated on
        a copy with the hero captured at hero_cell (default: this
        executor's cell). Reads terrain, the patch and occupancy only;
        never places, changes control_cell or consumes a tick. kind is
        'patch'/'terrain'/'overlap' for a proven refusal and 'unsupported'
        when no occupancy snapshot is bound (not a proven obstacle).
        """
        world = self.route_world
        if not (world.frozen_occupancy_enabled
                or world.native_occupancy_enabled):
            return {'kind': 'unsupported', 'participant': None,
                    'cell': None, 'point': None,
                    'reason': 'participant sync needs a captured occupancy '
                              'snapshot'}
        bound = self._bound_participants(cells, hero_cell)
        return self._validated_arrangement(bound)[2]

    def _select_segment(self):
        target = self.route[self.route_index]
        step = segment_step(self.controlled.float_world, target,
                            self.scenario['profile_xy_step'])
        self.intermediate_target = target
        self.route_index += 1
        self.velocity = step.velocity
        self._stop_world = step.stop_world
        self._next_world = step.next_world
        self.next_cell = step.next_cell
        self._cell_pending = self.next_cell != self.current_cell
        return self._direction_heading(*step.direction)

    def _check_route_cell(self):
        if (not (self.route_world.frozen_occupancy_enabled
                 or self.route_world.native_occupancy_enabled)
                or self.route_world.obstacle(self.next_cell) == -1):
            return
        if self.current_cell == self.destination:
            # The actor already occupies its destination cell, so the route is
            # complete. The occupied prospective cell lies beyond the
            # destination and must not be entered, and replanning here would
            # ask the planner for a route from the destination cell to itself,
            # which has no walkable waypoint. The arrival reset in advance()
            # ends the walk.
            self.next_cell = self.current_cell
            self._cell_pending = False
            return
        if self.route_retry:
            # 209D4's second-collision float reset is outside this observed
            # one-replan slice. Stop explicitly, never invent a route/snap.
            raise UnsupportedRoute('second occupied-cell recovery is not supported')
        route = (
            self.route_world.plan(self.current_cell, self.destination, conservative=True)
            if self.route_world.frozen_occupancy_enabled else
            self.route_world.plan_bounded(self.current_cell, self.destination))
        if route is None:
            raise UnsupportedRoute('native route search has no supported result')
        self.route = tuple(route)
        self.route_index = 0
        self.route_retry = 1
        self._cell_pending = False
        # 20A18 restores prefetch from the published float, calls 20444 and
        # assigns its heading directly: no turn phase or clock reset.
        self.heading = self._select_segment()

    def _publish_step(self):
        self.published_steps += 1
        self.controlled.float_world = self._next_world
        self._charge_combat()
        self._next_world = tuple(_float32(p + v) for p, v in zip(
            self._next_world, self.velocity))
        if self._cell_pending:
            self._cell_pending = False
            self.current_cell = self.next_cell
        self.next_cell = tuple(int(v / s) for v, s in zip(self._next_world, CELL_SIZE))
        self._cell_pending = self.next_cell != self.current_cell
        if self._cell_pending:
            self._check_route_cell()

    def advance(self, now_ms):
        if self._last_tick is None:
            self._last_tick = now_ms
            return False
        changed = False
        # 14021060 retains clock phase in idle and uses strict elapsed > tick.
        while now_ms - self._last_tick > self.tick_ms:
            self._last_tick += self.tick_ms
            self.processed_ticks += 1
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
                if (self.route_index < len(self.route)
                        and self.current_cell != self.destination):
                    try:
                        self.heading = self._select_segment()
                        self._publish_step()  # 21060 commits a step in this same tick.
                    except UnsupportedRoute as exc:
                        self.route_error = str(exc)
                        self.moving = False
                        self.velocity = (0.0, 0.0)
                        self._next_world = self.controlled.float_world
                    changed = True
                    continue
                # Native idle reset restores the previous float, rather than
                # snapping the accumulator to an invented exact cell center.
                self.moving = False
                self.velocity = (0.0, 0.0)
                self._next_world = previous
                self.tick_ms = self.idle_tick_ms
                self.heading = (0, 1, 1, 1, 2, 3, 3, 3, 4, 5, 5, 5, 6, 7, 7, 7)[
                    self.heading - 10]  # 14020E64 walk -> idle
            else:
                try:
                    self._publish_step()
                except UnsupportedRoute as exc:
                    self.route_error = str(exc)
                    self.moving = False
                    self.velocity = (0.0, 0.0)
                    self._next_world = self.controlled.float_world
            changed = True
        return changed

    def status(self):
        mode = (
            'Frozen synthetic occupancy control; southwest routes only. '
            if self.route_world.frozen_occupancy_enabled else
            'Captured native occupancy snapshot (%s); NPCs do not move; indirect '
            'routes are limited to recovered north/west, north/east, south/west '
            'and south/east monotonic slices. '
            % (self.native_snapshot_id or 'movement759-distinct-detour-command')
            if self.route_world.native_occupancy_enabled else
            'Captured terrain patch; only clear direct rays are enabled. ')
        camera_mode = (
            'PORT_ONLY follow active' if self.camera_follow_enabled else
            'PORT_ONLY follow disabled')
        return ('RL_5 entity %d: world %s; destination %s; intermediate %s; %s; '
                'camera %s (%s; native camera policy unsupported). %s%s' % (
                    self.controlled.entity_id, self.controlled.world_position,
                    self.destination, self.intermediate_target,
                    'turning' if self.turning else ('moving' if self.moving else 'idle'),
                    self.camera, camera_mode, mode,
                    self.route_error or
                    'Nonmonotonic indirect routes, dynamic NPC simulation and '
                    'formation behavior remain unsupported.'))


@dataclass
class ParticipantWalker:
    """One non-hero participant walking a route by native ticks.

    Reuses the confirmed arithmetic: segment_step (14020444), drain_ap
    (1401b66c) and GroundMovement.advance's walking rules (strict elapsed
    > tick clock, segment select on overshoot in the same tick, publish
    then charge/drain AP). Participant-dependent inputs are explicit: the
    speed profile (no native NPC profile has been recovered, so the
    caller passes a test profile), the tick intervals and the AP pool
    with its carried accumulator. The hero's heading/turn animation phase
    and the dynamic occupied-cell replan are not modelled; a route is
    planned on a stable per-actor view before the walk (stated boundary).
    """

    entity_id: int
    cell: tuple
    float_world: tuple
    profile_xy_step: tuple
    walk_tick_ms: int
    idle_tick_ms: int
    ap: int
    max_ap: int
    accumulator: int = 0
    tick_ms: int = 0
    last_tick: int | None = None
    route: tuple = ()
    route_index: int = 0
    destination: tuple | None = None
    velocity: tuple = (0.0, 0.0)
    stop_world: tuple = ()
    next_world: tuple = ()
    next_cell: tuple = ()
    moving: bool = False
    cell_pending: bool = False
    stopped: str | None = None
    steps: int = 0
    command_steps: int = 0
    total_cost: int = 0

    @classmethod
    def at_cell(cls, entity_id, cell, *, profile_xy_step, walk_tick_ms,
                idle_tick_ms, ap, max_ap):
        # The captured initial world (882,733) is exactly the centre of the
        # control cell (73,81): cell * (12,9) + (6,4). A participant known
        # only by its cell starts at that centre.
        cell = tuple(cell)
        # advance()'s loop advances last_tick by tick_ms: a zero or
        # negative interval never progresses (an infinite loop after a
        # stop, where it would only continue). Refuse it before any
        # movement starts.
        for value in (walk_tick_ms, idle_tick_ms):
            if not isinstance(value, int) or value <= 0:
                raise ValueError(
                    f'tick interval must be a positive int, got {value!r}')
        float_world = (cell[0] * CELL_SIZE[0] + 6, cell[1] * CELL_SIZE[1] + 4)
        return cls(entity_id=entity_id, cell=cell, float_world=float_world,
                   profile_xy_step=tuple(profile_xy_step),
                   walk_tick_ms=walk_tick_ms, idle_tick_ms=idle_tick_ms,
                   ap=ap, max_ap=max_ap, tick_ms=walk_tick_ms,
                   next_world=float_world, stop_world=float_world)

    def begin_turn(self, ap):
        """140182c0 turn start: restore AP and zero the carried remainder.

        Runs once per participant turn (even a turn that never moves):
        the remainder never crosses a turn boundary.
        """
        self.ap = ap
        self.accumulator = 0

    def command(self, route, now_ms):
        """Accept a planned route: 1401B504 consumes commands before ticking.

        The clock continues from the walker's last tick (monotonic, no
        restart per command); the walk rate is restored after an idle
        stop and the command's own tick counter starts at zero.
        """
        if not route:
            return False
        if self.last_tick is None:
            self.last_tick = now_ms
        self.tick_ms = self.walk_tick_ms
        self.command_steps = 0
        self.route = tuple(route)
        self.route_index = 0
        self.destination = self.route[-1]
        self.stopped = None
        self._select_segment()
        self.moving = True
        return True

    def _select_segment(self):
        step = segment_step(self.float_world, self.route[self.route_index],
                            self.profile_xy_step)
        self.route_index += 1
        self.velocity = step.velocity
        self.stop_world = step.stop_world
        self.next_world = step.next_world
        self.next_cell = step.next_cell
        self.cell_pending = self.next_cell != self.cell

    def _publish_step(self):
        self.float_world = self.next_world
        cost = native_move_cost(self.velocity)
        self.total_cost += cost
        self.accumulator += cost
        self.ap, self.accumulator, _debit = drain_ap(self.ap, self.accumulator)
        self.steps += 1
        self.command_steps += 1
        self.next_world = tuple(_float32(p + v) for p, v in zip(
            self.next_world, self.velocity))
        if self.cell_pending:
            self.cell_pending = False
            self.cell = self.next_cell
        self.next_cell = tuple(int(v / s) for v, s in zip(
            self.next_world, CELL_SIZE))
        self.cell_pending = self.next_cell != self.cell
        if self.ap <= 0:
            self.stop('ap-exhausted')

    def stop(self, reason):
        """Halt the walk (native AP-0 turn end drops the route)."""
        self.stopped = reason
        self.route = ()
        self.route_index = 0
        self.moving = False
        self.velocity = (0.0, 0.0)
        self.next_world = self.float_world
        self.tick_ms = self.idle_tick_ms

    def advance(self, now_ms):
        """One clock batch; returns whether anything changed."""
        if self.last_tick is None:
            self.last_tick = now_ms
            return False
        changed = False
        # 14021060 retains clock phase and uses strict elapsed > tick.
        while now_ms - self.last_tick > self.tick_ms:
            self.last_tick += self.tick_ms
            if not self.moving:
                continue
            previous = self.float_world
            before = sum((target - value) ** 2
                         for target, value in zip(self.stop_world, previous))
            after = sum((target - value) ** 2
                        for target, value in zip(self.stop_world, self.next_world))
            if before < after:
                if (self.route_index < len(self.route)
                        and self.cell != self.destination):
                    self._select_segment()
                    self._publish_step()
                else:
                    self.stop('route-complete')
            else:
                self._publish_step()
            changed = True
        return changed


def route_native_cost(start_cell, route, *, profile_xy_step, walk_tick_ms,
                      idle_tick_ms=None, max_steps=10000):
    """Accumulated native movement cost (+0x618) of executing one cell route.

    Runs the ParticipantWalker's own publish sequence from the start cell
    centre with an unbounded AP pool and sums native_move_cost per step:
    exactly the units the AP drain consumes (>>3) and the resolver's path
    forecast reports (FUN_14021754 accumulation >> 3). It is a length
    source for a planned route, not a measurement of a native NPC speed:
    the profile is the caller's explicit input. Raises UnsupportedRoute
    when the walker cannot execute the route; returns None when the
    max_steps bound is reached without completing it.
    """
    idle = walk_tick_ms if idle_tick_ms is None else idle_tick_ms
    walker = ParticipantWalker.at_cell(
        0, start_cell, profile_xy_step=profile_xy_step,
        walk_tick_ms=walk_tick_ms, idle_tick_ms=idle,
        ap=10 ** 6, max_ap=10 ** 6)
    if not walker.command(route, 0):
        return None
    now = 0
    while walker.moving and walker.steps < max_steps:
        now += walker.tick_ms + 1
        walker.advance(now)
    if walker.moving:
        return None
    return walker.total_cost
