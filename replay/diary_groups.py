"""Diary 45-block group headers, headless port.

Each 45-block heads one quest group: [MARKER, section, offered,
?, ?, flag, id, Y, M, D, ...stage entries + runtime tail]. The
offered stage (w2) is the quest OFFER: for 38/41 slot1 headers an
edge (offered -> min-reached-stage) exists in the diary graph; the
other 3 (71, 383, 544) were offered but never reached (no
22-block, no edge). Reached stages live in 22-blocks; the tail
holds entry copies + runtime pointers (skipped like w6-14).
"""
from __future__ import annotations

import struct


def group_headers(walk: dict, chunk: bytes) -> list[dict]:
    """45-block headers: section/offered/flag/id/date per group."""
    count = len(chunk) // 4
    words = struct.unpack_from('<%di' % count, chunk[:count * 4])
    headers = []
    for block in walk['blocks']:
        if block['size'] != 45:
            continue
        a = block['offset']
        headers.append({
            'section': words[a + 1],
            'offered': words[a + 2],
            'flag': words[a + 5],
            'ref_id': words[a + 6],
            'date': (words[a + 7], words[a + 8], words[a + 9]),
        })
    return headers
