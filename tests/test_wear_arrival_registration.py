"""Arrival registration helpers: synthetic cases and negative controls.

No game resource is opened. The mask/NCC machinery comes from the order
probe and is exercised here on synthetic arrays: a pasted template must peak
at the paste position, its mirror must not, a contradictory colour table
must conflict, an unseen level must stay unknown, and a template larger
than the frame must be refused.
"""
import sys
import unittest
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from wear_arrival_registration import (bind_arrivals,
                                       case_counts_as_independent,
                                       case_verdict, channel_rule,
                                       channel_tables, classify,
                                       column_from_frame, expected_top_left,
                                       mirror_canvas, mirror_axis,
                                       permutation_outcomes,
                                       single_coverage_keys,
                                       split_train_check, top_layer_at)
from wear_frame_order_probe import ProbeRefusal, masked_ncc, top_peaks


class MirrorTest(unittest.TestCase):
    def test_half_integer_axis_keeps_integer_pixels(self):
        canvas = np.zeros((3, 9))
        canvas[1, 2] = 5.0
        mask = canvas > 0
        lum, flipped = mirror_canvas(canvas, mask, 3.5)
        self.assertEqual(list(zip(*np.nonzero(flipped))), [(1, 5)])
        self.assertEqual(lum[1, 5], 5.0)
        # x -> 2*axis - x: 2*3.5 - 2 = 5
        self.assertEqual(int(2 * 3.5 - 2), 5)

    def test_mirror_of_mirror_restores(self):
        rng = np.random.default_rng(7)
        canvas = rng.random((6, 13))
        mask = canvas > 0.5
        once_l, once_m = mirror_canvas(canvas, mask, 6.0)
        twice_l, twice_m = mirror_canvas(once_l, once_m, 6.0)
        self.assertTrue(np.array_equal(mask, twice_m))
        self.assertTrue(np.allclose(canvas[twice_m], twice_l[twice_m]))

    def test_axis_is_degenerate_with_translation(self):
        # a flip about axis and axis+2 is the same image shifted by 4
        rng = np.random.default_rng(11)
        canvas = rng.random((4, 20))
        mask = canvas > 0.3
        a, _m = mirror_canvas(canvas, mask, 8.0)
        b, _m = mirror_canvas(canvas, mask, 10.0)
        self.assertTrue(np.allclose(b[:, 4:], a[:, :-4]))

    def test_axis_convention(self):
        self.assertEqual(mirror_axis(182), 181.5)
        self.assertEqual(2 * mirror_axis(182), 363)


SCHEME_756 = {'after_mid': {'phase': 'after-mid-arrival'},
              'after_return': {'phase': 'return-arrival'},
              'final': {'phase': 'final-arrival'}}
SCHEME_757 = {'after_mid': {'phase': 'after-mid-arrival'},
              'after_forward': {'phase': 'return-arrival'},
              'after_return': {'phase': 'final-arrival'}}


class BindingTest(unittest.TestCase):
    def test_both_arrival_schemes_bind_by_phase(self):
        bound, problems = bind_arrivals(SCHEME_756)
        self.assertEqual(bound, {'after-mid': 'after_mid',
                                 'return': 'after_return', 'final': 'final'})
        self.assertEqual(problems['missing'], [])
        self.assertEqual(problems['unused_entries'], [])
        bound, problems = bind_arrivals(SCHEME_757)
        self.assertEqual(bound, {'after-mid': 'after_mid',
                                 'return': 'after_forward',
                                 'final': 'after_return'})
        self.assertEqual(problems['missing'], [])
        self.assertEqual(problems['unused_entries'], [])

    def test_binding_is_independent_of_dict_order(self):
        reversed_scheme = dict(reversed(list(SCHEME_757.items())))
        self.assertEqual(bind_arrivals(reversed_scheme)[0],
                         bind_arrivals(SCHEME_757)[0])

    def test_missing_duplicate_unknown(self):
        bound, problems = bind_arrivals({'after_mid': {'phase': 'after-mid-arrival'},
                                         'x': {'phase': 'return-arrival'},
                                         'y': {'phase': 'return-arrival'},
                                         'z': {'phase': 'mystery'}})
        self.assertEqual(bound, {'after-mid': 'after_mid'})
        # a duplicated phase is reported as a duplicate, not also as
        # missing; the frame is simply absent from the binding
        self.assertEqual(problems['missing'],
                         [{'frame': 'final', 'phase': 'final-arrival'}])
        self.assertEqual(problems['duplicate'],
                         [{'frame': 'return', 'keys': ['x', 'y']}])
        self.assertEqual(problems['unknown_phase'],
                         [{'key': 'z', 'phase': 'mystery'}])
        self.assertEqual(problems['unused_entries'],
                         [{'key': 'x', 'phase': 'return-arrival'},
                          {'key': 'y', 'phase': 'return-arrival'}])


