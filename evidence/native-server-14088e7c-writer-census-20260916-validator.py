import hashlib
import json
from pathlib import Path

ROOT = Path(r'G:/ws/zlato2re/evidence')
E = json.loads((ROOT / 'native-server-14088e7c-writer-census-20260916.json').read_text())
for key, digest_key in (
    ('raw_slot_dump', 'raw_slot_dump_sha256'),
    ('section_map', 'section_map_sha256'),
    ('writer_disassembly', 'writer_disassembly_sha256'),
):
    assert hashlib.sha256((ROOT / Path(E[key]).name).read_bytes()).hexdigest() == E[digest_key]
S = E['slot']
assert S['image_base'] == '0x14000000'
assert S['section_raw_size'] == '0x7000'
assert S['section_relative_offset'] == '0xFE7C'
assert S['raw_offset'] is None and S['file_bytes'] is None
assert S['virtual_zero_fill_bytes'] == '00 00 00 00'
assert S['loader_initial_value'] == 0
assert E['result'] == '14088e7c_only_terminal_path_static_writer_initial_zero'
print({'status': 'passed', 'result': E['result'], 'initial_value': S['loader_initial_value']})
