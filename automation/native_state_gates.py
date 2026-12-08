"""Reusable state gates for native dialogue screenshots and owner rows.

These helpers evaluate already-captured images, context records and read-only
snapshots.  They never launch, foreground, move the pointer or send input; a
caller remains responsible for those gates and for its own evidence record.

The primitives encode the 2026-11-06 validated Kotar route: page identity by a
strict reference diff, reply selection by an actual dark glyph pixel inside a
known logical row, context generation/caller matching, a unique Client/Server
actor join, and raw/parsed owner-row agreement.  Similarity alone is never
target or reply evidence.
"""
from __future__ import annotations

import struct

from PIL import Image, ImageChops, ImageStat


def diff_gate(image, reference, box, mean_limit=2.0, changed_limit=0.02):
    """Compare the same crop of two RGB images.

    ``changed`` is the fraction of pixels whose strongest channel differs by at
    least 9 levels.  Both limits must pass.  A reference compared with itself
    is the only unconditional positive; callers supply negative controls.
    """
    if image.size != reference.size:
        raise ValueError('image and reference sizes differ')
    left = image.convert('RGB').crop(box)
    right = reference.convert('RGB').crop(box)
    difference = ImageChops.difference(left, right).convert('L')
    histogram = difference.histogram()
    mean = float(ImageStat.Stat(difference).mean[0])
    changed = sum(histogram[9:]) / float(sum(histogram))
    return {'match': mean < mean_limit and changed < changed_limit,
            'mean': round(mean, 4), 'changed': round(changed, 5),
            'mean_limit': mean_limit, 'changed_limit': changed_limit}


def dark_reply_point(image, block, x_range=(220, 789), dark_limit=40,
                     min_dark=20):
    """Return a real dark pixel inside a logical reply row.

    The block is ``(y0, y1)`` inclusive.  A row with fewer than ``min_dark``
    pixels darker than ``dark_limit`` is rejected; otherwise the dark pixel
    nearest the row centre is returned.  The point is never a fixed x guess.
    """
    y0, y1 = block
    x0, x1 = x_range
    if y0 > y1 or x0 > x1:
        raise ValueError('invalid block or x range')
    pixels = image.convert('RGB').load()
    dark = [(x, y) for y in range(y0, y1 + 1)
            for x in range(x0, x1 + 1) if max(pixels[x, y]) < dark_limit]
    check = {'y': [y0, y1], 'dark_pixels': len(dark)}
    if len(dark) < min_dark:
        return None, check
    center_x, center_y = (x0 + x1) // 2, (y0 + y1) // 2
    point = min(dark, key=lambda item: (item[0] - center_x) ** 2
                + (item[1] - center_y) ** 2)
    check['point'] = list(point)
    return point, check


def context_gate(context, expected=None, active=1, caller=22):
    """Require an active page and, when supplied, the same generation/caller."""
    if context.get('active') != active or context.get('caller') != caller:
        return False
    if expected is not None:
        if (context.get('generation') != expected.get('generation')
                or context.get('caller') != expected.get('caller')):
            return False
    return True


def owner_multiset(snapshot):
    """Return sorted occupied owner rows after raw/parsed agreement.

    Multiplicity is preserved.  A raw/parsed mismatch is an error, never a
    repaired row.
    """
    rows = []
    for item in (snapshot.get('current_item_records') or {}).get('item_records') or []:
        if item.get('registry_bit_occupied') is False:
            continue
        raw = bytes.fromhex(item['raw_0xC0'])
        raw_row = (struct.unpack_from('<I', raw, 0x08)[0],
                   struct.unpack_from('<I', raw, 0xA8)[0],
                   struct.unpack_from('<i', raw, 0xB0)[0])
        parsed = (int(item['kind_u32_at_0x08']),
                  int(item['item_reference_u32_at_0xA8']),
                  int(item['amount_signed_i32_at_0xB0']))
        if raw_row != parsed:
            raise ValueError('owner raw/parsed row disagrees')
        rows.append(parsed)
    return sorted(rows)


def target_gate(snapshot, client_sha256, client_base,
                client_name='Верховный Жрец Котар',
                server_name='L1_3.P1_Kotar', entity_id=2, actor_key=2):
    """Verify one unique Client entity and its Server actor-key join.

    The caller must separately verify the owner ``+0x418`` hit pointer and the
    foreground immediately before a settled click.
    """
    clients = [e for e in snapshot.get('client_entities', [])
               if e.get('entity_id') == entity_id]
    server_counts = snapshot.get('server_type2_actor_count_by_key', {})
    server = snapshot.get('server_type2_positions', {}).get(str(actor_key))
    module = snapshot.get('modules', {}).get('Client.dll', {})
    valid = (
        len(clients) == 1
        and clients[0].get('name_region_cp1251') == client_name
        and str(server_counts.get(str(actor_key))) == '1'
        and server is not None and server.get('actor_key') == actor_key
        and server.get('name_region_cp1251') == server_name
        and clients[0].get('position_raw') == server.get('position_raw')
        and module.get('file_sha256') == client_sha256
        and module.get('base') == client_base
    )
    return {'valid': valid, 'client_count': len(clients),
            'client_pointer': clients[0].get('pointer') if len(clients) == 1 else None,
            'server': server, 'module': module,
            'server_count': server_counts.get(str(actor_key))}
