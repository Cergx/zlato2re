"""Magic entry table from scripts.pak `scripts\\magic.scr`, headless port.

The .scr text format is documented in the file header itself
(evidence/native-magic-table-contracts.json: 97 entries, 78 with a
school). Each entry carries EP/AP cost fields (base/k) and one or
more `special:` blocks (IDSPEC name + base/k value + SPECF flags).
This loader preserves every parsed field; numeric IDSPEC ids are
resolved only for the four arms ported in replay/magic_cost
(0x1f/0x20/0x30/0x31) and SPECF bits only for the four known names —
unknown names stay visible instead of being guessed.
"""
from __future__ import annotations

import os
import re
import struct

from automation.host_paths import resolve_host_path
from replay.magic_cost import (
    IDSPEC_ENERGY_CURRENT, IDSPEC_HEALTH_CURRENT, IDSPEC_TRANSFER_ENERGY,
    IDSPEC_TRANSFER_HEALTH, SCHOOL_NAMES, SPECF_TIME_PERMANENT,
    SPECF_VALUE_CHANGE_ABSOLUTE, SPECF_VALUE_CHANGE_RELATIVE,
    SPECF_VALUE_REPLACE, resolve_cast, special_value, spell_ap_cost,
    spell_ep_cost, spell_scale)
from replay.pak_reader import Pak

IDSPEC_IDS = {
    'IDSPEC_TRANSFER_HEALTH': IDSPEC_TRANSFER_HEALTH,
    'IDSPEC_TRANSFER_ENERGY': IDSPEC_TRANSFER_ENERGY,
    'IDSPEC_HEALTH_CURRENT': IDSPEC_HEALTH_CURRENT,
    'IDSPEC_ENERGY_CURRENT': IDSPEC_ENERGY_CURRENT,
}
SPECF_BITS = {
    'SPECF_TIME_PERMANENT': SPECF_TIME_PERMANENT,
    'SPECF_VALUE_CHANGE_ABSOLUTE': SPECF_VALUE_CHANGE_ABSOLUTE,
    'SPECF_VALUE_CHANGE_RELATIVE': SPECF_VALUE_CHANGE_RELATIVE,
    'SPECF_VALUE_REPLACE': SPECF_VALUE_REPLACE,
}
SCHOOL_IDS = {name: sid for sid, name in SCHOOL_NAMES.items()}

# Runtime template-record offsets (EXE loader FUN_00428cb8 in
# FUN_00428928; Server reads the same offsets — evidence
# magic-cost-20261213.json). 'flags_packed' is the +0x10c bitfield;
# bit identities from the FUN_00428cb8 dispatch decompile
# (2026-12-15): enclosed_space bit0, need_trace bit1,
# play_mode=="SIMPLE" bit2 / else bit3 (the FUN_1401a878 reach+5
# bit), rt_mode bit4, aimed_cast bit5. ai_one_apply has NO handler
# in the dispatch — the loader ignores that scr field.
FLAGS10C_BITS = {
    'enclosed_space': 0x01,
    'need_trace': 0x02,
    'play_simple': 0x04,
    'play_random': 0x08,
    'rt_mode': 0x10,
    'aimed_cast': 0x20,
}


def flags_packed(entry: dict) -> int:
    """Runtime +0x10c bitfield recomputed from parsed scr fields."""
    packed = 0
    if entry.get('enclosed_space'):
        packed |= FLAGS10C_BITS['enclosed_space']
    if entry.get('need_trace'):
        packed |= FLAGS10C_BITS['need_trace']
    if entry.get('play_mode') == 'SIMPLE':
        packed |= FLAGS10C_BITS['play_simple']
    elif entry.get('play_mode'):
        packed |= FLAGS10C_BITS['play_random']
    if entry.get('rt_mode'):
        packed |= FLAGS10C_BITS['rt_mode']
    if entry.get('aimed_cast'):
        packed |= FLAGS10C_BITS['aimed_cast']
    return packed
