"""Strict evaluator for the observed l1_3 Kotar dialogue path.

This is intentionally not a general CScript VM. Unsupported node, command,
state, cycle, or record shapes fail closed rather than falling back to captures.
"""

import math
import re


D_SAY = 0x01000004
D_ANSWER = 0x01000006
D_QUEST_COMPLETE = 0x07000000
D_PLAY_SOUND = 0x01000007
D_CLOSE_DIALOG = 0x01000005
RS_PERSON_ADD_ITEM = 0x05000004
RS_PERSON_TRANSFER_ITEM = 0x05000001
#: `RS_PassToTradePanel` (0x0700000D, handler 0x14041558) takes no arguments and
#: only opens the trade window, so the port records the request as an effect and
#: invents no trade state.
RS_PASS_TO_TRADE_PANEL = 0x0700000D
#: `RS_SetPersonParameterI` (0x04000001, handler 0x140409D4): three arguments
#: (owner, parameter, value). The handler's gate (`push 3; push 3`) passes for the
#: packaged shape and returns 0.0 at 0x140913F8 when it fails; the body then
#: compares the parameter name and routes each name to its native writer
#: (ENERGY pool, LIFE set_life, REPUTATION helper, the seven primary-stat
#: clones in mode=1; EXPERIENCE/MAXIMUM LIFE fall through). The port applies
#: ``_write_person_parameter`` to the same caller-supplied parameter table the
#: reader consults, so a later read in the same run sees the native result.
RS_SET_PERSON_PARAMETER_I = 0x04000001
#: `RS_SetTribesRelation` (0x03000002, handler 0x14040078): the gate wants three
#: arguments, and the packaged calls pass three strings. The body then reads three
#: GLOBALS (0x14089740, 0x14089748, 0x14089750) instead of its arguments, resolves
#: two ids and a value and calls 0x140162B0 — and it returns the constant at
#: 0x14091388 = 0.0 either way. The relation table itself is native state the port
#: does not model, so the request is recorded and 0.0 is returned.
RS_SET_TRIBES_RELATION = 0x03000002
#: `RS_AddTime` (0x06000003, handler 0x14040F34): its gate pushes ZERO, while the
#: packaged calls pass two numeric arguments, so the gate always fails and the
#: handler returns the constant at 0x14091448 = 0.0. A zero-argument call would
#: take the unmodelled success path and is refused.
RS_ADD_TIME = 0x06000003
RS_PERSON_TRANSFER_ITEM = 0x05000001
RS_PERSON_TRANSFER_ALL_ITEMS = 0x05000003
RS_PERSON_REMOVE_ITEM = 0x05000005
#: The four item moves `RS_GetItemCountI`/`RS_TestPersonHasItem` can observe. A
#: non-hero owner's count is the number of moves THIS run has applied for that
#: (owner, item) pair, so the packaged execution order decides it and nothing is
#: invented; the package census only says whether such a move exists at all.
ITEM_MOVE_COMMANDS = (RS_PERSON_TRANSFER_ITEM, RS_PERSON_TRANSFER_ALL_ITEMS,
                      RS_PERSON_ADD_ITEM, RS_PERSON_REMOVE_ITEM)
RS_STORYLINE_ENABLE = 0x07000004
RS_STAGE_ENABLE = 0x07000001
RS_QUEST_ENABLE = 0x07000002
# `RS_StageComplete` (0x07000003, handler 0x140404B4): two string arguments.
# The handler returns the constant at 0x140913D0 = 0.0 either way; on gate
# success it resolves both ids through [0x14088E04] vtable +0x2C and, only when
# both resolve, writes a 0x58-byte completion record into a bit-indexed list.
# This port records the authored request and does not claim installed
# completion state or resolution of the referenced ids.
RS_STAGE_COMPLETE = 0x07000003
RS_SET_LOCATION_ACCESS = 0x07000008
# `RS_EnableTrigger` (0x07000009, handler 0x140416E8): two arguments
# (trigger-name string, numeric flag: 1.0 enables, 0.0 disables).
# Packaged: L21_1_T0_into_cave+1 (open) and L21_1_T4_FILLING+0
# (close) at the Marvia gate. The port defers the request.
RS_ENABLE_TRIGGER = 0x07000009
# `RS_SetSpecialPerk` (0x0700000C, name 0x14091960, handler 0x14041264):
# one NUMERIC argument (packaged: 1024.0/2048.0 perk bitflags, 27 sites).
# Both handler paths return the double at 0x14091488 = 0.0; the port defers
# the authored perk request like AddExp.
RS_SET_SPECIAL_PERK = 0x0700000C
# `RS_SetWeather` (0x0700000B, name 0x14091950, handler 0x14041204): one
# NUMERIC argument (10 sites, all (24,)). All paths return 0.0; recorded.
RS_SET_WEATHER = 0x0700000B
# `RS_SetInjured` (0x07000013, name 0x14091A68, handler 0x14041C34): person
# + numeric flag (8 sites, all (22,24); packaged: Hero+0). All paths 0.0.
RS_SET_INJURED = 0x07000013
# `RS_SetUndeadState` (0x0700000F, name 0x140919F4, handler 0x140415E0):
# person + numeric flag (7 sites, all (22,24)). All paths 0.0; recorded.
RS_SET_UNDEAD_STATE = 0x0700000F
# `RS_ClearEvent` (0x07000007, name 0x140918F8, handler 0x14040F04): one
# OPERAND (1 site: variable KrezDeath); the handler clears the event id in
# [0x14089740] via 0x1405B6C4. Returns 0.0; the port defers the request.
RS_CLEAR_EVENT = 0x07000007
# `LE_CastMagic` (0x02000002, name 0x140916B4, handler 0x1403FEB8): spell +
# x + y (7 sites, all (22,24,24); packaged: vis_light+342+1152). All 0.0.
LE_CAST_MAGIC = 0x02000002
# `WD_SetVisible` (0x03000005, name 0x14091BBC, handler 0x140423E8): object
# + numeric flag (16 sites, all (22,24)). All paths 0.0; recorded.
WD_SET_VISIBLE = 0x03000005
# The two party commands of the D143 graph. The native Server.dll registry
# function 0x14042464 registers 0x04000007 with the name pointer 0x14091AC4
# ('RS_AddToHeroPartyName', handler 0x14041D28) and 0x04000008 with the name
# pointer 0x14091ADC ('RS_RemoveFromHeroPartyName', handler 0x14041E24).
RS_ADD_TO_HERO_PARTY_NAME = 0x04000007
RS_REMOVE_FROM_HERO_PARTY_NAME = 0x04000008
# The ally-policy command: 0x0400000A is registered with the name pointer
# 0x14091BB0 ('RS_AllyCmd', handler 0x14042308). It takes TWO string
# arguments - the person name and the policy name.
RS_ALLY_CMD = 0x0400000A
# `RS_DelPerson` (0x04000006, handler 0x14041CF8): one string
# argument (person reference). Packaged: the rouge pickpocket
# despawns itself after the theft (L2_1.P50_Burtun). The port
# records the despawn request as a policy effect.
RS_DEL_PERSON = 0x04000006
# `RS_AddPerson_1` (0x04000002, name 0x14091A34, handler 0x14041814): five
# arguments (mode string, target string, three numerics; 15 sites, all
# (22,22,24,24,24)). Packaged: STAY/'',0,0,20000 (apparitions) and
# RANDOM/'',6-or-15,0,10000-or-12000 (ambush spawns). All handler paths
# return 0.0; the port records the spawn request as a policy effect.
RS_ADD_PERSON_1 = 0x04000002
# `RS_AddPerson_2` (0x04000003, name 0x14091A44, handler 0x14041900): eight
# arguments (person ref, x, y, direction, CP1251 display title, party/group,
# dialogue script, inventory; 15 sites, all (22,24,24,22,22,22,22,22)).
# Handler returns 0.0 on every constant path plus one RNG-draw path; every
# packaged call assigns scratch 'result', so the port records the
# placed-spawn request as a policy effect (void).
RS_ADD_PERSON_2 = 0x04000003
# `WD_LoadArea` (0x03000000, name 0x140916C4, handler 0x1403FF1C): two
# string arguments (area, entry; 30 sites, all (22,22)). Packaged entries:
# 'GM' (global-map travel), local 'a'/'l'/'hok', explicit 'L.._e_..'
# portals. All handler paths return 0.0; the port records the transition
# request as a policy effect.
WD_LOAD_AREA = 0x03000000
# `RS_GetPersonParameterI` (0x0400000C is GetPersonSkillI). Registered with
# the name pointer 0x140917A8 and handler 0x140404F0; the handler compares
# its second argument against EXPERIENCE, REPUTATION, INTELLIGENCE, WISDOM,
# STRENGTH, CONSTITUTION, DEXTERITY, LUCK, PERCEPTION, MAXIMUM LIFE, LIFE and
# ENERGY. REPUTATION reads the person's reputation field (+0x6C) through
# 0x1400CC0C, EXPERIENCE its experience field (+0x70) through 0x1400CC84.
RS_GET_PERSON_PARAMETER_I = 0x04000000
# `RS_TestPersonHasItem` (0x05000000, handler 0x14040144) and `RS_GetItemCountI`
# (0x05000002, handler 0x14040D40) are ONE chain: resolve the person (0x1402914C),
# get its inventory (0x1404BF8C with [0x14088DF8] and person+0x10), count the item
# (0x1404C574). The first returns 1.0 when the count is positive and 0.0 otherwise;
# the second returns the count.
RS_TEST_PERSON_HAS_ITEM = 0x05000000
RS_GET_ITEM_COUNT_I = 0x05000002
# `RS_IsPersonExistsI` (0x04000004, handler 0x14041CB4) calls 0x14036B58 with
# the person name and returns its world index as a double: the value is a
# property of the loaded world, so the caller supplies the set of persons the
# level places.
RS_IS_PERSON_EXISTS_I = 0x04000004
# `RS_AddExp` (0x04000005, handler 0x14040D04): one NUMERIC argument
# (packaged calls pass the XP amount, e.g. 40.0 after a weapon grant).
# The effect applies to the hero; the port defers it like quest effects.
RS_ADD_EXP = 0x04000005
# `RS_GetDialogEnabled` (0x0700000E, handler 0x140410B4): the argument is a
# NUMERIC dialog id, and every packaged call passes 2. The handler looks the id up
# in the table at [ecx+0x1CF8], reads property type 0x15 of the object at
# [0x14088E00] through 0x1400CB64, scales by 0.01 and normalises through the band
# function 0x14006288 (thresholds 0.0 / 1.0), yielding 1.0 or 0.0.
RS_GET_DIALOG_ENABLED = 0x0700000E
# `RS_GetDaysFromBeginningI` (0x06000002, handler 0x14040DE8): takes no
# arguments; the handler reads the game clock object [0x14088E14] through its
# vtable +0x18 and calls 0x1405B140, returning the day count as a double. The
# value is clock/session state (the save carries the stored timestamp variable,
# not this counter), so the caller supplies it. `RS_GetDayOrNight`
# (0x06000000, 0x14040D98) and `RS_GetCurrentTimeOfDayI` (0x06000001, 0x14040DB8)
# are the sibling clock reads and stay out of this arm.
RS_GET_DAYS_FROM_BEGINNING_I = 0x06000002
# `RS_GetDayOrNight` (0x06000000, handler 0x14040D98): the no-argument gate
# (`push -1` at 0x14040D98) passes for the packaged zero-argument calls, and the
# success path at 0x14040DAB reads the clock object [0x14088E14] and calls its
# vtable slot +0xC, the same session clock `RS_GetDaysFromBeginningI` reads at
# +0x18. Its value is session state, so the caller supplies it and a missing
# value fails closed instead of guessing day or night.
RS_GET_DAY_OR_NIGHT = 0x06000000
# `RS_TestHeroHasPartyName` (0x04000009, handler 0x14041F20) requires THREE
# arguments (the gate at 0x14041F31 pushes 3) and returns the double at
# 0x14091560 = 0.0 when the count does not match. Every packaged call passes ONE
# argument, so the native answer is that gate failure value.
RS_TEST_HERO_PARTY_NAME = 0x04000009
# `RS_GetRandMinMaxI` (0x0700000A, handler 0x14041BF8): two NUMERIC arguments.
# The handler calls the running MSVC LCG (0x1406C09F: state = state*0x343FD +
# 0x269EC3; return (state>>16) & 0x7FFF) and computes
#   low + trunc((rand15 / 32768.0) * ((high - low) + 0.99999))
# in double precision, so the result is inclusive over [low, high]; when
# high <= low the handler returns low unchanged. The caller supplies the LCG
# seed, because the native stream state is session state and is not in the save.
RS_GET_RAND_MINMAX_I = 0x0700000A

