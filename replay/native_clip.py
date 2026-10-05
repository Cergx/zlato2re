"""Native-confirmed MDSC placement geometry.

Contract recovered from Client.dll (PROVEN_STATIC):
  0x1202F26E/0x1202F28D  two service vtable+0x20 calls; destination is
                         (24*x - record[+0], 18*y - record[+4])
  0x1202F2A1             negative delta -> clamp to 0, accumulate |d| into the
                         offset accumulator (0x1211130C / 0x12111310) and wrap
                         one whole cell (24 / 18)
  0x1202F392/0x1202F3D5  extent clamped to the object bounds obj+0xB4 / obj+0xB8
  0x12015D38             two USER32!SetRect calls build the placement rect and
                         the object bounds rect
  0x12015C98             hand-rolled IntersectRect: edge-overlap rejection,
                         per-edge clipping, empty-result detection

`clip` returns (ok, dest, extent, carry_x, carry_y). `ok == False` means the
intersection is empty and the placement is DROPPED - the native failure return is
`xor eax,eax`.

No bitmap operation is modelled: none was found on this path. The green-channel
coverage compositor stays DIAGNOSTIC (mask_consumer.py) and must not be wired
into the normal renderer.
"""

CELL_W, CELL_H = 24, 18


def delta(destination, cell_index):
    """Native: dest = 24*x - record[+0] (resp. 18*y - record[+4])."""
    return CELL_W * cell_index - destination


def wrap(delta_value, carry):
    """Native branch on the sign of the delta.

    Positive: keep the carry unchanged. Negative: clamp the in-cell offset to 0,
    accumulate |delta| into the carry and advance one whole cell.
    """
    if delta_value >= 0:
        # positive: the delta IS the in-cell origin offset
        return delta_value, carry, 0
    # negative: clamp the in-cell offset to 0, carry |delta|, advance one cell
    return 0, carry + abs(delta_value), -1


def extent(origin, carry, cell, object_extent):
    """Native stores origin + cell - carry, then clamps to the object bound.

    `origin` is the register value AFTER the sign branch: the delta itself when it
    is positive, 0 when it was negative (the native code does `xor ecx,ecx`).
    """
    return min(origin + cell - carry, object_extent)


def clip(dx, dy, carry_x, carry_y, obj_w, obj_h):
    """Full contract. Returns (ok, rect, extent, carry_x, carry_y).

    dx/dy ARE the signed destination deltas (24*x - record[+0], 18*y - record[+4]).
    rect is the placement rect (left, top, right, bottom); extent is (w, h) after
    the object clamp. A non-ok result means DROP.
    """
    ox, cx, _ = wrap(dx, carry_x)
    oy, cy, _ = wrap(dy, carry_y)
    w = extent(ox, cx, CELL_W, obj_w)
    h = extent(oy, cy, CELL_H, obj_h)

    left, top = ox, oy
    right, bottom = left + w, top + h

    # hand-rolled IntersectRect: reject on any non-overlapping edge
    if (bottom <= 0 or left >= obj_w or bottom <= top or right <= left):
        return False, None, None, cx, cy
    # per-edge clipping against the object rect (0, 0, obj_w, obj_h)
    if left < 0:
        cx += -left
        left = 0
    if top < 0:
        cy += -top
        top = 0
    if right > obj_w:
        right = obj_w
    if bottom > obj_h:
        bottom = obj_h
    # empty-result detection
    if right <= left or bottom <= top:
        return False, None, None, cx, cy
    return True, (left, top, right, bottom), (right - left, bottom - top), cx, cy


def _self_check():
    # positive delta: origin IS the delta; X cell 24, Y cell 18
    ok, r, e, cx, cy = clip(5, 5, 0, 0, 40, 30)
    assert ok and r == (5, 5, 34, 28) and e == (29, 23), (r, e)
    # negative delta: clamp to 0, carry |delta|, advance one cell
    ok, r, e, cx, cy = clip(-7, -3, 0, 0, 40, 30)
    assert ok and r == (0, 0, 17, 15) and cx == 7 and cy == 3, (r, cx, cy)
    # extent clamped down to the object bound, rect clipped to it
    ok, r, e, cx, cy = clip(20, 15, 0, 0, 24, 18)
    assert ok and r == (20, 15, 24, 18) and e == (4, 3), (r, e)
    # a placement entirely outside the object is DROPPED (native xor eax,eax)
    ok, r, e, cx, cy = clip(100, 100, 0, 0, 24, 18)
    assert ok is False and r is None and e is None, (ok, r, e)
    # empty intersection -> drop
    ok, r, e, cx, cy = clip(100, 100, 0, 0, 24, 18)
    assert ok is False and r is None, (ok, r)
    print('native_clip self-check PASS')


if __name__ == '__main__':
    _self_check()