"""Tests for replay/wear_static.py.

Two parts:
  * synthetic cases for the assembly contract, the refusal cases and the
    invariance to input order;
  * a real-resource part (skipped when the local resources are absent) that
    compares the module against a naive independent enumeration on all 60
    cells and against the original frames on the whole silhouette of the two
    observed poses.
"""
import os
import random
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from wear_static import Layer, WearStaticError, assemble, cut_layer, quantize


def layer(kind, colour, alpha=255, size=(3, 3), x=0, y=0):
    pixels = np.zeros(size + (4,), dtype=np.uint8)
    pixels[..., :3] = colour
    pixels[..., 3] = alpha
    return Layer(kind, pixels, x, y)


def naive_assembly(layers, orders):
    """Independent enumeration: plain loops, no wear_static code.

    For each order it scans from the top down and takes the first layer
    covering the pixel; it returns per-pixel possible colours and top kinds.
    """
    by_kind = {l.kind: l for l in layers}
    height = max(l.y + l.pixels.shape[0] for l in layers)
    width = max(l.x + l.pixels.shape[1] for l in layers)
    colours = {}
    tops = {}
    ambiguous = []
    for y in range(height):
        for x in range(width):
            found = []
            for order in orders:
                top = None
                for kind in reversed(order):
                    current = by_kind[kind]
                    h, w = current.pixels.shape[:2]
                    if current.x <= x < current.x + w \
                            and current.y <= y < current.y + h \
                            and current.pixels[y - current.y,
                                               x - current.x, 3] > 0:
                        top = current
                        break
                if top is not None:
                    found.append((top.kind,
                                  quantize(top.pixels[y - top.y,
                                                      x - top.x, :3])))
            if not found:
                continue
            distinct = sorted({colour for _kind, colour in found})
            tops[(x, y)] = tuple(sorted({kind for kind, _c in found}))
            if len(distinct) == 1:
                colours[(x, y)] = distinct[0]
            else:
                ambiguous.append((x, y))
    return colours, tops, ambiguous


class QuantizeTest(unittest.TestCase):
    def test_truncates(self):
        self.assertEqual(quantize((255, 255, 255)), (248, 252, 248))
        self.assertEqual(quantize((7, 3, 9)), (0, 0, 8))


class SyntheticAssemblyTest(unittest.TestCase):
    def test_equal_colour_of_two_layers_is_unambiguous(self):
        a = layer('a', (10, 20, 30))
        b = layer('b', (10, 20, 30))
        result = assemble([a, b], [('a', 'b'), ('b', 'a')])
        self.assertEqual(result.status, 'EXACT')
        self.assertEqual(result.colours[(1, 1)], quantize((10, 20, 30)))
        self.assertEqual(result.top_layers[(1, 1)], ('a', 'b'))
        self.assertEqual(result.collapsed, ())

    def test_quantization_collapse_is_reported_separately(self):
        a = layer('a', (200, 100, 50))
        b = layer('b', (201, 101, 51))
        result = assemble([a, b], [('a', 'b'), ('b', 'a')])
        self.assertEqual(result.status, 'EXACT')     # one masked colour
        self.assertEqual(len(result.collapsed), 9)
        entry = result.collapsed[0]
        self.assertEqual([source['layers'] for source in entry['sources']],
                         [['a'], ['b']])
        self.assertEqual(entry['masked'], list(quantize((200, 100, 50))))

    def test_third_overlapping_layer_is_an_option(self):
        a = layer('a', (200, 0, 0))
        b = layer('b', (0, 200, 0))
        c = layer('c', (0, 0, 200))
        result = assemble([a, b, c], [('a', 'b', 'c'), ('b', 'c', 'a'),
                                      ('c', 'a', 'b')])
        self.assertEqual(result.status, 'AMBIGUOUS')
        at_centre = [entry for entry in result.ambiguous
                     if entry['canvas'] == [1, 1]]
        self.assertEqual(len(at_centre), 1)
        self.assertEqual(sorted(o['layer'] for o in at_centre[0]['options']),
                         ['a', 'b', 'c'])

    def test_transparent_fields_stay_transparent(self):
        a = layer('a', (50, 60, 70))
        a.pixels[0, 0, 3] = 0
        result = assemble([a], [('a',)])
        self.assertNotIn((0, 0), result.colours)
        self.assertIn((2, 2), result.colours)
        frame = result.frame()
        self.assertEqual(int(frame[..., 3].sum()), 255 * 8)
        self.assertEqual(int(frame[0, 0, 3]), 0)

    def test_ambiguity_is_structured_not_a_pick(self):
        a = layer('a', (200, 0, 0))
        b = layer('b', (0, 200, 0))
        result = assemble([a, b], [('a', 'b'), ('b', 'a')])
        self.assertEqual(result.status, 'AMBIGUOUS')
        self.assertEqual(result.colours, {})
        self.assertEqual(len(result.ambiguous), 9)
        entry = [e for e in result.ambiguous if e['canvas'] == [1, 1]][0]
        self.assertEqual([o['layer'] for o in entry['options']],
                         ['a', 'b'])
        self.assertEqual(int(result.frame()[..., 3].sum()), 0)

    def test_one_undetermined_pixel_makes_the_whole_result_ambiguous(self):
        a = layer('a', (200, 0, 0))
        b = layer('b', (0, 200, 0), alpha=255, size=(1, 1), x=0, y=0)
        result = assemble([a, b], [('a', 'b'), ('b', 'a')])
        self.assertEqual(result.status, 'AMBIGUOUS')
        self.assertEqual([entry['canvas'] for entry in result.ambiguous],
                         [[0, 0]])
        # every other pixel keeps its single colour
        self.assertEqual(len(result.colours), 8)

    def test_orders_and_layers_permutation_invariance(self):
        a = layer('a', (200, 0, 0))
        b = layer('b', (0, 200, 0), x=1, y=1)
        c = layer('c', (0, 0, 200), x=0, y=1)
        orders = [('a', 'c', 'b'), ('c', 'b', 'a'), ('b', 'a', 'c')]
        first = assemble([a, b, c], orders)
        rng = random.Random(7)
        shuffled_layers = [a, b, c]
        shuffled_orders = list(orders)
        for _ in range(5):
            rng.shuffle(shuffled_layers)
            rng.shuffle(shuffled_orders)
            again = assemble(shuffled_layers, shuffled_orders)
            self.assertEqual(first, again)


