"""Native RNG (MSVC rand/FUN_140061e4/FUN_14006288) tests."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from replay.native_rng import MsvcRand


class NativeRngTest(unittest.TestCase):
    def test_seed1_sequence_matches_msvc(self):
        rng = MsvcRand()
        self.assertEqual([rng.rand() for _ in range(5)],
                         [41, 18467, 6334, 26500, 19169])

    def test_randint_edges_and_range(self):
        rng = MsvcRand()
        self.assertEqual(rng.randint(5, 5), 5)
        self.assertEqual(rng.randint(5, 3), 5)
        rng = MsvcRand()
        values = [rng.randint(0, 1) for _ in range(200)]
        self.assertTrue(set(values) <= {0, 1})
        rng = MsvcRand()
        values = [rng.randint(-3, 7) for _ in range(500)]
        self.assertTrue(all(-3 <= v <= 7 for v in values))

    def test_randint_first_roll_pinned(self):
        # rand()=41 -> round((1+0.99999) * 41/32767) = round(0.0025) = 0
        self.assertEqual(MsvcRand().randint(0, 1), 0)
        # second roll rand()=18467 -> round(1.99999 * 18467/32767) = 1
        rng = MsvcRand()
        rng.randint(0, 1)
        self.assertEqual(rng.randint(0, 1), 1)

    def test_chance_bounds(self):
        rng = MsvcRand()
        self.assertFalse(rng.chance(0.0))
        self.assertFalse(rng.chance(-0.5))
        self.assertTrue(rng.chance(1.0) or rng.chance(1.5))
        self.assertTrue(MsvcRand().chance(2.0))

    def test_chance_first_rolls(self):
        # rand()=41 -> 41/32767 ~= 0.00125 < 0.45
        self.assertTrue(MsvcRand().chance(0.45))
        # 41/32767 ~= 0.00125 > 0.001
        self.assertFalse(MsvcRand().chance(0.001))


if __name__ == '__main__':
    unittest.main()