MAGIC_ENTRY_OFFSETS = {
    'name': 0x00,
    'time_apply': 0x108,
    'flags_packed': 0x10C,
    'type_flags': 0x110,
    'radius_damage': 0x114,
    'school': 0x118,
    'speed_correcting': 0x11C,
    'source_y': 0x120,
    'destination_y': 0x124,
    'base_ap': 0x4CB0,
    'k_ap': 0x4CB4,
    'base_ep': 0x4CB8,
    'k_ep': 0x4CBC,
    'specials': 0x4CC4,
    'specials_count': 0x4CC8,
}

# Loader float conversion (EXE FUN_00428cb8 @00429164/67, @91d8/db,
# @91fa/fd): FILD scr_int -> FMUL float [0x00484cc4] -> FSTP into
# +0x11c/+0x120/+0x124. The constant bytes 0a d7 23 3c are exactly
# f32 0.01 (percent -> fraction), section-mapped read 2026-12-15.
PERCENT_TO_FLOAT = 0.01


def to_runtime_float(scr_int: int) -> float:
    """Scr int percent -> runtime f32 (value * 0.01f, FUN_00428cb8)."""
    return struct.unpack('<f', struct.pack('<f', scr_int * PERCENT_TO_FLOAT))[0]


_ENTRY_RE = re.compile(r'magic:\s*"([^"]+)"\s*\{')
_SPECIAL_RE = re.compile(r'special:\s*([A-Za-z_0-9]+)\s*\{([^}]*)\}')
_FIELD_RE = re.compile(r'^([A-Za-z_0-9]+)\s+(.+?)\s*$')
_INT_RE = re.compile(r'^-?\d+$')


def _strip_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        buf = []
        in_str = False
        i = 0
        while i < len(line):
            ch = line[i]
            if ch == '"':
                in_str = not in_str
            elif not in_str and ch == '/' and line[i:i + 2] == '//':
                break
            buf.append(ch)
            i += 1
        out.append(''.join(buf))
    return '\n'.join(out)


def _value(raw: str):
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"':
        return raw[1:-1]
    if _INT_RE.match(raw):
        return int(raw)
    if '|' in raw or re.fullmatch(r'[A-Za-z_0-9]+(\s*\|\s*[A-Za-z_0-9]+)*', raw):
        return [part.strip() for part in raw.split('|') if part.strip()]
    return raw


def _fields(body: str) -> dict:
    fields = {}
    for line in body.splitlines():
        m = _FIELD_RE.match(line.strip())
        if m:
            fields[m.group(1)] = _value(m.group(2))
    return fields


def _special(name: str, body: str) -> dict:
    f = _fields(body)
    flag_names = f.get('flags') or []
    if isinstance(flag_names, str):
        flag_names = [flag_names]
    bits = 0
    unknown = []
    for flag in flag_names:
        if flag in SPECF_BITS:
            bits |= SPECF_BITS[flag]
        else:
            unknown.append(flag)
    return {
        'idspec': name,
        'idspec_id': IDSPEC_IDS.get(name),
        'base_value': f.get('base_value'),
        'k_value': f.get('k_value'),
        'flags': None if unknown else bits,
        'flag_names': flag_names,
        'unknown_flags': unknown,
    }


def parse_magic_scr(text: str) -> dict[str, dict]:
    """Parse magic.scr text into entries keyed by tech name."""
    text = _strip_comments(text)
    entries = {}
    pos = 0
    while True:
        m = _ENTRY_RE.search(text, pos)
        if m is None:
            break
        depth = 0
        i = m.end() - 1  # at '{'
        start = i + 1
        while i < len(text):
            if text[i] == '{':
                depth += 1
            elif text[i] == '}':
                depth -= 1
                if depth == 0:
                    break
            i += 1
        body = text[start:i]
        pos = i + 1
        specials = [_special(name, sbody)
                    for name, sbody in _SPECIAL_RE.findall(body)]
        f = _fields(_SPECIAL_RE.sub('', body))
        school = f.get('school') if isinstance(f.get('school'), str) else None
        entries[m.group(1)] = {
            'name': m.group(1),
            'school': school,
            'school_id': SCHOOL_IDS.get(school) if school else None,
            'base_ap': f.get('base_AP'),
            'k_ap': f.get('k_AP'),
            'base_ep': f.get('base_EP'),
            'k_ep': f.get('k_EP'),
            'aimed_cast': f.get('aimed_cast'),
            'rt_mode': f.get('rt_mode'),
            'enclosed_space': f.get('enclosed_space'),
            'radius_damage': f.get('radius_damage'),
            'time_apply': f.get('time_apply'),
            'speed_correcting': f.get('speed_correcting'),
            'play_mode': f.get('play_mode'),
            'source_y': f.get('source_y'),
            'destination_y': f.get('destination_y'),
            'need_trace': f.get('need_trace'),
            'ai_one_apply': f.get('ai_one_apply'),
            'type_flags': f.get('type_flags') or [],
            'specials': specials,
        }
    return entries


