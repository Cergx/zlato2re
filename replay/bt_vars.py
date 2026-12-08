"""BT_VARS runtime variable table (name -> f64), headless port.

Layout (slot0/slot1 EXACT): tag + [chunklen][count][0][firstlen],
then count records of [name][f64 value][u32 flags]; records except
the last carry the next name's u32 length after flags. Flags observed
0/1/2 (semantics parked). Values grounded: slot1 voevoda_povtor 10.0,
L19_2_state 1.0, GetWeapon 4.0, Kotar_povtor 6.0; slot0 Kotar_povtor
1.0, GetWeapon 0.0.
"""
import struct


def load_vars(chunk: bytes) -> dict[str, float]:
    """Walk the BT_VARS chunk; return name -> f64 value (EXACT)."""
    return {name: value
            for name, value, _flag in load_vars_full(chunk)}


def load_vars_full(chunk: bytes) -> list[tuple[str, float, int]]:
    """Walk the BT_VARS chunk; return (name, value, flags) (EXACT).

    Flags are mostly stable per name (0 = quest-ish, 1 = npc/state-ish,
    2 = {alk, Kotar_povtor}) but 14 flip 1->0 slot0->slot1 at equal
    values: the flag tracks something per-save (dirty/owner list?),
    not the variable. Parked (needs the var manager).
    The last record carries no flags/len (chunk ends after its f64);
    it reports flags -1.
    """
    chunk = bytes(chunk)
    _total, count, _zero, length = struct.unpack_from('<4i', chunk, 8)
    offset = 8 + 16
    found = []
    for _ in range(count):
        name = chunk[offset:offset + length].decode('ascii')
        value = struct.unpack_from('<d', chunk, offset + length)[0]
        offset += length + 8
        if offset == len(chunk):
            found.append((name, value, -1))
            break
        flags = struct.unpack_from('<I', chunk, offset)[0]
        offset += 4
        length = struct.unpack_from('<I', chunk, offset)[0]
        offset += 4
        found.append((name, value, flags))
    if offset != len(chunk) or len(found) != count:
        raise ValueError('BT_VARS walk did not consume exactly: '
                         'off=%d len=%d vars=%d count=%d'
                         % (offset, len(chunk), len(found), count))
    return found
