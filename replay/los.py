"""Native LOS predicate FUN_14014d70 (Server.dll query object method),
exact port used by the FUN_14010d38 twin smoothing (this+0x4c==0
branch; FUN_14012d4c remains scoped).

Structure recovered from the full decompile (runs/pathfind-port-
20261216/q37) with PE-verified constants (slope numerator 1.0f at
0x1408e1b0, round offset 0.0f at 0x1408e1a8): eight octant branches
selected by (sign dx, sign dy, |dx| vs |dy|), each a DDA walk:

- dominant axis steps by sign; minor coordinate accumulates the
  float slope (minorDelta * (1.0f/majorDelta), f32 arithmetic with
  per-step rounded accumulation into the this+0x38 slot) and takes
  ROUND(p1.minor -/+ acc) per branch (x87 round-half-even).
- endpoint inclusion differs by branch (verified per branch):
  included B1(dx<0,dy<0,x) B2(dx<0,dy<0,y) B3(dx<0,dy>=0,x)
  B6(dx>=0,dy<0,y); excluded (final step skipped, loop guards
  |major| > 1) B4(dx<0,dy>=0,y) B5(dx>=0,dy<0,x)
  B7(dx>=0,dy>=0,x) B8(dx>=0,dy>=0,y).
- per-step rejection (return 0/blocked): cellMajor == 0 or
  cellMinor == 0 or cellX >= mgr_w or cellY >= mgr_h (EXE slot+0x48
  dims, compared as in ffd4 asm), or collision slot+0x64 nonzero,
  or any footprint-shifted cell in-bounds with pass_grid != -1 and
  != blocked_id (native polarity, bug-for-bug: passable footprint
  cells BLOCK the line). Exhausting the steps returns 1 (clear).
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
            base = _f32(float(p1[1]))
            v = _f32(base - acc) if minor_sub else _f32(base + acc)
            cy = round(v)
        else:
            cy = p1[1] + k * sign_major
            base = _f32(float(p1[0]))
            v = _f32(base - acc) if minor_sub else _f32(base + acc)
            cx = round(v)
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
