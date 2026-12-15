"""Native LOS predicate FUN_14014d70 (Server.dll query object method),
exact port used by the FUN_14010d38 twin smoothing (this+0x4c==0
branch; los_clear_alt ports FUN_14012d4c else-branch).

Structure recovered from the full decompile (runs/pathfind-port-
20261215/q37) with PE-verified constants (slope numerator 1.0f at
0x1408e1b0, round offset 0.0f at 0x1408e1a8): eight octant branches
selected by (sign dx, sign dy, |dx| vs |dy|), each a DDA walk:

- dominant axis steps by sign; minor coordinate accumulates the
  float slope (minorDelta * (1.0f/majorDelta), f32 arithmetic with
  per-step rounded accumulation into the this+0x38 slot) and takes
  ROUND(p1.minor -/+ acc + 0.5) per branch: the added constant is
  f64 0.5 at 0x1408e1a8 (faddl sites, PE-read 2026-12-15; the f32
  read 0.0 in earlier scoping was the low half of the f64). The
  fistp rounding mode is truncation (fixture-arbitrated
  2026-12-15: trunc(v+0.5) matches all 8 RL5 fixture legs;
  half-even does not — leg3/direct-ray counterexamples in
  evidence/pathfind-ground-integration-20261215.json).
- endpoint inclusion differs by branch (verified per branch):
  included B1(dx<0,dy<0,x) B2(dx<0,dy<0,y) B3(dx<0,dy>=0,x)
  B6(dx>=0,dy<0,y); excluded (final step skipped, loop guards
  |major| > 1) B4(dx<0,dy>=0,y) B5(dx>=0,dy<0,x)
  B7(dx>=0,dy>=0,x) B8(dx>=0,dy>=0,y).
- per-step rejection (return 0/blocked): cellMajor == 0 or
  cellMinor == 0 or cellX >= mgr_w or cellY >= mgr_h (EXE slot+0x48
  dims, compared as in ffd4 asm), or collision slot+0x64 nonzero,
  or any footprint-shifted cell in-bounds occupied in the occupancy
  grid (pass_grid != -1 and != blocked_id; -1 = free, blocked_id =
  pair+0x20 admitted occupant — same grid semantics as ffd4
  expansion, live-censused iteration944). Exhausting the steps
  returns 1 (clear).
"""

import struct

_F32 = struct.Struct('<f')


def _f32(v):
    return _F32.unpack(_F32.pack(v))[0]


def _branch(dx, dy):
    """(major_is_x, slope_num, slope_den, acc_subtract, minor_subtract,
    include_endpoint) per native dispatch."""
    if dx < 0:
        if dy < 0:
            if dx < dy:   # B1 x-major
                return (True, dy, dx, False, True, True)
            return (False, dx, dy, False, True, True)   # B2
        if dx < -dy:      # B3 x-major
            return (True, dy, dx, True, False, True)
        return (False, dx, dy, False, False, False)     # B4
    if dy < 0:
        if -dy < dx:      # B5 x-major
            return (True, dy, dx, False, False, False)
        return (False, dx, dy, True, False, True)       # B6
    if dy < dx:           # B7 x-major
        return (True, dy, dx, False, False, False)
    return (False, dx, dy, False, False, False)         # B8


def los_clear(p1, p2, *, width, height, pass_grid, collision,
              mgr_w, mgr_h, footprint, blocked_id=-1):
    """FUN_14014d70 truth: True iff native returns nonzero (clear)."""
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    major_x, num, den, acc_sub, minor_sub, include_end = _branch(dx, dy)
    major_delta = dx if major_x else dy
    steps = abs(major_delta) if include_end else abs(major_delta) - 1
    if steps <= 0:
        return True
    # slope = num * (1.0f / den) in f32 (both native operand orders
    # are the same f32 product)
    slope = _f32(_f32(1.0 / _f32(float(den))) * _f32(float(num)))
    acc = _f32(0.0)
    sign_major = 1 if major_delta > 0 else -1
    for k in range(1, steps + 1):
        acc = _f32(acc - slope) if acc_sub else _f32(acc + slope)
        if major_x:
            cx = p1[0] + k * sign_major
            base = float(p1[1])
            v = (base - acc) if minor_sub else (base + acc)
            cy = int(v + 0.5)
        else:
            cy = p1[1] + k * sign_major
            base = float(p1[0])
            v = (base - acc) if minor_sub else (base + acc)
            cx = int(v + 0.5)
        if cx == 0 or cy == 0 or cx >= mgr_w or cy >= mgr_h:
            return False
        if collision(cx, cy):
            return False
        for fx, fy in footprint:
            px = cx + fx
            py = cy + fy
            if 0 <= px < width and 0 <= py < height:
                gv = pass_grid[py * width + px]
                if gv != -1 and gv != blocked_id:
                    return False
    return True


