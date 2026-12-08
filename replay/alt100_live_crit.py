"""Headless 0x100 live-CRIT regression: Ilon->Cergx for 42, direct LIFE.

Replays the live-formula26 call 3 chain stage by stage from the
fixture: P pass, range bounds and f32 terms, base draw, CRIT,
no-defense, factor argument and percent, damage base
and total, output event, then the direct LIFE application with
an untouched pool. P/crit/def draws are outcome-consistent
boundary draws (native draws unsampled); crit_mult 1.8 is
outcome-consistent (0x1400bbf4 unsampled); addend +1 stays an observed input.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from replay.alt_factor import (alt_branch_factor, alt_branch_range,
                               alt_crit_defense, alt_full_strike,
                               alt_ranged_draw)
from replay.calc_gate import p_roll
from replay.combat_state import (CombatState, Fighter, apply_alt_direct_hit)
from replay.physical_damage import physical_damage_after_defense

FIXTURE = ROOT / 'tests/fixtures/alt100_live_crit.json'


def f32bits(value: float) -> int:
    return struct.unpack('<I', struct.pack('<f', value))[0]


def run(fixture_path=FIXTURE):
    fix = json.loads(Path(fixture_path).read_text(encoding='utf-8'))
    assert p_roll(fix['p']['prob'], fix['p']['draw']) is fix['p']['expect_pass']
    r = fix['range']
    rng = alt_branch_range(r['handle'], tuple(r['row_fields']), v2c=r['v2c'],
                           f94=r['f94'], g7c8=r['g7c8'], mod_lo=r['mod_lo'],
                           mod_hi=r['mod_hi'])
    exp = fix['expect_range']
    assert (rng.ok, rng.low, rng.high) == (exp['ok'], exp['low'], exp['high']), rng
    assert f32bits(rng.term_lo) == exp['term_lo_bits'], rng.term_lo
    assert f32bits(rng.term_hi) == exp['term_hi_bits'], rng.term_hi
    draw = alt_ranged_draw(rng.low, rng.high, fix['draw_rng'])
    assert draw == fix['expect_draw'], draw
    strike = alt_crit_defense(draw, hit_config=fix['hit_config'],
                              **fix['crit'], **fix['defense'])
    exp = fix['expect_strike']
    assert (strike.value, strike.crit, strike.early) == (
        exp['value'], exp['crit'], exp['early']), strike
    f = fix['factor']
    factor = alt_branch_factor(f['skill6'], f['stat5a8'],
                               [tuple(row) for row in f['rows']],
                               f['modifier_result'])
    exp = fix['expect_factor']
    assert f32bits(factor.argument) == exp['argument_bits'], factor.argument
    assert factor.percent == exp['percent'], factor
    d = fix['damage']
    # NOTE live-hit passes draw here (== strike.value without crit); the crit
    # path must feed the multiplied strike value like alt_full_strike does.
    damage = physical_damage_after_defense(strike.value, factor.percent,
                                           addend=d['addend'],
                                           hit_config_8c=d['hit_config_8c'],
                                           dfe8_flags=d['dfe8_flags'])
    exp = fix['expect_damage']
    assert f32bits(damage.argument) == exp['argument_bits'], damage.argument
    assert (damage.rounded_base, damage.total) == (
        exp['rounded'], exp['total']), damage
    out = alt_full_strike(fix['src'], fix['tgt'], fix['tail'], fix['range'],
                          draw_rng=fix['draw_rng'], crit_bundle=fix['crit'],
                          hit_config=fix['hit_config'],
                          defense_bundle=fix['defense'],
                          factor_bundle=fix['factor'],
                          damage_bundle=fix['damage'])
    exp = fix['expect']
    assert (out.status, out.event, out.crit,
            out.percent) == (exp['status'], exp['event'], True,
                             exp['percent']), out
    state = CombatState({int(k): Fighter(int(k), v['name'], v['life'])
                         for k, v in fix['fighters'].items()})
    assert fix['route'] == 'direct'
    apply_alt_direct_hit(state, out.event)
    assert state.fighter(fix['tgt']).life == exp['life'], state
    assert fix['pool'] == exp['pool']
    return {'life': state.fighter(fix['tgt']).life, 'pool': fix['pool']}


def main():
    summary = run()
    print(f"ALT100_LIVE_CRIT_PASS: Ilon->Cergx 42 direct, "
          f"life={summary['life']} pool={summary['pool']}")


if __name__ == '__main__':
    main()