class CaseVerdictTest(unittest.TestCase):
    prediction = {'row': 2, 'column': 3, 'mirrored': True, 'cell': [2, 3]}

    def test_row_verdict_is_independent_of_the_column(self):
        verdict = case_verdict(self.prediction, [2, 5, True])
        self.assertTrue(verdict['row_hit'])
        self.assertTrue(verdict['mirror_hit'])
        self.assertFalse(verdict['column_hit'])
        self.assertFalse(verdict['cell_hit'])

    def test_wrong_reflection_is_reported_alone(self):
        verdict = case_verdict(self.prediction, [2, 3, False])
        self.assertTrue(verdict['row_hit'])
        self.assertFalse(verdict['mirror_hit'])
        self.assertTrue(verdict['column_hit'])

    def test_inferred_binding_is_not_an_independent_run(self):
        self.assertFalse(case_counts_as_independent('inferred: arrival record'))
        self.assertTrue(case_counts_as_independent('code: settled then capture'))
        self.assertTrue(case_counts_as_independent("arrivals.json['northwest']"))


class PlacementTest(unittest.TestCase):
    def test_straight_and_mirrored_share_the_formula(self):
        P = [700, 400]
        origin = [161, 141]
        support = (182, 219)
        self.assertEqual(expected_top_left(P, origin, support),
                         [679, 322])
        self.assertEqual(expected_top_left(P, origin, support, True),
                         [679, 322])

    def test_negative_wrong_support(self):
        P = [700, 400]
        origin = [161, 141]
        self.assertNotEqual(expected_top_left(P, origin, (182, 219)),
                            expected_top_left(P, origin, (180, 219)))

    def test_column_from_frame(self):
        self.assertEqual(column_from_frame(4), 3)
        self.assertEqual(column_from_frame(1), 0)
        self.assertIsNone(column_from_frame(0))


class ColourTableTest(unittest.TestCase):
    def test_consistent_table(self):
        tables = channel_tables({'red': [(64, 48), (64, 48), (80, 64)]})
        rule, conflicts = channel_rule(tables['red'])
        self.assertEqual(rule, {64: 48, 80: 64})
        self.assertEqual(conflicts, {})
        self.assertEqual(classify(rule, 64), 'match:48')

    def test_contradictory_table(self):
        tables = channel_tables({'red': [(64, 48), (64, 64)]})
        rule, conflicts = channel_rule(tables['red'])
        self.assertEqual(conflicts, {64: [48, 64]})
        self.assertEqual(classify(rule, 64, conflicts), 'conflict:48,64')

    def test_unknown_level_is_not_interpolated(self):
        tables = channel_tables({'green': [(80, 88)]})
        rule, _conflicts = channel_rule(tables['green'])
        self.assertEqual(classify(rule, 76), 'unknown')

    def test_split_is_deterministic(self):
        train, check = split_train_check([(3, 1), (1, 2), (2, 1), (0, 0)])
        self.assertEqual(train, [(0, 0), (2, 1)])
        self.assertEqual(check, [(1, 2), (3, 1)])


