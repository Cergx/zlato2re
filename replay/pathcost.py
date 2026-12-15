"""Native path-cost manager, exact port of the FUN_140025ac/25cc/27c4/
029dc/02ae0 leaf family on the Server.dll +0x44 grid object (the object
owned by the FUN_1400ff28/FUN_1400ffd4 path query, DAT_14088da8+0x44).

Decompiled semantics (srv_p3, runs/pathfind-port-20261215 + retained
astar-ffd4/pathquery-ff28 dumps):

- FUN_140025ac(obj, destx, desty, mode): seed. head(+0x20)=tail(+0x24)=0,
  cur_g(+0x14)=0, mode(+0x2c)=mode, dest(+0xc/+0x10)=(destx, desty).
  The ff28 caller seeds mode=1.
- Grid entries stride 0x18 indexed [y*w+x] (width at +4, base +0x28):
  +0 x, +4 y, +8 g, +0xc f, +0x10 prev, +0x14 next. The frontier is a
  sorted doubly-linked list (head +0x20 smallest f, tail +0x24).
- FUN_140025cc(obj, xy, step): insert/update. g = step + cur_g(+0x14);
  f = g + 12*ROUND(min*0.375+max) in mode 0, or
  f = g + 0xe100 - 96*ROUND(min*0.375+max) in mode != 0, where
  (min, max) are the sorted |destx-x|, |desty-y| deltas and the float
  constants at 0x1408c500/0x1408c504 are both 0.375f (PE-verified).
  obj+0 tracks the maximum f ever computed (unsigned compare).
  Insertion walks from the tail via prev while new_f < node_f (strict),
  then splices after the stop node; reaching the head's prev inserts
  at the head. Equal f therefore keeps insertion order (stable).
- FUN_140027c4(obj, xy, step): improvement check. Returns 0 when the
  list is empty. Computes the candidate f (same formulas; mode-0 uses
  the 0x1408c504 constant, also 0.375f), updates obj+0 max, and when
  candidate < entry.f rewrites entry.g = step + cur_g and entry.f:
  prev==0 (head) and tail (next==0) entries keep their position
  (fields only); middle entries are unlinked and re-spliced after the
  last prev-chain node with f <= candidate (walk stops at a node whose
  prev is 0 even if candidate undercuts the head — bug-for-bug).
- FUN_140029dc(obj, out): pop head. out.xy = head xy; cur_g = head.g
  (+0x14); head = head.next; new head.prev = 0. Returns 1, or 0 empty.
- FUN_14002ae0(obj): head.g if head else 0. The ffd4 budget test is
  `budget <= budget_g()` evaluated BEFORE the pop, i.e. in g-cost
  units (orthogonal step 10, diagonal 14), not expansion count.

The ffd4 driver itself is NOT ported: its per-block frontier list
comes from the DAT_14088e30 manager vtable (+0x48/+100 calls whose
result list feeds the direction blocks), whose semantics are not yet
bound. tick_override's path_ok therefore stays an explicit caller
input; this module supplies the exact cost leaves for that port.
"""

_ROUND_K = 0.375
_MODE1_BASE = 0xE100


class _Entry:
    __slots__ = ('x', 'y', 'g', 'f', 'prev', 'next')

    def __init__(self):
        self.x = 0
        self.y = 0
        self.g = 0
        self.f = 0
        self.prev = None
        self.next = None


class PathCost:
    """FUN_140025ac-seeded sorted frontier over a w*h entry grid."""

    def __init__(self, width):
        self.width = width
        self.entries = {}
        self.head = None
        self.tail = None
        self.cur_g = 0
        self.mode = 0
        self.dest_x = 0
        self.dest_y = 0
        self.max_f = 0

    def _heuristic(self, x, y):
        dx = abs(self.dest_x - x)
        dy = abs(self.dest_y - y)
        lo = dx if dx < dy else dy
        hi = dy if dx < dy else dx
        # Inline fistp ROUND under the process x87 CW: truncation
        # (FUN_1400619c sets CW bits 0x0C00=truncate explicitly for
        # its own converts; fixture-arbitrated 2026-12-15 for the
        # inline LOS ROUND sites, same CW). lo*0.375+hi is exact in
        # binary floating point (0.375 = 3/8), int() = trunc here.
        return int(lo * _ROUND_K + hi)

    def _f(self, g, x, y):
        h = self._heuristic(x, y)
        if self.mode == 0:
            return g + h * 0xC
        return g + _MODE1_BASE - h * 0x60

    def _entry(self, x, y):
        key = (x, y)
        e = self.entries.get(key)
        if e is None:
            e = _Entry()
            self.entries[key] = e
        return e

    @staticmethod
    def _u32(v):
        # Native f compares are unsigned (jae/jb in insert/improve
        # asm); mode-1 f can go negative and then sorts huge.
        return v & 0xFFFFFFFF

    def _track_max(self, f):
        # native update is an unsigned compare against obj+0
        fu = f & 0xFFFFFFFF
        if fu > self.max_f:
            self.max_f = fu

    def seed(self, dest_x, dest_y, mode):
        """FUN_140025ac."""
        self.head = None
        self.tail = None
        self.cur_g = 0
        self.mode = mode
        self.dest_x = dest_x
        self.dest_y = dest_y

    def insert(self, x, y, step):
        """FUN_140025cc: set g/f, splice into the sorted list by f."""
        e = self._entry(x, y)
        g = step + self.cur_g
        f = self._f(g, x, y)
        e.g = g
        e.f = f
        self._track_max(f)
        e.x = x
        e.y = y
        if self.head is None:
            e.prev = None
            e.next = None
            self.head = e
            self.tail = e
            return
        node = self.tail
        nf = node.f
        fu = self._u32(f)
        while fu < self._u32(nf):
            prev = node.prev
            if prev is None:
                e.prev = None
                e.next = node
                self.head = e
                node.prev = e
                return
            node = prev
            nf = node.f
        # splice after node
        nxt = node.next
        e.prev = node
        e.next = nxt
        node.next = e
        if nxt is None:
            self.tail = e
        else:
            nxt.prev = e

    def improve(self, x, y, step):
        """FUN_140027c4: lower entry g/f when the candidate wins."""
        if self.head is None:
            return False
        e = self._entry(x, y)
        g = step + self.cur_g
        f = self._f(g, x, y)
        self._track_max(f)
        if not self._u32(f) < self._u32(e.f):
            return False
        e.f = f
        e.g = g
        prev = e.prev
        if prev is None:
            return True
        if e.next is None:
            return True
        # walk prev chain while candidate undercuts node f
        node = prev
        nf = node.f
        fu = self._u32(f)
        while fu < self._u32(nf):
            p = node.prev
            if p is None:
                break
            node = p
            nf = node.f
        # unlink e, splice after node (native placement, even when the
        # walk stopped at the head with f still below head.f)
        nxt = e.next
        prev.next = nxt
        nxt.prev = prev
        after = node.next
        e.prev = node
        e.next = after
        node.next = e
        if after is None:
            self.tail = e
        else:
            after.prev = e
        return True

    def pop(self):
        """FUN_140029dc: extract the head (smallest f)."""
        head = self.head
        if head is None:
            return None
        out = (head.x, head.y)
        self.cur_g = head.g
        nxt = head.next
        self.head = nxt
        if nxt is not None:
            nxt.prev = None
        else:
            self.tail = None
        return out

    def budget_g(self):
        """FUN_14002ae0: head g or 0 when empty."""
        return self.head.g if self.head is not None else 0
