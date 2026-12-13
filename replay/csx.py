"""CSX decoder - corpus-confirmed layout, alpha inversion and colour key.

Layout (CORPUS_CONFIRMED on 5859/5859 mask files):
    int32  paletteCount          (256 on every corpus file)
    BGRA   fillColor
    BGRA   palette[paletteCount]  (bytes stored B,G,R,A)
    int32  width, int32 height
    int32  lineOffsets[height+1]  (first == 0, last == len(payload), monotonic)
    byte   payload[lineOffsets[height]]

Opcodes: 105 skip one pixel, 106 run (colour,count), 108 clear run,
107 escaped literal (ABSENT from the whole corpus), otherwise the byte is a
palette index.

`previous_pixel_side_effect` selects between the two legacy behaviours, which
differ only at opcode 106: the C# variant also rewrites the pixel immediately
before the run. Native behaviour is UNKNOWN; default is the TypeScript
(no side effect) reading, which renders cleaner.
"""
from __future__ import annotations

import struct

from dataclasses import dataclass, field
from typing import List, Tuple

# This decoder is SEMANTICALLY NEUTRAL. It recovers the encoded image (palette,
# fill, dimensions, scanline offsets, opcodes, index data) and applies only the
# format-level alpha convention BOTH legacy lineages apply (255 - stored).
# It does not decide what a CSX image MEANS. The colour key and the
# coverage/occlusion reading belong to the consumer (see compositor.py) and only
# for resources some consumer has actually proven to be masks.


class CsxError(ValueError):
    pass


@dataclass
class Csx:
    width: int
    height: int
    fill: Tuple[int, int, int, int]          # stored B,G,R,A
    palette: List[Tuple[int, int, int, int]]
    pixels: List[int] = field(default_factory=list)

    def raw(self, x: int, y: int):
        """Raw stored B,G,R,A of the palette entry this pixel references."""
        idx = self.pixels[y * self.width + x]
        return self.fill if idx < 0 else self.palette[idx]

    def rgba(self, x: int, y: int):
        """(r,g,b,a) with the format-level alpha inversion (255 - stored)."""
        b, g, r, a = self.raw(x, y)
        return (r, g, b, 255 - a)


_DECODE_CACHE = {}


def decode(data: bytes, previous_pixel_side_effect: bool = False) -> Csx:
    """Memoized decode: scene loading re-decodes the same packaged
    lightmaps on every panel prepare; the bytes are immutable inputs
    and consumers only read the palette/pixels."""
    import hashlib
    key = (hashlib.sha256(data).digest(), previous_pixel_side_effect)
    cached = _DECODE_CACHE.get(key)
    if cached is not None:
        return cached
    result = _decode_uncached(data, previous_pixel_side_effect)
    if len(_DECODE_CACHE) >= 64:
        _DECODE_CACHE.clear()
    _DECODE_CACHE[key] = result
    return result


def _decode_uncached(data: bytes, previous_pixel_side_effect: bool = False) -> Csx:
    if len(data) < 12:
        raise CsxError("too short")
    (count,) = struct.unpack_from("<i", data, 0)
    if count <= 0 or count > 256:
        raise CsxError("palette count %d out of range" % count)
    fill = tuple(data[4:8])
    palette = [tuple(data[8 + 4 * i: 12 + 4 * i]) for i in range(count)]
    off = 8 + 4 * count
    w, h = struct.unpack_from("<ii", data, off)
    off += 8
    if w <= 0 or h <= 0:
        raise CsxError("bad dimensions %dx%d" % (w, h))
    if off + 4 * (h + 1) > len(data):
        raise CsxError("truncated offset table")
    offsets = list(struct.unpack_from("<%di" % (h + 1), data, off))
    off += 4 * (h + 1)
    payload = data[off:]
    if offsets[0] != 0:
        raise CsxError("first line offset %d" % offsets[0])
    if offsets[-1] != len(payload):
        raise CsxError("final line offset %d != payload %d" % (offsets[-1], len(payload)))
    if any(offsets[i] > offsets[i + 1] for i in range(h)):
        raise CsxError("line offsets not monotonic")

    pixels = [-1] * (w * h)
    for y in range(h):
        bi, pi, end = offsets[y], y * w, y * w + w
        row_start = pi
        while pi < row_start + w and bi < offsets[y + 1]:
            op = payload[bi]
            bi += 1
            if op == 105:
                pi += 1
            elif op == 106:
                color, run = payload[bi], payload[bi + 1]
                bi += 2
                if color >= count:
                    raise CsxError("run colour %d >= palette %d" % (color, count))
                if run == 0:
                    raise CsxError("zero-length run")
                run = min(run, row_start + w - pi)
                for i in range(run):
                    pixels[pi + i] = color
                if previous_pixel_side_effect and pi != row_start:
                    pixels[pi - 1] = color
                pi += run
            elif op == 108:
                run = payload[bi]
                bi += 1
                pi += min(run, row_start + w - pi)
            elif op == 107:
                color = payload[bi]
                bi += 1
                if color >= count:
                    raise CsxError("literal colour %d >= palette %d" % (color, count))
                pixels[pi] = color
                if previous_pixel_side_effect and pi != row_start:
                    pixels[pi - 1] = color
                pi += 1
            else:
                if op >= count:
                    raise CsxError("literal %d >= palette %d" % (op, count))
                pixels[pi] = op
                pi += 1
        if pi != row_start + w:
            raise CsxError("row %d decoded %d/%d" % (y, pi - row_start, w))
        if bi != offsets[y + 1]:
            raise CsxError("row %d left %d bytes" % (y, offsets[y + 1] - bi))
    return Csx(w, h, fill, palette, pixels)