_CACHE: dict[str, dict[str, dict]] = {}


def load_magic_entries(pak_path: str | None = None) -> dict[str, dict]:
    """Entries from authoritative scripts.pak (cached per path)."""
    if pak_path is None:
        base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
        pak_path = os.path.join(base, 'scripts.pak')
    if pak_path not in _CACHE:
        text = Pak(pak_path).read('scripts\\magic.scr').decode('cp1251')
        _CACHE[pak_path] = parse_magic_scr(text)
    return _CACHE[pak_path]


def cast_costs(entry: dict, intel: int, skill17: int, school_skill: int,
               global_mode: bool = False, flags_f8: int = 0):
    """(ep_cost, ap_cost) for an entry, or None without cost fields."""
    if (entry.get('school_id') is None or entry.get('base_ep') is None
            or entry.get('base_ap') is None):
        return None
    return (
        spell_ep_cost(entry['base_ep'], entry['k_ep'], entry['school_id'],
                      school_skill, intel, skill17, global_mode, flags_f8),
        spell_ap_cost(entry['base_ap'], entry['k_ap'], entry['school_id'],
                      school_skill, intel, skill17, global_mode, flags_f8),
    )


# type_flags numeric bits (EXE FUN_004280c0 parser dispatch order:
# TARGET_ENEMY=1, TARGET_ALLY=2, HEALING=4, IS_WEAPON=8,
# IS_EFFECT=0x10). Bit meanings cross-checked: resolver zeroing on
# &2 (ALLY) and player heal-cast gate on &4 (FUN_1401a15c).
TYPE_FLAG_BITS = {
    'FMT_TARGET_ENEMY': 0x01,
    'FMT_TARGET_ALLY': 0x02,
    'FMT_HEALING': 0x04,
    'FMT_IS_WEAPON': 0x08,
    'FMT_IS_EFFECT': 0x10,
}


def type_flags_value(entry: dict) -> int:
    """Numeric +0x110 type_flags from parsed flag names."""
    value = 0
    for name in entry.get('type_flags') or ():
        value |= TYPE_FLAG_BITS.get(name, 0)
    return value


def player_first_heal_cast(entries, *, pool_ep, pool_ap, intel, skill17,
                           school_skills=None, global_mode=False,
                           flags_f8=0) -> dict:
    """FUN_1401a15c contained port: first affordable HEALING cast.

    Scans the actor spell list in order; entries without
    FMT_HEALING (type_flags bit2, +0x110 & 4) are skipped. The
    first entry whose EP/AP costs fit both pools wins: mask
    +0xf54 := 0x200, 0x42-dword action record copied to +0xd20
    (not modeled beyond the word count), EP debited unclamped
    (affordability pre-checked), AP clamped at 0. Trace hook
    FUN_1405cd34 and enqueue FUN_1401d750 are side calls, not
    modeled. school_skills maps school id -> caster skill value
    (native reads via cb64 getters); missing schools default 0.
    """
    skills = school_skills or {}
    for index, entry in enumerate(entries):
        if not type_flags_value(entry) & TYPE_FLAG_BITS['FMT_HEALING']:
            continue
        costs = cast_costs(entry, intel, skill17,
                           skills.get(entry.get('school_id'), 0),
                           global_mode, flags_f8)
        if costs is None:
            continue
        ep_cost, ap_cost = costs
        if ep_cost <= pool_ep and ap_cost <= pool_ap:
            return {'cast': True, 'index': index,
                    'entry': entry.get('name'),
                    'ep_cost': ep_cost, 'ap_cost': ap_cost,
                    'ep_after': pool_ep - ep_cost,
                    'ap_after': max(pool_ap - ap_cost, 0),
                    'mask': 0x200, 'record_words': 0x42}
    return {'cast': False, 'reason': 'no-affordable-healing-spell'}


