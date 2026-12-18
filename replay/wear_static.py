"""Static wear appearance: one cell from an explicit layer set and orders.

Pure assembly. The caller supplies already-decoded layers, each with its
canvas position in the common HAD/IAD origin, plus the admissible draw
orders (bottom to top). This module reads no files, knows no run artifacts,
no original screenshots and no host paths, and imports nothing from
``tools``.

Positions are descriptor values only: the bottom of a layer's bounding box
is never treated as a support ("feet") point.

Colour model: the measured RGB565 truncation ``rgb & (248, 252, 248)``.
Uniqueness is decided on that masked model alone - the low bits are not
established by the evidence, so they are never reported as proven. When two
layers have different source RGB that collapse to the same masked colour,
the pixel is NOT ambiguous in the measured model but the collapse is
reported separately.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Mapping, Tuple

import numpy as np

QUANT_MASK = (248, 252, 248)


class WearStaticError(ValueError):
    """The layer set, geometry or order list violates the assembly contract."""

    def __init__(self, reason, **detail):
        self.reason = reason
        self.detail = detail
        parts = ['%s=%r' % (key, detail[key]) for key in sorted(detail)]
        super().__init__('%s%s' % (reason, (': ' + ' '.join(parts))
                                   if parts else ''))


@dataclass(frozen=True)
class Layer:
    """One decoded sheet cell placed on the cell canvas (common origin)."""

    kind: str
    pixels: np.ndarray          # (h, w, 4) uint8 RGBA
    x: int
    y: int


@dataclass(frozen=True)
class Assembly:
    """Per-pixel outcome over all admissible orders (measured 565 model)."""

    canvas: Tuple[int, int]
    layers: Tuple[str, ...]
    orders: int
    status: str                 # EXACT | AMBIGUOUS
    colours: Mapping[Tuple[int, int], Tuple[int, int, int]]
    top_layers: Mapping[Tuple[int, int], Tuple[str, ...]]
    ambiguous: Tuple[Mapping, ...]
    collapsed: Tuple[Mapping, ...] = field(default=())
    # Pre-rendered RGBA when the caller skipped the per-pixel diagnostics;
    # frame() then returns it instead of drawing ``colours``.
    array: np.ndarray = None

    def frame(self):
        """RGBA array: established masked colour, opaque on the silhouette."""
        if self.array is not None:
            return self.array
        width, height = self.canvas
        out = np.zeros((height, width, 4), dtype=np.uint8)
        for (x, y), colour in self.colours.items():
            out[y, x] = (colour[0], colour[1], colour[2], 255)
        return out


def quantize(colour):
    """The measured RGB565 truncation: the only bits the evidence pins."""
    return tuple(int(v) & m for v, m in zip(colour, QUANT_MASK))


def cut_layer(sheet, grid, kind, row, column, x, y):
    """One RGBA cell of a decoded sheet placed at (x, y).

    ``sheet`` is a decoded CSX (``width``/``height``/``rgba``); ``grid`` is
    ``(columns, rows, frame_w, frame_h)`` from the cell descriptor. A cell
    index outside the descriptor grid is refused, never clamped.
    """
    columns, rows, frame_w, frame_h = grid
    if not (0 <= row < rows and 0 <= column < columns):
        raise WearStaticError('cell index out of range', row=row,
                              column=column, rows=rows, columns=columns)
    if frame_w <= 0 or frame_h <= 0:
        raise WearStaticError('missing resource', kind=kind,
                              frame=(frame_w, frame_h))
    pixels = np.zeros((frame_h, frame_w, 4), dtype=np.uint8)
    for yy in range(frame_h):
        sy = row * frame_h + yy
        if sy >= sheet.height:
            continue
        for xx in range(frame_w):
            sx = column * frame_w + xx
            if sx >= sheet.width:
                continue
            if sheet.pixels[sy * sheet.width + sx] < 0:
                continue        # the fill colour is not part of the cell
            pixels[yy, xx] = sheet.rgba(sx, sy)
    return Layer(kind, pixels, x, y)


def _validate(layers, orders, canvas):
    if not layers:
        raise WearStaticError('no layers')
    kinds = []
    for layer in layers:
        if layer.kind in kinds:
            raise WearStaticError('duplicate layer', kind=layer.kind)
        kinds.append(layer.kind)
        pixels = layer.pixels
        if not isinstance(pixels, np.ndarray) or pixels.ndim != 3 \
                or pixels.shape[2] != 4:
            raise WearStaticError('bad layer pixels', kind=layer.kind,
                                  shape=getattr(pixels, 'shape', None))
        if pixels.shape[0] <= 0 or pixels.shape[1] <= 0:
            raise WearStaticError('missing resource', kind=layer.kind)
        alpha = pixels[..., 3]
        bad = (alpha > 0) & (alpha < 255)
        if bad.any():
            yy, xx = np.nonzero(bad)[0][0], np.nonzero(bad)[1][0]
            raise WearStaticError('non-binary alpha', kind=layer.kind,
                                  at=(int(xx), int(yy)),
                                  value=int(alpha[yy, xx]))
    kinds = tuple(sorted(kinds))
    if not orders:
        raise WearStaticError('no admissible orders')
    seen = set()
    for order in orders:
        order = tuple(order)
        if len(set(order)) != len(order):
            raise WearStaticError('duplicate layer in order', order=order)
        if set(order) != set(kinds):
            raise WearStaticError('incomplete order', order=order,
                                  layers=kinds)
        if order in seen:
            raise WearStaticError('duplicate order', order=order)
        seen.add(order)
    if canvas is not None:
        width, height = canvas
        if width <= 0 or height <= 0:
            raise WearStaticError('bad canvas', canvas=canvas)
        for layer in layers:
            h, w = layer.pixels.shape[:2]
            if layer.x < 0 or layer.y < 0 or layer.x + w > width \
                    or layer.y + h > height:
                raise WearStaticError('layer outside canvas', kind=layer.kind,
                                      rect=(layer.x, layer.y, w, h),
                                      canvas=canvas)
    return kinds


def assemble(layers, orders, canvas=None, diagnose=True):
    """Visible colour per pixel over every admissible order.

    A pixel whose visible masked colour is the same under every order is
    returned even when the top layer is not determined. One pixel with more
    than one possible masked colour makes the whole result AMBIGUOUS: the
    ambiguous entries carry coordinates, layers and colours and no frame is
    produced for them.

    ``diagnose=False`` skips the per-pixel diagnostic dictionaries when the
    result is unambiguous (the frame is rendered with numpy instead); an
    AMBIGUOUS result still runs the full path so its entries are kept.
    """
    kinds = _validate(layers, orders, canvas)
    width = canvas[0] if canvas else max(l.x + l.pixels.shape[1]
                                        for l in layers)
    height = canvas[1] if canvas else max(l.y + l.pixels.shape[0]
                                         for l in layers)
    cover: Dict[str, np.ndarray] = {}
    source: Dict[str, np.ndarray] = {}
    for layer in layers:
        h, w = layer.pixels.shape[:2]
        covered = np.zeros((height, width), dtype=bool)
        colours = np.zeros((height, width, 3), dtype=np.int16)
        covered[layer.y:layer.y + h, layer.x:layer.x + w] = \
            layer.pixels[..., 3] > 0
        colours[layer.y:layer.y + h, layer.x:layer.x + w] = \
            layer.pixels[..., :3]
        cover[layer.kind] = covered
        source[layer.kind] = colours
    masked = {kind: source[kind] & np.array(QUANT_MASK, dtype=np.int16)
              for kind in kinds}
    packed = {kind: (masked[kind][..., 0].astype(np.int32) << 16)
              | (masked[kind][..., 1].astype(np.int32) << 8)
              | masked[kind][..., 2].astype(np.int32) for kind in kinds}
    silhouette = np.zeros((height, width), dtype=bool)
    for kind in kinds:
        silhouette |= cover[kind]
    ys, xs = np.nonzero(silhouette)
    flat_cover = np.stack([cover[kind][ys, xs] for kind in kinds])
    flat_packed = np.stack([packed[kind][ys, xs] for kind in kinds])
    flat_source = np.stack([source[kind][ys, xs] for kind in kinds])
    count = len(orders)
    observed = np.empty((count, len(xs)), dtype=np.int32)
    tops = np.zeros((len(kinds), len(xs)), dtype=bool)
    for index, order in enumerate(orders):
        rank = {kind: position for position, kind in enumerate(order)}
        score = np.where(flat_cover,
                         np.array([rank[kind] for kind in kinds],
                                  dtype=np.int16)[:, None], -1)
        top = score.argmax(axis=0)
        observed[index] = np.take_along_axis(flat_packed, top[None],
                                            axis=0)[0]
        for position in range(len(kinds)):
            tops[position] |= top == position
    ordered = np.sort(observed, axis=0)
    distinct = np.ones_like(ordered, dtype=bool)
    distinct[1:] = ordered[1:] != ordered[:-1]
    variants = distinct.sum(axis=0)
    ambiguous = variants > 1
    if not diagnose and not ambiguous.any():
        value = ordered[0]
        rgb = np.empty((len(xs), 3), dtype=np.uint8)
        rgb[:, 0] = (value >> 16) & 255
        rgb[:, 1] = (value >> 8) & 255
        rgb[:, 2] = value & 255
        out = np.zeros((height, width, 4), dtype=np.uint8)
        out[ys, xs, :3] = rgb
        out[ys, xs, 3] = 255
        colours = dict(zip(zip(xs.tolist(), ys.tolist()),
                           (tuple(int(v) for v in pixel)
                            for pixel in rgb.tolist())))
        return Assembly(canvas=(width, height), layers=kinds, orders=count,
                        status='EXACT', colours=colours, top_layers={},
                        ambiguous=(), collapsed=(), array=out)
    colours = {}
    top_layers = {}
    collapsed = []
    for index, (x, y) in enumerate(zip(xs.tolist(), ys.tolist())):
        possible = tuple(kinds[i] for i in range(len(kinds)) if tops[i, index])
        top_layers[(x, y)] = possible
        if ambiguous[index]:
            continue
        value = int(ordered[0, index])
        colours[(x, y)] = ((value >> 16) & 255, (value >> 8) & 255,
                          value & 255)
        seen = {}
        for position, kind in enumerate(kinds):
            if not tops[position, index]:
                continue
            key = int(flat_packed[position, index])
            seen.setdefault(key, []).append(
                (kind, tuple(int(v) for v in flat_source[position, index])))
        for key, members in seen.items():
            groups = {}
            for kind, rgb in members:
                groups.setdefault(rgb, []).append(kind)
            if len(groups) > 1:
                collapsed.append({
                    'canvas': [x, y],
                    'masked': [(key >> 16) & 255, (key >> 8) & 255,
                               key & 255],
                    'sources': [{'rgb': list(rgb), 'layers': sorted(kinds_)}
                                for rgb, kinds_ in sorted(groups.items())],
                })
    entries = []
    for index in np.nonzero(ambiguous)[0]:
        x, y = int(xs[index]), int(ys[index])
        options = []
        for position, kind in enumerate(kinds):
            if not tops[position, index]:
                continue
            value = int(flat_packed[position, index])
            options.append({'layer': kind,
                            'source': [int(v) for v in
                                       flat_source[position, index]],
                            'masked': [(value >> 16) & 255,
                                       (value >> 8) & 255, value & 255]})
        entries.append({'canvas': [x, y], 'options': options})
    entries.sort(key=lambda entry: (entry['canvas'][1], entry['canvas'][0]))
    collapsed.sort(key=lambda entry: (entry['canvas'][1],
                                      entry['canvas'][0]))
    return Assembly(
        canvas=(width, height), layers=kinds, orders=count,
        status='AMBIGUOUS' if entries else 'EXACT',
        colours=colours, top_layers=top_layers,
        ambiguous=tuple(entries), collapsed=tuple(collapsed))
