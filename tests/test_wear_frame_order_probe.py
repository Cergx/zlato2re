"""Tests for tools/wear_frame_order_probe.py.

The NCC tests are the red tests of the 2026-12-18 goal: before the fix the
synthetic 24x32 frame with a 6x8 block at [6:12, 10:18] scored 0.636690075
at (13, 12) and the 6x9 one scored 1.0 at (13, 12); both must be 1.0 at
(10, 6). Every case is also checked against a brute-force masked NCC.

The sweep is exercised on synthetic arrays only; the real frame work is a
retained run artifact and is not a test dependency.
"""
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from wear_frame_order_probe import (ORDER_A, ORDER_B, classify_registration,
                                    decide_order, dedupe_by_sha, fit_pixels,
                                    layer_kind_for_group, masked_ncc,
                                    masked_ncc_direct, matching_copies,
                                    ncc_sweep, top_peaks)


def block(width, height=6, seed=42):
    return np.random.default_rng(seed).integers(0, 256, (height, width),
                                               dtype=np.uint8)


def rgba(values):
    out = np.zeros(values.shape + (4,), dtype=np.uint8)
    out[..., 0] = values
    out[..., 1] = values
    out[..., 2] = values
    out[..., 3] = 255
    return out


def frame_with(values, y, x, shape=(24, 32)):
    frame = np.zeros(shape, dtype=np.uint8)
    frame[y:y + values.shape[0], x:x + values.shape[1]] = values
    return frame


class NccSweepSyntheticTest(unittest.TestCase):
    def sweep_one(self, values, y, x, frame=None, canvas=None):
        frame = frame if frame is not None else frame_with(values, y, x)
        template = rgba(values)

        def source(_row, _col):
            return [('t', template, x, y)]
        return frame, ncc_sweep(frame.astype(float), source, 1, 1)

    def assert_peak(self, results, position):
        self.assertEqual(len(results), 1)
        best = results[0]
        self.assertAlmostEqual(best['score'], 1.0, places=9)
        self.assertEqual(tuple(best['template_top_left_frame']), position)

    def test_w8(self):
        _frame, results = self.sweep_one(block(8), 6, 10)
        self.assert_peak(results, (10, 6))

    def test_w9(self):
        _frame, results = self.sweep_one(block(9), 6, 10)
        self.assert_peak(results, (10, 6))

    def test_mask_with_holes(self):
        values = block(9)
        template = rgba(values)
        template[1:4, 2:6, 3] = 0          # holes: excluded from the fit
        frame = frame_with(values, 6, 10)

        def source(_row, _col):
            return [('t', template, 10, 6)]
        results = ncc_sweep(frame.astype(float), source, 1, 1)
        self.assert_peak(results, (10, 6))

    def test_transparent_border_keeps_canvas_origin(self):
        values = block(8)
        template = np.zeros((12, 16, 4), dtype=np.uint8)
        template[3:9, 4:12] = rgba(values)
        frame = frame_with(values, 6, 10)

        # the RGBA array's own origin is the canvas origin: the block sits
        # at internal (3, 4), i.e. canvas (4, 3)
        def source(_row, _col):
            return [('t', template, 0, 0)]
        results = ncc_sweep(frame.astype(float), source, 1, 1)
        best = results[0]
        self.assertAlmostEqual(best['score'], 1.0, places=9)
        self.assertEqual(tuple(best['template_top_left_frame']), (10, 6))
        self.assertEqual(tuple(best['canvas_origin_frame']), (6, 3))

    def test_all_edges(self):
        values = block(7, height=5)
        h, w = values.shape
        for y, x in [(0, 0), (24 - h, 0), (0, 32 - w), (24 - h, 32 - w)]:
            _frame, results = self.sweep_one(values, y, x)
            self.assert_peak(results, (x, y))

    def test_parities(self):
        for w in range(5, 11):
            for h in (3, 4, 5, 6):
                values = block(w, height=h)
                _frame, results = self.sweep_one(values, 7, 9)
                self.assert_peak(results, (9, 7))

    def test_two_identical_objects_keep_both_peaks(self):
        values = block(6)
        frame = frame_with(values, 2, 3)
        frame[12:18, 18:24] = values
        template = rgba(values)

        def source(_row, _col):
            return [('t', template, 3, 2)]
        ncc, _valid, _n = masked_ncc(
            frame.astype(float), template[..., 0].astype(float),
            template[..., 3] > 0)
        peaks = top_peaks(ncc, np.ones_like(ncc, dtype=bool))
        found = {(p['x'], p['y']) for p in peaks}
        self.assertIn((3, 2), found)
        self.assertIn((18, 12), found)
        scores = [p['score'] for p in peaks if (p['x'], p['y']) in
                  {(3, 2), (18, 12)}]
        self.assertTrue(len(scores) == 2)
        self.assertAlmostEqual(scores[0], scores[1], places=9)

    def test_zero_variance_has_no_peak(self):
        frame = np.zeros((24, 32))
        template = rgba(block(8))[..., 0].astype(float)
        mask = np.ones(template.shape, dtype=bool)
        _ncc, valid, _n = masked_ncc(frame, template, mask)
        self.assertFalse(valid.any())


