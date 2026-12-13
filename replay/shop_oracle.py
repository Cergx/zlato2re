"""Packaged base prices for Gryn's level-one weapon candidates.

Joins the authored inventory list to item templates. It does not read the
merchant's current stock or quote a trade; native valuation uses live item
and hero fields that are not supplied by this list.
"""
from __future__ import annotations

from replay.item_labels import load_item_labels
from replay.item_stats import load_item_stats
from replay.merchant_stock import load_merchant_stock

WEAPON_PREFIXES = ('SWR', 'BOW', 'AXE', 'SPR', 'CLU', 'DAG', 'ARW', 'BLT')


def gryn_lv1_oracle() -> list[dict]:
    """Return candidate weapon rows with template base prices, sorted by tech."""
    stock = load_merchant_stock('inv008_weapon_trader')
    labels = load_item_labels()
    by_tech = {entry['tech']: uid for uid, entry in labels.items()}
    oracle = []
    for row in stock['rows']:
        tech = row['tech']
        if row['nums']['min_level'] > 1 or tech == 'MON_1_0_1':
            continue
        if tech.split('_')[0] not in WEAPON_PREFIXES:
            continue
        uid = by_tech.get(tech)
        oracle.append({'tech': tech, 'uid': uid,
                       'base_price': load_item_stats(uid)['price'],
                       'qty': (row['nums']['min_qty'],
                               row['nums']['max_qty'])})
    return sorted(oracle, key=lambda entry: entry['tech'])