class RefusalTest(unittest.TestCase):
    def setUp(self):
        self.a = layer('a', (10, 10, 10))
        self.b = layer('b', (20, 20, 20))

    def assert_refused(self, reason, layers, orders, canvas=None):
        with self.assertRaises(WearStaticError) as caught:
            assemble(layers, orders, canvas)
        self.assertEqual(caught.exception.reason, reason)

    def test_empty_orders(self):
        self.assert_refused('no admissible orders', [self.a, self.b], [])

    def test_incomplete_order(self):
        self.assert_refused('incomplete order', [self.a, self.b], [('a',)])

    def test_duplicate_layer_inside_order(self):
        self.assert_refused('duplicate layer in order', [self.a, self.b],
                            [('a', 'a')])

    def test_duplicate_order(self):
        self.assert_refused('duplicate order', [self.a, self.b],
                            [('a', 'b'), ('a', 'b')])

    def test_duplicate_layer(self):
        self.assert_refused('duplicate layer', [self.a, self.a], [('a',)])

    def test_unknown_kind_in_order(self):
        self.assert_refused('incomplete order', [self.a], [('a', 'z')])

    def test_missing_resource(self):
        empty = Layer('b', np.zeros((0, 0, 4), dtype=np.uint8), 0, 0)
        self.assert_refused('missing resource', [self.a, empty],
                            [('a', 'b')])

    def test_outside_canvas(self):
        self.assert_refused('layer outside canvas', [self.a], [('a',)],
                            canvas=(2, 3))

    def test_non_binary_alpha(self):
        semi = layer('b', (20, 20, 20), alpha=128)
        self.assert_refused('non-binary alpha', [self.a, semi],
                            [('a', 'b')])

    def test_wrong_cell_index(self):
        sheet = np.zeros((4, 6, 4), dtype=np.uint8)
        with self.assertRaises(WearStaticError) as caught:
            cut_layer(_Sheet(sheet), (2, 1, 2, 2), 'a', 0, 2, 0, 0)
        self.assertEqual(caught.exception.reason, 'cell index out of range')


class _Sheet(object):
    """Minimal decoded-sheet stand-in: width/height/pixels/rgba."""

    def __init__(self, pixels):
        self.pixels_rgba = pixels
        self.height, self.width = pixels.shape[:2]
        self.pixels = [1] * (self.width * self.height)

    def rgba(self, x, y):
        return tuple(int(v) for v in self.pixels_rgba[y, x])


def resources_available():
    import wear_static_report
    return wear_static_report.resources_available()