def targeting_ok(entry: dict, target_kind, target_present=True):
    """Scr-field targeting gate: (ok, reason|None).

    Literal contract from the magic.scr fields only (runtime
    targeting consumption is unbound — evidence
    native-magic-targeting-flags.json is a static census):
    FMT_TARGET_ENEMY/FMT_TARGET_ALLY restrict the declared target
    kind; aimed_cast=1 requires an explicit target. target_kind
    None skips the kind check (legacy calls already chose pools).
    """
    if entry.get('aimed_cast') == 1 and not target_present:
        return False, 'needs-target'
    if target_kind is not None:
        flags = entry.get('type_flags') or []
        allowed = set()
        if 'FMT_TARGET_ENEMY' in flags:
            allowed.add('enemy')
        if 'FMT_TARGET_ALLY' in flags:
            allowed.add('ally')
        if target_kind not in allowed:
            return False, 'target-kind-mismatch'
    return True, None


def resolve_entry_cast(entry: dict, *, caster_ep, caster_ap, caster_life,
                       caster_life_max, target_life, target_energy,
                       intel, skill17, school_skill, global_mode=False,
                       flags_f8=0, caster_energy=None, caster_energy_max=None,
                       target_locked=False, target_kind=None,
                       target_present=True) -> dict:
    """Resolve one cast of a parsed entry through resolve_cast.

    Contained consumer join: entry cost fields -> affordability ->
    first special with a ported numeric idspec -> special_value
    amount -> resolve_cast (debit + arm). Fail-closed refusals
    (no writes implied): 'no-cost-fields' (weapon/no-school
    entries), 'unaffordable', 'no-ported-special' (no special with
    a resolved IDSPEC id), 'unknown-spec-flags' (SPECF names with
    no ported bit). Pools/stats stay explicit caller inputs, as in
    resolve_cast — EP/AP are runtime actor fields, not save state.
    """
    base = {'entry': entry.get('name')}
    costs = cast_costs(entry, intel, skill17, school_skill, global_mode,
                       flags_f8)
    if costs is None:
        return {'cast': False, 'reason': 'no-cost-fields', **base}
    ep_cost, ap_cost = costs
    priced = {'ep_cost': ep_cost, 'ap_cost': ap_cost}
    if ep_cost > caster_ep or ap_cost > caster_ap:
        return {'cast': False, 'reason': 'unaffordable', **base, **priced}
    ok, reason = targeting_ok(entry, target_kind, target_present)
    if not ok:
        return {'cast': False, 'reason': reason, **base, **priced}
    special = next((s for s in entry.get('specials') or ()
                    if s.get('idspec_id') is not None), None)
    if special is None:
        return {'cast': False, 'reason': 'no-ported-special', **base,
                **priced}
    if special.get('flags') is None:
        return {'cast': False, 'reason': 'unknown-spec-flags', **base,
                **priced, 'unknown_flags': special.get('unknown_flags') or []}
    amount = special_value(special['base_value'], special['k_value'],
                           spell_scale(intel, skill17))
    result = resolve_cast(
        caster_ep=caster_ep, caster_ap=caster_ap, caster_life=caster_life,
        caster_life_max=caster_life_max, caster_energy=caster_energy,
        caster_energy_max=caster_energy_max, target_life=target_life,
        target_energy=target_energy, target_locked=target_locked,
        base_ep=entry['base_ep'], k_ep=entry['k_ep'], base_ap=entry['base_ap'],
        k_ap=entry['k_ap'], school=entry['school_id'],
        school_skill=school_skill, intel=intel, skill17=skill17,
        global_mode=global_mode, flags_f8=flags_f8,
        idspec=special['idspec_id'], amount=amount, flags=special['flags'])
    if result is None:  # affordability re-check inside resolve_cast
        return {'cast': False, 'reason': 'unaffordable', **base, **priced}
    return {'cast': True, 'idspec': special['idspec'], **base, **result}
