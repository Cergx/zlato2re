"""Extract entries from a GoldenLand AGE Engine `PAK ` archive.

The format was recovered statically and verified against scripts.pak (4,485 entries)
and engineres.pak (1,041 entries):

    offset 0   "PAK "                     magic
    offset 4   u32                        reserved (0 in both archives)
    offset 8   u32                        entry_count
    offset 12  INDEX: entry_count x { u32 namelen, name (CP1251), u32 a, u32 b }
               then the DATA region
    entry data at offset b: u32 codec | u32 compressed_size | payload
                            codec 1 = zlib, 0 = stored

`a` is the UNCOMPRESSED size (verified against the decompressed length) and `b` is the
absolute file offset of the entry's data - the first entry's b equals the index end.

Usage:
    python tools/extract_pak.py ARCHIVE.pak -o OUTDIR [--manifest m.json] [--check]

`--check` re-extracts and verifies every payload against the manifest's sha256, so a
re-extraction can be proven byte-for-byte identical.
"""
import argparse
import hashlib
import json
import pathlib
import struct
import zlib


def parse_index(raw):
    if raw[:4] != b'PAK ':
        raise ValueError(f'bad magic {raw[:4]!r} - not a PAK archive')
    count = struct.unpack_from('<I', raw, 8)[0]
    off = 12
    entries = []
    for _ in range(count):
        if off + 4 > len(raw):
            raise ValueError('index truncated at namelen')
        namelen = struct.unpack_from('<I', raw, off)[0]
        off += 4
        name = raw[off:off + namelen]
        if len(name) != namelen:
            raise ValueError(f'index truncated in name of {namelen} bytes')
        off += namelen
        if off + 8 > len(raw):
            raise ValueError('index truncated at a/b')
        a, b = struct.unpack_from('<II', raw, off)
        off += 8
        entries.append((name.decode('cp1251', 'replace'), a, b))
    return count, entries, off


def payload_of(raw, a, b):
    codec = struct.unpack_from('<I', raw, b)[0]
    blob = raw[b + 8:b + a]
    return codec, (blob if codec == 0 else zlib.decompress(blob))


def is_text(blob):
    """CP1251-aware: Cyrillic bytes (>=160) are legitimate text here, not noise."""
    s = blob[:4096]
    if not s:
        return False
    printable = sum(1 for x in s if 32 <= x < 127 or x in (9, 10, 13) or x >= 160)
    return printable / len(s) > 0.90


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('archive')
    ap.add_argument('-o', '--out', required=True)
    ap.add_argument('--manifest')
    ap.add_argument('--no-extract', action='store_true',
                    help='write the manifest only; do not write payload files')
    ap.add_argument('--check', action='store_true',
                    help='verify payloads against the manifest sha256 instead of writing')
    a = ap.parse_args()

    raw = pathlib.Path(a.archive).read_bytes()
    count, entries, index_end = parse_index(raw)
    out = pathlib.Path(a.out)
    prev = {}
    if a.check:
        if not a.manifest:
            ap.error('--check requires --manifest')
        doc = json.loads(pathlib.Path(a.manifest).read_text(encoding='utf-8'))
        rows_prev = doc.get('entries')
        if rows_prev is None:
            ap.error(
                f'manifest {a.manifest} is not in extract_pak schema (no top-level "entries"). '
                f'Regenerate it:  python tools/extract_pak.py {a.archive} -o OUT --manifest {a.manifest}')
        prev = {e['name']: e for e in rows_prev}

    rows, text, binary, mismatched = [], 0, 0, []
    for name, a_size, b_off in entries:
        codec, blob = payload_of(raw, a_size, b_off)
        digest = hashlib.sha256(blob).hexdigest()
        if a.check:
            ref = prev.get(name)
            if ref is None:
                # the exact case --check exists to report; must not raise first
                mismatched.append(name)
                continue
            got = ref.get('sha256') or ref.get('sha256_prefix')
            if not got or not (digest == got or digest.startswith(got)):
                mismatched.append(name)
            continue
        if is_text(blob):
            text += 1
            if not a.no_extract:
                dest = out / name.replace('\\', '/').split('/', 1)[-1]
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(blob)
        else:
            binary += 1
        rows.append({
            'name': name, 'uncompressed_size': a_size, 'data_offset': b_off,
            'codec': codec, 'text': is_text(blob), 'sha256': digest,
        })

    if a.check:
        print(f'checked {len(entries)} entries: {"ALL MATCH" if not mismatched else str(len(mismatched)) + " MISMATCH"}')
        for n in mismatched[:10]:
            print('   mismatch:', n)
        return 1 if mismatched else 0

    if a.manifest:
        m = {
            'schema': 'zlato2re.pak-extract-manifest.v1',
            'archive': a.archive,
            'archive_sha256': hashlib.sha256(raw).hexdigest(),
            'entry_count': count,
            'index_bytes': index_end,
            'text': text, 'binary': binary,
            'entries': rows,
        }
        pathlib.Path(a.manifest).write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding='utf-8')
        print(f'{count} entries -> {a.out}  text {text}  binary {binary}')
        print(f'manifest -> {a.manifest}')
    else:
        print(f'{count} entries -> {a.out}  text {text}  binary {binary}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())