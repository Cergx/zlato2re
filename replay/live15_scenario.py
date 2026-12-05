"""Headless replay of the live15 two-action Ilon-on-hero fight.

Action 1 (mask 0x100) takes the observed early exit: the event gains the
0x4 mark with a zero value and no LIFE changes. The P/Q decision itself
is pinned by the fixture, not ported here.
Action 2 (mask 0x40) runs the ported arithmetic: defense factor, damage
after defense, and the attacker's LIFE steal.

Target and turn selection are out of scope: both actions are fixed.

    python -m replay.live15_scenario
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from replay.physical_damage import (life_steal_bonus,
                                    physical_damage_after_defense,
                                    physical_defense_factor)

FIXTURE = ROOT / 'tests/fixtures/live15_two_actions.json'


def run(fixture_path=FIXTURE):
    fix = json.loads(Path(fixture_path).read_text(encoding='utf-8'))
    lives = {int(k): v['life'] for k, v in fix['fighters'].items()}
    first, second = fix['actions']

    src, tgt, mask = first['input'][0], first['input'][1], first['input'][2]
    assert (first['p_test']['eax'], first['p_test']['zf']) == (0, True), first['p_test']
    assert first['branch'] == ['BRANCH_E'], first['branch']
    early = [src, tgt, mask | 0x4, 0, 0]
    assert early == first['output'], (early, first['output'])
    assert lives == {int(k): v for k, v in first['lives_after'].items()}, lives

    factor = physical_defense_factor(second['stat6'], second['base_stat'],
                                     [tuple(r) for r in second['rows']])
    steal = life_steal_bonus(second['steal_skill'], lives[1])
    damage = physical_damage_after_defense(second['draw'], factor.percent, steal)
    assert damage.total == second['output'][3], (damage, second['output'])
    lives[1] -= damage.total
    lives[3] += steal
    assert lives == {int(k): v for k, v in second['lives_after'].items()}, lives
    return {'action1': {'output': early},
            'action2': {'factor': factor.percent, 'steal': steal,
                        'damage': damage.total, 'lives': dict(lives)}}


def main():
    summary = run()
    second = summary['action2']
    print(f"LIVE15_SCENARIO_PASS: early-exit no-damage ok; factor hit "
          f"damage={second['damage']} steal={second['steal']} "
          f"hero=54->{second['lives'][1]} ilon=48->{second['lives'][3]}")


if __name__ == '__main__':
    main()
