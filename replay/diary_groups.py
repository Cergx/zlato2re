"""Diary 45-block group headers, headless port.

Each 45-block heads one quest group: [MARKER, section, offered,
?, ?, flag, id, Y, M, D, ...entries, w24-26 echo, tail]. The
offered stage (w2) is the quest OFFER (38/41 edge to min-reached;
71/383/544 never reached). w24-26 echo (offered, offered+1, flag).
The tail holds runtime pointers (skipped like w6-14); w10-14/w23
are per-group allocator ids (open).
"""
from __future__ import annotations

import struct


def group_headers(walk: dict, chunk: bytes) -> list[dict]:
    """45-block headers: section/offered/flag/id/date/chapter."""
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
            'chapter': words[a + 23],
            'entry': (words[a + 24], words[a + 25], words[a + 26]),
        })
    return headers
