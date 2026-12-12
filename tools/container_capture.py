"""Collect registry rows against a retained occupancy bitmap, including failures."""


def collect_slots(row_ptrs, bitmap, read_row):
    bound = len(row_ptrs)
    if len(bitmap) != (bound + 7) // 8:
        raise ValueError('invalid occupancy bitmap length')
    owners = {}
    errors = []
    for key, ptr in enumerate(row_ptrs):
        if not bitmap[key >> 3] & (1 << (key & 7)):
            continue
        try:
            if not ptr:
                raise OSError('null occupied row')
            record = read_row(key, ptr)
        except OSError as exc:
            errors.append({'item_id': key, 'row': ptr, 'error': str(exc)})
            continue
        owners.setdefault(str(record['owner']), []).append(record)
    return {'bound': bound, 'occupied_hex': bitmap.hex(), 'read_errors': errors,
            'owners': owners}
