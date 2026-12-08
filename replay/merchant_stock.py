"""Merchant stock (.inv) loader, headless port.

The placed person's `inventory_reference` stem resolves to
`scripts\\inventory\\<stem>.inv` in scripts.pak. Parsing reuses
replay/inv_reader.parse_inv (ONE convention); columns are the native
five-column form (min_level, max_level, chance, min_qty, max_qty).
Labels join via replay/item_labels by tech id.
"""
from __future__ import annotations

import os

from automation.host_paths import resolve_host_path
from replay.inv_reader import parse_inv
from replay.pak_reader import Pak

COLUMNS = ('min_level', 'max_level', 'chance', 'min_qty', 'max_qty')


def load_merchant_stock(stem: str) -> dict:
    """Parse one .inv stock table by inventory-reference stem."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    raw = Pak(os.path.join(base, 'scripts.pak')).read(
        'scripts\\inventory\\%s.inv' % stem)
    resource = parse_inv(raw)
    rows = [{'tech': item['id'],
             'nums': dict(zip(COLUMNS, item['nums']))} for item in
            resource['items']]
    return {'stem': stem, 'header': resource['header'], 'rows': rows}
