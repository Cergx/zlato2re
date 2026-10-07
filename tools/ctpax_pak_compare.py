"""Source-level unglpak.bms transcription; never executes imported binaries."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'replay'))
from pak_reader import Pak

UPSTREAM = 'https://www.ctpax-x.org/index.php?goto=files&lang=en&show=136'

def reference_entries(data):
    assert data[:4] == b'PAK '
    count = struct.unpack_from('<I', data, 8)[0]
    cursor = 12
    for _ in range(count):
        size = struct.unpack_from('<I', data, cursor)[0]
        cursor += 4
        name = data[cursor:cursor + size].decode('cp1251')
        cursor += size
        usize, offset = struct.unpack_from('<II', data, cursor)
        cursor += 8
        codec = struct.unpack_from('<I', data, offset)[0]
        if codec == 0:
            body = data[offset + 4:offset + 4 + usize]
        else:  # BMS treats every nonzero codec as zlib, unlike current reader.
            clen = struct.unpack_from('<I', data, offset + 4)[0]
            body = zlib.decompress(data[offset + 8:offset + 8 + clen])
        assert len(body) == usize, name
        yield name, usize, hashlib.sha256(body).hexdigest()

def compare(path):
    pak = Pak(path)
    reference = {name: (size, digest) for name, size, digest in reference_entries(pak.data)}
    current = {e.name: (e.usize, hashlib.sha256(pak.read(e.name)).hexdigest()) for e in pak.entries}
    assert len(reference) == len(current) == len(pak.entries), 'duplicate archive names'
    rows = []
    counts = dict.fromkeys(('EXACT', 'MISSING_CURRENT', 'MISSING_CTPAX',
                           'CONTENT_MISMATCH', 'PATH_NORMALIZATION_ONLY'), 0)
    for name in sorted(reference.keys() | current.keys()):
        if name not in current:
            category = 'MISSING_CURRENT'
        elif name not in reference:
            category = 'MISSING_CTPAX'
        elif reference[name] != current[name]:
            category = 'CONTENT_MISMATCH'
        else:
            category = 'EXACT'
        counts[category] += 1
        row = {'relative_path': name, 'classification': category}
        if category == 'EXACT':
            row.update(uncompressed_size=current[name][0], output_sha256=current[name][1])
        else:
            row.update(current=current.get(name), ctpax_transcription=reference.get(name))
        rows.append(row)
    return {'pak': path.name, 'sha256': hashlib.sha256(pak.data).hexdigest(),
            'entry_count': len(pak.entries), 'classification_counts': counts, 'entries': rows}

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output', required=True, type=Path)
    ap.add_argument('paks', nargs='+', type=Path)
    args = ap.parse_args()
    out = args.output.resolve()
    assert out.is_relative_to(ROOT) and not out.is_relative_to(ROOT / 'reference')
    snapshot = ROOT / 'reference/external/gltools'
    provenance = []
    for name in ('csxtotga.c', 'csxtotga.exe', 'unglpak.bat', 'unglpak.bms'):
        path = snapshot / name
        data = path.read_bytes()
        provenance.append({'relative_path': path.relative_to(ROOT).as_posix(),
                           'byte_size': len(data), 'sha256': hashlib.sha256(data).hexdigest(),
                           'upstream_url': UPSTREAM, 'source_note': 'User-provided immutable snapshot; retrieval time unknown.',
                           'executed': False})
    result = {'provenance': provenance, 'method': 'Independent source-level transcription of unglpak.bms; QuickBMS not run.',
              'lineage': 'CTPAX-X historical reference; independent of known TS/C# lineage unless contrary evidence emerges.',
              'evidence_level': 'CORRELATION; reference agreement is not native proof',
              'source_semantics': {'stored': 'four-byte codec header; read FileSize bytes',
                                   'compressed': 'BMS accepts any nonzero codec as zlib; current accepts only 1',
                                   'paths': 'raw index names decoded CP1251; no output-filesystem normalization simulated',
                                   'limits': 'Source transcription, not QuickBMS execution. PATH_NORMALIZATION_ONLY cannot arise when both retain raw names.',
                                   'quickbms_availability': 'No executable on PATH or in searched .vendor/tools/runtime trees; no download attempted.',
                                   'upstream_page': 'Read during intake; listing credits CTPAX-X, 2014-10-31; retrieved snapshot identity not independently compared to upstream ZIP.'},
              'paks': [compare(p) for p in args.paks]}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2), encoding='utf-8')
    for item in result['paks']:
        print(item['pak'], item['classification_counts'])

if __name__ == '__main__':
    main()
