"""Headless replay of the live15 two-action Ilon-on-hero fight.

Action 1 (mask 0x100) takes the observed early exit: the event gains the
0x4 mark with a zero value and no LIFE changes. The P/Q decision itself
is pinned by the fixture, not ported here.
Action 2 (mask 0x40) runs the shared combat-state handler: defense
factor, damage after defense, and the attacker's LIFE steal clamped to
maximum LIFE. Target and turn selection are out of scope.

A synthetic clamp control follows the replay: at 49/50 LIFE with a
computed steal of 3 the attacker gains only 1 while the target still
takes the full 17 damage.

    python -m replay.live15_scenario
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from replay.calc_gate import (decide_call, observed_branch, p_roll,
                              percent_to_prob, precheck_outcome,
                              precheck_percent)
from replay.combat_state import (CombatState, Fighter, apply_early_exit,
                                 apply_factor_hit, apply_precheck_trigger)

FIXTURE = ROOT / 'tests/fixtures/live15_two_actions.json'


def run(fixture_path=FIXTURE):
    fix = json.loads(Path(fixture_path).read_text(encoding='utf-8'))
    state = CombatState({int(k): Fighter(int(k), v['name'], v['life'],
                                         v.get('max_life'), v.get('ap'))
                         for k, v in fix['fighters'].items()})
    first, second = fix['actions']

    src, tgt, mask = first['input'][0], first['input'][1], first['input'][2]
    gate = observed_branch(first['p_test'], first['branch'])
    assert gate == {'outcome': 'early', 'via': 'P', 'observed': True}, gate
    early = apply_early_exit(state, src, tgt, mask)
    assert early == first['output'], (early, first['output'])
    lives = {k: f.life for k, f in state.fighters.items()}
    assert lives == {int(k): v for k, v in first['lives_after'].items()}, lives

    hit = apply_factor_hit(state, second['input'][0], second['input'][1],
                           draw=second['draw'], stat6=second['stat6'],
                           base_stat=second['base_stat'],
                           rows=[tuple(r) for r in second['rows']],
                           steal_skill=second['steal_skill'])
    assert hit['damage'] == second['output'][3], (hit, second['output'])
    lives = {k: f.life for k, f in state.fighters.items()}
    assert lives == {int(k): v for k, v in second['lives_after'].items()}, lives
    return {'action1': {'output': early},
            'action2': {'factor': hit['factor'], 'steal': hit['steal'],
                        'damage': hit['damage'], 'lives': dict(lives)}}


def synthetic_clamp_control():
    """Synthetic: steal clamped at maximum LIFE, damage untouched."""
    state = CombatState({1: Fighter(1, 'Cergx', 54, None),
                         3: Fighter(3, 'Ilon', 49, 50)})
    hit = apply_factor_hit(state, 3, 1, draw=20, stat6=1, base_stat=15,
                           rows=[(97, 18), (100, 23), (95, 29)], steal_skill=15)
    assert hit['damage'] == 17, hit
    assert hit['steal'] == 3 and hit['gained'] == 1, hit
    assert (state.fighter(1).life, state.fighter(3).life) == (37, 50), state
    return hit


def synthetic_precheck_control():
    """Synthetic: 0x8 trigger zeroes source AP and marks the bit, LIFE kept."""
    state = CombatState({1: Fighter(1, 'Cergx', 54, None, 38),
                         3: Fighter(3, 'Ilon', 48, None, 38)})
    percent = precheck_percent(4, 5.0)
    assert percent == 5, percent
    gate = precheck_outcome(hit_config=0, prob=percent_to_prob(percent), draw=0)
    assert gate == {'outcome': 'early', 'via': 'precheck-0x8'}, gate
    bit = apply_precheck_trigger(state, 3)
    assert bit == 0x8 and state.fighter(3).ap == 0, (bit, state)
    assert (state.fighter(1).life, state.fighter(3).life) == (54, 48), state
    assert precheck_outcome(hit_config=7, prob=0.5, draw=0) == {'outcome': 'pass'}
    assert decide_call(0.22, 7208, 0, 64)['branch'] == 'factor-0x40'
    zero = precheck_percent(5)
    assert zero == 0 and p_roll(percent_to_prob(zero), None) is False, zero
    return gate


def main():
    summary = run()
    second = summary['action2']
    print(f"LIVE15_SCENARIO_PASS: early-exit no-damage ok; factor hit "
          f"damage={second['damage']} steal={second['steal']} "
          f"hero=54->{second['lives'][1]} ilon=48->{second['lives'][3]}")
    synthetic_clamp_control()
    print('CLAMP_CONTROL_PASS [synthetic]: steal 3 at 49/50 gains 1, damage stays 17')
    synthetic_precheck_control()
    print('PRECHECK_CONTROL_PASS [synthetic]: 0x8 zeroes source AP, LIFE kept, pass reaches R/P/Q')


if __name__ == '__main__':
    main()
