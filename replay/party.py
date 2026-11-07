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


def admitted_party(pak_levels, level):
    """The source-backed party of one level, or None when it admits nobody.

    Only the packaged level record decides membership: a level whose person
    carries a 'party\\' inventory reference admits that person, and a level
    with no such person has no party authority here. A level with more than
    one such person fails closed instead of picking one.
    """
    member = level_party_member(pak_levels, level)
    if member is None:
        return None
    return HeroParty((member,))


def admitted_hero_party(pak_levels, level, expected=None):
    """The admitted hero party for one level."""
    member = level_party_member(pak_levels, level)
    if member is None:
        raise PartyError('level %s has no admitted party member' % level)
    if expected is not None and member != expected:
        raise PartyError('level %s party member %r is not %r'
                         % (level, member, expected))
    return HeroParty((member,))

# The native ally-policy table. Server.dll FUN_140421a8 compares the policy
# name BYTE FOR BYTE against this chain (there is no case folding) and
# returns the code; a name it does not know falls back to 0
# (CMD_ALLY_DO_NOT_FIGHT) in the native, while this port refuses an unknown
# name instead of applying that fallback.
POLICY_CODES = {
    'CMD_ALLY_DO_NOT_FIGHT': 0,
    'CMD_ALLY_ALL_TARGET': 1,
    'CMD_ALLY_WEAK_TARGET': 2,
    'CMD_ALLY_HERO_DANGER': 3,
    'CMD_ALLY_HERO_TARGET': 4,
    'CMD_ALLY_NOT_HERO_TARGET': 5,
}
POLICY_COMMAND = 0x0400000A
POLICY_NAMES = {code: name for name, code in POLICY_CODES.items()}

# The native's state decision for a ZERO stored order. The native sends the
# literal 'Изменим состояние на бегство' (Server.dll 0x1408E798) and sets
# the actor's state flag at +0x6d0 to 1. The name is the native's own word
# from that literal, and the case is proven end to end: with a zero stored
# order the reader's branch does not depend on the LIFE, the threshold or
# the referenced object.
NATIVE_FLEE_DECISION = 'FLEE'


class UnsupportedPolicy(ValueError):
    """The ally-policy command cannot be applied to this context."""


def policy_code(name):
    """The native policy code of one policy name, or None when unknown.

    The native lookup (FUN_140421a8) compares the name BYTE FOR BYTE against
    the CMD_ALLY_* literals - there is no case folding - and falls back to 0
    (CMD_ALLY_DO_NOT_FIGHT) for a name it does not know. This port compares
    byte-exactly too and reports the unknown name as unsupported instead of
    silently applying a policy nobody asked for; that strictness is a
    PORT-level decision, because the native's own fallback would apply
    CMD_ALLY_DO_NOT_FIGHT.
    """
    if not isinstance(name, str) or not name:
        raise UnsupportedPolicy('the policy name is missing')
    for known, code in POLICY_CODES.items():
        if known == name:
            return code
    return None


