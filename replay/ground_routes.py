"""Bounded RL_5 route contract recovered from Server.dll, not generic A*.

14010D38: ordered eight-neighbor expansion, 10/14 costs and the native
025CC/027C4 stable linked queue (including its decrease-key ordering).
14D70 uses a center-line footprint check; 12D4C widens southwest rays and
checks corners after an occupied prospective cell selects conservative mode.
The input fixture contains world cells only, never routes or position samples.
"""
import json
from pathlib import Path
import struct


def _float32(value):
    return struct.unpack('<f', struct.pack('<f', value))[0]


class UnsupportedRoute(ValueError):
    """The bounded native contract cannot decide this route."""


class NativeRouteWorld:
    def __init__(self, data, frozen_data=None, native_data=None):
        if frozen_data is not None and native_data is not None:
            raise ValueError('choose frozen or captured native occupancy, not both')
        terrain = data['terrain_patch']
        self.bounds = tuple(terrain['bounds'])
        self.dimensions = tuple(data['native_dimensions'])
        self.terrain = frozenset(map(tuple, terrain['blocked_cells']))
        self.occupancy = {}
        self.footprint = ()
        self.control_cell = None
        self.ignored_entity_id = data['controlled_entity_id']
        self.frozen_occupancy_enabled = frozen_data is not None
        self.native_occupancy_enabled = native_data is not None
        occupancy_data = frozen_data if frozen_data is not None else native_data
        if occupancy_data is not None:
            self.footprint = tuple(map(tuple, occupancy_data['footprint']))
            self.control_cell = tuple(occupancy_data['control_cell'])
            self.ignored_entity_id = occupancy_data['controlled_entity_id']
            for x, y, entity_id in occupancy_data['occupancy_cells']:
                if not self.known((x, y)):
                    raise ValueError('native occupancy fixture escapes its captured bounds')
                if (x, y) in self.occupancy:
                    raise ValueError('duplicate cell in native occupancy fixture')
                self.occupancy[x, y] = entity_id
        left, top, right, bottom = self.bounds
        self.target_cells = frozenset(
            (x, y) for x in range(left + 1, right - 1)
            for y in range(top + 1, bottom - 1)
            if (x, y) not in self.terrain)

    @staticmethod
    def _scenario_path(name):
        return Path(__file__).resolve().parents[1] / 'evidence/scenarios' / name

    @classmethod
    def _load_terrain_data(cls):
        data = json.loads(cls._scenario_path(
            'slot1-rl5-terrain-routing.json').read_text(encoding='utf-8'))
        terrain = data['terrain_patch']
        bounds = terrain['bounds']
        blocked = list(map(tuple, terrain['blocked_cells']))
        if (data['schema'] != 'zlato2.rl5-terrain-routing.v1'
                or data['status'] != 'PROVEN_RUNTIME'
                or not data['cleanup_verified']
                or not data['protected_input_signatures_unchanged']
                or data['controlled_entity_id'] != 1
                or data['native_dimensions'] != [100, 118]
                or bounds != [54, 64, 80, 90]
                or terrain['cell_count'] != (bounds[2] - bounds[0]) * (bounds[3] - bounds[1])
                or len(blocked) != 28
                or len(blocked) != len(set(blocked))
                or any(not (bounds[0] <= x < bounds[2]
                            and bounds[1] <= y < bounds[3]) for x, y in blocked)
                or terrain['tile_word_sha256']
                != '65bee97e071cd4a0f946b2c4500dcd1ec42b6b916520a2016f29c867e70da324'):
            raise ValueError('terrain-routing evidence lacks complete native terrain coverage')
        directions = set()
        for sample in data['direct_route_samples']:
            start, target = sample['start_cell'], sample['target_cell']
            if (not sample['accepted']
                    or sample['route_buffer'] != [target, target]
                    or start == target):
                raise ValueError('terrain-routing sample is not a proven direct native route')
            directions.add((1 if target[0] > start[0] else -1,
                            1 if target[1] > start[1] else -1))
        blocked_control = data['blocked_destination_control']
        detour = data['observed_but_unsupported_detour']
        if (directions != {(-1, -1), (-1, 1), (1, -1), (1, 1)}
                or tuple(blocked_control['target_cell']) not in blocked
                or blocked_control['accepted']
                or detour['native_route_buffer'] == detour['prior_port_candidate_route']
                or data['frozen_occupancy_control']['normal_gameplay_uses_frozen_occupancy']):
            raise ValueError('terrain-routing evidence does not establish its acceptance limits')
        return data

    @classmethod
    def load(cls):
        return cls(cls._load_terrain_data())

    @classmethod
    def load_frozen_occupancy(cls):
        terrain_data = cls._load_terrain_data()
        data = json.loads(cls._scenario_path(
            'slot1-rl5-route-world.json').read_text(encoding='utf-8'))
        terrain = terrain_data['terrain_patch']
        if (data['status'] != 'PROVEN_RUNTIME' or not data['cleanup_verified']
                or not data['protected_input_signatures_unchanged']
                or data['controlled_entity_id'] != 1
                or 3 not in data['registered_occupant_ids']
                or [*data['control_cell'], 3] not in data['occupancy_cells']
                or data['bounds'] != terrain['bounds']
                or data['native_dimensions'] != terrain_data['native_dimensions']
                or set(map(tuple, data['terrain_blocked_cells']))
                != set(map(tuple, terrain['blocked_cells']))
                or len(data['footprint']) != 9
                or len(set(map(tuple, data['footprint']))) != 9
                or set(map(tuple, data['terrain_blocked_cells'])) & {
                    (x, y) for x, y, _ in data['occupancy_cells']}):
            raise ValueError('frozen occupancy evidence differs from the verified terrain patch')
        return cls(terrain_data, data)

    @classmethod
    def load_native_occupancy(cls, snapshot_id=None):
        terrain_data = cls._load_terrain_data()
        terrain = terrain_data['terrain_patch']
        evidence = json.loads(cls._scenario_path(
            'slot1-rl5-terrain-detours.json').read_text(encoding='utf-8'))
        snapshot_id = snapshot_id or evidence['viewer_occupancy_snapshot_id']
        snapshots = [snapshot for snapshot in evidence['occupancy_snapshots']
                     if snapshot['id'] == snapshot_id]
        if len(snapshots) != 1:
            raise ValueError('native viewer occupancy snapshot is not unique')
        snapshot = snapshots[0]
        footprint = tuple(map(tuple, evidence['controlled_footprint']))
        actors = {actor['entity_id']: tuple(actor['cell'])
                  for actor in snapshot['actors']}
        cells = [tuple(cell) for cell in snapshot['occupancy_cells']]
        left, top, right, bottom = terrain['bounds']
        expected_cells = {
            (center[0] + dx, center[1] + dy, entity_id)
            for entity_id, center in actors.items()
            for dx, dy in footprint
            if left <= center[0] + dx < right and top <= center[1] + dy < bottom
        }
        controlled_entity_id = evidence['controlled_entity_id']
        # The snapshot declares the actors that were registered in its raw
        # command-time frame. Entity 2/3 may be absent or edge-clipped in a
        # given frame; only the controlled actor and the ternary registered-ID
        # domain are invariant.
        # Registered actor cells and their footprints come from this exact
        # frame; they need not match the unrelated baseline route sample.
        if (evidence['schema'] != 'zlato2.rl5-terrain-detours.v1'
                or evidence['status'] != 'PROVEN_RUNTIME'
                or not evidence['cleanup_verified']
                or not evidence['protected_input_signatures_unchanged']
                or controlled_entity_id != 1
                or evidence['native_dimensions'] != terrain_data['native_dimensions']
                or evidence['terrain_patch']['bounds'] != terrain['bounds']
                or evidence['terrain_patch']['tile_word_sha256']
                != terrain['tile_word_sha256']
                or len(footprint) != 9 or len(set(footprint)) != 9
                or set(footprint) != {
                    (dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)}
                or snapshot['confidence'] != 'PROVEN_RUNTIME'
                or not snapshot['capture_kind'].startswith('raw native 26x26')
                or len(snapshot['source_world_frame']) != 64
                or any(c not in '0123456789abcdef'
                       for c in snapshot['source_world_frame'])
                or not actors or set(actors) - {1, 2, 3}
                or controlled_entity_id not in actors
                or any(not (0 <= x < terrain_data['native_dimensions'][0]
                            and 0 <= y < terrain_data['native_dimensions'][1])
                       for x, y in actors.values())
                or len(cells) != len(expected_cells) or len(set(cells)) != len(cells)
                or set(cells) != expected_cells
                or set(map(tuple, terrain['blocked_cells'])) & {
                    (x, y) for x, y, _ in cells}):
            raise ValueError('native occupancy snapshot is incomplete or mismatched')
        native_data = {
            'footprint': [list(offset) for offset in footprint],
            'control_cell': list(actors[1]),
            'controlled_entity_id': evidence['controlled_entity_id'],
            'occupancy_cells': [list(cell) for cell in cells],
        }
        return cls(terrain_data, native_data=native_data)


    def known(self, cell):
        x, y = cell
        left, top, right, bottom = self.bounds
        return left <= x < right and top <= y < bottom

    def terrain_clear(self, cell):
        x, y = cell
        if x <= 0 or y <= 0 or x >= self.dimensions[0] or y >= self.dimensions[1]:
            raise UnsupportedRoute('route reaches an unsupported world edge')
        if not self.known(cell):
            raise UnsupportedRoute('terrain outside captured native terrain patch is unknown')
        return cell not in self.terrain

    def direct_route(self, start, destination):
        if not self.known(start):
            raise UnsupportedRoute('current actor cell is outside captured native terrain')
        if not self.terrain_clear(destination):
            return None
        if not self.visible(start, destination, conservative=False):
            return None
        return [destination, destination]

    def obstacle(self, cell):
        if not (self.frozen_occupancy_enabled or self.native_occupancy_enabled):
            return -1
        for dx, dy in self.footprint:
            point = cell[0] + dx, cell[1] + dy
            if not self.known(point):
                raise UnsupportedRoute('footprint leaves captured native occupancy patch')
            occupant = self.occupancy.get(point, -1)
            if occupant not in (-1, self.ignored_entity_id):
                return occupant
        return -1

    def clear(self, cell):
        return self.terrain_clear(cell) and self.obstacle(cell) == -1

    def visible(self, start, end, conservative):
        dx, dy = end[0] - start[0], end[1] - start[1]
        if conservative and (dx > 0 or dy > 0):
            raise UnsupportedRoute('conservative ray outside recovered southwest/axis slice')
        if not dx and not dy:
            return True
        major = 0 if abs(dx) > abs(dy) else 1
        minor = 1 - major
        delta = (dx, dy)
        count = abs(delta[major])
        signs = tuple(1 if v >= 0 else -1 for v in delta)
        if conservative and not delta[minor]:
            # 12D4C cardinal branches omit the already-validated endpoint.
            count -= 1
        extra = int(conservative and bool(delta[minor]))
        ratio = _float32(_float32(1 / (abs(delta[major]) + extra))
                         * (abs(delta[minor]) + extra))
        accumulator = 0.0
        for step in range(1, count + 1):
            previous = accumulator
            accumulator = _float32(accumulator + ratio)
            if conservative and int(previous) != int(accumulator) and step > 1:
                corner = list(start)
                corner[major] -= step - 1
                corner[minor] = int(start[minor] - previous + 0.5 + ratio)
                if not self.clear(tuple(corner)):
                    return False
            point = list(start)
            point[major] += signs[major] * step
            point[minor] = int(start[minor] + signs[minor] * accumulator + 0.5)
            if not self.clear(tuple(point)):
                return False
        return True

    def isolated_view(self, actors, ignored_entity_id):
        """Isolated per-actor view of this occupancy snapshot (non-mutating).

        ``actors`` maps entity_id -> current cell for the participants
        whose footprints are relocated to their current positions; every
        other registered occupant stays at its captured cell. Only the
        moving actor's own footprint is ignored when planning; the others
        keep blocking by the captured contract (NativeRouteWorld.obstacle).
        The shared snapshot, other views and the hero's control world are
        never mutated: this returns an independent copy.
        """
        if not (self.frozen_occupancy_enabled or self.native_occupancy_enabled):
            raise ValueError('an isolated actor view needs an occupancy snapshot')
        if ignored_entity_id not in actors:
            raise ValueError('the ignored actor must be one of the relocated actors')
        view = object.__new__(type(self))
        view.bounds = self.bounds
        view.dimensions = self.dimensions
        view.terrain = self.terrain
        view.target_cells = self.target_cells
        view.footprint = self.footprint
        view.frozen_occupancy_enabled = self.frozen_occupancy_enabled
        view.native_occupancy_enabled = self.native_occupancy_enabled
        view.occupancy = dict(self.occupancy)
        for entity_id in actors:
            for cell in [cell for cell, occupant in view.occupancy.items()
                         if occupant == entity_id]:
                del view.occupancy[cell]
        for entity_id, cell in actors.items():
            for dx, dy in view.footprint:
                point = (cell[0] + dx, cell[1] + dy)
                if not view.known(point):
                    raise ValueError(
                        'actor footprint leaves the captured occupancy patch')
                if point in view.occupancy:
                    raise ValueError(
                        'actor footprint overlaps a registered occupant')
                view.occupancy[point] = entity_id
        view.ignored_entity_id = ignored_entity_id
        view.control_cell = tuple(actors[ignored_entity_id])
        return view

    def plan(self, start, destination, conservative=False):
        return self._plan(start, destination, conservative,
                          admit_destination=False)

    def plan_approach(self, start, destination):
        """Native 14010d38 request toward an occupied target cell.

        The native admits the first occupant of the destination footprint
        (FUN_14020d88 pair+0x20) and the walk re-decides at weapon range;
        plan() keeps the stricter refusal for hero movement commands.
        """
        return self._plan(start, destination, False, admit_destination=True)

    def _plan(self, start, destination, conservative, admit_destination):
        if start == destination:
            # A route from a cell to itself has no waypoint to walk: the
            # actor already stands there. The native route buffer duplicates
            # its terminal destination, so this request cannot be answered
            # with a walkable route and must not be answered with one.
            return None
        if not self.terrain_clear(destination):
            return None
        if not admit_destination and self.obstacle(destination) != -1:
            return None
        if conservative and (destination[0] > start[0] or destination[1] > start[1]):
            raise UnsupportedRoute('replanning outside recovered southwest/axis slice')
        # Native twin FUN_14010d38 over this world's bound inputs
        # (fixture-arbitrated exact on all four captured detour
        # buffers, 2026-12-15): occupancy grid with the controlled
        # actor's own footprint cells cleared (FUN_14020c08/12d00),
        # collision = terrain-bitfield cells plus outside-patch
        # unknowns (port evidence bound), pair+0x20 admitted occupant
        # = first occupant at the destination footprint
        # (FUN_14020d88), footprint = template offsets, LOS =
        # FUN_14014d70 (los_clear) or the conservative visible slice.
        import sys
        _root = str(Path(__file__).resolve().parents[1])
        if _root not in sys.path:
            sys.path.insert(0, _root)
        from replay.los import los_clear
        from replay.pathfind import find_path_to_dest
        width, height = self.dimensions
        footprint = list(self.footprint) if self.footprint else [(0, 0)]
        occ = [-1] * (width * height)
        for (x, y), eid in self.occupancy.items():
            if eid != self.ignored_entity_id and 0 <= x < width and 0 <= y < height:
                occ[y * width + x] = eid
        admitted = -1
        for dx, dy in footprint:
            px, py = destination[0] + dx, destination[1] + dy
            if (0 <= px < width and 0 <= py < height
                    and occ[py * width + px] != -1):
                admitted = occ[py * width + px]
                break

        def collision(x, y):
            return not self.known((x, y)) or (x, y) in self.terrain

        if conservative:
            def los(a, b):
                return a == b or self.visible(a, b, True)
        else:
            def los(a, b):
                return a == b or los_clear(
                    a, b, width=width, height=height, pass_grid=occ,
                    collision=collision, mgr_w=width, mgr_h=height,
                    footprint=footprint, blocked_id=admitted)

        try:
            found, smoothed, _raw = find_path_to_dest(
                width, height, occ, collision, width, height,
                start, destination, footprint, blocked_id=admitted, los=los)
        except UnsupportedRoute:
            raise
        except ValueError as exc:
            raise UnsupportedRoute(str(exc)) from exc
        if not found:
            return None
        if len(smoothed) > 110:
            raise UnsupportedRoute('native fixed route buffer capacity exceeded')
        # 10D38 writes its final destination without incrementing the count;
        # 20444 treats that count as the last index. Preserve the duplicate.
        return smoothed + [destination]

    def plan_bounded(self, start, destination):
        """Use the native planner only within independently backed slices.

        14010D38's ordered search and 14D70 compression are direction-agnostic.
        Matched raw route/arrival evidence supports monotonic indirect paths in
        all four diagonal quadrants. Keep each compressed waypoint within one
        of those slices; nonmonotonic paths remain outside this contract.
        """
        return self._bounded(start, self.plan(start, destination))

    def plan_approach_bounded(self, start, destination):
        """plan_approach inside the same recovered monotonic slices."""
        return self._bounded(start, self.plan_approach(start, destination))

    def _bounded(self, start, route):
        if route is None:
            return None
        northwest = all(x <= start[0] and y <= start[1] for x, y in route)
        northeast = all(x >= start[0] and y <= start[1] for x, y in route)
        southwest = all(x <= start[0] and y >= start[1] for x, y in route)
        southeast = all(x >= start[0] and y >= start[1] for x, y in route)
        if not (northwest or northeast or southwest or southeast):
            raise UnsupportedRoute(
                'native route leaves the four recovered monotonic diagonal slices')
        return route
