"""The saved Hero's EFFECTIVE Strength and Constitution, from an admitted capture.

WHAT THIS IS
------------
The native's attribute accessors do not read the Hero's sheet directly.
`FUN_12020620` (the strength) and `FUN_120205B8` (the second attribute, the
constitution) read the actor proxy's SERVER record and then apply the
native's modifier lookup and the proxy's bonus field:

    effective = clamp(round(lookup(proxy->record[index], modifier_type))
                      + (proxy->bonus when proxy->flag is not zero),
                      1, runtime_upper_clamp)

`FUN_1201B1C4` (the lookup) walks the proxy's modifier rows - 0x14-byte
records of [type, value, flags, packed level range, one dword] - and for
every occupied row of the requested type that passes the applicability
test the flags word selects the term:

    0x40  a FLAT term:    + the row value
    0x80  a PERCENT term: + the row value * 0.01 * the input value
    0x100  the MAXIMUM rule: the result becomes the 0x100 row value with
           the largest magnitude and the other terms are DISCARDED

The same flags word carries the applicability bits: 0x02 applies the row
only when the proxy's float at +0x3C is 1.0, 0x04 only when it is 0.0,
0x08 enables the packed level-range test against the proxy's level
(+0x2C) and sub-level (+0x30), and 0x200 makes the row never apply.

The rounding is the native's own (`FUN_12004794`): 0.5 is added above
zero and -0.5 otherwise and the result is truncated toward zero.

WHY A CAPTURE
--------------
These inputs are RUNTIME values of the native's actor proxy. The port
does not run the native, so the values are read once in the live
disposable client and admitted here as a capture that is pinned to its
session, its actor and its source. The capture also carries the NATIVE'S
OWN seven values - the ones the native's own panel producer computed -
and this module refuses to publish an effective value unless the model
reproduces them exactly. A capture without the native's own values
publishes nothing.

The captured STORED sheet values remain a different thing and are not
substituted for these: the server's record (proxy+0x50) and the client's
own sheet (client owner+0x5C0) are two different objects.
"""
from __future__ import annotations

import struct
from pathlib import Path

#: The admitted capture of the current actor's effective-value inputs.
ADMITTED_CAPTURE_PATH = 'evidence/rl5-hero-effective-capture.json'
ADMITTED_CAPTURE_FIELD = 'admitted_capture'

#: The modifier type the native's strength accessor uses.
STRENGTH_MODIFIER_TYPE = 6
#: The modifier type the native's second accessor uses. That accessor
#: reads the CONSTITUTION slot - the game's own agility (Ловкость) is the
#: THIRD field, dexterity.
CONSTITUTION_MODIFIER_TYPE = 7

#: The term selectors in a row's flags word.
FLAG_FLAT = 0x40
FLAG_PERCENT = 0x80
FLAG_MAXIMUM = 0x100

#: The applicability bits in the same flags word.
FLAG_CONDITION_ONE = 0x02
FLAG_CONDITION_ZERO = 0x04
FLAG_LEVEL_RANGE = 0x08
FLAG_NEVER = 0x200

#: The percent scale the native applies (the client's constant
#: _DAT_12123c84 reads 0.01).
PERCENT_SCALE = 0.01


class EffectiveAttributeError(ValueError):
    """The effective values are missing, malformed or not arbitrated."""


def round_half_away(value):
    """The native's rounding: 0.5 above zero, -0.5 otherwise, truncated."""
    shifted = value + 0.5 if value > 0.0 else value - 0.5
    return int(shifted)              # Python's int() truncates toward zero


def _row_is_applicable(row, level, sublevel, condition):
    """The native's applicability test for one modifier row."""
    flags = row.get('flags') or 0
    if (flags & FLAG_CONDITION_ONE) and condition != 1.0:
        return False
    if (flags & FLAG_CONDITION_ZERO) and condition != 0.0:
        return False
    if flags & FLAG_LEVEL_RANGE:
        packed = row.get('packed_range') or 0
        min_level = (packed >> 8) & 0xF
        min_sublevel = packed & 0xF
        max_level = (packed >> 0x18) & 0xF
        max_sublevel = (packed >> 0x10) & 0xF
        if min_level > level:
            return False
        if min_level == level and sublevel < min_sublevel:
            return False
        if level > max_level:
            return False
        if level == max_level and sublevel > max_sublevel:
            return False
    if flags & FLAG_NEVER:
        return False
    return True


