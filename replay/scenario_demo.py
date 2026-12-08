"""Playable-scenario demo: chain -> trip -> fight -> loot, headless.

Wires the confirmed ports into one scripted run: the placed-terminal
full chain (gw0->4, bow+arrows granted), the l1_3->l1_2 trip plan
(west exit -> arrival -> Gryn -> oracle prices), then the combat sim
seeded fight (Ilon vs hero+Zem). Victory loots arrows into the
chain owner. All inputs are packaged saves + recorded chains; no
live game, no RNG beyond the sim seed.
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from automation.host_paths import resolve_host_path
from replay.chain_runner import play_weapon_chain
from replay.combat_sim import simulate_battle
from replay.date_epoch import days_from_beginning
from replay.diary_blocks import diary_chunk, logical_records, walk_blocks
from replay.hero_record import read_hero_sheet
from replay.recipes import load_recipes
from replay.rest_advance import advance_rest
from replay.shop_oracle import gryn_lv1_oracle
from replay.spellbook import known_spells
from replay.xp_level import level_threshold, xp_to_level
from save_reader import load_world

LOOT_ARROWS = 30  # [INFERENCE] victory loot size; native loot unobserved.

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
    buf = open(str(resolve_host_path('authoritative_zlato2') / 'Saves'
                   / 'slot1.sav'), 'rb').read()
    return read_hero_sheet(load_world(buf)[1])


def play_demo(seed: int = 1) -> dict:
    """Chain then fight; returns {gw, bow, arrows, victory, rounds}."""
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
    fight = simulate_battle(seed=seed)
    victory = fight['outcome'] == 'victory'
    arrows = sum(amount for ref, amount in items if ref == 919)
    if victory:
        arrow = next(item for item in owner.items
                     if item.item_reference == 919)
        owner = dataclasses.replace(
            owner, items=owner.items + (dataclasses.replace(arrow, amount=LOOT_ARROWS),))
        arrows = sum(item.amount for item in owner.items
                     if item.item_reference == 919)
    oracle = gryn_lv1_oracle()
    knife = next(row for row in oracle if row['uid'] == 620)
    rested = advance_rest(21, 5)
    days = days_from_beginning(1125, 9, 11)
    owned = {ref for ref, _ in items}
    craftable = sum(1 for recipe in load_recipes().values()
                    if set(recipe['inputs']) <= owned)
    journal = walk_blocks(diary_chunk(1))
    records = logical_records(journal)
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
            'knife_price': knife['price'],
            'rested': rested,
            'days': days,
            'craftable': craftable,
            'journal_groups': journal['count'],
            'journal_records': sum(1 for rec in records
                                   if rec['size'] == 22),
            'spells': [s['tech'] for s in known_spells(_cergx_sheet())],
            'victory': victory,
            'rounds': fight['rounds'],
            'loot_arrows': arrows}


if __name__ == '__main__':
    print(play_demo())
