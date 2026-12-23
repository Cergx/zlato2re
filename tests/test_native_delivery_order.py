"""RE-C666 r2 (2997): order_or_watch regression - an unsent order
(outside/void derived pixel) must never enter an arrival wait, and
goto must consume the shared path. No game, no window: deliveries
are stubbed at the click_world/watch_arrival boundary."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay')]

from automation.native_delivery import NativeDelivery  # noqa: E402


def _bare():
    d = object.__new__(NativeDelivery)
    d.events = []
    d.emit = lambda **kw: d.events.append(kw)
    return d


class TestOrderOrWatch(unittest.TestCase):

    def test_unsent_never_waits(self):
        d = _bare()
        d._last_skip_reason = 'void'
        d.click_world = lambda *a, **k: (None, {}, None)

        def forbidden(*a, **k):
            raise AssertionError('watch called for an unsent order')

        d.watch_arrival = forbidden
        status, reason = d.order_or_watch(
            (100, 100), 't', (1000, 1000), watch_grid=(1, 1), watch_s=40)
        self.assertEqual((status, reason), ('unsent', 'void'))
        self.assertTrue(any(e.get('event') == 'order_unsent'
                            for e in d.events))

    def test_delivered_waits_once(self):
        d = _bare()
        d.click_world = lambda *a, **k: ((10, 10), {}, None)
        calls = []
        d.watch_arrival = lambda grid, tag, seconds: (
            calls.append((grid, tag, seconds)), 'arrived')[1]
        status, result = d.order_or_watch(
            (100, 100), 't', (1000, 1000), watch_grid=(1, 1), watch_s=40)
        self.assertEqual((status, result), ('delivered', 'arrived'))
        self.assertEqual(len(calls), 1)

    def test_goto_delivered_path_initializes_hero(self):
        # RE-C666 closing review (2997): delivered goto must not read
        # an unassigned hero before the first poll.
        d = _bare()
        hero = {'pos': [500, 500], 'grid': [41, 55]}
        d.snap = lambda: ({}, 'k', hero)
        d.order_or_watch = lambda *a, **k: ('delivered', None)
        d.dist = lambda h, w: 0
        ok, final = d.goto((500, 500), 't', (1000, 1000), timeout=30)
        self.assertTrue(ok)
        self.assertIs(final, hero)

    def test_goto_unsent_returns_without_polling(self):
        d = _bare()
        hero = {'pos': [0, 0], 'grid': [0, 0]}
        d.snap = lambda: ({}, 'k', hero)
        d.order_or_watch = lambda *a, **k: ('unsent', 'outside')
        d.dist = lambda h, w: 9999
        ok, final = d.goto((500, 500), 't', (1000, 1000), timeout=30)
        self.assertFalse(ok)
        self.assertIs(final, hero)
        self.assertFalse(any(e.get('event') == 'goto_poll'
                             for e in d.events))


    def test_goto_stall_reissues_once_then_arrives(self):
        # Stationary polls -> exactly one bounded reissue -> progress
        # to arrival (fake clock; no real waiting, no double-send
        # beyond the single reissue contract).
        import automation.native_delivery as nd

        class FakeTime:
            def __init__(self):
                self.t = 0.0

            def monotonic(self):
                return self.t

            def sleep(self, s):
                self.t += s

        d = _bare()
        fake = FakeTime()
        positions = ([[0, 0]] * 9 + [[250, 250]] * 2 + [[500, 500]])
        state = {'i': 0, 'issues': 0}

        def snap():
            i = min(state['i'], len(positions) - 1)
            state['i'] += 1
            pos = positions[i]
            return {}, 'k', {'pos': pos, 'grid': [pos[0] // 12, pos[1] // 9]}

        def issue(*a, **k):
            state['issues'] += 1
            return ('delivered', None)

        d.snap = snap
        d.order_or_watch = issue
        d.dist = lambda h, w: abs(h['pos'][0] - w[0]) + abs(h['pos'][1] - w[1])
        real_time = nd.time
        nd.time = fake
        try:
            ok, final = d.goto((500, 500), 't', (1000, 1000), timeout=30,
                               stall_s=7.0, reissue=1)
        finally:
            nd.time = real_time
        self.assertTrue(ok)
        self.assertEqual(final['pos'], [500, 500])
        self.assertEqual(state['issues'], 2)


    def test_real_goto_chain_through_click_world(self):
        # RE-C667 r2: exercise the REAL chain goto -> order_or_watch
        # -> click_world (screen stubs only below click_world) so the
        # delivered path polls with the observed hero and arrives.
        import automation.native_delivery as nd
        from unittest import mock

        d = _bare()
        d.hwnd = 1
        hero_far = {'pos': [0, 0], 'grid': [0, 0]}
        hero_near = {'pos': [500, 500], 'grid': [41, 55]}
        snaps = iter([hero_far, hero_far, hero_near, hero_near, hero_near])

        def snap():
            try:
                hero = next(snaps)
            except StopIteration:
                hero = hero_near
            return {'camera': [0, 0, 0, 0]}, 'k', hero

        d.snap = snap
        d.screen_of = lambda world, s: (10, 10)
        d.inside = lambda pt: True
        d.dist = lambda h, w: abs(h['pos'][0] - w[0])
        clicks = []
        d.click_screen = lambda pt, tag: clicks.append((pt, tag))

        class Img:
            def getpixel(self, xy):
                return (255, 255, 255)

        with mock.patch.object(nd.n, '_grab', return_value=Img()):
            ok, final = d.goto((500, 500), 't', (1000, 1000), timeout=30)
        self.assertTrue(ok)
        self.assertEqual(final['pos'], [500, 500])
        self.assertEqual(len(clicks), 1)


    def test_goto_prep_run_uses_double_click(self):
        # Real chain with run_interval_ms: exactly one fast double
        # click (prep-route contract), then arrive.
        import automation.native_delivery as nd
        from unittest import mock

        d = _bare()
        d.hwnd = 1
        hero = {'pos': [500, 500], 'grid': [41, 55]}
        d.snap = lambda: ({'camera': [0, 0, 0, 0]}, 'k', hero)
        d.screen_of = lambda world, s: (10, 10)
        d.inside = lambda pt: True
        d.dist = lambda h, w: 0
        doubles = []
        d.double_click_screen = lambda pt, tag, **k: doubles.append((pt, k))
        d.click_screen = lambda *a, **k: self.fail('single click in prep')

        class Img:
            def getpixel(self, xy):
                return (255, 255, 255)

        with mock.patch.object(nd.n, '_grab', return_value=Img()):
            ok, _f = d.goto((500, 500), 't', (1000, 1000), timeout=30,
                            run_interval_ms=150)
        self.assertTrue(ok)
        self.assertEqual(len(doubles), 1)
        self.assertEqual(doubles[0][1].get('interval_ms'), 150)

    def test_goto_pans_once_then_delivers(self):
        # Target starts outside the client rect; one pan brings it
        # inside and the SAME order is delivered (no second order).
        import automation.native_delivery as nd
        from unittest import mock

        d = _bare()
        d.hwnd = 1
        cam = {'xy': [0, 0]}
        hero = {'pos': [0, 0], 'grid': [0, 0]}

        def snap():
            return ({'camera': [cam['xy'][0], cam['xy'][1]],
                     'viewport': [0, 0]}, 'k', hero)

        d.snap = snap
        # Real production projection/bounds/dist (no substitutes):
        # world (1200,500) at camera (0,0) projects to (1200,500),
        # outside the real 12..1012 x 12..708 client limits.
        d.screen_of = nd.NativeDelivery.screen_of
        d.inside = nd.NativeDelivery.inside
        d.dist = nd.NativeDelivery.dist

        def pan_toward(world, scene):
            cam['xy'] = [400, 0]
            hero['pos'] = [1200, 500]
            return snap()

        pans = []
        d.pan_toward = lambda world, scene: (pans.append(world),
                                             pan_toward(world, scene))[1]
        clicks = []
        d.click_screen = lambda pt, tag: clicks.append(pt)

        class Img:
            def getpixel(self, xy):
                return (255, 255, 255)

        with mock.patch.object(nd.n, '_grab', return_value=Img()):
            ok, _f = d.goto((1200, 500), 't', (2000, 1000), timeout=30)
        self.assertTrue(ok)
        self.assertEqual(len(pans), 1)
        self.assertEqual(clicks, [(800, 500)])

    def test_goto_skipped_reissue_stops_without_polling(self):
        # Stationary -> stall -> reissue is UNSENT (void): goto
        # returns False at once, no further polls or third issue.
        import automation.native_delivery as nd

        class FakeTime:
            def __init__(self):
                self.t = 0.0

            def monotonic(self):
                return self.t

            def sleep(self, s):
                self.t += s

        d = _bare()
        hero = {'pos': [0, 0], 'grid': [0, 0]}
        snap_calls = {'n': 0}

        def snap():
            snap_calls['n'] += 1
            return {}, 'k', hero

        seq = iter([('delivered', None), ('unsent', 'void')])
        issues = {'n': 0}

        def issue(*a, **k):
            issues['n'] += 1
            return next(seq)

        d.snap = snap
        d.order_or_watch = issue
        d.dist = lambda h, w: 9999
        real_time = nd.time
        nd.time = FakeTime()
        try:
            ok, _f = d.goto((500, 500), 't', (1000, 1000), timeout=60,
                            stall_s=7.0, reissue=1)
        finally:
            nd.time = real_time
        self.assertFalse(ok)
        self.assertEqual(issues['n'], 2)
        # post-send snap (1) + polls until stall at t=7 (7) + the one
        # unsent-path snap; no poll may follow the unsent reissue.
        self.assertLessEqual(snap_calls['n'], 9)


if __name__ == '__main__':
    unittest.main()