def _cell_blocked(cx, cy, *, width, height, pass_grid, collision,
                  mgr_w, mgr_h, footprint, blocked_id):
    if cx == 0 or cy == 0 or cx >= mgr_w or cy >= mgr_h:
        return True
    if collision(cx, cy):
        return True
    for fx, fy in footprint:
        px = cx + fx
        py = cy + fy
        if 0 <= px < width and 0 <= py < height:
            gv = pass_grid[py * width + px]
            if gv != -1 and gv != blocked_id:
                return True
    return False


def los_clear_alt(p1, p2, *, width, height, pass_grid, collision,
                  mgr_w, mgr_h, footprint, blocked_id=-1):
    """FUN_14012d4c (twin this+0x4c!=0 branch) exact port.

    Differences from FUN_14014d70 (evidence/los12d4c-scoped-20261215):
    two point params; per-branch deltas adjusted by +-1 (slope uses
    adjusted values, steps run 1..|raw major| — endpoint included in
    all main branches); dual accumulators with a CONDITIONAL
    sub-check at step>1 when ROUND(prevAcc) != ROUND(newAcc) on the
    previous major cell; conditional minor op order is asm-derived
    for all 8 branches (FADDP/FSUBRP sequences at the 0x1408e198
    sites, x87 stack-traced; decompile text formulas for B4-B8 were
    wrong and are superseded by the asm table). Zero-delta-axis
    specials differ: west
    dy==0 includes endpoint only when |dx|>1 (guard dx!=-1), east
    dy==0 / south dx==0 exclude endpoint (steps 1..n-1, guard n>1).
    """
    kw = dict(width=width, height=height, pass_grid=pass_grid,
              collision=collision, mgr_w=mgr_w, mgr_h=mgr_h,
              footprint=footprint, blocked_id=blocked_id)
    dx0 = p2[0] - p1[0]
    dy0 = p2[1] - p1[1]

    def special_horiz(sign, include_end):
        n = abs(dx0)
        last = n if include_end else n - 1
        if include_end and n == 1:
            return True  # west guard: dx != -1 fails, loop skipped
        for k in range(1, last + 1):
            if _cell_blocked(p1[0] + k * sign, p1[1], **kw):
                return False
        return True

    # branch table: (major_x, adj_num, adj_den, acc_sub, minor_sub,
    #                cond_first_sub_slope, cond_second_sub_prev)
    # conditional minor op order is asm-derived (FADDP/FSUBRP
    # sequences at the _DAT_1408e198 sites, stack-traced): first op
    # combines base with slope, second with prevAcc.
    if dx0 < 0:
        if dy0 < 0:
            dx, dy = dx0 - 1, dy0 - 1
            if dx < dy:
                br = (True, dy, dx, False, True, False, True)    # B1
            else:
                br = (False, dx, dy, False, True, False, True)   # B2
        elif dy0 == 0:
            return special_horiz(-1, True)
        elif dx0 < -dy0:
            dx, dy = dx0 - 1, dy0 + 1
            br = (True, dy, dx, True, False, False, False)       # B3
        else:
            dx, dy = dx0 - 1, dy0 + 1
            br = (False, dx, dy, True, True, True, False)        # B4
    elif dy0 < 0:
        dx, dy = dx0 + 1, dy0 - 1
        if -dy0 < dx0:
            br = (True, dy, dx, True, True, False, False)        # B5
        else:
            br = (False, dx, dy, True, False, True, False)       # B6
    elif dy0 < dx0:
        if dy0 == 0:
            if dx0 <= 1:
                return True
            return special_horiz(1, False)
        dx, dy = dx0 + 1, dy0 + 1
        br = (True, dy, dx, False, False, True, False)           # B7
    else:
        if dx0 == 0:
            if dy0 <= 1:
                return True
            for k in range(1, dy0):
                if _cell_blocked(p1[0], p1[1] + k, **kw):
                    return False
            return True
        dx, dy = dx0 + 1, dy0 + 1
        br = (False, dx, dy, False, False, True, True)           # B8

    major_x, num, den, acc_sub, minor_sub, cond_sub_slope, cond_sub_prev = br
    slope = _f32(_f32(1.0 / _f32(float(den))) * _f32(float(num)))
    steps = abs(dx0 if major_x else dy0)
    sign_major = 1 if (dx0 if major_x else dy0) > 0 else -1
    acc = _f32(0.0)
    prev = _f32(0.0)
    p1_major = p1[0] if major_x else p1[1]
    p1_minor = p1[1] if major_x else p1[0]
    for k in range(1, steps + 1):
        acc = _f32(acc - slope) if acc_sub else _f32(acc + slope)
        if k > 1 and int(prev) != int(acc):
            base = float(p1_minor)
            signed = (base - slope) if cond_sub_slope else (base + slope)
            # f64 const 0.5 at 0x1408e198 (faddl) sits between the
            # slope op and the prev-acc op in every decompiled form:
            # ROUND(((base -/+ slope) + 0.5) -/+ prev).
            v = (signed + 0.5 - prev) if cond_sub_prev else (signed + 0.5 + prev)
            cmin = int(v)
            cmaj = p1_major + (k - 1) * sign_major
            cx, cy = (cmaj, cmin) if major_x else (cmin, cmaj)
            if _cell_blocked(cx, cy, **kw):
                return False
        base = float(p1_minor)
        v = (base - acc) if minor_sub else (base + acc)
        cmin = int(v + 0.5)
        cmaj = p1_major + k * sign_major
        cx, cy = (cmaj, cmin) if major_x else (cmin, cmaj)
        if _cell_blocked(cx, cy, **kw):
            return False
        prev = acc
    return True


