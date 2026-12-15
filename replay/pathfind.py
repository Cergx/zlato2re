"""Native path query driver, exact port of FUN_1400ff28 + FUN_1400ffd4
(Server.dll, query object DAT_14088da8; cost leaves in replay/pathcost.py).

Bound semantics (srv_p3 + EXE host_action_full decompiles,
runs/pathfind-port-20261215):

- ff28(this, pairStruct, budget): zeroes visited (w*h dwords at +0x14),
  seeds the cost manager with dest=(pair[+8], pair[+0xc]) and mode=1
  (FUN_140025ac), runs ffd4. ffd4 nonzero -> fail (0). Else back-walk
  parents (+0x10 stride-8 table) from the last current cell (+0x2c/+0x30)
  until the start pair (pair[0], pair[1]); path length at +0x40; return 1.
  The mode=0 twin FUN_14010d38 (find_path_to_dest) inlines the same
  blocks but pops until the dest cell itself surfaces (no budget cut),
  with an expansion counter abort past 0x834 gated on pair+0x10 and
  the gv_addon setting, then LOS-smooths the back-walked path
  (FUN_14014d70 when this+0x4c==0, else FUN_14012d4c; both take an
  explicit los predicate here).
- ffd4 loop per round: visited[current] = 2; then eight unrolled
  direction blocks in fixed order (dx,dy,cost): (+1,0,10), (-1,0,10),
  (0,+1,10), (0,-1,10), (+1,-1,14), (+1,+1,14), (-1,-1,14), (-1,+1,14).
  Per block: refresh bounds via EXE slot+0x48 (movement_action_
  00427e74: out = {mgr+0x328 width, mgr+0x32c height}); cand0 =
  current+delta; skip the block when cand0.x == 0 or cand0.y == 0 or
  cand0.x >= mgrW or cand0.y >= mgrH (signed compares), or when the
  EXE slot+0x64 test (FUN_00426234: collision bitfield at mgr+0x330,
  mask 0x100 << ((x&1) + 2*(y&1))) returns nonzero.
  Then the footprint gate (asm 140100d8-14010130, twin decompile
  q22 identical): for each footprint cell f in pairStruct+0x14 list
  (actor+0x5c4 <- template object +0x214, count +0x210),
  cand = f + current + delta: candX = listX + curX + dx,
  candY = listY + curY + dy. Out-of-bounds footprint cells are
  skipped (continue); the occupancy grid DAT_14088dac value at an
  in-bounds footprint cell being neither -1 (free) nor
  pairStruct+0x20 (actor+0x5d0 admitted-occupant id, default -1)
  ABORTS the whole direction block (asm 1401011c cmpl $-1/je next
  cell, 14010121 cmpl 0x20(%esi)/jne next block; live grid census
  iteration944: -1 = 121032 cells free, values 0..7 = 8 actors x9).
  Visited/parent/frontier are keyed on the cand0 CENTER cell only
  (asm 14010132 post-loop single check; earlier per-footprint-cell
  port reading was wrong for footprint != [(0,0)]): visited 2:
  ignore. visited 1: FUN_140027c4 improve -> on success parent =
  current. visited 0: mark 1, parent = current, FUN_140025cc insert.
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


def _expand_round(width, height, pass_grid, collision, mgr_w, mgr_h,
                  footprint, blocked_id, visited, parent, cost, cur):
    """One ffd4 round of direction blocks from cur (visited set by caller)."""
    for dx, dy, step in _DIRECTIONS:
        cand0x = cur[0] + dx
        cand0y = cur[1] + dy
        if cand0x == 0 or cand0y == 0:
            continue
        if cand0x >= mgr_w or cand0y >= mgr_h:
            continue
        if collision(cand0x, cand0y):
            continue
        admitted = True
        for fx, fy in footprint:
            cx = fx + cur[0] + dx
            cy = fy + cur[1] + dy
            if cx < 0 or cy < 0 or cx >= width or cy >= height:
                continue
            gv = pass_grid[cy * width + cx]
            if gv != -1 and gv != blocked_id:
                admitted = False
                break
        if not admitted:
            continue
        idx = cand0y * width + cand0x
        st = visited[idx]
        if st == 1:
            if cost.improve(cand0x, cand0y, step):
                parent[idx] = cur
            st = visited[idx]
        if st == 0:
            visited[idx] = 1
            parent[idx] = cur
            cost.insert(cand0x, cand0y, step)


def _back_walk(parent, width, cur, start):
    path = []
    node = cur
    while node != (start[0], start[1]):
        path.append(node)
        node = parent[node[1] * width + node[0]]
    path.append(node)
    return path


def find_path(width, height, pass_grid, collision, mgr_w, mgr_h,
                    start, dest, footprint, blocked_id=-1, budget=400, mode=1):
    cost = PathCost(width)
    cost.seed(dest[0], dest[1], mode)
    visited = [0] * (width * height)
    parent = [None] * (width * height)
    cur = (start[0], start[1])
    while True:
        visited[cur[1] * width + cur[0]] = 2
        _expand_round(width, height, pass_grid, collision, mgr_w, mgr_h,
                      footprint, blocked_id, visited, parent, cost, cur)
        budget_now = cost.budget_g()
        nxt = cost.pop()
        if nxt is None:
            return (False, [], None)
        cur = nxt
        if budget <= budget_now:
            return (True, _back_walk(parent, width, cur, start), cur)


def _smooth(raw, los):
    """Twin smoothing loop: from the last raw point (start), repeatedly
    take the first raw point (scanning from raw[0]) the LOS predicate
    accepts; stops when the kept point equals raw[0]. Native rescans
    from index 0 after every kept point (asm 14011b87-14011bc5:
    candidates raw[0..count-2] ascending); on scan exhaustion the
    native loop re-enters with kept unchanged (14011c23 -> 14011b77)
    and spins forever unless some candidate is accepted — the
    port raises ValueError instead (fail-closed divergence,
    documented)."""
    out = []
    kept = raw[-1]
    while kept != raw[0]:
        for cand in raw:
            if los(kept, cand):
                break
        if cand == kept:
            # No progress: the predicate rejected every point ahead of
            # kept (and kept itself). Native predicates accept their
            # own consecutive cells, so this is a caller-contract
            # violation; fail closed instead of looping forever.
            raise ValueError('los predicate made no smoothing progress')
        out.append(cand)
        kept = cand
    return out


def find_path_to_dest(width, height, pass_grid, collision, mgr_w, mgr_h,
                      start, dest, footprint, blocked_id=-1,
                      los=lambda a, b: True, abort_check=None):
    """FUN_14010d38 twin: mode-0 seed, pop until dest popped (no budget
    cut), then back-walk + LOS smoothing. Returns (found, smoothed,
    raw). abort_check mirrors the counter>0x834 world callback gate:
    invoked per non-dest pop past 2100 expansions when provided;
    returning False aborts (native return 0)."""
    cost = PathCost(width)
    cost.seed(dest[0], dest[1], 0)
    visited = [0] * (width * height)
    parent = [None] * (width * height)
    cur = (start[0], start[1])
    expansions = 0
    while True:
        visited[cur[1] * width + cur[0]] = 2
        _expand_round(width, height, pass_grid, collision, mgr_w, mgr_h,
                      footprint, blocked_id, visited, parent, cost, cur)
        nxt = cost.pop()
        if nxt is None:
            return (False, [], [])
        cur = nxt
        if cur == (dest[0], dest[1]):
            raw = _back_walk(parent, width, cur, start)
            return (True, _smooth(raw, los), raw)
        over = expansions > 0x834
        expansions += 1
        if over and abort_check is not None and not abort_check():
            return (False, [], [])
