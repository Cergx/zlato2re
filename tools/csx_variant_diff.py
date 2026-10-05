"""Render CSX masks under both legacy decodeLine variants and measure divergence.

Parsing alone cannot discriminate: TS and C# both parse 5702/5702. They differ in
whether opcode 106 (run) and 107 (literal) also rewrite the PREVIOUS decoded
pixel, which changes the image without changing validity.

Writes diagnostic PNGs to --render.
"""
from __future__ import annotations

import argparse
import collections
import glob
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from csx_probe import read_header, MASK_GLOB  # noqa: E402

from PIL import Image


def decode(path, prev_pixels):
    d = open(path, "rb").read()
    count, fill, palette, w, h, offsets, payload = read_header(d)
    pixels = [-1] * (w * h)
    for y in range(h):
        bi, pi, pend = offsets[y], y * w, y * w + w
        end = offsets[y + 1]
        while pi < pend and bi < end:
            op = payload[bi]
            bi += 1
            if op == 105:
                pi += 1
            elif op == 106:
                color = payload[bi]
                run = payload[bi + 1]
                bi += 2
                run = min(run, pend - pi)
                for i in range(run):
                    pixels[pi + i] = color
                if prev_pixels and pi != y * w:
                    pixels[pi - 1] = color
                pi += run
            elif op == 108:
                pi += min(payload[bi], pend - pi)
                bi += 1
            elif op == 107:
                color = payload[bi]
                bi += 1
                pixels[pi] = color
                if prev_pixels and pi != y * w:
                    pixels[pi - 1] = color
                pi += 1
            else:
                pixels[pi] = op
                pi += 1
    return count, fill, palette, w, h, pixels


def to_rgba(palette, fill, w, h, pixels):
    """Palette/fill bytes are stored B,G,R,A; both legacy decoders invert the alpha
    byte (255 - a) and return (r,g,b,a)."""
    img = Image.new("RGBA", (w, h))
    px = img.load()
    pal = [(c[2], c[1], c[0], 255 - c[3]) for c in palette]
    fl = (fill[2], fill[1], fill[0], 255 - fill[3])
    for i, idx in enumerate(pixels):
        px[i % w, i // w] = pal[idx] if idx >= 0 else fl
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", default="")
    ap.add_argument("--sample", type=int, default=60)
    ap.add_argument("--glob", default=MASK_GLOB)
    args = ap.parse_args()

    files = sorted(glob.glob(args.glob))
    print("files: %d" % len(files))

    differ = 0
    ratios = []
    worst = []
    for path in files:
        _, _, _, w, h, a = decode(path, False)
        _, _, _, _, _, b = decode(path, True)
        n = w * h
        diff = sum(1 for x, y in zip(a, b) if x != y)
        if diff:
            differ += 1
            ratios.append(diff / n)
            worst.append((diff / n, path, w, h))
        if args.render and diff:
            os.makedirs(args.render, exist_ok=True)
            name = os.path.basename(os.path.dirname(os.path.dirname(
                os.path.dirname(path)))) + "_" + os.path.basename(path)
            ca, fa, pa, wa, ha, _ = decode(path, False)
            cb, fb, pb, wb, hb, _ = decode(path, True)
            to_rgba(pa, fa, wa, ha, a).save(os.path.join(args.render, name[:-4] + "_TS.png"))
            to_rgba(pb, fb, wb, hb, b).save(os.path.join(args.render, name[:-4] + "_CS.png"))

    print("files where TS and C# pixels DIFFER: %d of %d" % (differ, len(files)))
    if ratios:
        ratios.sort()
        print("  differing-pixel ratio: min %.4f  median %.4f  max %.4f"
              % (ratios[0], ratios[len(ratios) // 2], ratios[-1]))
    worst.sort(reverse=True)
    for r, p, w, h in worst[:5]:
        print("  worst: %-60s %dx%d  %.2f%% pixels differ" % (p[-58:], w, h, 100 * r))
    return 0


if __name__ == "__main__":
    sys.exit(main())