class PermutationTest(unittest.TestCase):
    kinds = ['base', 'armor', 'elbarms', 'helmet', 'weapon']

    def test_top_layer_follows_the_order(self):
        self.assertEqual(top_layer_at(('base', 'helmet', 'weapon'),
                                      ['helmet', 'weapon']), 'weapon')
        self.assertEqual(top_layer_at(('base', 'weapon', 'helmet'),
                                      ['helmet', 'weapon']), 'helmet')
        self.assertEqual(top_layer_at(('base',), ['helmet']), None)

    def test_two_opaque_layers_split_every_order(self):
        colours = {'helmet': (64, 76, 80), 'weapon': (80, 80, 80)}
        outcomes = permutation_outcomes(self.kinds, ['helmet', 'weapon'],
                                        colours)
        self.assertEqual(sum(len(v) for v in outcomes.values()), 120)
        counts = {colour: len(orders) for colour, orders in outcomes.items()}
        self.assertEqual(counts[(64, 76, 80)], 60)
        self.assertEqual(counts[(80, 80, 80)], 60)


class CoverageCoordinatesTest(unittest.TestCase):
    def test_mirrored_mask_intersects_original_cover(self):
        # asymmetric mask: A at array (0, 7) -> canvas (0, 0);
        # B at array (1, 1) -> canvas (6, 1) for axis 3.5
        mask = np.zeros((2, 9), dtype=bool)
        mask[0, 7] = mask[1, 1] = True
        axis = 3.5
        cover = np.zeros((2, 9), dtype=int)
        cover[0, 0] = 1   # A is single-covered in ORIGINAL coordinates
        cover[1, 6] = 2   # B is double-covered
        self.assertEqual(single_coverage_keys(mask, cover, axis), [(0, 0)])
        # a cover laid out in ARRAY coordinates must not be consulted with
        # array coordinates: the correct mapping finds nothing there ...
        cover_array = np.zeros((2, 9), dtype=int)
        cover_array[0, 7] = 1
        cover_array[1, 1] = 2
        self.assertEqual(single_coverage_keys(mask, cover_array, axis), [])
        # ... while indexing it with the mirrored array coordinates would
        # keep A and drop B, the wrong answer this helper exists to prevent
        wrong = [(int(xx), int(yy)) for yy, xx in zip(*np.nonzero(mask))
                 if cover_array[yy, xx] == 1]
        self.assertEqual(wrong, [(7, 0)])


class SyntheticRegistrationTest(unittest.TestCase):
    def _frame_and_template(self):
        rng = np.random.default_rng(3)
        template = rng.random((7, 5)) * 10
        mask = np.ones((7, 5), dtype=bool)
        mask[0, 0] = False
        frame = np.zeros((30, 40))
        frame[12:19, 21:26] = template
        return frame, template, mask

    def test_paste_peaks_at_the_paste_position(self):
        frame, template, mask = self._frame_and_template()
        ncc, valid, n = masked_ncc(frame, template, mask)
        self.assertEqual(n, mask.sum())
        peaks = top_peaks(ncc, valid, count=1)
        self.assertEqual((peaks[0]['x'], peaks[0]['y']), (21, 12))
        self.assertAlmostEqual(peaks[0]['score'], 1.0, places=9)

    def test_mirror_does_not_match_the_straight_paste(self):
        frame, template, mask = self._frame_and_template()
        straight, valid, _ = masked_ncc(frame, template, mask)
        mirrored, _valid, _ = masked_ncc(
            frame, template[:, ::-1], mask[:, ::-1])
        self.assertGreater(straight[12, 21], 0.99)
        self.assertLess(mirrored[12, 21], 0.9)

    def test_incomplete_frame_is_refused(self):
        template = np.ones((9, 4))
        mask = np.ones((9, 4), dtype=bool)
        with self.assertRaises(ProbeRefusal):
            masked_ncc(np.zeros((5, 30)), template, mask)


if __name__ == '__main__':
    unittest.main()
