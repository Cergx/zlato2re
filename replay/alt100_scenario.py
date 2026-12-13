"""Headless 0x100 scenario: defense-early preserves state, two hits share one pool.

Runs the ported chain end to end from a fixture: a defense-early keeps
LIFE and the +0x1500 pool untouched, then two distributed hits of 9
spend the same pool 5 -> 1 -> 0 while LIFE falls 54 -> 49 -> 41. The
per-action route models the unported 0x88 distribution gate; the 0x400
branch check stays in place.
"""
from __future__ import annotations

if not __debug__:
    raise RuntimeError(
        "0x100 harness requires assertions enabled; run Python without -O"
    )


import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from replay.alt_factor import alt_full_strike
from replay.combat_state import (CombatState, Fighter, apply_alt_direct_hit,
                                 apply_alt_distributed_hit)

FIXTURE = ROOT / 'tests/fixtures/alt100_two_hits.json'


def run(fixture_path=FIXTURE):
    fix = json.loads(Path(fixture_path).read_text(encoding='utf-8'))
    state = CombatState({int(k): Fighter(int(k), v['name'], v['life'])
                         for k, v in fix['fighters'].items()})
    tgt = fix['tgt']
    pool = fix['pool']
    for action in fix['actions']:
        out = alt_full_strike(fix['src'], tgt, fix['tail'], action['range'],
                              draw_rng=action['draw_rng'],
                              crit_bundle=action['crit'],
                              hit_config=action['hit_config'],
                              defense_bundle=action['defense'],
                              factor_bundle=action['factor'],
                              damage_bundle=action['damage'])
        exp = action['expect']
        assert (out.status, out.event) == (exp['status'], exp['event']), (action['name'], out)
        if out.event is not None and action['route'] == 'distributed' and out.event[2] & 0x400:
            res = apply_alt_distributed_hit(state, tgt, out.event[3],
                                            pool_avail=pool,
                                            life_base=state.fighter(tgt).life)
            pool = res['pool_after']
        elif out.event is not None:
            apply_alt_direct_hit(state, out.event)
        assert state.fighter(tgt).life == exp['life'], (action['name'], state)
        assert pool == exp['pool'], (action['name'], pool)
    return {'life': state.fighter(tgt).life, 'pool': pool}


def main():
    summary = run()
    print(f"ALT100_SCENARIO_PASS: defense-early preserves 54/5; two "
          f"distributed 9s share the pool to "
          f"life={summary['life']} pool={summary['pool']}")


if __name__ == '__main__':
    main()