class AllyPolicyState:
    """The stored ally policy of every party member.

    The native stores the policy code on the PERSON RECORD (actor+0x6cc),
    so this is the party's per-member policy state, not a global flag.
    """

    def __init__(self, policies=None, flags=None):
        self._policies = dict(policies or {})
        self._flags = dict(flags or {})

    def __eq__(self, other):
        return isinstance(other, AllyPolicyState) and \
            self._policies == other._policies and \
            self._flags == other._flags

    def policy_of(self, person):
        """The stored policy code of one member, or None."""
        return self._policies.get(person)

    def flag_of(self, person):
        """The stored state flag of one member, or None.

        The native stores the actor's combat state in the state flag at
        +0x6d0: the branch that sends the flee literal sets it to 1 and
        the branch that sends the attack literal sets it to 0. The flag is
        a persisted actor field - the save restore at 0x1401ec27 writes it
        back - so this port keeps it per member next to the stored order.
        None means the flag was never evaluated for that member, which is
        not the same as a flag of 0.
        """
        return self._flags.get(person)

    def has_orders(self):
        """True when any member (current or retained) has a stored order."""
        return any(code is not None for code in self._policies.values())

    def stored(self):
        """Every stored order and flag, including noncurrent members."""
        return {'policies': dict(self._policies), 'flags': dict(self._flags)}

    def with_policy(self, person, code):
        """The state after the policy of one member is set."""
        updated = dict(self._policies)
        updated[person] = code
        return AllyPolicyState(updated, self._flags)

    def with_flag(self, person, flag):
        """The state after the state flag of one member is set."""
        updated = dict(self._flags)
        updated[person] = flag
        return AllyPolicyState(self._policies, updated)

    def evaluate(self, person):
        """The native's per-tick state decision for one member.

        The native reader (FUN_1401a24c) is the actor's own state
        decision and it WRITES the state flag: the branch that sends the
        flee literal sets it to 1, the branch that sends the attack literal
        sets it to 0. Only the case this port can decide is evaluated: an
        EXPLICIT zero stored order always takes the flee branch,
        independently of the LIFE, the threshold and the referenced object,
        so the flag becomes 1. Every other case - a member whose order
        field the port does not know, and a nonzero stored order, whose
        branch also needs the LIFE threshold and the referenced object -
        leaves the flag untouched, because the port cannot decide it.
        """
        if self.policy_of(person) == 0:
            return self.with_flag(person, 1)
        return self

    def readback(self, person):
        """The bounded native reader's result for one member.

        The native reader (FUN_1401a24c, body 0x1401a24c-0x1401a2cd) reads
        the stored order, the actor's state flag, the actor's LIFE against
        a threshold and the referenced object, and it takes the branch that
        sends the native's flee literal when the stored order is zero
        (0x1401a26e: testl %eax,%eax -> je) or when the LIFE is below the
        threshold; otherwise it takes the branch that sends the native's
        attack literal when the referenced object's +0x244 is zero, and
        that branch is reachable only from the flag 1.

        The readback REPORTS the STORED state flag, the way the native's
        own next evaluation reads it: the flag is written by the decision
        and kept (the save restore at 0x1401ec27 writes it back), so it is
        state, not a value recomputed on every read.

        ONE bounded case of that decision is proven end to end and is
        modelled here: an EXPLICIT zero stored order - the code 0 of
        CMD_ALLY_DO_NOT_FIGHT - always takes the flee branch, independently
        of the LIFE, the threshold and the referenced object, because the
        LIFE check can only divert into the same branch. The native's state
        flag then becomes 1, and the native announces the flee literal.

        A member with NO stored order is a different case: the native's
        order field holds whatever its setup wrote, and this port does not
        know that value, so nothing is decided for it. The same holds for
        a nonzero stored order, whose branch also depends on the LIFE
        threshold and on the referenced object. In both cases the flag was
        never evaluated, so 'decision' stays None and 'decision_supported'
        stays False.
        """
        code = self.policy_of(person)
        flag = self.flag_of(person)
        if code is None:
            return {'person': person, 'policy_code': None,
                    'policy_name': None, 'readback': 'NO_POLICY',
                    'state_flag': flag,
                    'decision': None, 'decision_supported': False,
                    'decision_limit': 'the native order field of a member '
                                       'without a stored order is unknown '
                                       'to this port, and the native '
                                       'decision also depends on the LIFE '
                                       'threshold and the referenced object, '
                                       'which this port does not model'}
        if code == 0:
            # The native reader tests the stored order for NONZERO
            # (0x1401a26e: testl %eax,%eax -> je), so the code 0 of
            # CMD_ALLY_DO_NOT_FIGHT is NO ORDER for the reader, not an
            # applied policy.
            return {'person': person, 'policy_code': code,
                    'policy_name': POLICY_NAMES.get(code),
                    'readback': 'NO_POLICY', 'state_flag': flag,
                    'decision': NATIVE_FLEE_DECISION if flag == 1 else None,
                    'decision_supported': flag == 1,
                    'decision_limit': 'a zero stored order always takes the '
                                       'native branch that sends the flee '
                                       'literal and sets the state flag to '
                                       '1, independently of the LIFE, the '
                                       'threshold and the referenced object'}
        return {'person': person, 'policy_code': code,
                'policy_name': POLICY_NAMES.get(code), 'readback': 'POLICY_SET',
                'state_flag': flag,
                'decision': None, 'decision_supported': False,
                'decision_limit': 'the native reader decides with the LIFE '
                                  'threshold and the current target, which '
                                  'this port does not model'}


def apply_policy_command(members, policies, policy_name, person=None):
    """Apply the native RS_AllyCmd to the member named by the command.

    The native handler resolves the dialogue partner's group, selects the
    member whose NAME matches the command's name argument (FUN_14016c88
    compares the name byte for byte with each group member's name record at
    +0x4c) and writes the policy code to that person's order field. This
    port selects the party member by the same name argument and refuses the
    command when no such member is in the party.

    After the order is stored, the native's own state decision runs on the
    next tick and writes the member's state flag, so this port evaluates
    the member once as well; the result is read back from the stored flag.

    Returns (policies, result).
    """
    if person is not None and not isinstance(person, str) or not person:
        raise UnsupportedPolicy('the ally policy needs a member name')
    code = policy_code(policy_name)
    if code is None:
        raise UnsupportedPolicy('unknown ally policy %r' % (policy_name,))
    if person not in tuple(members):
        raise UnsupportedPolicy(
            'the ally policy target %r is not in the party' % (person,))
    updated = policies.with_policy(person, code)
    updated = updated.evaluate(person)
    return updated, updated.readback(person)