#: The commands the generic tag-50 arm models. Anything else is refused by name
#: rather than by an argument-count accident.
HANDLED_COMMANDS = frozenset((
    D_SAY, D_ANSWER, D_PLAY_SOUND, D_QUEST_COMPLETE, D_CLOSE_DIALOG,
    RS_ALLY_CMD, RS_ADD_TO_HERO_PARTY_NAME, RS_REMOVE_FROM_HERO_PARTY_NAME,
    RS_PERSON_ADD_ITEM, RS_STORYLINE_ENABLE, RS_STAGE_ENABLE, RS_QUEST_ENABLE,
    RS_SET_LOCATION_ACCESS, RS_PASS_TO_TRADE_PANEL,
    RS_SET_PERSON_PARAMETER_I, RS_SET_TRIBES_RELATION, RS_ADD_TIME,
    RS_ADD_EXP, RS_PERSON_REMOVE_ITEM, RS_ENABLE_TRIGGER,
    RS_DEL_PERSON, RS_ADD_PERSON_1, RS_SET_SPECIAL_PERK, WD_LOAD_AREA,
    RS_ADD_PERSON_2, RS_SET_WEATHER, RS_SET_INJURED, RS_SET_UNDEAD_STATE,
    RS_CLEAR_EVENT, LE_CAST_MAGIC, WD_SET_VISIBLE,
))
HANDLED_COMMANDS = HANDLED_COMMANDS | frozenset((RS_STAGE_COMPLETE,))

#: The native 15-bit generator used by `RS_GetRandMinMaxI`.
RAND_LCG_MULTIPLIER = 0x343FD
RAND_LCG_INCREMENT = 0x269EC3
RAND_LCG_SCALE = 2.0 ** -15
RAND_LCG_BIAS = 0.99999
#: The parameter names the handler accepts, in its comparison order.
PERSON_PARAMETERS = ('EXPERIENCE', 'REPUTATION', 'INTELLIGENCE', 'WISDOM',
                     'STRENGTH', 'CONSTITUTION', 'DEXTERITY', 'LUCK',
                     'PERCEPTION', 'MAXIMUM LIFE', 'LIFE', 'ENERGY')
#: The person the getter can resolve in this port: only the hero's sheet
#: parameters are packaged.
PERSON_PARAMETER_OWNER = 'HERO'
#: Primary stats the native setter routes to the calculator clones
#: (FUN_1400b824/b5e8/b3ac/aabc/b170/acf8/af34, mode=1). The clones'
#: contained semantics live in replay/stat_training.py.
PERSON_STAT_PARAMETERS = frozenset((
    'INTELLIGENCE', 'WISDOM', 'STRENGTH', 'CONSTITUTION', 'DEXTERITY',
    'LUCK', 'PERCEPTION'))
#: Cap standing for ``*(DAT_1407fb64 + 0x8c)`` — the ``ch_max_primary_value``
#: settings entry (default 30; evidence/training-cap-setting-20261214.json).
#: The native clones refuse any target outside [1, cap] before writing.
PERSON_STAT_CAP = 30
#: REPUTATION is the calculator percent channel (slice+0x6c): FUN_140409d4
#: routes its write to FUN_1400aa18 and its read to FUN_1400cc0c. The base
#: ctor FUN_1400d7e4 bounds the channel [-50, 50] under the default
#: ``gv_addon`` setting (0; [-100, 100] otherwise, registry default 0 in
#: runs/gvaddon-20261214; decompile-verified 20261215:
#: evidence/reputation-addon-branch-20261215.json). The addon branch
#: (wider bounds, positive-delta halving under flag +0xf8&0x400000) is
#: modelled behind explicit inputs, defaulting to the shipped branch.
REPUTATION_BOUND = 50
REPUTATION_BOUND_ADDON = 100
#: ``ch_max_skill_value`` default (settings registry, FUN_14003884) capping
#: the FUN_1400cb64 slot reads the REPUTATION delta scaling consults.
REPUTATION_SKILL_CAP = 15
#: Names the native setter's comparison chain never matches (getter-only):
#: EXPERIENCE and MAXIMUM LIFE fall through with no write.
PERSON_PARAMETER_GETTER_ONLY = frozenset(('EXPERIENCE', 'MAXIMUM LIFE'))


