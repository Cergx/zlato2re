"""Native path query driver, exact port of FUN_1400ff28 + FUN_1400ffd4
(Server.dll, query object DAT_14088da8; cost leaves in replay/pathcost.py).

Bound semantics (srv_p3 + EXE host_action_full decompiles,
runs/pathfind-port-20261216):

- ff28(this, pairStruct, budget): zeroes visited (w*h dwords at +0x14),
  seeds the cost manager with dest=(pair[+8], pair[+0xc]) and mode=1
  (FUN_140025ac), runs ffd4. ffd4 nonzero -> fail (0). Else back-walk
  parents (+0x10 stride-8 table) from the last current cell (+0x2c/+0x30)
  until the start pair (pair[0], pair[1]); path length at +0x40; return 1.
  The mode=0 twin FUN_14010d38 inlines the same loop; not ported.
- ffd4 loop per round: visited[current] = 2; then eight unrolled
  direction blocks in fixed order (dx,dy,cost): (+1,0,10), (-1,0,10),
  (0,+1,10), (0,-1,10), (+1,-1,14), (+1,+1,14), (-1,-1,14), (-1,+1,14).
  Per block: refresh bounds via EXE slot+0x48 (movement_action_
  00427e74: out = {mgr+0x328 width, mgr+0x32c height}); cand0 =
  current+delta; skip the block when cand0.x == 0 or cand0.y == 0 or
  cand0.x >= mgrW or cand0.y >= mgrH (signed compares), or when the
  EXE slot+0x64 test (FUN_00426234: collision bitfield at mgr+0x330,
  mask 0x100 << ((x&1) + 2*(y&1))) returns nonzero.
  Then for each footprint cell f in pairStruct+0x14 list
  (actor+0x5c4 <- template object +0x214, count +0x210):
  cand = f + current + delta (asm-verified):
  candX = listX + curX + dx, candY = listY + curY + dy.
  Skip when cand out of [0,w)x[0,h) (this+0x50/+0x54), or the
  passability grid DAT_14088dac value is -1 or == pairStruct+0x20
  blocked id (actor+0x5d0, default -1). visited 2: ignore. visited 1:
  FUN_140027c4 improve -> on success parent = current. visited 0:
  mark 1, parent = current, FUN_140025cc insert.
  Round tail: budget test `budget <= FUN_14002ae0()` (head.g BEFORE
  the pop); pop (FUN_140029dc): empty -> return 1 (ff28 fail);
  else current = popped, and on budget hit write current into the
  pair struct dest slots (+8/+0xc, overwriting dest) and return 0.
  So ff28 "success" is budget exhaustion with a parent chain back to
  start; frontier exhaustion is failure (unreachable).

Explicit inputs mirror the native boundaries: pass_grid (DAT_14088dac
contents), collision (EXE +0x64 bit test), mgr_w/mgr_h (EXE +0x48 out),
footprint (template list), blocked_id (pair+0x20).
"""

from replay.pathcost import PathCost

_DIRECTIONS = (
    (1, 0, 10), (-1, 0, 10), (0, 1, 10), (0, -1, 10),
    (1, -1, 14), (1, 1, 14), (-1, -1, 14), (-1, 1, 14),
)


def find_path(width, height, pass_grid, collision, mgr_w, mgr_h,
                    start, dest, footprint, blocked_id=-1, budget=400, mode=1):
    cost = PathCost(width)
    cost.seed(dest[0], dest[1], mode)
    visited = [0] * (width * height)
    parent = [None] * (width * height)
    cur = (start[0], start[1])
    while True:
        visited[cur[1] * width + cur[0]] = 2
        for dx, dy, step in _DIRECTIONS:
            cand0x = cur[0] + dx
            cand0y = cur[1] + dy
            if cand0x == 0 or cand0y == 0:
                continue
            if cand0x >= mgr_w or cand0y >= mgr_h:
                continue
            if collision(cand0x, cand0y):
                continue
            for fx, fy in footprint:
                cx = fx + cur[0] + dx
                cy = fy + cur[1] + dy
                if cx < 0 or cy < 0 or cx >= width or cy >= height:
                    continue
                gv = pass_grid[cy * width + cx]
                if gv == -1 or gv == blocked_id:
                    continue
                idx = cy * width + cx
                st = visited[idx]
                if st == 1:
                    if cost.improve(cx, cy, step):
                        parent[idx] = cur
                    st = visited[idx]
                if st == 0:
                    visited[idx] = 1
                    parent[idx] = cur
                    cost.insert(cx, cy, step)
        budget_now = cost.budget_g()
        nxt = cost.pop()
        if nxt is None:
            return (False, [], None)
        cur = nxt
        if budget <= budget_now:
            # ff28 back-walk from cur to start via parents
            path = []
            node = cur
            while node != (start[0], start[1]):
                path.append(node)
                node = parent[node[1] * width + node[0]]
            path.append(node)
            return (True, path, cur)
