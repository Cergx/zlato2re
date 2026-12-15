"""Regression: campaign-progress join across save slices."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(HERE)
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))

from progress import progress_cards  # noqa: E402


class TestProgress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = {c.number: c for c in progress_cards()}

    def test_ten_cards(self):
        self.assertEqual(sorted(self.cards), list(range(10)))

    def test_slot0_full_card(self):
        card = self.cards[0]
        self.assertEqual(card.visited_count, 1)
        self.assertEqual(card.saved_area_key, 'L1_3')
        self.assertEqual(card.last_phrase, 15151.0)
        self.assertEqual(card.last_answer, 13699.0)
        self.assertEqual(card.kotar_povtor, 1.0)
        self.assertEqual(card.hero_body_len, 2404)

    def test_slot1_endgame_card(self):
        card = self.cards[1]
        self.assertEqual(card.visited_count, 114)
        self.assertEqual(card.saved_area_key, 'RL_5')
        self.assertEqual(card.hero_body_len, 51359)

    def test_slots_4_5_share_travel_and_hero_but_not_dialogue(self):
        four, five = self.cards[4], self.cards[5]
        self.assertEqual(four.visited_count, five.visited_count)
        self.assertEqual(four.hero_body_len, five.hero_body_len)
        self.assertNotEqual(four.saved_area_key, five.saved_area_key)
        self.assertNotEqual((four.last_phrase, four.last_answer),
                            (five.last_phrase, five.last_answer))

    def test_hero_length_grows_with_visited_count(self):
        # Hero body accumulates per-level data and is never pruned:
        # strictly monotonic in visited count across all 10 slots.
        rows = sorted((c.visited_count, c.hero_body_len)
                      for c in self.cards.values())
        self.assertTrue(
            all(rows[i][1] <= rows[i + 1][1] for i in range(len(rows) - 1)))
        self.assertEqual(rows[0], (1, 2404))
        self.assertEqual(rows[-1], (114, 51359))

    def test_exit_counts_at_saved_area_keys(self):
        # The area key is read from BT_INFO and used only to select the
        # packaged resource preview; it is not a saved spawn coordinate.
        from automation.host_paths import resolve_host_path
        from pak_reader import Pak
        from travel import exit_positions

        base = os.fspath(resolve_host_path('pak_data_dir',
                                            must_exist=True))
        pak = Pak(os.path.join(base, 'levels.pak'))
        # Slots 2 (L106) and 4 (L1_2_10) gained exits when
        # exit_positions learned SEF-pack parent geometry
        # (3deeeef13): lvl-less levels now resolve instead of
        # raising (previously counted 0 via the except branch).
        expected = {0: 1, 1: 1, 2: 1, 3: 5, 4: 1,
                    5: 5, 6: 1, 7: 1, 8: 10, 9: 1}
        for number, want in expected.items():
            area_key = self.cards[number].saved_area_key
            try:
                count = len(exit_positions(pak, area_key.lower()))
            except Exception:
                count = 0
            self.assertEqual(count, want, 'slot %d (%s)'
                             % (number, area_key))

if __name__ == '__main__':
    unittest.main(verbosity=2)