def _reputation_skill_doubles(skills, slot):
    """One FUN_1400cb64 slot read for the REPUTATION delta scaling.

    Native FUN_1400aa18 doubles a positive delta when slot 2 exceeds 4 and
    a negative delta when slot 3 exceeds 4. The port reads the saved Hero
    skill slots with zero bonus arrays (the hero_slice_inputs stance):
    value clamped to [0, REPUTATION_SKILL_CAP], ``< 1`` reads as 0. A
    missing or malformed slot source never doubles.
    """
    if not isinstance(skills, (list, tuple)) or slot >= len(skills):
        return False
    value = skills[slot]
    if isinstance(value, bool) or not isinstance(value, (int, float)) \
            or not math.isfinite(value):
        return False
    value = int(value)
    if value < 1:
        value = 0
    elif value > REPUTATION_SKILL_CAP:
        value = REPUTATION_SKILL_CAP
    return value > 4


def _write_person_parameter(person_parameters, parameter, value, *,
                            addon=False, person_flags=0):
    """Apply one hero write with the native dispatcher FUN_140409d4 semantics.

    ENERGY writes the pool field directly. REPUTATION goes through
    FUN_1400aa18 (percent channel slice+0x6c, bounds [-50, 50] under the
    default gv_addon=0): the getter FUN_1400cc0c first clamps the stored
    field (writing the clamp back), the target clamps to the same bounds,
    the delta doubles when FUN_1400cb64 slot 2 (positive) or slot 3
    (negative) exceeds 4, and the scaled delta is added to the stored
    field unclamped (the next getter read clamps again). Skill slots ride
    the optional ``REPUTATION_SKILLS`` entry of the same dict (saved Hero
    BT_HERO core slots, zero bonus arrays); without it no scaling fires.
    The gv_addon branch is modelled behind the addon/person_flags inputs
    ([-100, 100] bounds; positive-delta halving after skill doubling when
    person flag +0xf8&0x400000 is set; default shipped addon=0).
    Remaining divergence: the getter's modifier 0x1c (identity on
    current modifier tables). See
    evidence/reputation-delta-modeled-20261214.json. LIFE goes
    through set_life FUN_14019674 (unconditional when the actor lock flag
    +0xf58 is 0, raise-only when set); the port models the default unlocked
    branch, the script-toggled lock being unmodelled. The seven primary
    stats call the calculator clones in mode=1 (delta=0 folding of the
    staged slots model in replay/stat_training.py): a refused cap writes
    nothing, STRENGTH assigns, and every other stat's difference spills
    into the STRENGTH delta slot +0x16c — the stat's own effective value
    is unchanged. No packaged script writes the seven stats, ENERGY or
    MAXIMUM LIFE (census 2026-12-14: 236 calls are REPUTATION x227, LIFE
    x7, EXPERIENCE x2); an unseeded stat folds nothing rather than
    inventing a base the sheet never supplied.
    """
    if parameter in PERSON_PARAMETER_GETTER_ONLY:
        return
    if parameter in PERSON_STAT_PARAMETERS:
        target = int(value)
        if target < 1 or target > PERSON_STAT_CAP:
            return
        if parameter == 'STRENGTH':
            person_parameters['STRENGTH'] = float(target)
        elif (parameter in person_parameters
                and 'STRENGTH' in person_parameters):
            person_parameters['STRENGTH'] = (
                float(person_parameters['STRENGTH'])
                + (target - int(float(person_parameters[parameter]))))
        return
    if parameter == 'REPUTATION':
        stored = person_parameters.get('REPUTATION')
        if isinstance(stored, (int, float)) \
                and not isinstance(stored, bool) and math.isfinite(stored):
            current = int(stored)
        else:
            current = 0
        bound = REPUTATION_BOUND_ADDON if addon else REPUTATION_BOUND
        current = max(-bound, min(bound, current))
        target = max(-bound, min(bound, int(value)))
        delta = target - current
        skills = person_parameters.get('REPUTATION_SKILLS')
        if delta > 0:
            if _reputation_skill_doubles(skills, 2):
                delta *= 2
            if addon and (person_flags & 0x400000):
                delta >>= 1
        elif delta < 0 and _reputation_skill_doubles(skills, 3):
            delta *= 2
        person_parameters['REPUTATION'] = float(current + delta)
        return
    person_parameters[parameter] = float(value)
#: Names the evaluator may WRITE even when the caller's state does not carry them.
#: A write is allowed when the name is in this set OR already present in the
#: state, which is the native script variable table (BT_VARS) plus the seeded
#: session values: the native writer (manager at [0x1407F9A0], vtable +0x1C) is
#: name-agnostic, so a carried variable is writable by construction. An unknown
#: name still fails closed, which keeps a typo or an unsupported path visible.
WRITABLE_STATE = frozenset(('Kotar_povtor', 'L1_Svetlograd_s1_MainQuest',
                             'L23_zevfira_povtor', 'HeroHasParty'))


class UnsupportedDialogueScript(ValueError):
    """The parsed CScript path exceeds the recovered execution subset."""


class NoDialoguePage(UnsupportedDialogueScript):
    """The walk finished correctly and selected no page.

    This is the graph's own answer for the state it was given — a value-driven
    chain where no branch speaks — not a recovered-subset limit. It derives from
    UnsupportedDialogueScript so existing callers keep failing closed, and a
    consumer that wants to say "этот NPC сейчас ничего не говорит" can tell the
    two apart.
    """


def _link(nodes, node, offset):
    value = node.dword.get(offset)
    if value is None or value == 0:
        return None
    if not (isinstance(value, tuple) and len(value) == 2 and value[0] == 'node'):
        raise UnsupportedDialogueScript('unresolved node link at +0x%X' % offset)
    index = value[1]
    if not isinstance(index, int) or not 0 <= index < len(nodes):
        raise UnsupportedDialogueScript('node link outside parsed graph: %r' % (index,))
    return index


def _number(node, label):
    try:
        value = float(node.f64)
    except (TypeError, ValueError, OverflowError):
        raise UnsupportedDialogueScript('%s is not numeric' % label)
    if not math.isfinite(value) or not value.is_integer():
        raise UnsupportedDialogueScript('%s is not a finite integer' % label)
    return int(value)


def _name(node):
    if not isinstance(node.s, bytes):
        raise UnsupportedDialogueScript('state name is not a byte string')
    try:
        return node.s.decode('ascii')
    except UnicodeDecodeError as exc:
        raise UnsupportedDialogueScript('state name is not ASCII') from exc


def _arguments(nodes, call, count):
    arguments = []
    for index in range(count):
        offset = 0x18 + index * 4
        arg_index = _link(nodes, call, offset)
        if arg_index is None:
            raise UnsupportedDialogueScript('command has no supported argument')
        arguments.append(nodes[arg_index])
    if call.dword.get(0x18 + count * 4) not in (None, 0):
        raise UnsupportedDialogueScript('command has too many arguments')
    return arguments


def _string(node, label):
    if node.tag != 22 or not isinstance(node.s, bytes):
        raise UnsupportedDialogueScript('%s argument is not a byte string' % label)
    try:
        value = node.s.decode('ascii')
    except UnicodeDecodeError as exc:
        raise UnsupportedDialogueScript('%s reference is not ASCII' % label) from exc
    if not value:
        raise UnsupportedDialogueScript('%s reference is empty' % label)
    return value


def _person_parameter_value(parameter, person_parameters):
    """One `RS_GetPersonParameterI` value with the native unknown-name rule.

    Native handler 0x140404F0 initialises its result to 0.0 and lets an
    unrecognised name fall through to the epilogue, so a name outside
    PERSON_PARAMETERS is 0.0 without looking at the person; a known name still
    needs a supplied finite source.
    """
    if parameter not in PERSON_PARAMETERS:
        return 0.0
    if not isinstance(person_parameters, dict):
        raise UnsupportedDialogueScript(
            'no person parameter source for %r' % parameter)
    value = person_parameters.get(parameter)
    if value is None or not isinstance(value, (int, float)) \
            or isinstance(value, bool) or not math.isfinite(value):
        raise UnsupportedDialogueScript(
            'person parameter %r is not a finite number' % parameter)
    if parameter == 'REPUTATION':
        # FUN_1400cc0c stores the clamped field back on every read, so
        # the port does the same; modifier 0x1c is identity here.
        clamped = max(-REPUTATION_BOUND,
                      min(REPUTATION_BOUND, int(float(value))))
        person_parameters[parameter] = float(clamped)
        return float(clamped)
    return float(value)


WRITE_NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]*\Z')


