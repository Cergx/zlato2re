import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')]

import struct
from unittest import TestCase

from automation import native_combat_log as log

BASE = 0x12000000
OWNER = 0x04000158


def game_blob(head, count, rows):
    raw = bytearray(log.OBJECT_BYTES)
    for offset, value in ((0, BASE + log.VTABLE_RVA), (log.HEAD_OFFSET, head), (log.COUNT_OFFSET, count)):
        struct.pack_into("<I", raw, offset, value)
    for slot, parts in rows.items():
        for line, text in enumerate(parts):
            start = log.RING_OFFSET + slot * log.SLOT_SIZE + line * log.LINE_SIZE
            encoded = text.encode("cp1251")
            struct.pack_into("<I", raw, start, len(encoded))
            raw[start + 4:start + 4 + len(encoded)] = encoded
    return raw


class NativeCombatLogTests(TestCase):
    def test_ring_wrap_excludes_inactive_records_and_keeps_equal_misses(self):
        miss = "Илон промахивается"
        before = log.decode_history(game_blob(39, 2, {38: ("Ранее",), 39: (miss,)}), OWNER, BASE)
        after = log.decode_history(game_blob(1, 4, {38: ("Ранее",), 39: (miss,), 0: (miss,),
                                                       1: (miss,), 2: ("Старая запись",)}), OWNER, BASE)
        self.assertEqual([slot for slot, _ in after.rows], [38, 39, 0, 1])
        new = [log.describe(row) for row in log.appended(before, after)]
        self.assertEqual([(row["slot"], row["kind"], row["target"]) for row in new],
                         [(0, "miss", None), (1, "miss", None)])

    def test_damage_wrap_and_other_outcomes(self):
        damage = log.describe((2, ("Илон наносит Земфира", "34 пунктов повреждений")))
        self.assertEqual((damage["attacker"], damage["target"], damage["amount"]), ("Илон", "Земфира", 34))
        self.assertEqual(log.describe((3, ("Илон отражает атаку",)))["defender"], "Илон")
        self.assertEqual(log.describe((4, ("Земфира применяет магию Лечение",)))["kind"], "spell")
        self.assertTrue(log.describe((5, ("Илон промахивается и теряет ход",)))["lost_turn"])

    def test_death_names_the_actor_without_guessing_an_attacker(self):
        self.assertEqual(log.describe((11, ("Земфира умирает",))),
                         {"slot": 11, "text": "Земфира умирает", "kind": "death", "actor": "Земфира"})

    def test_bad_layout_does_not_create_events(self):
        raw = game_blob(1, 1, {1: ("Илон промахивается",)})
        struct.pack_into("<I", raw, log.RING_OFFSET + log.SLOT_SIZE, log.LINE_SIZE)
        with self.assertRaisesRegex(ValueError, "length"):
            log.decode_history(raw, OWNER, BASE)
        with self.assertRaisesRegex(ValueError, "head/count"):
            log.decode_history(game_blob(40, 1, {}), OWNER, BASE)

    def test_lost_overlap_is_not_reported_as_new_attacks(self):
        before = log.History(OWNER, 0, ((0, ("Илон промахивается",)),))
        after = log.History(OWNER, 1, ((0, ("Другая запись",)), (1, ("Земфира промахивается",))))
        with self.assertRaisesRegex(ValueError, "overlap"):
            log.appended(before, after)


if __name__ == '__main__':
    import unittest
    unittest.main(verbosity=2)
