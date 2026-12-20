"""Headless scenario projection: chain -> trip plan -> simulated fight.

Wires the confirmed ports into one scripted view: the placed-terminal
full chain (gw0->4, bow+arrows granted), an l1_3->l1_2 route plan,
nominal rest/calendar/diary metrics, a packaged item base price, and a
seeded combat simulation. This does not execute travel, trade, combat,
or loot in the live game. Hero ammunition comes from the post-chain
inventory; the battle's Zemfira bolt stack remains a simulation input.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from automation.host_paths import resolve_host_path
from replay.chain_runner import play_weapon_chain
from replay.combat_sim import ARROW_UIDS, combat_sfx_keys, simulate_battle
from replay.date_epoch import days_from_beginning
from replay.diary_blocks import diary_chunk, logical_records, walk_blocks
from replay.hero_record import read_hero_sheet
from replay.recipes import load_recipes
from replay.rest_advance import REST_HOUR_CHOICES, advance_rest
from replay.shop_oracle import gryn_lv1_oracle
from replay.hero_card import hero_card
from replay.magic_cost import SCHOOL_RESIST_GETTERS
from replay.magic_entries import load_magic_entries, resolve_entry_cast
from replay.spellbook import known_spells
from replay.xp_level import level_threshold, xp_to_level
from save_reader import load_hero_root_pools, load_world


TRIP = {'exit': ('tg_exit_L1_2.scr', (-1, 2933)),
        'arrival': ('L1_2_e_L1_3', (309, 51)),
        'gryn': (238, 266)}
# Spaces: exit is .lvl TDSC pixels; arrival/gryn are SEF units.
# TRIP_PX converts the SEF legs via PERSON_UNIT (12, 9), verified
# live (Kotar sef (284,68) -> px (3408,612) lands on his desk).
TRIP_PX = {'arrival_px': (309 * 12, 51 * 9),
           'gryn_px': (238 * 12, 266 * 9)}
# Svetlograd lane waypoints (TDSC-px, live passes 48-49): from the
# chapel skirt S along x~3000 (clear of the chapel door trigger
# and the market tents) into the tannery yard NW gap by the forge.
TRIP_LANE = [(3053, 1564), (3000, 1800), (2950, 2100), (2856, 2394)]
# Temple re-walk legs (TDSC-px, live passes 54-58): Kotar desk
# through the office door, W along the corridor, arch to the
# barracks, grand hall crossed WESTWARD to the deck head
# (the mosaic SW is railings), down the deck to the landing.
TRIP_TEMPLE = [(3408, 612), (3265, 680), (3100, 780), (2900, 850),
               (2400, 1200), (1900, 1400), (1450, 1750),
               (1200, 2300), (950, 2650), (700, 2900)]


def _cergx_sheet():
    path = resolve_host_path('authoritative_zlato2') / 'Saves' / 'slot1.sav'
    with open(path, 'rb') as stream:
        buf = stream.read()
    return read_hero_sheet(load_world(buf)[1])


def spell_cast_projection(pools, intel, skill17, skills,
                          entry_key='dark_boiling_blood'):
    """Contained cast projection: one spellbook entry self-cast.

    ``pools`` is the save_reader (life, ep, ap) triple; the caster
    targets himself (native self-sacrifice shape). The entry's
    school skill is skills[SCHOOL_RESIST_GETTERS[school][1]]
    (stat idx equals SCHOOL_SKILL[school] per magic_cost census;
    DARK 5 -> 3, preserving the legacy dark_boiling_blood pin).
    Returns the resolve_entry_cast outcome subset consumed by the
    demo dict and the viewer cast button; fail-closed refusals
    (unaffordable, missing-factor-pct, ...) pass through.
    """
    life, ep, ap = pools
    entry = load_magic_entries()[entry_key]
    _getter = SCHOOL_RESIST_GETTERS.get(entry.get('school_id') or 0)
    school_skill = skills[_getter[1]] if _getter else 0
    cast = resolve_entry_cast(
        entry,
        caster_ep=ep, caster_ap=ap, caster_life=life,
        caster_life_max=life, target_life=life, target_energy=ep,
        intel=intel, skill17=skill17, school_skill=school_skill,
        # Deterministic projection: native draws _rand() per cast
        # (f980 head range decode); draw 0 pins the lo endpoint.
        amount_draw=0)
    return {k: cast.get(k) for k in (
        'cast', 'reason', 'idspec', 'ep_cost', 'ap_cost', 'delta',
        'caster_ep', 'caster_ap', 'target_life', 'effect_row', 'side_row',
        'result_flags')}


def play_demo(seed: int = 1, *, rest_hours: int = 1) -> dict:
    """Chain then simulate a fight; project the selected rest duration."""
    rested = advance_rest(21, 5, hours=rest_hours)
    xp = []
    session = play_weapon_chain(sink=xp.append)
    xp_total = sum(cmd.get('amount', 0) for view in xp
                   for cmd in (view or {}).get('deferred_commands') or ()
                   if cmd.get('command_id') == 0x04000005)
    # slot0 Vertas starts at XP 0 (hero_card); the chain grant applies once.
    level = xp_to_level(int(xp_total))
    xp_next = level_threshold(level + 1) - int(xp_total)
    owner = session.hero_owner.current_owner
    items = [(item.item_reference, item.amount) for item in owner.items]
    hero_ammo = tuple((ref, amount) for ref, amount in items
                      if ref in ARROW_UIDS)
    arrows_before = sum(amount for _, amount in hero_ammo)
    fight = simulate_battle(seed=seed, hero_ammo=hero_ammo)
    victory = fight['outcome'] == 'victory'
    # Every non-refused hero shot spends one arrow, even if it misses.
    arrows_spent = sum(
        1 for event in fight['events']
        if event.get('src') == 'hero' and 'refused' not in event)
    arrows_remaining = arrows_before - arrows_spent
    from replay.pak_reader import Pak
    sounds_pak = Pak(str(resolve_host_path('authoritative_zlato2') / 'Data'
                         / 'sounds.pak'))
    battle_events = combat_sfx_keys(sounds_pak, fight, {'hero': 'hero'})
    oracle = gryn_lv1_oracle()
    knife = next(row for row in oracle if row['uid'] == 620)
    days = days_from_beginning(1125, 9, 11)
    owned = {ref for ref, _ in items}
    craftable = sum(1 for recipe in load_recipes().values()
                    if set(recipe['inputs']) <= owned)
    journal = walk_blocks(diary_chunk(1))
    records = logical_records(journal)
    # Contained cast consumer: Cergx casts dark_boiling_blood on
    # himself through resolve_entry_cast with slot1 sheet/root
    # pools bound (HEALTH_CURRENT arm; delta 20 at LIFE 80 is the
    # live-verified pin from the resolver unit tests).
    _buf = (resolve_host_path('authoritative_zlato2') / 'Saves'
            / 'slot1.sav').read_bytes()
    _world = load_world(_buf)[1]
    _card = hero_card(_world)
    spell_cast = spell_cast_projection(
        load_hero_root_pools(_world), _card['effective_stats'][4],
        _card['skills'][17], _card['skills'])
    return {'gw': session.committed['L1_Svetlograd_n1_GetWeapon'],
            'bow': (713, 1) in items,
            'arrows': (919, 50) in items,
            'xp': xp_total,
            'level': level,
            'xp_next': xp_next,
            'trip': dict(TRIP),
            'trip_px': dict(TRIP_PX),
            'trip_lane': list(TRIP_LANE),
            'trip_temple': list(TRIP_TEMPLE),
            'knife_base_price': knife['base_price'],
            'rested': rested,
            'days': days,
            'craftable': craftable,
            'journal_groups': journal['count'],
            'journal_records': sum(1 for rec in records
                                   if rec['size'] == 22),
            'spells': [s['tech'] for s in known_spells(_cergx_sheet())],
            'spell_cast': spell_cast,
            'victory': victory,
            'battle_events': battle_events,
            'rounds': fight['rounds'],
            'arrows_before': arrows_before,
            'arrows_spent': arrows_spent,
            'arrows_remaining': arrows_remaining}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--rest-hours', type=int, choices=REST_HOUR_CHOICES,
                        default=1, help='hours to project from the rest panel')
    parser.add_argument('--sfx', action='store_true',
                        help='play the first resolved battle sfx via DARE')
    args = parser.parse_args()
    demo = play_demo(rest_hours=args.rest_hours)
    print(demo)
    if args.sfx:
        key = next((e['sfx'][0] for e in demo['battle_events'] if e['sfx']),
                   None)
        if key is None:
            print('sfx: no resolved battle key')
        else:
            from replay.dare_audio import DareAudioBackend
            from replay.pak_reader import Pak
            backend = DareAudioBackend(
                Pak(str(resolve_host_path('authoritative_zlato2') / 'Data'
                        / 'sounds.pak')))
            try:
                backend.play_sample_ref(key)
                print('sfx played:', key)
            finally:
                backend.close()