def script_assigns_state(nodes, name):
    """Whether this graph names a variable as an assignment target."""
    if not isinstance(name, str) or not WRITE_NAME.fullmatch(name):
        return False
    encoded = name.encode('ascii')
    targets = {('node', index) for index, node in enumerate(nodes)
               if node.tag == 23 and node.s == encoded}
    return bool(targets) and any(
        node.tag == 50 and node.dword.get(0x10) in targets for node in nodes)


def _check_write_name(name, state):
    """A script write may create a variable, as the native manager does.

    The packaged graphs write-and-read their own repeat flags
    (`L10_ruler_povtor` twice each in `l10_ruler`, `L10_smith_povtor` in
    `l10_1_smith`, `uznik1` four times in `uznik`), and none of those names is in
    the save: the first visit writes the flag and the second visit reads it, which
    only works if the write creates the value. So a syntactically plausible
    variable name is accepted whether or not the save carries it, and the write is
    recorded in `state` exactly like a saved variable. A name that is not an
    identifier is still refused.
    """
    if name in state or name in WRITABLE_STATE:
        return
    if not WRITE_NAME.match(name or ''):
        raise UnsupportedDialogueScript('unsupported state write %r' % name)


ARITHMETIC_TAGS = (14, 15, 16, 17)
DIVISION_BY_ZERO = 10000000000.0


def _arithmetic_value(nodes, node, state=None, person_parameters=None):
    """The value of a native arithmetic operator node (tags 0x0E..0x11).

    `FUN_1403A010` switches on `node+0x3C` through the table at 0x14090580
    (bounds `cmp eax, 0x32`), so each case below is the operator itself:
      0x0E 0x1403A33E  evaluates both children, `faddp`        -> left + right
      0x0F 0x1403A314  evaluates both children, `fsubrp st(1)` -> left - right
      0x10 0x1403A2EA  evaluates both children, `fmulp`        -> left * right
      0x11 0x1403A2A1  evaluates the RIGHT child first, compares it to the
           constant at 0x14090560 (0.0) and returns the constant at 0x14090550
           (1e10) on a zero divisor; otherwise evaluates the left child and
           `fdiv` -> left / right
    The comparison tags 6 and 8 use `fcompp` instead, so 0x0F is arithmetic and
    the earlier note that it returned its second child is withdrawn.
    """
    if node.tag in (21, 24):
        return node.f64
    if node.tag not in ARITHMETIC_TAGS:
        return None
    first_index, second_index = _link(nodes, node, 0x10), _link(nodes, node, 0x14)
    if first_index is None or second_index is None:
        return None
    state = state or {}
    if node.tag == 17:
        divisor = _operand_value(nodes, nodes[second_index], state,
                                 person_parameters)
        if divisor is None or not math.isfinite(divisor):
            return None
        if divisor == 0:
            return DIVISION_BY_ZERO
        dividend = _operand_value(nodes, nodes[first_index], state,
                                  person_parameters)
        if dividend is None or not math.isfinite(dividend):
            return None
        return dividend / divisor
    first = _operand_value(nodes, nodes[first_index], state, person_parameters)
    second = _operand_value(nodes, nodes[second_index], state, person_parameters)
    if first is None or second is None:
        return None
    if not (math.isfinite(first) and math.isfinite(second)):
        raise UnsupportedDialogueScript('non-finite arithmetic operand')
    if node.tag == 14:
        return first + second
    if node.tag == 15:
        return first - second
    return first * second


def _operand_value(nodes, node, state, person_parameters):
    """A comparison operand: state name, number, tag-15 second child, or call.

    Only `RS_GetPersonParameterI` may appear as an inline call operand in the
    packaged graphs (six rows in l11.p522_desperados); any other command stays
    refused instead of being guessed.
    """
    if node.tag == 23:
        name = _name(node)
        if name not in state:
            raise UnsupportedDialogueScript('absent state variable %r' % name)
        return state[name]
    # Tag 21 shares the tag-24 payload shape (an 8-byte numeric literal); the
    # packaged set is 37 nodes and every value is 0.0 or 1.0, so it reads as a
    # number and not as a separate operand kind.
    if node.tag in (21, 24):
        return node.f64
    if node.tag in (6, 8):
        # Native FUN_1403A010 cases 0x6 and 0x8 evaluate the two children and
        # return the FPU flag word of `first < second` (below bit 8, unordered
        # bit 10, equal bit 14) — captured in
        # runs/iteration1144-c045-node-exec/query-console.log. A consumer that
        # uses the node as a boolean reads that word as nonzero, so the port
        # yields 1.0 / 0.0 and treats an unordered comparison as a refusal.
        first_index, second_index = _link(nodes, node, 0x10), _link(nodes, node, 0x14)
        if first_index is None or second_index is None:
            return None
        first = _operand_value(nodes, nodes[first_index], state, person_parameters)
        second = _operand_value(nodes, nodes[second_index], state, person_parameters)
        if first is None or second is None:
            return None
        if not (math.isfinite(first) and math.isfinite(second)):
            raise UnsupportedDialogueScript('unordered comparison operand')
        return 1.0 if first < second else 0.0
    if node.tag in ARITHMETIC_TAGS:
        return _arithmetic_value(nodes, node, state, person_parameters)
    if node.tag == 48:
        command = _number(node, 'command ID')
        if command == 0:
            # Not a registry id: native executor FUN_14039888 looks the id up in
            # [0x14088DDC] via 0x14004F14 and, on a miss, returns the double at
            # 0x14090530 = 0.0 without running a handler. 51 packaged nodes carry
            # id 0 (7 members), so the miss value is the measured answer.
            return 0.0
        if command != RS_GET_PERSON_PARAMETER_I:
            raise UnsupportedDialogueScript(
                'unsupported predicate call %d' % command)
        arguments = _arguments(nodes, node, 2)
        owner = _string(arguments[0], 'parameter owner')
        parameter = _string(arguments[1], 'parameter name')
        if owner.upper() != PERSON_PARAMETER_OWNER:
            raise UnsupportedDialogueScript(
                'person parameter owner %r is not the hero' % owner)
        return _person_parameter_value(parameter, person_parameters)
    return None


def _predicate(nodes, index, state, person_parameters=None, active=None):
    """Finite numeric comparisons and the native short-circuit AND/OR arms.

    Native Server.dll FUN_1403A010 dispatches on node+0x3C. Its case 2 arm
    evaluates the +0x10 child and returns 0 when it is zero, otherwise
    evaluates the +0x14 child and returns 1 only when both are nonzero
    (boolean AND, short-circuit on a zero left operand). Its case 0 arm
    returns 1 when the +0x10 child is nonzero without evaluating the +0x14
    child, otherwise it evaluates the +0x14 child (boolean OR, short-circuit
    on a nonzero left operand). Captured decompilation:
    runs/iteration903-tag2-consumer/query-console.log.
    """
    if active is None:
        active = set()
    if index in active:
        raise UnsupportedDialogueScript('cycle in dialogue predicate')
    active.add(index)
    try:
        node = nodes[index]
        if node.tag == 48:
            # A command call used directly as an AND/OR child has no 0x10/0x14
            # links: native case 0x30 returns the handler's double and the
            # boolean consumer reads it as nonzero.
            value = _operand_value(nodes, node, state, person_parameters)
            if value is None or not math.isfinite(value):
                raise UnsupportedDialogueScript('unsupported predicate operands')
            return value != 0
        left_index, right_index = _link(nodes, node, 0x10), _link(nodes, node, 0x14)
        if left_index is None or right_index is None:
            raise UnsupportedDialogueScript('incomplete dialogue predicate')
        if node.tag == 2:
            return (_predicate(nodes, left_index, state, person_parameters, active)
                    and _predicate(nodes, right_index, state, person_parameters, active))
        if node.tag == 0:
            return (_predicate(nodes, left_index, state, person_parameters, active)
                    or _predicate(nodes, right_index, state, person_parameters, active))
        if node.tag in (6, 8):
            # Cases 0x6/0x8 of FUN_1403A010 compare the two children and return
            # an FPU flag word; a boolean consumer reads it as `first < second`.
            first = _operand_value(nodes, nodes[left_index], state,
                                   person_parameters)
            second = _operand_value(nodes, nodes[right_index], state,
                                    person_parameters)
            if first is None or second is None:
                raise UnsupportedDialogueScript('unsupported predicate operands')
            if not (math.isfinite(first) and math.isfinite(second)):
                raise UnsupportedDialogueScript('unordered comparison operand')
            return first < second
        if node.tag not in (7, 10, 11):
            raise UnsupportedDialogueScript('unsupported predicate tag %d' % node.tag)
        left, right = nodes[left_index], nodes[right_index]
        actual = _operand_value(nodes, left, state, person_parameters)
        expected = _operand_value(nodes, right, state, person_parameters)
        if actual is None or expected is None:
            raise UnsupportedDialogueScript('unsupported predicate operands')
        if any(not isinstance(value, (int, float)) or not math.isfinite(value)
               for value in (actual, expected)):
            raise UnsupportedDialogueScript('predicate operand is not finite numeric state')
        if node.tag == 7:
            return actual == expected
        return actual < expected if node.tag == 11 else actual > expected
    finally:
        active.remove(index)