def reach_walk(p1, p2, *, width, height, pass_grid, blocked1000,
               blocked_id=-1):
    """FUN_1401245c with the native out-cell: (clear, blocker_cell).

    On failure the second element is the first blocked cell (the
    param_5 out-cell FUN_14034ae8 consumes); on success None.
    """
    ok, cell = _reach_walk_impl(p1, p2, width=width, height=height,
                                pass_grid=pass_grid,
                                blocked1000=blocked1000,
                                blocked_id=blocked_id)
    return ok, cell


def reach_clear(p1, p2, *, width, height, pass_grid, blocked1000,
                blocked_id=-1):
    """FUN_1401245c battle-reach predicate, exact port.

    DDA line walk (same query-object layout: slope/counter/
    accumulator) whose per-cell test is FUN_1400fb1c: occupancy
    grid value must be -1 or == blocked_id AND the 0x1000 layer
    bit clear at the cell (blocked1000(x, y) -> bool). Callers:
    FUN_14034ae8 (resolver reach) and FUN_14034228. Constants
    PE-verified: slope numerator 1.0f at 0x1408e190, round offset
    f64 0.5 at 0x1408e188, accumulator seed 0.0 at 0x1408e194;
    ROUND = trunc(v + 0.5) (x87 CW truncate, as in los_clear).

    Endpoint semantics (all 8 branches): only intermediate cells
    are tested (steps 1..|major|-1; |major| < 2 walks nothing and
    returns True) — the target cell itself is the caller's
    actor-at-cell check. Native fb1c has no bounds test; the port
    fails closed (blocked) outside the grid, a caller-contract
    divergence documented here.
    """
    ok, _cell = _reach_walk_impl(p1, p2, width=width, height=height,
                                 pass_grid=pass_grid,
                                 blocked1000=blocked1000,
                                 blocked_id=blocked_id)
    return ok


def _reach_walk_impl(p1, p2, *, width, height, pass_grid, blocked1000,
                     blocked_id=-1):
    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]
    # (major_x, acc_subtract, minor_subtract) per quadrant block;
    # slope = (1.0f / major) * minor with SIGNED deltas (native
    # operand order IC190/major*minor in f32).
    if dx >= 0 and dy < 0:
        if -dy < dx:
            br = (True, False, False)
        else:
            br = (False, True, False)
    elif dx < 0 and dy < 0:
        if dx < dy:
            br = (True, False, True)
        else:
            br = (False, False, True)
    elif dx < 0:
        if dx < -dy:
            br = (True, True, False)
        else:
            br = (False, False, False)
    else:
        if dy < dx:
            br = (True, False, False)
        else:
            br = (False, False, False)
    major_x, acc_sub, minor_sub = br
    major = dx if major_x else dy
    minor = dy if major_x else dx
    steps = abs(major) - 1
    if steps < 1:
        return True, None
    slope = _f32(_f32(1.0 / _f32(float(major))) * _f32(float(minor)))
    sign_major = 1 if major > 0 else -1
    acc = _f32(0.0)
    for k in range(1, steps + 1):
        acc = _f32(acc - slope) if acc_sub else _f32(acc + slope)
        if major_x:
            cx = p1[0] + k * sign_major
            v = (float(p1[1]) - acc) if minor_sub else (float(p1[1]) + acc)
            cy = int(v + 0.5)
        else:
            cy = p1[1] + k * sign_major
            v = (float(p1[0]) - acc) if minor_sub else (float(p1[0]) + acc)
            cx = int(v + 0.5)
        if not (0 <= cx < width and 0 <= cy < height):
            return False, (cx, cy)
        gv = pass_grid[cy * width + cx]
        if gv != -1 and gv != blocked_id:
            return False, (cx, cy)
        if blocked1000(cx, cy):
            return False, (cx, cy)
    return True, None
