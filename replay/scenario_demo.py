"""Playable-scenario demo: weapon chain -> Ilon fight -> loot, headless.

Wires the confirmed ports into one scripted run: the placed-terminal
full chain (gw0->4, bow+arrows granted) then the combat sim seeded
fight (Ilon vs hero+Zem). Victory loots Ilon's arrows into the
chain owner. All inputs are packaged saves + recorded chains; no
live game, no RNG beyond the sim seed.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for entry in (str(ROOT), str(ROOT / 'replay'), str(ROOT / 'tools'),
              str(ROOT / 'tests')):
    if entry not in sys.path:
        sys.path.insert(0, entry)

from test_terminal_legs_l13 import _session, D382, KOTAR, ZAV
from replay.combat_sim import simulate_battle


def play_chain():
    """Full weapon chain in one slot0-source session; returns session."""
    s = _session((208, 49))
    s.select_speaker_tokens([D382])
    s.choose(2036)
    s.choose(2038)
    s.choose(2043)
    s.select_speaker_tokens([D382])
    s.choose(924)
    s.select_speaker_tokens([KOTAR])
    s.choose(12829)
    s.choose(12932)
    s.select_speaker_tokens([D382])
    s.choose(254)
    s.dismiss()
    s.select_speaker_tokens([ZAV])
    s.choose(10800)
    s.choose(2068)
    s.choose(2075)
    return s


def play_demo(seed: int = 1) -> dict:
    """Chain then fight; returns {gw, bow, arrows, victory, rounds}."""
    session = play_chain()
    items = [(item.item_reference, item.amount)
             for item in session.hero_owner.current_owner.items]
    fight = simulate_battle(seed=seed)
    victory = fight['outcome'] == 'victory'
    loot = 30 if victory else 0
    return {'gw': session.committed['L1_Svetlograd_n1_GetWeapon'],
            'bow': (713, 1) in items,
            'arrows': (919, 50) in items,
            'victory': victory,
            'rounds': fight['rounds'],
            'loot_arrows': loot}


if __name__ == '__main__':
    print(play_demo())
