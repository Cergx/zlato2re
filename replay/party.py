"""The hero's party roster and the two native party commands.

The native Server.dll registry function 0x14042464 registers command
0x04000008 with the name pointer 0x14091ADC ('RS_RemoveFromHeroPartyName',
handler 0x14041E24) and command 0x04000007 with the name pointer 0x14091AC4
('RS_AddToHeroPartyName', handler 0x14041D28). The remove handler resolves
the person by script name through FUN_1402914c, locates the person's slot
through FUN_14027f7c, tests the party-membership bitset at world+0x2568,
reads the party roster array at world+0x2564 and calls FUN_14017134 with the
person's party index: it changes that person's membership of the hero's
party. A person who is not a member is not changed.

The admitted membership comes from the packaged level record. Only six
persons across the 261 packaged level records carry a 'party\\' inventory
reference, and each is the named companion of its level; in the Земфира
level l2_2_1 the person L2_1.P143_Zemfira is the only one, with the
inventory reference 'party\\zemfira'. The configured RL_5 save agrees: the
saved hero record holds the same person reference and the script variable
HeroHasParty reads 2.0.

This roster is the port-shaped party state. It is NOT a native packet
clone, it does not model the native party formation or the companion's
follow behaviour, and a membership change here does not move any actor.
"""
from dataclasses import dataclass

PARTY_INVENTORY_PREFIX = 'party\\'
ADD_TO_HERO_PARTY_NAME = 0x04000007
REMOVE_FROM_HERO_PARTY_NAME = 0x04000008
# The native party size that the command result is measured against. The
# native add helper 0x14016FCC and the native remove helper 0x14017134 both
# end with 'movl 0xf44(%edi), %eax; negl %eax; addl $0x4, %eax', where
# world+0xf44 is the party roster count, so a party command returns
# 4 - the party size. The configured RL_5 save holds HeroHasParty = 2.0,
# which is 4 - 2 for the admitted party of the hero and Земфира - the same
# positive control the persisted value gives for the membership itself.
NATIVE_PARTY_RESULT_BIAS = 4


class PartyError(ValueError):
    """The party roster or its admitted membership is not source-backed."""


@dataclass(frozen=True)
class HeroParty:
    """The ordered party members, by person resource."""

    members: tuple

    def __post_init__(self):
        if not isinstance(self.members, tuple):
            raise PartyError('party members must be a tuple')
        for member in self.members:
            if not isinstance(member, str) or not member:
                raise PartyError('party member %r is not a person resource' % (member,))
        if len(set(self.members)) != len(self.members):
            raise PartyError('party roster holds a duplicate member')

    def has(self, person):
        return person in self.members

    def with_person(self, person):
        """The roster after the native add command for one person."""
        if self.has(person):
            return self
        return HeroParty(self.members + (person,))

    def without_person(self, person):
        """The roster after the native remove command for one person."""
        if not self.has(person):
            return self
        return HeroParty(tuple(member for member in self.members
                               if member != person))

    def apply(self, command):
        """Apply one native party command; return (roster, changed)."""
        command_id = command.get('command_id')
        person = command.get('person')
        if not isinstance(person, str) or not person:
            raise PartyError('party command carries no person resource')
        if command_id == ADD_TO_HERO_PARTY_NAME:
            updated = self.with_person(person)
        elif command_id == REMOVE_FROM_HERO_PARTY_NAME:
            updated = self.without_person(person)
        else:
            raise PartyError('unknown party command 0x%08X' % (command_id or 0))
        return updated, updated.members != self.members


def party_size(members):
    """The native party size of a roster of companions.

    The hero is the owner of the party and is always one of its members, so
    the native roster count is one more than the number of companions. The
    configured RL_5 save agrees: HeroHasParty = 2.0 is 4 - 2 for the hero
    and Земфира.
    """
    return 1 + len(members)


def native_party_result(members):
    """The native result of a party command: 4 - the party size."""
    return float(NATIVE_PARTY_RESULT_BIAS - party_size(members))


def level_party_member(pak_levels, level):
    """The admitted party member of one level, or None.

    The member is the level person whose inventory reference is a 'party\\'
    reference. A level with no such person, or with more than one, fails
    closed instead of picking one.
    """
    from sef_text import parse_persons

    back = chr(92)
    for prefix in ('levels' + back + 'single' + back,
                   'levels' + back + 'multiplayer' + back):
        name = prefix + level + back + level + '.sef'
        if name in pak_levels.by_name:
            persons = parse_persons(
                pak_levels.read(name).decode('cp1251', 'replace'))
            members = [record['resource'] for record in persons
                       if isinstance(record.get('scr_inv'), str)
                       and record['scr_inv'].lower().startswith(PARTY_INVENTORY_PREFIX)]
            if len(members) > 1:
                raise PartyError('level %s has %d party members' % (level, len(members)))
            return members[0] if members else None
    return None


def admitted_hero_party(pak_levels, level, expected=None):
    """The admitted hero party for one level."""
    member = level_party_member(pak_levels, level)
    if member is None:
        raise PartyError('level %s has no admitted party member' % level)
    if expected is not None and member != expected:
        raise PartyError('level %s party member %r is not %r'
                         % (level, member, expected))
    return HeroParty((member,))
