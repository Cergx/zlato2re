"""Quest table + diary mechanism tests."""
import struct
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from save_reader import load_world
from replay.quest_tables import load_quest_tables


def _diary(slot):
    path = (ROOT / 'runtime' / 'disposable' / 'work' / 'game' / 'Saves'
            / slot)
    world = load_world(path.read_bytes())[1]
    start = world.find(b'BT_DIARY ')
    if start < 0:
        start = world.find(b'BT_DIARY')
    return world[start:world.find(b'BT_', start + 8)]


class QuestTablesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.quests = load_quest_tables()

    def test_count(self):
        self.assertEqual(len(self.quests), 555)

    def test_tower_head(self):
        self.assertEqual(self.quests[0]['tech'], 'tower')
        self.assertEqual(self.quests[0]['lit'], 'Башня Шурба-Хала')
        self.assertEqual(self.quests[1]['tech'], 'tower_1')

    def test_road_spots(self):
        self.assertEqual(self.quests[482]['tech'], 'road')
        self.assertEqual(self.quests[482]['lit'], 'Дорога в Марвию')
        self.assertEqual(self.quests[483]['tech'], 'road_1')

    def test_slot0_quest_is_road(self):
        diary = _diary('slot0.sav')
        count = struct.unpack_from('<i', diary, 3 * 4)[0]
        quest = struct.unpack_from('<i', diary, 27 * 4)[0]
        stage = struct.unpack_from('<i', diary, 28 * 4)[0]
        self.assertEqual((count, quest, stage), (1, 482, 483))

    def test_slot0_diary_date_matches_save(self):
        from replay.save_info import current_date, parse_bt_info
        diary = _diary('slot0.sav')
        entry_date = tuple(struct.unpack_from('<i', diary, i * 4)[0]
                           for i in (10, 11, 12))
        path = (ROOT / 'runtime' / 'disposable' / 'work' / 'game'
                / 'Saves' / 'slot0.sav')
        world = load_world(path.read_bytes())[1]
        _tag, info = parse_bt_info(world)
        self.assertEqual(entry_date, current_date(info))

    def test_slot1_bag_record_observed(self):
        # Raw observed dwords (positional, NOT a decoded walk): quest
        # base 504 (bag) + stage 510 (bag_6); the trailing 173 is a raw
        # dword (stage-id-shaped, NOT the L19_2_state value: BT_VARS
        # holds L19_2_state = 1.0).
        diary = _diary('slot1.sav')
        quest = struct.unpack_from('<i', diary, 4641 * 4)[0]
        stage = struct.unpack_from('<i', diary, 4642 * 4)[0]
        raw = struct.unpack_from('<i', diary, 4651 * 4)[0]
        self.assertEqual((quest, stage, raw), (504, 510, 173))
        self.assertEqual(self.quests[504]['tech'], 'bag')
        self.assertEqual(diary.find(b'L19_2_state\x00'), 18592)

    def test_slot1_clean_quest_pairs_observed(self):
        # 9 positional (quest, quest+1) pairs after -1 marks with the
        # [1][0][0][1] trailer (observed, NOT a decoded walk; bag also
        # appears at 4641/42 with stage 510 = history + current).
        diary = _diary('slot1.sav')
        expected = [(27, 0, 1), (116, 6, 7), (3800, 463, 464),
                    (4021, 474, 475), (4154, 482, 483), (4265, 488, 489),
                    (4354, 494, 495), (4553, 504, 505), (4885, 527, 528)]
        for off, quest, stage in expected:
            actual = (struct.unpack_from('<i', diary, off * 4)[0],
                      struct.unpack_from('<i', diary, (off + 1) * 4)[0])
            self.assertEqual(actual, (quest, stage))

    def test_slot1_count_and_first_quest(self):
        diary = _diary('slot1.sav')
        count = struct.unpack_from('<i', diary, 3 * 4)[0]
        quest = struct.unpack_from('<i', diary, 27 * 4)[0]
        self.assertEqual(count, 42)
        self.assertEqual(quest, 0)


if __name__ == '__main__':
    unittest.main()
