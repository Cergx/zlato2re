"""GoldenLand 2 trader/chest inventory (.inv) reader.

Line grammar (measured on inv008_weapon_trader.inv, 238 files):
  header scalars:  `regenerate_chance 75` (bare key + ints)
  native five-column row: `item "ID" min_level max_level chance_percent min_qty max_qty`
  `//` comments pass through, including commented-out `//item` rows.
  Integer tokens only; native fractional parsing and general random generation
  are not implemented here. Four/six-column resource rows remain raw records.
"""
from __future__ import annotations

import re

HEADER_RE = re.compile(r'([A-Za-z_]+)\s+(-?\d+(?:\s+-?\d+)*)')
ITEM_RE = re.compile(r'item\s+"([^"]+)"((?:\s+-?\d+){4,6})')
def parse_inv(data: bytes) -> dict:
    """Parse one .inv file into {'header': {...}, 'items': [...]}."""
    text = data.decode('cp1251', 'replace')
    body = []
    for line in text.splitlines():
        line = line.split('//')[0]
        if line.strip():
            body.append(line)
    text = '\n'.join(body)
    header = {}
    for m in HEADER_RE.finditer(text):
        key = m.group(1)
        if key == 'item':
            continue
        header[key] = [int(v) for v in m.group(2).split()]
    items = []
    for m in ITEM_RE.finditer(text):
        items.append({'id': m.group(1),
                      'nums': [int(v) for v in m.group(2).split()]})
    return {'header': header, 'items': items}
