"""Bounded reconstruction of the native trade-unit-price calculation.

This models prices for an already materialized item instance. It does not
invent merchant stock, item effects, current hero state, or an offer. Python
binary64 is not the native x87 execution environment; only the captured
whole-number modifier example is qualified end-to-end here. Other fractional
rounding edges remain an explicit limitation.
"""
from __future__ import annotations

import math
import os
import re

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak

_VALUE_FLAGS = (0x40, 0x80, 0x100)
_TIME_FLAGS = (0x01, 0x02, 0x04, 0x08, 0x10, 0x20)


class TradePriceError(ValueError):
    """The packaged special-price source is absent or malformed."""


def parse_special_price_table(source: str) -> dict[int, dict[str, tuple[float, ...]]]:
    """Read value/time price coefficients from ``specials.scr`` in ID order."""
    table = {}
    pattern = re.compile(r"\bspecial_desc\s+\S+(?:\s+random_sign)?\s*\{([\s\S]*?)\}", re.I)
    for match in pattern.finditer(source):
        rows = [line.split() for line in re.sub(r"//.*$", "", match[1], flags=re.M).splitlines()
                if line.strip()]
        if len(rows) < len(_VALUE_FLAGS) + len(_TIME_FLAGS):
            raise TradePriceError('incomplete special price definition')
        try:
            prices = tuple(float(row[-1]) for row in rows[:len(_VALUE_FLAGS) + len(_TIME_FLAGS)])
        except (ValueError, IndexError) as exc:
            raise TradePriceError('non-numeric special price coefficient') from exc
        if not all(math.isfinite(value) for value in prices):
            raise TradePriceError('non-finite special price coefficient')
        table[len(table)] = {'value': prices[:len(_VALUE_FLAGS)],
                             'time': prices[len(_VALUE_FLAGS):]}
    if not table:
        raise TradePriceError('special price source has no definitions')
    return table


def load_special_price_table() -> dict[int, dict[str, tuple[float, ...]]]:
    """Load and parse the protected packaged ``specials.scr`` source."""
    data = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    source = Pak(os.path.join(data, 'scripts.pak')).read(
        'scripts\\item_class_specials\\specials.scr').decode('cp1251')
    return parse_special_price_table(source)


def special_price_contribution(effect: dict, table: dict[int, dict]) -> float:
    """Price adjustment for one materialized [id, amount, flags, duration] effect."""
    definition = table.get(effect['special_id'])
    if definition is None:
        return 0
    try:
        value_index = _VALUE_FLAGS.index(effect['flags'] & 0x1C0)
        time_index = _TIME_FLAGS.index(effect['flags'] & 0x3F)
    except ValueError:
        return 0
    return effect['amount'] * definition['value'][value_index] * definition['time'][time_index]


def native_trade_price_multiplier(alchemy_skill: int, addon_mode: bool,
                                  special_perks: int) -> float:
    """Client.dll price multiplier; add-on perk transforms apply only in add-on mode."""
    multiplier = 2.5 - 0.1 * alchemy_skill
    if addon_mode:
        if special_perks & 0x10:
            multiplier = 1 + 0.75 * (multiplier - 1)
        if special_perks & 0x400:
            multiplier = 1 + 0.85 * (multiplier - 1)
    return max(1, multiplier)


def native_durability_price_factor(durability: int) -> float:
    """Client.dll durability coefficient for the native 0..100 range."""
    return 0.75 + 0.0025 * max(0, min(100, durability))


def native_trade_unit_price(base_price: int, contributions, direction: str,
                            multiplier: float, durability: int = 100,
                            currency: bool = False) -> int:
    """Truncating per-effect unit price from Client.dll 0x1206e967..0x1206ec49.

    Sell divides by the multiplier (live-measured 44 for base 112 at
    multiplier 2.5, gryn-sell-quote-20261212.md); the decompiler's
    apparent 0.75 inversion numerator is a symbol-alias artifact.
    """
    if direction not in ('buy', 'sell'):
        raise TradePriceError('direction must be buy or sell')
    if currency:
        return 1
    durable = math.trunc(base_price * native_durability_price_factor(durability))
    adjusted = durable
    for contribution in contributions:
        adjusted = math.trunc(adjusted + contribution)
    adjusted = max(adjusted, math.trunc(durable / 3))
    price = adjusted * multiplier if direction == 'buy' else adjusted / multiplier
    return max(1, math.trunc(price))