def evaluate_supported_dialogue(nodes, initial_state, party_members=(),
                                person_parameters=None, item_counts=None,
                                level_persons=None, dialog_enabled=None,
                                random_seed=None, days_from_beginning=None,
                                day_night=None, item_grants=None):
    """Calculate the supported Kotar graph, including its farewell requests.

    State writes and selected person/item arguments are calculated. The caller
    applies supported current-owner and quest effects. Quest requests remain
    ordered and deferred until the separate registration/diary consumer.
    D_CloseDialog produces a calculated request; the admitted delivery context
    owns generation. Full wire/timing remain open; audio is PORT_ONLY.

    Control flow is limited to tag49 continuations, finite tag7 equality,
    tag10 strict-greater/tag11 strict-less and the short-circuit tag2 AND /
    tag0 OR arms, plus convergent tag50 wrappers.
    Native binary loading binds the first allocated graph node as the entry.
    """
    if not nodes or not isinstance(initial_state, dict):
        raise UnsupportedDialogueScript('missing graph or dialogue state')
    state = dict(initial_state)
    for key in ('LastPhrase', 'LastAnswer'):
        if key not in state or not isinstance(state[key], (int, float)) or not math.isfinite(state[key]):
            raise UnsupportedDialogueScript('missing finite %s state' % key)
    pc = 0
    visited = set()
    phrase_key = None
    reply_keys = []
    audio_commands = []
    state_writes = []
    run_grants = {}
    ambiguous_owners = set()
    deferred_commands = []
    item_commands = []
    party_commands = []
    policy_commands = []
    # The party roster of the evaluation: the companions of the hero, which
    # the native party commands change. The result of a party command is
    # measured against the native party size, so the walk needs the roster.
    party = tuple(party_members)
    random_state = [int(random_seed) & 0xFFFFFFFF
                    if random_seed is not None else 0]
    close_requested = False

    while pc is not None:
        if pc in visited:
            raise UnsupportedDialogueScript('cycle before dialogue record end')
        visited.add(pc)
        if len(visited) > len(nodes):
            raise UnsupportedDialogueScript('step limit exceeded')
        node = nodes[pc]

        if node.tag == 49:
            pc = _link(nodes, node, 0x0C)
            continue

        if node.tag in (0, 2, 6, 7, 8, 10, 11):
            pc = _link(nodes, node,
                       0x0C if _predicate(nodes, pc, state, person_parameters)
                       else 0x08)
            continue

        if node.tag == 50:
            left_index = _link(nodes, node, 0x10)
            right_index = _link(nodes, node, 0x14)
            true_next = _link(nodes, node, 0x0C)
            false_next = _link(nodes, node, 0x08)
            if true_next != false_next:
                raise UnsupportedDialogueScript('non-convergent tag-50 continuation')
            if left_index is None or right_index is None:
                raise UnsupportedDialogueScript('incomplete tag-50 operation')
            left, right = nodes[left_index], nodes[right_index]
            if item_grants is not None and right.tag == 48 \
                    and isinstance(right.f64, (int, float)) \
                    and not isinstance(right.f64, bool) \
                    and _number(right, 'command ID') in ITEM_MOVE_COMMANDS:
                # The packaged shapes are fixed: `RS_PersonTransferItemI` takes
                # (from, to, item, count), `RS_PersonAddItem` and
                # `RS_PersonRemoveItem` take (owner, item, count). No packaged
                # call uses the all-items command, so encountering it refuses
                # instead of guessing what "all" means for an owner.
                move = _number(right, 'command ID')
                if move == RS_PERSON_TRANSFER_ALL_ITEMS:
                    raise UnsupportedDialogueScript(
                        'all-items transfer is not enumerable')
                # The amount is an operand: packaged calls pass a literal in most
                # places but a variable in five (`mon_1` and friends), and the
                # native handler reads the script value in either case.
                try:
                    if move == RS_PERSON_TRANSFER_ITEM:
                        arguments = _arguments(nodes, right, 4)
                        destination = _string(arguments[1], 'item destination')
                        item = _string(arguments[2], 'item name')
                        amount = _operand_value(nodes, arguments[3], state,
                                                person_parameters)
                        sign = 1
                    else:
                        arguments = _arguments(nodes, right, 3)
                        destination = _string(arguments[0], 'item owner')
                        item = _string(arguments[1], 'item name')
                        amount = _operand_value(nodes, arguments[2], state,
                                                person_parameters)
                        sign = 1 if move == RS_PERSON_ADD_ITEM else -1
                except UnsupportedDialogueScript as ex:
                    msg = str(ex)
                    if 'argument' not in msg and 'reference is empty' not in msg \
                            and 'not ASCII' not in msg:
                        raise
                    # Arity/type gate failure (packaged: d313 4-arg AddItem
                    # vs the 3-arg spec; d311 tag-21 0.0 owner vs the string
                    # spec): the validator returns 0, no grant happens, the
                    # 0.0 result is scratch. Skip ledger and record. Absent
                    # variables and bad amounts still raise (callers retry
                    # the former; the latter is never valid).
                    pc = true_next
                    continue
                if amount is None or not math.isfinite(amount):
                    raise UnsupportedDialogueScript('item count is not numeric')
                if amount < 0:
                    raise UnsupportedDialogueScript('negative item count')
                key = (destination.upper(), item.upper())
                moved = run_grants.get(key, 0) + sign * amount
                run_grants[key] = max(0, moved)
                # The ledger exists so a later count query sees the move; the
                # move itself is also an authored effect, so it is published to
                # the same `item_commands` list the item arm fills. Without this
                # the ledger swallowed every packaged move and the viewer had no
                # item effect to show.
                item_commands.append({
                    'command_id': move,
                    'person': destination,
                    'reference': item,
                    'amount': amount,
                    'direction': 'in' if sign > 0 else 'out',
                })
                pc = true_next
                continue
            if left.tag == 23 and right.tag == 24:
                name = _name(left)
                _check_write_name(name, state)
                value = right.f64
                if not isinstance(value, (int, float)) or not math.isfinite(value):
                    raise UnsupportedDialogueScript('state-write value is not finite')
                state[name] = value
                state_writes.append((name, value))
            elif left.tag == 23 and right.tag in ARITHMETIC_TAGS:
                # `item = <arithmetic>`: the operator case evaluates its
                # children and the store writes the result.
                name = _name(left)
                _check_write_name(name, state)
                value = _arithmetic_value(nodes, right, state, person_parameters)
                if value is None:
                    raise UnsupportedDialogueScript(
                        'arithmetic operand has no supported value')
                state[name] = value
                state_writes.append((name, value))
            elif left.tag == 23 and right.tag in (21, 23):
                # `var = <literal-or-var>`: tag 21 shares the tag-24 payload
                # shape (packaged: 0.0/1.0); tag 23 reads the state variable.
                name = _name(left)
                _check_write_name(name, state)
                value = _operand_value(nodes, right, state, person_parameters)
                if value is None or not math.isfinite(value):
                    raise UnsupportedDialogueScript('copy-write value is not finite')
                state[name] = value
                state_writes.append((name, value))
            elif left.tag == 23 and right.tag == 48:
                name = _name(left)
                command = _number(right, 'command ID')
                if command == 0:
                    # Registry miss: the native executor FUN_14039888 looks
                    # id 0 up in [0x14088DDC] via 0x14004F14 and, on a miss,
                    # returns 0.0 without running a handler (same rule as the
                    # predicate id-0 nodes). Packaged: 49 nodes (result x44,
                    # barter scratch price x2 / pric x3) — the 0.0 IS written.
                    _check_write_name(name, state)
                    state[name] = 0.0
                    state_writes.append((name, 0.0))
                    pc = true_next
                    continue
                if (name != 'result'
                        and command not in (RS_TEST_HERO_PARTY_NAME,
                                            RS_GET_DAY_OR_NIGHT,
                                            RS_GET_DAYS_FROM_BEGINNING_I,
                                            RS_GET_RAND_MINMAX_I,
                                            RS_GET_PERSON_PARAMETER_I,
                                            RS_TEST_PERSON_HAS_ITEM,
                                            RS_GET_ITEM_COUNT_I,
                                            RS_IS_PERSON_EXISTS_I,
                                            RS_GET_DIALOG_ENABLED)
                        and command not in (RS_ADD_TO_HERO_PARTY_NAME,
                                            RS_REMOVE_FROM_HERO_PARTY_NAME)):
                    raise UnsupportedDialogueScript('unsupported call result target %r' % name)
                if command == RS_GET_DIALOG_ENABLED:
                    arguments = _arguments(nodes, right, 1)
                    dialog = _number(arguments[0], 'dialog id')
                    if not isinstance(dialog_enabled, dict):
                        raise UnsupportedDialogueScript(
                            'no dialog enabled source for dialog %d' % dialog)
                    if dialog not in dialog_enabled:
                        raise UnsupportedDialogueScript(
                            'dialog %d has no enabled value' % dialog)
                    percent = dialog_enabled[dialog]
                    if not isinstance(percent, (int, float)) or isinstance(percent, bool):
                        raise UnsupportedDialogueScript(
                            'dialog %d enabled value is not a number' % dialog)
                    # Native: percentage x 0.01, then the band function returns
                    # 1 only above its 0.0/1.0 thresholds; the arm yields 1.0 or 0.0.
                    value = 1.0 if percent * 0.01 > 0.0 else 0.0
                    state[name] = value
                    state_writes.append((name, value))
                    pc = true_next
                    continue
                if command == RS_PERSON_TRANSFER_ITEM:
                    arguments = _arguments(nodes, right, 4)
                    destination = _string(arguments[0], 'transfer destination')
                    source = _string(arguments[1], 'transfer source')
                    reference = _string(arguments[2], 'transfer item')
                    amount = _number(arguments[3], 'transfer amount')
                    if (not math.isfinite(amount) or amount < 0
                            or int(amount) != amount):
                        raise UnsupportedDialogueScript(
                            'person transfer amount is unsupported')
                    # The authored call writes the recipient first; the later
                    # P618 item-count query reads Hero, so the second argument
                    # is the source of the conserved move.
                    item_commands.append({
                        'command_id': command,
                        'person': destination,
                        'source': source,
                        'reference': reference,
                        'amount': int(amount),
                        'direction': 'in',
                    })
                    state[name] = float(amount)
                    state_writes.append((name, float(amount)))
                    pc = true_next
                    continue
                if command == RS_IS_PERSON_EXISTS_I:
                    arguments = _arguments(nodes, right, 2)
                    level_name = _string(arguments[0], 'level name')
                    person = _string(arguments[1], 'person name')
                    if not isinstance(level_persons, dict):
                        raise UnsupportedDialogueScript(
                            'no level person source for %r' % level_name)
                    placed = level_persons.get(level_name.upper())
                    if placed is None:
                        raise UnsupportedDialogueScript(
                            'level %r is not packaged' % level_name)
                    value = 1.0 if person.upper() in placed else 0.0
                    state[name] = value
                    state_writes.append((name, value))
                    pc = true_next
                    continue
                if command in (RS_TEST_PERSON_HAS_ITEM, RS_GET_ITEM_COUNT_I):
                    try:
                        arguments = _arguments(nodes, right, 2)
                        owner = _string(arguments[0], 'item owner')
                        item = _string(arguments[1], 'item name')
                    except UnsupportedDialogueScript:
                        # Arity/type gate failure (packaged: d578 TestHasItem
                        # with 4 args vs the 2-string spec; d311 tag-21 0.0
                        # owner): the native validator returns 0 and the
                        # handler returns 0.0 with no read.
                        state[name] = 0.0
                        state_writes.append((name, 0.0))
                        pc = true_next
                        continue
                    if owner.upper() != PERSON_PARAMETER_OWNER:
                        # The save stores no record for a non-party actor (the
                        # BT_HERO chunk holds the Hero root record plus the party
                        # members: zemfira and ghost), so a non-hero owner's
                        # inventory is the packaged-transfer state. A packaged
                        # script that grants the item to that owner makes the
                        # answer order-dependent; with no grant the owner never
                        # receives the item and the count is natively 0.
                        key = (owner.upper(), item.upper())
                        if not isinstance(item_grants, (set, frozenset)):
                            raise UnsupportedDialogueScript(
                                'item owner %r is not the hero' % owner)
                        if (owner.upper(), '*') in item_grants \
                                or owner.upper() in ambiguous_owners:
                            raise UnsupportedDialogueScript(
                                'packaged scripts move all items to %r, so %r is '
                                'not enumerable' % (owner, item))
                        value = float(run_grants.get(key, 0))
                        if command == RS_TEST_PERSON_HAS_ITEM:
                            value = 1.0 if value > 0 else 0.0
                        state[name] = value
                        state_writes.append((name, value))
                        pc = true_next
                        continue

                    if not isinstance(item_counts, dict):
                        raise UnsupportedDialogueScript(
                            'no item count source for %r' % item)
                    count = item_counts.get(item.upper(), 0)
                    if not isinstance(count, (int, float)) or isinstance(count, bool):
                        raise UnsupportedDialogueScript(
                            'item count for %r is not a number' % item)
                    value = (1.0 if count > 0 else 0.0
                             if command == RS_TEST_PERSON_HAS_ITEM
                             else float(count))
                    state[name] = value
                    state_writes.append((name, value))
                    pc = true_next
                    continue
                if command == RS_TEST_HERO_PARTY_NAME:
                    arguments = _arguments(nodes, right, 1)
                    _string(arguments[0], 'party person name')
                    # Native needs three arguments; with the packaged single
                    # argument the gate fails and the handler returns 0.0.
                    value = 0.0
                    state[name] = value
                    state_writes.append((name, value))
                    pc = true_next
                    continue
                if command == RS_GET_DAY_OR_NIGHT:
                    _arguments(nodes, right, 0)
                    if day_night is None or not isinstance(day_night, (int, float)) \
                            or isinstance(day_night, bool) \
                            or not math.isfinite(day_night):
                        raise UnsupportedDialogueScript(
                            'no clock source for the day/night flag')
                    value = float(day_night)
                    state[name] = value
                    state_writes.append((name, value))
                    pc = true_next
                    continue
                if command == RS_GET_DAYS_FROM_BEGINNING_I:
                    arguments = _arguments(nodes, right, 0)
                    if arguments:
                        raise UnsupportedDialogueScript(
                            'days-from-beginning takes no arguments')
                    if days_from_beginning is None:
                        raise UnsupportedDialogueScript(
                            'no clock source for the day count')
                    value = float(days_from_beginning)
                    if not math.isfinite(value):
                        raise UnsupportedDialogueScript(
                            'the day count is not finite')
                    state[name] = value
                    state_writes.append((name, value))
                    pc = true_next
                    continue
                if command == RS_GET_RAND_MINMAX_I:
                    arguments = _arguments(nodes, right, 2)
                    low = _number(arguments[0], 'random low bound')
                    high = _number(arguments[1], 'random high bound')
                    if random_seed is None:
                        raise UnsupportedDialogueScript(
                            'no random stream source for the range [%d, %d]'
                            % (low, high))
                    # Native: one shared LCG stream, advanced once per call.
                    random_state[0] = ((random_state[0] * RAND_LCG_MULTIPLIER
                                        + RAND_LCG_INCREMENT) & 0xFFFFFFFF)
                    draw = (random_state[0] >> 16) & 0x7FFF
                    if high <= low:
                        value = float(low)
                    else:
                        scaled = ((draw * RAND_LCG_SCALE)
                                  * ((high - low) + RAND_LCG_BIAS))
                        value = float(low) + float(math.trunc(scaled))
                    state[name] = value
                    state_writes.append((name, value))
                    pc = true_next
                    continue
                if command == RS_GET_PERSON_PARAMETER_I:
                    arguments = _arguments(nodes, right, 2)
                    owner = _string(arguments[0], 'parameter owner')
                    parameter = _string(arguments[1], 'parameter name')
                    if owner.upper() != PERSON_PARAMETER_OWNER:
                        raise UnsupportedDialogueScript(
                            'person parameter owner %r is not the hero' % owner)
                    # The shared resolver carries the native unknown-name rule
                    # (0.0 default at 0x14040518, fall-through at 0x14040937).
                    value = _person_parameter_value(parameter, person_parameters)
                    state[name] = float(value)
                    state_writes.append((name, float(value)))
                    pc = true_next
                    continue
                # An unmodelled command must name itself: parsing arguments
                # first made `RS_SetPersonParameterI` (3 args) fail as
                # `command has too many arguments`, which hid the real reason
                # from every later investigation.
                if command not in HANDLED_COMMANDS:
                    raise UnsupportedDialogueScript(
                        'unsupported command 0x%08X' % command)
                if command == RS_STAGE_COMPLETE:
                    arguments = _arguments(nodes, right, 2)
                    deferred_commands.append({
                        'command_id': command,
                        'reference': _string(arguments[0], 'quest'),
                        'stage_reference': _string(arguments[1], 'stage'),
                    })
                    pc = true_next
                    continue
                count = (0 if command == RS_PASS_TO_TRADE_PANEL else
                         5 if command == RS_ADD_PERSON_1 else
                         8 if command == RS_ADD_PERSON_2 else
                         3 if command in (RS_PERSON_ADD_ITEM,
                                          RS_PERSON_REMOVE_ITEM,
                                          RS_SET_PERSON_PARAMETER_I,
                                          RS_SET_TRIBES_RELATION,
                                          LE_CAST_MAGIC) else
                         2 if command == RS_ADD_TIME else
                         2 if command in (RS_STAGE_ENABLE, RS_QUEST_ENABLE,
                                          RS_SET_LOCATION_ACCESS, RS_ALLY_CMD,
                                          RS_ENABLE_TRIGGER, WD_LOAD_AREA,
                                          RS_SET_INJURED, RS_SET_UNDEAD_STATE,
                                          WD_SET_VISIBLE) else 1)
                arguments_missing = False
                try:
                    arguments = _arguments(nodes, right, count)
                except UnsupportedDialogueScript:
                    if command not in (RS_ADD_TIME, RS_PERSON_ADD_ITEM):
                        raise
                    arguments_missing = True
                    arguments = []
                if command == RS_SET_TRIBES_RELATION:
                    # Arguments are read for shape only: the native body ignores
                    # them and works on globals.
                    _string(arguments[0], 'tribe')
                    _string(arguments[1], 'tribe')
                    _string(arguments[2], 'relation')
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'set-tribes-relation',
                    })
                    state[name] = 0.0
                    state_writes.append((name, 0.0))
                    pc = true_next
                    continue
                if command == RS_ADD_TIME:
                    if arguments_missing:
                        raise UnsupportedDialogueScript(
                            'zero-argument RS_AddTime takes the unmodelled '
                            'success path')
                    # Two packaged numeric arguments fail the zero-argument gate,
                    # so the handler returns 0.0 without touching the clock.
                    state[name] = 0.0
                    state_writes.append((name, 0.0))
                    pc = true_next
                    continue
                if command == RS_SET_PERSON_PARAMETER_I:
                    # The packaged third argument is a VARIABLE (223 of 234 calls
                    # are `(string, string, name)`; the rest are literals or
                    # arithmetic), so it is read as an operand rather than as a
                    # number.
                    owner = _string(arguments[0], 'parameter owner')
                    parameter = _string(arguments[1], 'parameter name')
                    is_hero = owner.upper() == PERSON_PARAMETER_OWNER
                    if parameter not in PERSON_PARAMETERS:
                        # The native body falls through its name table for an
                        # unknown name, so there is nothing to write.
                        pc = true_next
                        continue
                    if is_hero and not isinstance(person_parameters, dict):
                        raise UnsupportedDialogueScript(
                            'no person parameter source for %r' % parameter)
                    value = _operand_value(nodes, arguments[2], state,
                                           person_parameters)
                    if value is None or not math.isfinite(value):
                        raise UnsupportedDialogueScript(
                            'person parameter value is not finite')
                    if is_hero:
                        _write_person_parameter(person_parameters, parameter,
                                                float(value))
                    # A non-hero owner (packaged: circus killing artist3 with
                    # LIFE=0) is recorded for the world consumer; only the
                    # hero's sheet is applied in this port.
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'set-person-parameter',
                        'person': owner,
                        'parameter': parameter,
                        'value': float(value),
                    })
                    pc = true_next
                    continue
                if command == RS_PASS_TO_TRADE_PANEL:
                    policy_commands.append({'command_id': command,
                                            'effect': 'trade-panel'})
                    pc = true_next
                    continue
                if command == RS_DEL_PERSON:
                    arguments = _arguments(nodes, right, 1)
                    dnode = arguments[0]
                    if dnode.tag != 22 or not isinstance(dnode.s, bytes):
                        raise UnsupportedDialogueScript('deleted person argument is not a byte string')
                    try:
                        deleted = dnode.s.decode('ascii')
                    except UnicodeDecodeError as exc:
                        raise UnsupportedDialogueScript('deleted person reference is not ASCII') from exc
                    # Empty is packaged once (piven_slave node 114); the
                    # native handler passes it to 0x14027CF0 unconditionally.
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'del-person',
                        'person': deleted,
                    })
                    pc = true_next
                    continue
                if command == RS_PERSON_ADD_ITEM and (
                        arguments_missing or arguments[0].tag != 22):
                    # Gate failure: d313's 4-arg call vs the 3-arg spec, and
                    # d311's tag-21 0.0 owner vs the string spec (x3; the
                    # numeric-index fallback 0x14029270 is unmodeled). The
                    # validator returns 0: no grant is recorded.
                    pc = true_next
                    continue
                if command == RS_ADD_PERSON_1:
                    # The packaged target is empty at all 15 sites: decode
                    # tag-22 ASCII explicitly since _string rejects empty.
                    tnode = arguments[1]
                    if tnode.tag != 22 or not isinstance(tnode.s, bytes):
                        raise UnsupportedDialogueScript('spawn target argument is not a byte string')
                    try:
                        target = tnode.s.decode('ascii')
                    except UnicodeDecodeError as exc:
                        raise UnsupportedDialogueScript('spawn target reference is not ASCII') from exc
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'add-person',
                        'mode': _string(arguments[0], 'spawn mode'),
                        'target': target,
                        'a': _number(arguments[2], 'spawn arg'),
                        'b': _number(arguments[3], 'spawn arg'),
                        'c': _number(arguments[4], 'spawn arg'),
                    })
                    pc = true_next
                    continue
                if command == RS_ADD_PERSON_2:
                    # The display title is CP1251 (Russian names), not ASCII;
                    # dialogue/inventory are empty at several sites.
                    tnode = arguments[4]
                    if tnode.tag != 22 or not isinstance(tnode.s, bytes):
                        raise UnsupportedDialogueScript('spawn title argument is not a byte string')
                    try:
                        title = tnode.s.decode('cp1251')
                    except UnicodeDecodeError as exc:
                        raise UnsupportedDialogueScript('spawn title is not CP1251') from exc
                    rest = []
                    for k, label in ((6, 'spawn dialogue'), (7, 'spawn inventory')):
                        anode = arguments[k]
                        if anode.tag != 22 or not isinstance(anode.s, bytes):
                            raise UnsupportedDialogueScript('%s argument is not a byte string' % label)
                        try:
                            rest.append(anode.s.decode('ascii'))
                        except UnicodeDecodeError as exc:
                            raise UnsupportedDialogueScript('%s is not ASCII' % label) from exc
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'add-person-2',
                        'person': _string(arguments[0], 'spawn person'),
                        'x': _number(arguments[1], 'spawn x'),
                        'y': _number(arguments[2], 'spawn y'),
                        'direction': _string(arguments[3], 'spawn direction'),
                        'title': title,
                        'party': _string(arguments[5], 'spawn party'),
                        'dialogue': rest[0],
                        'inventory': rest[1],
                    })
                    pc = true_next
                    continue
                if command == WD_LOAD_AREA:
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'load-area',
                        'area': _string(arguments[0], 'area'),
                        'entry': _string(arguments[1], 'entry'),
                    })
                    pc = true_next
                    continue
                if command == RS_SET_INJURED:
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'set-injured',
                        'person': _string(arguments[0], 'injured person'),
                        'value': _number(arguments[1], 'injured flag'),
                    })
                    pc = true_next
                    continue
                if command == RS_SET_UNDEAD_STATE:
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'set-undead-state',
                        'person': _string(arguments[0], 'undead person'),
                        'value': _number(arguments[1], 'undead flag'),
                    })
                    pc = true_next
                    continue
                if command == WD_SET_VISIBLE:
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'set-visible',
                        'object': _string(arguments[0], 'visible object'),
                        'value': _number(arguments[1], 'visible flag'),
                    })
                    pc = true_next
                    continue
                if command == LE_CAST_MAGIC:
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'cast-magic',
                        'spell': _string(arguments[0], 'spell'),
                        'x': _number(arguments[1], 'spell x'),
                        'y': _number(arguments[2], 'spell y'),
                    })
                    pc = true_next
                    continue
                arg = arguments[0]
                if command == D_SAY:
                    if arg.tag != 24:
                        raise UnsupportedDialogueScript('D_Say argument is not numeric')
                    key = _number(arg, 'D_Say key')
                    if phrase_key is not None:
                        return _result(phrase_key, reply_keys, state, audio_commands,
                                       state_writes, deferred_commands, visited,
                                       item_commands, party_commands,
                                       policy_commands, close_requested)
                    phrase_key = key
                elif command == D_ANSWER:
                    if phrase_key is None or arg.tag != 24:
                        raise UnsupportedDialogueScript('D_Answer before D_Say or nonnumeric key')
                    reply_keys.append(_number(arg, 'D_Answer key'))
                elif command == D_PLAY_SOUND:
                    if arg.tag != 22 or not isinstance(arg.s, bytes):
                        raise UnsupportedDialogueScript('D_PlaySound argument is not a string')
                    try:
                        reference = arg.s.decode('ascii')
                    except UnicodeDecodeError as exc:
                        raise UnsupportedDialogueScript('D_PlaySound reference is not ASCII') from exc
                    if not reference:
                        raise UnsupportedDialogueScript('D_PlaySound reference is empty')
                    audio_commands.append(reference)
                elif command == D_QUEST_COMPLETE:
                    if arg.tag != 22 or not isinstance(arg.s, bytes):
                        raise UnsupportedDialogueScript('RS_QuestComplete argument is not a byte string')
                    try:
                        quest_reference = arg.s.decode('ascii')
                    except UnicodeDecodeError as exc:
                        raise UnsupportedDialogueScript('RS_QuestComplete reference is not ASCII') from exc
                    if not quest_reference:
                        raise UnsupportedDialogueScript('RS_QuestComplete reference is empty')
                    deferred_commands.append({
                        'command_id': command,
                        'reference': quest_reference,
                    })
                elif command == RS_ALLY_CMD:
                    policy_commands.append({
                        'command_id': command,
                        'person': _string(arg, 'ally command person'),
                        'policy': _string(arguments[1], 'ally command policy'),
                    })
                elif command in (RS_ADD_TO_HERO_PARTY_NAME,
                                 RS_REMOVE_FROM_HERO_PARTY_NAME):
                    from party import native_party_result
                    person = _string(arg, 'party command person')
                    if command == RS_ADD_TO_HERO_PARTY_NAME:
                        if person not in party:
                            party = party + (person,)
                    elif person in party:
                        party = tuple(member for member in party
                                      if member != person)
                    result = native_party_result(party)
                    party_commands.append({
                        'command_id': command,
                        'person': person,
                        'result': result,
                    })
                    if name != 'result':
                        if name not in WRITABLE_STATE and name not in state:
                            raise UnsupportedDialogueScript(
                                'unsupported party result variable %r' % name)
                        state[name] = result
                        state_writes.append((name, result))
                elif command == RS_PERSON_ADD_ITEM:
                    # The amount is a variable or a literal depending on the call
                    # (`(string,string,name)` five times, `(string,string,number)`
                    # in the rest), so it is read as an operand.
                    amount = _operand_value(nodes, arguments[2], state,
                                            person_parameters)
                    if amount is None or not math.isfinite(amount):
                        raise UnsupportedDialogueScript('item count is not numeric')
                    item_commands.append({
                        'command_id': command,
                        'person': _string(arg, 'RS_PersonAddItem person'),
                        'reference': _string(arguments[1], 'RS_PersonAddItem item'),
                        'amount': amount,
                    })
                elif command == RS_PERSON_REMOVE_ITEM:
                    # `RS_PersonRemoveItem` (0x05000005, handler 0x14041478):
                    # same 3-arg shape as AddItem; the port records it as
                    # an item move with direction 'out' (e.g. the Marvia
                    # gate consuming QST_1_0_51).
                    amount = _operand_value(nodes, arguments[2], state,
                                            person_parameters)
                    if amount is None or not math.isfinite(amount):
                        raise UnsupportedDialogueScript('item count is not numeric')
                    item_commands.append({
                        'command_id': command,
                        'person': _string(arg, 'RS_PersonRemoveItem person'),
                        'reference': _string(arguments[1], 'RS_PersonRemoveItem item'),
                        'amount': amount,
                        'direction': 'out',
                    })
                elif command in (RS_STORYLINE_ENABLE, RS_STAGE_ENABLE, RS_QUEST_ENABLE):
                    request = {
                        'command_id': command,
                        'reference': _string(arg, 'quest'),
                    }
                    if command in (RS_STAGE_ENABLE, RS_QUEST_ENABLE):
                        request['stage_reference'] = _string(arguments[1], 'stage')
                    deferred_commands.append(request)
                elif command == RS_ENABLE_TRIGGER:
                    flag = _number(arguments[1], 'trigger flag')
                    deferred_commands.append({
                        'command_id': command,
                        'reference': _string(arg, 'trigger'),
                        'flag': flag,
                    })
                elif command == RS_SET_LOCATION_ACCESS:
                    variable = _string(arg, 'location') + '_state'
                    # Only a supplied, known-existing numeric variable is modeled.
                    # Port absence is not evidence of native lookup failure.
                    current = state.get(variable)
                    if not isinstance(current, (int, float)) or not math.isfinite(current):
                        raise UnsupportedDialogueScript('location access requires existing numeric state %r' % variable)
                    if arguments[1].tag != 24:
                        raise UnsupportedDialogueScript('location access value is not numeric')
                    value = _number(arguments[1], 'location access value')
                    if not -0x80000000 <= value <= 0x7fffffff:
                        raise UnsupportedDialogueScript('location access integer staging is unsupported')
                    value = float(value & 0xffffffff)
                    state[variable] = value
                    state_writes.append((variable, value))
                elif command == D_CLOSE_DIALOG:
                    if arg.tag != 24 or _number(arg, 'D_CloseDialog argument') != 0:
                        raise UnsupportedDialogueScript('unsupported close argument')
                    close_requested = True
                elif command == RS_ADD_EXP:
                    amount = _number(arg, 'RS_AddExp amount')
                    deferred_commands.append({
                        'command_id': command,
                        'amount': amount,
                    })
                elif command == RS_SET_SPECIAL_PERK:
                    perk = _number(arg, 'RS_SetSpecialPerk flag')
                    deferred_commands.append({
                        'command_id': command,
                        'perk': perk,
                    })
                elif command == RS_SET_WEATHER:
                    policy_commands.append({
                        'command_id': command,
                        'effect': 'set-weather',
                        'value': _number(arg, 'RS_SetWeather value'),
                    })
                elif command == RS_CLEAR_EVENT:
                    event = _operand_value(nodes, arg, state,
                                           person_parameters)
                    if event is None or not math.isfinite(event):
                        raise UnsupportedDialogueScript(
                            'RS_ClearEvent id is not finite')
                    deferred_commands.append({
                        'command_id': command,
                        'event': event,
                    })
                else:
                    raise UnsupportedDialogueScript('unsupported command 0x%08X' % command)
            else:
                raise UnsupportedDialogueScript('unsupported tag-50 operation %d/%d' % (left.tag, right.tag))
            pc = true_next
            continue

        raise UnsupportedDialogueScript('unsupported node tag %d at %d' % (node.tag, pc))

    if phrase_key is None and not close_requested:
        raise NoDialoguePage('path produced neither D_Say nor close request')
    return _result(phrase_key, reply_keys, state, audio_commands, state_writes,
                   deferred_commands, visited, item_commands, party_commands,
                   policy_commands, close_requested)


def _result(phrase_key, reply_keys, state, audio_commands, state_writes,
            deferred_commands, visited, item_commands, party_commands,
            policy_commands, close_requested):
    return {
        'phrase_key': phrase_key,
        'reply_keys': tuple(reply_keys),
        'state': state,
        'audio_commands': tuple(audio_commands),
        'state_writes': tuple(state_writes),
        'deferred_commands': tuple(deferred_commands),
        'item_commands': tuple(item_commands),
        'party_commands': tuple(party_commands),
        'policy_commands': tuple(policy_commands),
        'close_requested': close_requested,
        'visited_nodes': len(visited),
    }
