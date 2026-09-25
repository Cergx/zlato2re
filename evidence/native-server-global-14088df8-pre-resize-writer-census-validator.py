import hashlib, json, re
from pathlib import Path

source = Path('evidence/native-server-full-disassembly-20260916.txt')
artifact = Path('evidence/native-server-global-14088df8-pre-resize-writer-census-20260916.json')
t = source.read_text(encoding='utf-8')
data = json.loads(artifact.read_text(encoding='utf-8'))
rows = []
for line in t.splitlines():
    m = re.match(r'^([0-9a-f]+):', line)
    if m and int(m.group(1), 16) < int('1404e1bd', 16) and '14088df8' in line.lower():
        rows.append(line)
assert rows
assert all('movl\t%' not in line or '14088df8' in line.lower() for line in rows)
assert data['scope']['cutoff_exclusive'] == '0x1404E1BD'
assert data['result']['direct_global_relative_writers_before_cutoff'] == 1
assert data['result']['direct_bitmap_alias_writers_before_cutoff'] == 1
assert data['result']['post_publication_global_load_derived_bitmap_writers_before_cutoff'] == 0
assert data['result']['alias_writer_proven'] is True
assert data['derived_from'][0]['sha256'] == hashlib.sha256(source.read_bytes()).hexdigest()
checks = {
    '1403004a': '8b c8',
    '1403004c': 'e8 47 bc 01 00',
    '14030054': 'a3 f8 8d 08 14',
    '1404bd12': '89 42 30',
    '1404bd15': '89 42 2c',
    '1404bc30': '83 41 08 01',
}
for address, bytes_ in checks.items():
    assert re.search(rf'^{address}:\s+{re.escape(bytes_)}\s+', t, re.M), address
for address in ('14018a56', '1401f136'):
    assert any(line.startswith(address + ':') for line in t.splitlines())
print(json.dumps({'status':'passed','global_loads_before_cutoff':len(rows),'direct_global_relative_writers':1,'direct_bitmap_alias_writers':1,'post_publication_alias_writers':0}))
