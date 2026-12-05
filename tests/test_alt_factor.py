from unittest import TestCase

from replay.alt_factor import alt_branch_factor
from replay.physical_damage import physical_damage_after_defense


class AltFactorTests(TestCase):
    def test_empty_rows_returns_base(self):
        got = alt_branch_factor(10, 0, [], 10.0)
        self.assertEqual(got.argument, 10.0)
        self.assertEqual(got.percent, 10)

    def test_empty_rows_zero(self):
        got = alt_branch_factor(0, 0, [], 0.0)
        self.assertEqual(got.argument, 0.0)
        self.assertEqual(got.percent, 0)

    def test_single_filled_row(self):
        # weight 0.5, term 50.0, f32(50 * f32(0.333)) pinned.
        got = alt_branch_factor(0, 0, [(0, 100)], 16.649999618530273)
        self.assertEqual(got.argument, 16.649999618530273)
        self.assertEqual(got.percent, 17)

    def test_negative_row_reads_unsigned(self):
        got = alt_branch_factor(0, 0, [(0, -1)], 0.0)
        self.assertGreater(got.argument, 1e8)

    def test_modifier_drives_percent(self):
        got = alt_branch_factor(10, 0, [], 5.0)
        self.assertEqual(got.argument, 10.0)
        self.assertEqual(got.percent, 5)

    def test_percent_clamp(self):
        self.assertEqual(alt_branch_factor(0, 0, [], 200.0).percent, 90)
        self.assertEqual(alt_branch_factor(0, 0, [], -5.0).percent, 0)

    def test_factor_percent_feeds_shared_section(self):
        factor = alt_branch_factor(10, 0, [], 10.0)
        plain = physical_damage_after_defense(10, factor.percent)
        boosted = physical_damage_after_defense(10, factor.percent,
                                                hit_config_8c=1, dfe8_flags=0x20)
        self.assertEqual(factor.percent, 10)
        self.assertEqual(plain.rounded_base, 9)
        self.assertEqual(boosted.rounded_base, 10)
