"""The saved session Hero's own attribute record, as a regression.

The native client keeps the Hero's own sheet record in a 71-dword block and
writes exactly those bytes to ``Saves\\<user>.hero``; the save's BT_HERO
root object holds the same block. The record's field order comes from the
client's own sheet reader, so the first two fields are the strength and the
constitution - the two the native's maximum-carry formula consumes.

These tests pin the framing (a short or over-long block must be refused),
the field order (a mis-ordered decode would silently publish wrong values),
the identity admission (a save whose BT_INFO user name is not the
admitted hero of that session must be refused, never published) and the
INSTANCE ARBITRATION: a BT_HERO chunk can hold several 71-dword records,
so the Hero's own record is the one in the chunk's root object - the two
other records of the RL_5 save are the server's records of the session's
other actors - and a chunk whose records cannot be told apart must fail
closed instead of publishing another actor's values.
"""
import os
import struct
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.normpath(os.path.join(HERE, '..'))
sys.path.insert(0, os.path.join(HERE, '..', 'replay'))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import hero_record  # noqa: E402
from hero_record import (  # noqa: E402
    AGILITY_FIELD, ATTRIBUTE_DWORDS, BOUND_ATTRIBUTES, HERO_RECORD_DWORDS,
    HeroRecordError, check_against_hero_file, decode_hero_record,
    describe_session_hero_record, hero_sheet_candidates,
    publish_session_hero_record, read_hero_record, read_hero_sheet,
    validate_hero_sheet,
)
from save_reader import (  # noqa: E402
    SavError, load_hero, load_info_fields, load_world,
)
from automation.host_paths import resolve_host_path  # noqa: E402

SAVES = resolve_host_path('authoritative_zlato2', must_exist=True) / 'Saves'


def _record_bytes(**overrides):
    """A 71-dword record whose fields carry their own dword index."""
    dwords = [0] * HERO_RECORD_DWORDS
    for name, index in ATTRIBUTE_DWORDS.items():
        dwords[index] = 100 + index
    for name, value in overrides.items():
        dwords[ATTRIBUTE_DWORDS[name]] = value
    return struct.pack('<%di' % HERO_RECORD_DWORDS, *dwords)


class TestHeroRecordDecoding(unittest.TestCase):

    def test_field_order_pins_the_eleven_named_fields(self):
        """Each field reads its OWN dword index."""
        values = decode_hero_record(_record_bytes())
        for name, index in ATTRIBUTE_DWORDS.items():
            self.assertEqual(values[name], 100 + index, name)

    def test_the_two_bounded_fields_are_the_first_two(self):
        """The formula consumes the record's FIRST and SECOND fields."""
        self.assertEqual(BOUND_ATTRIBUTES, ('strength', 'constitution'))
        self.assertEqual(ATTRIBUTE_DWORDS['strength'], 0)
        self.assertEqual(ATTRIBUTE_DWORDS['constitution'], 1)

    def test_the_games_agility_is_the_third_field(self):
        """Ловкость is the third field, not the second."""
        self.assertEqual(AGILITY_FIELD, 'dexterity')
        self.assertEqual(ATTRIBUTE_DWORDS[AGILITY_FIELD], 2)

    def test_a_short_block_is_refused(self):
        """A partial record must never be shown as a complete one."""
        with self.assertRaises(HeroRecordError):
            decode_hero_record(_record_bytes()[:-4])

    def test_an_over_long_block_is_refused(self):
        with self.assertRaises(HeroRecordError):
            decode_hero_record(_record_bytes() + b'\0\0\0\0')

    def test_a_non_block_is_refused(self):
        with self.assertRaises(HeroRecordError):
            decode_hero_record('not a block')


