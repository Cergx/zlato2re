"""Shop price oracle for the Gryn live trip, headless port.

Joins inv008 lv1-reachable weapon rows (min_level <= 1, Vertas lv1)
to uid (item_labels) to .itm price (item_stats): 51 rows. The live
trip confirms panel price == oracle price per item (markup unknown,
expected 1.0x). Candidate formula inputs (all unconfirmed; no trade
skill among the 16 SKILL_*): level bands, REPUTATION, fame, luck.
Stock presence is RNG (chance 50), so absence proves nothing; only
shown prices confirm.
"""
from __future__ import annotations

from replay.item_labels import load_item_labels
from replay.item_stats import load_item_stats
from replay.merchant_stock import load_merchant_stock

WEAPON_PREFIXES = ('SWR', 'BOW', 'AXE', 'SPR', 'CLU', 'DAG', 'ARW', 'BLT')


def gryn_lv1_oracle() -> list[dict]:
    """lv1 weapon rows with uid + oracle price, sorted by tech."""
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
                       'price': load_item_stats(uid)['price'],
                       'qty': (row['nums']['min_qty'],
                               row['nums']['max_qty'])})
    return sorted(oracle, key=lambda entry: entry['tech'])