class BruteForceAgreementTest(unittest.TestCase):
    def test_full_maps_agree(self):
        rng = np.random.default_rng(7)
        for H, W, h, w in [(24, 32, 6, 8), (24, 32, 6, 9), (21, 17, 5, 7),
                          (20, 20, 4, 4), (23, 31, 7, 6)]:
            frame = rng.integers(0, 256, (H, W)).astype(float)
            template = rng.integers(0, 256, (h, w)).astype(float)
            mask = rng.random((h, w)) > 0.3
            mask[0, 0] = True
            fast, fast_valid, _n = masked_ncc(frame, template, mask)
            slow, slow_valid = masked_ncc_direct(frame, template, mask)
            np.testing.assert_array_equal(fast_valid, slow_valid)
            np.testing.assert_allclose(fast[slow_valid], slow[slow_valid],
                                       atol=1e-9)
            # outside the fully valid block every entry is the sentinel
            self.assertFalse(np.isfinite(fast[~fast_valid]).all() and
                             (fast[~fast_valid] > -2).any())

    def test_template_larger_than_frame_is_refused(self):
        with self.assertRaises(Exception):
            masked_ncc(np.zeros((4, 4)), np.zeros((6, 6)), np.ones((6, 6),
                                                                 dtype=bool))


class FitBoundaryTest(unittest.TestCase):
    def test_swap_invariance(self):
        a = np.zeros((8, 8, 4), dtype=np.uint8)
        a[..., :3] = 10
        a[..., 3] = 255
        b = np.zeros((8, 8, 4), dtype=np.uint8)
        b[..., :3] = 200
        b[..., 3] = 255
        one = fit_pixels([('armor', a, 0, 0), ('elbarms', b, 4, 4)], (12, 12))
        two = fit_pixels([('elbarms', b, 4, 4), ('armor', a, 0, 0)], (12, 12))
        np.testing.assert_array_equal(one[0], two[0])
        np.testing.assert_array_equal(one[1], two[1])
        self.assertEqual(one[2], two[2])

    def test_overlap_and_semi_transparent_are_excluded(self):
        a = np.zeros((6, 6, 4), dtype=np.uint8)
        a[..., 3] = 255
        b = np.zeros((6, 6, 4), dtype=np.uint8)
        b[..., 3] = 255
        c = np.zeros((6, 6, 4), dtype=np.uint8)
        c[..., 3] = 128
        lum, mask, stats = fit_pixels([('a', a, 0, 0), ('b', b, 3, 0),
                                       ('c', c, 0, 3)], (9, 9))
        # a rows 0..5 cols 0..5; b rows 0..5 cols 3..8; c rows 3..8 cols 0..5
        # and semi-transparent: overlaps are a/b 18, a/c 18, b/c 9, the
        # triple counted once -> 27; every c pixel is semi-transparent -> 36
        self.assertEqual(stats['overlap_pixels_excluded'], 27)
        self.assertEqual(stats['semi_transparent_excluded'], 36)
        self.assertEqual(int(mask.sum()), stats['fit_pixels'])
        # the overlapping column band and the semi-transparent band are out
        self.assertFalse(mask[0:6, 3:6].any())
        self.assertFalse(mask[3:6, 0:6].any())
        self.assertTrue(mask[0:3, 0:3].all())


class KindJoinTest(unittest.TestCase):
    def test_unique_kind(self):
        self.assertEqual(layer_kind_for_group(
            {'ponogi': ['xbows_guns/elbarms']}, 'Ponogi'), 'elbarms')

    def test_absent_group_is_named(self):
        with self.assertRaisesRegex(Exception, 'no wear.pak resource'):
            layer_kind_for_group({}, 'Ghost')

    def test_ambiguous_group_is_named(self):
        with self.assertRaisesRegex(Exception, 'ambiguous'):
            layer_kind_for_group(
                {'g': ['p1/armor', 'p1/helmet']}, 'G')