@unittest.skipUnless(resources_available(), 'local wear resources absent')
class RealResourcesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import itertools
        import wear_static_report as report
        from PIL import Image
        cls.report = report
        cls.data = report.load_conditional_set()
        grid = cls.data['grid']
        cls.variants = [(r, c) for r in range(grid['rows'])
                        for c in range(grid['columns'])]
        cls.kinds = sorted(d[0] for d in cls.data['descriptors'])
        cls.orders120 = sorted(itertools.permutations(cls.kinds))
        cls.orders8 = cls.eight_orders()
        cls.screens = {}
        for name, pose in report.FRAMES:
            path = os.path.join(report.ROOT, 'runs', 'movement-slot1-timing',
                                'screenshots', name)
            cls.screens[pose] = np.asarray(
                Image.open(path).convert('RGB')).astype(int)

    @classmethod
    def eight_orders(cls):
        exact = []
        for name, pose in cls.report.FRAMES:
            path = os.path.join(cls.report.ROOT, 'runs',
                                'movement-slot1-timing', 'screenshots', name)
            from PIL import Image
            screen = np.asarray(Image.open(path).convert('RGB')).astype(int)
            placed = cls.report.cell_layers(cls.data['descriptors'], *pose)
            found, _errors, _pixels = cls.report.brute_exact_orders(
                placed, cls.data['origin'], screen)
            exact.append(set(found))
        common = sorted(set.intersection(*exact))
        cls_exact = [len(found) for found in exact]
        assert cls_exact == [8, 8], cls_exact
        assert len(common) == 8, len(common)
        return [tuple(order) for order in common]

    def test_builder_matches_naive_enumeration_on_all_cells(self):
        for pose in self.variants:
            layers = self.report.cell_layers(self.data['descriptors'], *pose)
            result = assemble(layers, self.orders8)
            colours, tops, ambiguous = naive_assembly(layers, self.orders8)
            self.assertEqual(result.colours, colours, pose)
            self.assertEqual(result.top_layers, tops, pose)
            self.assertEqual([tuple(entry['canvas'])
                              for entry in result.ambiguous],
                             sorted(ambiguous, key=lambda p: (p[1], p[0])),
                             pose)

    def test_builder_matches_naive_enumeration_with_all_120_orders(self):
        pose = self.report.FRAMES[0][1]
        layers = self.report.cell_layers(self.data['descriptors'], *pose)
        result = assemble(layers, self.orders120)
        colours, tops, ambiguous = naive_assembly(layers, self.orders120)
        self.assertEqual(result.colours, colours)
        self.assertEqual(result.top_layers, tops)
        self.assertEqual(sorted((tuple(entry['canvas'])
                                 for entry in result.ambiguous),
                                key=lambda p: (p[1], p[0])),
                         sorted(ambiguous, key=lambda p: (p[1], p[0])))

    def test_module_matches_the_original_on_the_whole_silhouette(self):
        expected = {(1, 1): 1454, (1, 10): 1475}
        for name, pose in self.report.FRAMES:
            layers = self.report.cell_layers(self.data['descriptors'], *pose)
            result = assemble(layers, self.orders8)
            self.assertEqual(result.status, 'EXACT', pose)
            total = len(result.colours) + len(result.ambiguous)
            self.assertEqual(total, expected[pose], pose)
            screen = self.screens[pose]
            origin = self.data['origin']
            matching = 0
            for (x, y), colour in result.colours.items():
                if colour == quantize(tuple(int(v) for v in
                                            screen[origin[1] + y,
                                                   origin[0] + x])):
                    matching += 1
            self.assertEqual(matching, expected[pose], pose)

    def test_transfer_table_statuses(self):
        from wear_static import WearStaticError
        statuses = {}
        for pose in self.variants:
            layers = self.report.cell_layers(self.data['descriptors'], *pose)
            try:
                statuses[pose] = assemble(layers, self.orders8).status
            except WearStaticError as exc:
                statuses[pose] = 'REFUSED:%s' % exc.reason
        ambiguous = sorted(p for p, s in statuses.items()
                           if s == 'AMBIGUOUS')
        self.assertEqual(len([p for p, s in statuses.items()
                              if s == 'EXACT']), 52)
        self.assertEqual(ambiguous, [(3, 2), (3, 3), (3, 4), (3, 8),
                                     (3, 9), (3, 10), (4, 0), (4, 3)])
        self.assertTrue(all(statuses[(1, c)] == 'EXACT'
                            for c in range(12)))


if __name__ == '__main__':
    unittest.main()
