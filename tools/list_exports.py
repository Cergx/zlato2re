"""List PE exports (IMAGE_EXPORT_DIRECTORY), with the ordinal mapping done right.

Layout: Characteristics, TimeDateStamp, MajorVersion, MinorVersion, Name,
Base, NumberOfFunctions, NumberOfNames, AddressOfFunctions,
AddressOfNames, AddressOfNameOrdinals.

AddressOfNames and AddressOfNameOrdinals are parallel arrays; each name
points to an ordinal INDEX into AddressOfFunctions.
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from automation.host_paths import resolve_host_path


def _tables(b):
    e = struct.unpack_from('<I', b, 0x3c)[0]
    nsec = struct.unpack_from('<H', b, e + 6)[0]
    so = e + 24 + struct.unpack_from('<H', b, e + 20)[0]
    secs = []
    for i in range(nsec):
        q = so + i * 40
        vs, va, rs, pr = struct.unpack_from('<4I', b, q + 8)
        secs.append((va, vs, pr, rs))

    def r2o(r):
        for va, vs, pr, rs in secs:
            if va <= r < va + max(vs, rs):
                return pr + (r - va)
        return None

    opt = e + 24
    base = struct.unpack_from('<I', b, opt + 28)[0]
    return base, r2o, opt


def exports(path):
    b = open(path, 'rb').read()
    if len(b) < 64 or b[:2] != b'MZ':
        return 'not a PE'
    base, r2o, opt = _tables(b)
    edir, esize = struct.unpack_from('<2I', b, opt + 96)
    if not edir or not esize:
        return []
    o = r2o(edir)
    d = struct.unpack_from('<IIHHIIIIIII', b, o)
    nfun, nnames, afun, anames, aord = d[6], d[7], d[8], d[9], d[10]
    fo, no, oo = r2o(afun), r2o(anames), r2o(aord)
    if None in (fo, no, oo):
        return []
    funcs = struct.unpack_from('<%dI' % nfun, b, fo)
    names = struct.unpack_from('<%dI' % nnames, b, no)
    ords = struct.unpack_from('<%dH' % nnames, b, oo)
    out = []
    for i, nr in enumerate(names):
        p = r2o(nr)
        out.append((base + funcs[ords[i]],
                    b[p:b.find(b'\x00', p)].decode('latin1')))
    return out


GAME_ROOT = resolve_host_path("authoritative_zlato2", must_exist=True)
for f in ('GoldenLand.exe', 'Client.dll', 'Server.dll', 'dare.dll',
          'protect.dll'):
    try:
        ex = exports(GAME_ROOT / f)
    except Exception as exc:
        ex = 'error: %r' % (exc,)
    if isinstance(ex, str):
        print('%-16s %s' % (f, ex))
    else:
        print('%-16s %d exports: %s'
              % (f, len(ex), [(hex(a), n) for a, n in ex][:10]))