def modifier_lookup(capture, value, wanted_type):
    """The native's modifier lookup over the captured rows."""
    rows = capture.get('rows') or []
    terms = []
    maximum = 0.0
    max_mode = False
    level = capture.get('level') or 0
    sublevel = capture.get('sublevel') or 0
    condition = capture.get('condition')
    for row in rows:
        if not row.get('occupied'):
            continue
        if row.get('type') != wanted_type:
            continue
        if not _row_is_applicable(row, level, sublevel, condition):
            continue
        flags = row.get('flags') or 0
        row_value = float(row.get('value') or 0)
        if flags & FLAG_FLAT:
            terms.append(row_value)
        elif flags & FLAG_PERCENT:
            terms.append(row_value * PERCENT_SCALE * value)
        elif flags & FLAG_MAXIMUM:
            if max_mode:
                if abs(maximum) < abs(row_value):
                    maximum = row_value
            else:
                max_mode = True
                maximum = row_value
    if max_mode:
        return {'value': maximum, 'terms': terms, 'max_mode': True}
    return {'value': value + sum(terms), 'terms': terms, 'max_mode': False}


def effective_attribute(capture, index, wanted_type, bonus_offset):
    """The native's attribute accessor over the captured inputs."""
    record = capture.get('server_record')
    if not isinstance(record, list) or len(record) <= index:
        raise EffectiveAttributeError(
            'the capture has no server record dword %d' % index)
    stored = record[index]
    looked = modifier_lookup(capture, float(stored), wanted_type)
    value = round_half_away(looked['value'])
    bonus_applied = False
    bonus = capture.get(bonus_offset) or 0
    if (capture.get('flag') or 0) != 0:
        value += bonus
        bonus_applied = True
    limit = capture.get('clamp_limit')
    clamped = value
    if value < 2:
        clamped = 1
    elif limit and limit <= value:
        clamped = limit
    return {'stored': stored, 'lookup': looked, 'rounded': value,
            'bonus_applied': bonus_applied, 'bonus': bonus,
            'flag': capture.get('flag') or 0, 'clamp_limit': limit,
            'effective': clamped}


#: The capture fields the model REQUIRES. A missing one is a refusal,
#: never a silent default: the level, the sub-level and the condition
#: decide which rows apply, the bonuses and the clamp decide the result,
#: and the rows and the record are the lookup's input.
REQUIRED_CAPTURE_FIELDS = (
    'server_record', 'rows', 'flag', 'level', 'sublevel', 'condition',
    'bonus_strength', 'bonus_constitution', 'clamp_limit', 'native_values',
)


def require_capture_fields(capture):
    """Refuse a capture that does not carry every required input."""
    missing = [name for name in REQUIRED_CAPTURE_FIELDS
               if capture.get(name) is None]
    if missing:
        raise EffectiveAttributeError(
            'the admitted capture has no %s' % ', '.join(missing))
    if not capture.get('actor_key'):
        raise EffectiveAttributeError(
            'the admitted capture names no actor')
    return True


def effective_attributes(capture):
    """The effective Strength and Constitution of the captured actor.

    The model must reproduce the NATIVE'S OWN values, which the capture
    carries; when it does not, nothing is published.
    """
    require_capture_fields(capture)
    strength = effective_attribute(capture, 0, STRENGTH_MODIFIER_TYPE,
                                   'bonus_strength')
    constitution = effective_attribute(capture, 1, CONSTITUTION_MODIFIER_TYPE,
                                       'bonus_constitution')
    native = capture.get('native_values')
    if not isinstance(native, list) or len(native) < 2:
        raise EffectiveAttributeError(
            'the capture carries no native values, so the effective pair '
            'is not arbitrated')
    if native[0] != strength['effective'] or native[1] != constitution['effective']:
        raise EffectiveAttributeError(
            'the model does not reproduce the native values: strength %d '
            'against %d, constitution %d against %d'
            % (strength['effective'], native[0],
               constitution['effective'], native[1]))
    return {'strength': strength['effective'],
            'constitution': constitution['effective'],
            'details': {'strength': strength, 'constitution': constitution}}