class OrderPointsTest(unittest.TestCase):
    """Both orders, ambiguity and the empty case on a synthetic assembly."""

    def candidate(self, row, column, armor_colour, elbarms_colour,
                  origin=(0, 0)):
        armor = np.zeros((4, 4, 4), dtype=np.uint8)
        armor[..., :3] = armor_colour
        armor[..., 3] = 255
        elbarms = np.zeros((4, 4, 4), dtype=np.uint8)
        elbarms[..., :3] = elbarms_colour
        elbarms[..., 3] = 255
        return {'row': row, 'column': column, 'origin': origin,
                'score': 1.0,
                'cells': [('armor', armor, 0, 0), ('elbarms', elbarms, 2, 2)]}

    def candidates(self, armor_colour, elbarms_colour, columns=(0,)):
        return [self.candidate(0, c, armor_colour, elbarms_colour)
                for c in columns]

    def frame_with(self, colour, candidates):
        frame = np.zeros((16, 16, 3), dtype=np.uint8)
        covered = {}
        for candidate in candidates:
            for _label, rgba, px, py in candidate['cells']:
                for y in range(rgba.shape[0]):
                    for x in range(rgba.shape[1]):
                        if rgba[y, x, 3]:
                            key = (px + x, py + y)
                            covered.setdefault(key, []).append(
                                tuple(rgba[y, x, :3]))
        for (x, y), colours in covered.items():
            if len(colours) == 2:
                frame[y, x] = colour
        return frame

    def test_armor_above_wins(self):
        from wear_frame_order_probe import order_points
        cands = self.candidates((200, 100, 50), (10, 20, 30))
        frame = self.frame_with((200, 100, 48), cands)   # 565 of armor
        result = order_points(frame, cands, 1000)
        self.assertEqual(result['votes']['A'], 4)
        self.assertEqual(result['votes']['B'], 0)
        self.assertEqual(result['verdict'], ORDER_A)

    def test_elbarms_above_wins(self):
        from wear_frame_order_probe import order_points
        cands = self.candidates((200, 100, 50), (10, 20, 30))
        frame = self.frame_with((8, 20, 24), cands)      # 565 of elbarms
        result = order_points(frame, cands, 1000)
        self.assertEqual(result['votes']['B'], 4)
        self.assertEqual(result['verdict'], ORDER_B)

    def test_neither_votes_stay_ambiguous(self):
        from wear_frame_order_probe import order_points
        cands = self.candidates((200, 100, 50), (10, 20, 30))
        frame = self.frame_with((1, 2, 3), cands)
        result = order_points(frame, cands, 1000)
        self.assertEqual(result['votes']['against_both'], 4)
        self.assertEqual(result['verdict'], 'NO_DISCRIMINATING_POINTS')

    def test_equal_predictions_are_not_points(self):
        from wear_frame_order_probe import order_points
        cands = self.candidates((200, 100, 50), (200, 100, 50))
        frame = self.frame_with((200, 100, 48), cands)
        result = order_points(frame, cands, 1000)
        self.assertEqual(result['points'], [])
        self.assertEqual(result['verdict'], 'NO_DISCRIMINATING_POINTS')

    def test_disagreeing_columns_exclude_the_point(self):
        from wear_frame_order_probe import order_points
        cands = self.candidates((200, 100, 50), (10, 20, 30), columns=(0, 1))
        cands[1] = self.candidate(0, 1, (200, 100, 50), (77, 77, 77))
        frame = self.frame_with((200, 100, 48), [cands[0]])
        result = order_points(frame, cands, 1000)
        self.assertEqual(result['votes']['excluded_disagreeing'], 4)
        self.assertEqual(result['points'], [])

    def test_hud_band_is_excluded(self):
        from wear_frame_order_probe import order_points
        cands = self.candidates((200, 100, 50), (10, 20, 30))
        frame = self.frame_with((200, 100, 48), cands)
        result = order_points(frame, cands, viewport_height=0)
        self.assertEqual(result['votes']['excluded_hud'], 4)
        self.assertEqual(result['votes']['A'], 0)

    def test_same_column_different_rows_kept(self):
        from wear_frame_order_probe import admissible_candidates
        results = [{'score': 1.0, 'row': 0, 'column': 1},
                   {'score': 0.99, 'row': 1, 'column': 1},
                   {'score': 0.50, 'row': 0, 'column': 2}]
        kept = {(r['row'], r['column'])
                for r in admissible_candidates(results)}
        self.assertEqual(kept, {(0, 1), (1, 1)})

    def test_more_than_six_alternatives_kept(self):
        from wear_frame_order_probe import admissible_candidates
        results = [{'score': 1.0, 'row': i // 12, 'column': i % 12}
                   for i in range(8)]
        self.assertEqual(len(admissible_candidates(results)), 8)

    def test_alternative_position_keeps_identity(self):
        from wear_frame_order_probe import order_points
        # same column, different rows and DIFFERENT positions: with the
        # winner's origin applied to both, the second candidate would map
        # onto the first and produce votes; with its own origin it does not.
        cands = [self.candidate(0, 0, (200, 100, 50), (10, 20, 30),
                                origin=(0, 0)),
                 self.candidate(1, 0, (200, 100, 50), (10, 20, 30),
                                origin=(0, 10))]
        frame = self.frame_with((200, 100, 48), cands)
        result = order_points(frame, cands, 1000)
        self.assertEqual(result['candidates'], [[0, 0], [1, 0]])
        self.assertEqual(result['votes']['A'], 0)
        self.assertEqual(result['votes']['B'], 0)
        self.assertEqual(result['points'], [])


class DecideOrderTest(unittest.TestCase):
    def test_armor_above_wins(self):
        self.assertEqual(decide_order(7, 1), ORDER_A)

    def test_elbarms_above_wins(self):
        self.assertEqual(decide_order(1, 7), ORDER_B)

    def test_close_votes_are_ambiguous(self):
        self.assertEqual(decide_order(6, 5), 'AMBIGUOUS')
        self.assertEqual(decide_order(5, 5), 'AMBIGUOUS')

    def test_no_discriminating_points(self):
        self.assertEqual(decide_order(0, 0, excluded=40),
                         'NO_DISCRIMINATING_POINTS')
        self.assertEqual(decide_order(2, 1, min_votes=3),
                         'NO_DISCRIMINATING_POINTS')

    def test_min_votes_boundary_is_decisive(self):
        self.assertEqual(decide_order(3, 0), ORDER_A)
        self.assertEqual(decide_order(0, 3), ORDER_B)
        self.assertEqual(decide_order(3, 2), 'AMBIGUOUS')


class RegistrationVerdictTest(unittest.TestCase):
    def test_registered_requires_score_and_margin(self):
        self.assertEqual(classify_registration(0.81, 0.55), 'REGISTERED')

    def test_high_score_without_margin_is_ambiguous(self):
        self.assertEqual(classify_registration(0.81, 0.79),
                         'AMBIGUOUS_MARGIN')

    def test_low_score_is_ambiguous(self):
        self.assertEqual(classify_registration(0.56, 0.10),
                         'AMBIGUOUS_LOW_SCORE')


class SaveCopyControlTest(unittest.TestCase):
    def test_content_not_name(self):
        entries = [('runs/a/Saves/slot1.sav', 'aaa'),
                   ('runs/b/Saves/slot10.sav', 'aaa'),
                   ('runs/c/Saves/slot1.sav', 'bbb')]
        matches, others = matching_copies(entries, 'aaa')
        self.assertEqual(matches, ['runs/a/Saves/slot1.sav',
                                   'runs/b/Saves/slot10.sav'])
        self.assertEqual(others, ['runs/c/Saves/slot1.sav'])

    def test_duplicate_frames_collapse_by_sha_only(self):
        groups = dedupe_by_sha([
            ('full-5s', 'x/full5.png', 'h1'),
            ('panel-5s', 'x/panel5.png', 'h1'),
            ('full-15s', 'x/full15.png', 'h2')])
        self.assertEqual(sorted(groups), ['h1', 'h2'])
        self.assertEqual(groups['h1']['labels'], ['full-5s', 'panel-5s'])


class SaveFixtureJoinTest(unittest.TestCase):
    def test_root_cell_and_pools(self):
        from save_reader import (load_hero_root_pools,
                                 load_hero_root_position, load_world)
        path = ROOT / 'tests' / 'fixtures' / 'skirmish' / 'rl5-viewer-slot1.sav'
        world = load_world(path.read_bytes())[1]
        # the values the movement run's sampled hero state joins against
        self.assertEqual(load_hero_root_position(world), (73, 81))
        self.assertEqual(load_hero_root_pools(world), (80, 50, 38))


if __name__ == '__main__':
    unittest.main()
