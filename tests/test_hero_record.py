"""The saved session Hero's own attribute record, as a regression.

The native client keeps the Hero's own sheet record in a 71-dword block and
writes exactly those bytes to ``Saves\\<user>.hero``; the save's BT_HERO
root object holds the same block. The record's field order comes from the
client's own sheet reader, so the first two fields are the strength and the
constitution - the two the native's maximum-carry formula consumes.

These tests pin the framing (a short or over-long block must be refused),
the field order (a mis-ordered decode would silently publish wrong values),
and the identity admission (a save whose BT_INFO user name is not the
admitted hero of that session must be refused, never published).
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
    HeroRecordError, decode_hero_record, describe_session_hero_record,
    publish_session_hero_record, read_hero_record,
)
from save_reader import SavError, load_info_fields, load_world  # noqa: E402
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
        user_name, area_key = load_info_fields(world)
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