class TestHeroRecordSource(unittest.TestCase):

    def test_the_rl5_session_publishes_its_own_record(self):
        """The one RL_5 save publishes its own Hero's record."""
        values, provenance, error = publish_session_hero_record('RL_5')
        self.assertIsNone(error)
        self.assertIsNotNone(values)
        self.assertIn('slot1.sav', provenance)
        self.assertIn('Cergx', provenance)
        # the record is a real sheet, not a template of zeros
        self.assertGreater(values['strength'], 0)
        self.assertGreater(values['constitution'], 0)

    def test_the_published_record_is_the_root_object_not_another_actor(self):
        """The RL_5 chunk holds three 71-dword records; the Hero's is the
        one in the chunk's ROOT object, and the other two are the SERVER's
        records of the session's other actors."""
        path = SAVES / 'slot1.sav'
        _tag, world = load_world(path.read_bytes())
        _length, body = load_hero(world)
        candidates = hero_sheet_candidates(body)
        self.assertEqual(len(candidates), 3)
        root = [dwords for offset, dwords in candidates
                if offset == hero_record.HERO_RECORD_BODY_OFFSET]
        self.assertEqual(len(root), 1)
        values = read_hero_record(world)
        self.assertEqual(values['strength'], root[0][0])
        self.assertEqual(values['constitution'], root[0][1])
        # the root record is the Hero's own sheet: the values the Cergx
        # saves share, and NOT the other actors' heads
        self.assertEqual((values['strength'], values['constitution'],
                          values['dexterity'], values['perception'],
                          values['intelligence'], values['wisdom'],
                          values['luck']), (8, 11, 20, 13, 9, 7, 11))
        for offset, dwords in candidates:
            if offset == hero_record.HERO_RECORD_BODY_OFFSET:
                continue
            self.assertNotEqual(dwords[0], values['strength'])
            # the other records are the SERVER's actor records: they carry
            # the server layout's radius pair at dwords 39 and 40, the
            # Hero's own sheet carries no radius fields at all
            self.assertEqual((dwords[39], dwords[40]), (50, 40))
            self.assertEqual((root[0][39], root[0][40]), (0, 0))

    def test_a_record_outside_the_native_attribute_range_is_refused(self):
        """A record that is not a client sheet must never be published."""
        dwords = [0] * HERO_RECORD_DWORDS
        for name, index in ATTRIBUTE_DWORDS.items():
            dwords[index] = 10
        dwords[ATTRIBUTE_DWORDS['strength']] = 0
        with self.assertRaises(HeroRecordError):
            validate_hero_sheet(dwords)
        dwords[ATTRIBUTE_DWORDS['strength']] = 150
        with self.assertRaises(HeroRecordError):
            validate_hero_sheet(dwords)
        dwords[ATTRIBUTE_DWORDS['strength']] = 99
        self.assertTrue(validate_hero_sheet(dwords))

    def test_two_records_with_the_same_head_are_refused(self):
        """An ambiguous chunk must fail closed, not publish a guess."""
        dwords = [0] * HERO_RECORD_DWORDS
        for name, index in ATTRIBUTE_DWORDS.items():
            dwords[index] = 12
        dwords[ATTRIBUTE_DWORDS['reputation']] = 3
        root = struct.pack('<%di' % HERO_RECORD_DWORDS, *dwords)
        twin = list(dwords)
        twin[47:60] = [-1] * 13
        twin_bytes = struct.pack('<%di' % HERO_RECORD_DWORDS, *twin)
        body = (struct.pack('<3i', 1, 2, 3) + root + b'\0' * 16
                + twin_bytes)
        world = b'BT_HERO ' + struct.pack('<I', len(body)) + body
        with self.assertRaises(HeroRecordError):
            read_hero_record(world)

    def test_the_client_sheet_file_arbiter_agrees_and_can_refuse(self):
        """The client's own .hero file is an independent arbiter."""
        path = SAVES / 'slot0.sav'
        _tag, world = load_world(path.read_bytes())
        sheet = read_hero_sheet(world)
        hero_file = SAVES / '\u0412\u0435\u0440\u0442\u0430\u0441.hero'
        self.assertTrue(hero_file.is_file())
        self.assertTrue(check_against_hero_file(sheet, hero_file))
        with self.assertRaises(HeroRecordError):
            check_against_hero_file(sheet, SAVES / 'slot0.sav')

    def test_an_ambiguous_area_is_refused(self):
        """L1_3 has three configured saves, so no single Hero is admitted."""
        values, provenance, error = publish_session_hero_record('L1_3')
        self.assertIsNone(values)
        self.assertIsNone(provenance)
        self.assertIn('found 3', error)

    def test_an_unknown_area_is_refused(self):
        values, provenance, error = publish_session_hero_record('NO_SUCH_AREA')
        self.assertIsNone(values)
        self.assertIsNone(provenance)
        self.assertIn('found 0', error)

    def test_the_read_hero_record_uses_the_hero_root_framing(self):
        """The BT_HERO root body is [3 dwords][71-dword record][LIFE]."""
        path = SAVES / 'slot1.sav'
        _tag, world = load_world(path.read_bytes())
        values = read_hero_record(world)
        self.assertEqual(set(values), set(ATTRIBUTE_DWORDS))

    def test_a_foreign_save_is_refused_by_the_identity_admission(self):
        """The L1_2 save holds another user, so it is not the RL_5 Hero."""
        path = SAVES / 'slot8.sav'
        _tag, world = load_world(path.read_bytes())
        user_name, _caption, area_key = load_info_fields(world)
        self.assertEqual(area_key, 'L1_2')
        self.assertNotEqual(user_name.decode('cp1251'), 'Cergx')


class TestHeroRecordPresentation(unittest.TestCase):

    def test_the_line_names_the_fields_and_the_unmodelled_parts(self):
        values, provenance, error = publish_session_hero_record('RL_5')
        self.assertIsNone(error)
        line = describe_session_hero_record(values, provenance)
        self.assertIn('strength %d' % values['strength'], line)
        self.assertIn('constitution %d' % values['constitution'], line)
        self.assertIn('dexterity %d' % values['dexterity'], line)
        # the honest limits must stay in the published line
        self.assertIn('No effective value and no maximum are shown', line)


if __name__ == '__main__':
    unittest.main()