def describe_effective_pair(values, provenance):
    """One read-only line for the live presentation."""
    return (
        'Effective Strength %d and Constitution %d (the native\'s own '
        'values, reproduced by the recovered modifier lookup and accessor '
        'from the admitted capture of %s)'
        % (values['strength'], values['constitution'], provenance))


def _check_capture_digests(capture):
    """The capture's own source digests must still hold.

    The capture names the client and the save it was read from; if either
    has changed, the captured values no longer describe the session's
    bytes and the capture is refused rather than published.
    """
    import hashlib
    from automation.host_paths import resolve_host_path

    # The captures were read from the disposable runtime seeded by
    # runtime_base (its slot1 is a resave of the authoritative
    # slot1: identical hero state, different bytes), so the save
    # digest is checked against the base copy, not authoritative.
    expected = {
        'client_dll_sha256': resolve_host_path('authoritative_zlato2',
                                               must_exist=True) / 'Client.dll',
        'save_sha256': (resolve_host_path('runtime_base',
                                          must_exist=True) / 'game' / 'Saves'
                        / ('slot%s.sav' % capture.get('slot'))),
    }
    for name, path in expected.items():
        recorded = capture.get(name)
        if not recorded:
            continue
        try:
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError as exc:
            raise EffectiveAttributeError(
                'the admitted capture source %s is unreadable: %s'
                % (path.name, exc)) from exc
        if digest != recorded:
            raise EffectiveAttributeError(
                'the admitted capture was read from a different %s (%s now)'
                % (path.name, digest[:16]))


def load_admitted_effective_capture(area_key='RL_5', slot=1, repo_root=None):
    """The admitted effective-value capture of one session.

    The capture is read from the repository's evidence file, so the
    values are never hardcoded. A missing file, a missing field, an
    ambiguous value or a capture of another area or slot fails closed.
    """
    import json

    if repo_root is not None:
        root = Path(repo_root)
    else:
        from automation.host_paths import resolve_host_path
        root = Path(resolve_host_path('project_root', must_exist=True))
    path = root / ADMITTED_CAPTURE_PATH
    try:
        payload = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as error:
        raise EffectiveAttributeError(
            'the admitted effective capture is unreadable: %s' % error) from error
    capture = payload.get(ADMITTED_CAPTURE_FIELD)
    if not isinstance(capture, dict):
        raise EffectiveAttributeError(
            'the admitted capture has no capture record')
    captured_area = capture.get('area_key') or payload.get('area_key')
    # The session's area key is the SCENE's own spelling (lower case, e.g.
    # 'rl_5') and the capture's is the save's (upper case, 'RL_5'); the
    # comparison is case-insensitive, exactly as the stored-record reader
    # does, and the capture's own spelling stays canonical.
    if captured_area is not None and str(captured_area).casefold() != str(area_key).casefold():
        raise EffectiveAttributeError(
            'the admitted capture is for area %r, not %r'
            % (captured_area, area_key))
    captured_slot = capture.get('slot')
    if captured_slot is not None and captured_slot != slot:
        raise EffectiveAttributeError(
            'the admitted capture is for slot %r, not %r'
            % (captured_slot, slot))
    session = payload.get('session') or {}
    session_area = session.get('area_key')
    if session_area is not None and str(session_area).casefold() != str(area_key).casefold():
        raise EffectiveAttributeError(
            'the admitted capture session is for area %r, not %r'
            % (session_area, area_key))
    if session.get('slot') not in (None, slot):
        raise EffectiveAttributeError(
            'the admitted capture session is for slot %r, not %r'
            % (session.get('slot'), slot))
    _check_capture_digests(capture)
    return capture


def publish_session_effective_attributes(area_key='RL_5', slot=1):
    """The effective pair of the session's current actor, or a refusal.

    Returns ``(values, provenance, error)``; ``values`` is None and
    ``error`` names the reason whenever the capture is missing,
    malformed, of another context or not arbitrated by the native.
    """
    try:
        capture = load_admitted_effective_capture(area_key, slot)
    except EffectiveAttributeError as exc:
        return None, None, str(exc)
    try:
        values = effective_attributes(capture)
    except EffectiveAttributeError as exc:
        return None, None, str(exc)
    provenance = '%s (the admitted capture of the actor proxy behind the '
    provenance += 'client global DAT_12110EFC; the native\'s own values '
    provenance += 'reproduce the model)'
    return values, provenance % capture.get('actor_key', '?'), None
