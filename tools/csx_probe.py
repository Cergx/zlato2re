"""CSX probe: validate the header/payload grammar and compare the two legacy
decodeLine variants (TypeScript vs C#) over the whole mask corpus.

Variants differ only in whether opcode 106 (run) and 107 (literal) also
rewrite the PREVIOUS decoded pixel, and in whether an over-long run is
clamped (C#) or rejected (TS).

Usage:  python tools/csx_probe.py [--limit N] [--render DIR]
"""
from __future__ import annotations

import argparse
import collections
import glob
import os
import struct
import sys

MASK_GLOB = ".tmp/patched/levels/pack/*/bitmaps/masks/mask_*.csx"

OP_SKIP = 105
OP_RUN = 106
OP_LITERAL = 107
OP_CLEAR = 108


class Fail(Exception):
    pass


def read_header(d: bytes):
    if len(d) < 12:
        raise Fail("too short")
    (count,) = struct.unpack_from("<i", d, 0)
    if count <= 0 or count > 256:
        raise Fail("palette_count=%d" % count)
    off = 8 + 4 * count  # int32 count + BGRA fill + count*BGRA palette
    fill = d[4:8]
    palette = [tuple(d[8 + 4 * i: 12 + 4 * i]) for i in range(count)]
    if off + 8 > len(d):
        raise Fail("truncated before dims")
    w, h = struct.unpack_from("<ii", d, off)
    off += 8
    if w <= 0 or h <= 0 or w > 20000 or h > 20000:
        raise Fail("dims=%dx%d" % (w, h))
    need = 4 * (h + 1)
    if off + need > len(d):
        raise Fail("truncated in offsets")
    offsets = list(struct.unpack_from("<%di" % (h + 1), d, off))
    off += need
    payload = d[off:]
    if offsets[0] != 0:
        raise Fail("offsets[0]=%d" % offsets[0])
    if offsets[-1] != len(payload):
        raise Fail("offsets[-1]=%d payload=%d" % (offsets[-1], len(payload)))
    if any(offsets[i] > offsets[i + 1] for i in range(h)):
        raise Fail("offsets not monotonic")
    return count, fill, palette, w, h, offsets, payload


def decode_line(payload, start, end, pixels, pixel_start, width, count, prev_pixels):
    """Return (failure_or_None, opcode_counter, consumed_all).

    prev_pixels=True emulates the C# variant that also rewrites pixels[i-1].
    """
    bi, pi, pend = start, pixel_start, pixel_start + width
    ops = collections.Counter()
    while pi < pend and bi < end:
        op = payload[bi]
        bi += 1
        if op == OP_SKIP:
            pi += 1
            ops[op] += 1
        elif op == OP_RUN:
            if bi + 1 >= end:
                return "run_truncated", ops, False
            color = payload[bi]
            run = payload[bi + 1]
            bi += 2
            if run == 0:
                return "run_zero", ops, False
            if color >= count:
                return "run_palette_oob", ops, False
            if prev_pixels:
                run = min(run, pend - pi)
            elif run > pend - pi:
                return "run_overrun", ops, False
            for i in range(run):
                pixels[pi + i] = color
            if prev_pixels and pi != pixel_start:
                pixels[pi - 1] = color
            pi += run
            ops[op] += 1
        elif op == OP_LITERAL:
            if bi >= end:
                return "literal_truncated", ops, False
            color = payload[bi]
            bi += 1
            if color >= count:
                return "literal_palette_oob", ops, False
            pixels[pi] = color
            if prev_pixels and pi != pixel_start:
                pixels[pi - 1] = color
            pi += 1
            ops[op] += 1
        elif op == OP_CLEAR:
            if bi >= end:
                return "clear_truncated", ops, False
            run = payload[bi]
            bi += 1
            if run == 0:
                return "clear_zero", ops, False
            if prev_pixels:
                run = min(run, pend - pi)
            elif run > pend - pi:
                return "clear_overrun", ops, False
            pi += run
            ops[op] += 1
        else:
            if op >= count:
                return "default_palette_oob", ops, False
            pixels[pi] = op
            pi += 1
            ops[op] += 1
    if pi != pend:
        return "short_row", ops, False
    return None, ops, bi == end


def run_variant(path, prev_pixels):
    d = open(path, "rb").read()
    try:
        count, fill, palette, w, h, offsets, payload = read_header(d)
    except Fail as e:
        return ("header:" + str(e), None)
    pixels = [-1] * (w * h)
    ops = collections.Counter()
    for y in range(h):
        err, o, consumed = decode_line(payload, offsets[y], offsets[y + 1],
                                       pixels, y * w, w, count, prev_pixels)
        ops.update(o)
        if err:
            return ("line%d:%s" % (y, err), ops)
        if not consumed:
            return ("line%d:trailing_bytes" % y, ops)
    return None, ops


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    files = sorted(glob.glob(MASK_GLOB))
    if args.limit:
        files = files[: args.limit]
    print("CSX mask files: %d" % len(files))
    print("variant A = TypeScript (no previous-pixel rewrite, strict runs)")
    print("variant B = C#         (previous-pixel rewrite, clamped runs)\n")

    stats = {}
    for name, prev in (("TS", False), ("CS", True)):
        fails = collections.Counter()
        classes = collections.Counter()
        ops = collections.Counter()
        dims = collections.Counter()
        counts = collections.Counter()
        ok = 0
        for path in files:
            err, o = run_variant(path, prev)
            if err:
                classes[err.split(":")[0] if ":" in err else err] += 1
                fails[err.split(":")[-1]] += 1
            else:
                ok += 1
                d = open(path, "rb").read()
                counts[struct.unpack_from("<i", d, 0)[0]] += 1
                w, h = struct.unpack_from("<ii", d, 8 + 4 * struct.unpack_from("<i", d, 0)[0])
                dims[(w, h)] += 1
                ops.update(o)
        stats[name] = (ok, fails, classes, ops, dims, counts)
        print("%s: ok=%d fail=%d  (%.2f%% pass)" % (name, ok, len(files) - ok,
                                                    100.0 * ok / len(files)))
        if fails:
            print("   failure classes:")
            for k, v in fails.most_common(12):
                print("      %-28s %d" % (k, v))
        print("   opcodes: " + ", ".join("%d:%d" % (k, v) for k, v in sorted(ops.items())[:8]))
        print("   distinct dims: %d  distinct palette counts: %d" % (len(dims), len(counts)))
        print()

    a, b = stats["TS"], stats["CS"]
    print("DISCRIMINATOR: TS ok=%d vs CS ok=%d -> %s"
          % (a[0], b[0],
             "identical" if a[0] == b[0] else "variants differ on %d files"
             % abs(a[0] - b[0])))
    return 0


if __name__ == "__main__":
    sys.exit(main())