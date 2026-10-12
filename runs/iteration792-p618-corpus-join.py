import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.host_paths import resolve_host_path
from replay.pak_reader import Pak
from replay.scene_render import Scene
from replay.sdb_text import level_strings
from replay.sef_text import level_inhabitants, parse_persons

PAK_DIR = Path(resolve_host_path('pak_data_dir', must_exist=True))
levels = Pak(os.fspath(PAK_DIR / 'levels.pak'))
TARGET = 'l1.p618_svet_1zav'
TARGET_KEY = 'scripts\\dialogs\\l1_1\\l1.p618_svet_1zav.d618.age.cs'
MODE_PREFIXES = ('levels\\single\\', 'levels\\multiplayer\\')

def in_level_modes(key):
    folded = key.casefold()
    return folded.startswith(tuple(prefix.casefold() for prefix in MODE_PREFIXES))

def text_for(key):
    return levels.read(key).decode('cp1251', 'replace')

def has_literal(text, literal):
    return literal.casefold() in text.casefold()

def person_stem(resource):
    # SEF/RS_AddPerson identifiers are dotted but extensionless: os.path.splitext
    # would incorrectly treat everything after the first dot as an extension.
    value = (resource or '').replace('\\', '/').rsplit('/', 1)[-1].casefold()
    for suffix in ('.scr', '.cs', '.age'):
        if value.endswith(suffix):
            return value[:-len(suffix)]
    return value

# Pin both positive controls before reading a zero from the corpus scan.
kotar = [row for row in level_inhabitants(levels, 'l1_3')
         if 'kotar' in (row[0] or '').casefold()
         or 'котар' in (row[3] or '').casefold()]
if len(kotar) != 1:
    raise AssertionError('expected exactly one established L1_3 Kotar parser control; got %d' % len(kotar))
kotar_resource = kotar[0][0]
kotar_sef_key = 'levels\\single\\l1_3\\l1_3.sef'
if kotar_sef_key not in levels.by_name:
    raise KeyError('literal Kotar control .sef key absent: %s' % kotar_sef_key)
kotar_sef_text = text_for(kotar_sef_key)
if not has_literal(kotar_sef_text, kotar_resource):
    raise AssertionError('same .sef literal matcher missed known L1_3 control %r' % kotar_resource)

# The level AddPerson parser's established positive control is l6_2/init.scr.
# Its source names cross-level P130, while its parser record belongs to l6_2.
script_control_key = 'levels\\single\\l6_2\\scripts\\init.scr'
script_control_resource = 'L1_2.P130_Svetlograd_Heavy_Guard1'
if script_control_key not in levels.by_name:
    raise KeyError('literal AddPerson control key absent: %s' % script_control_key)
script_control_text = text_for(script_control_key)
if not has_literal(script_control_text, script_control_resource):
    raise AssertionError('same .scr literal matcher missed known P130 control')
script_control_scene = Scene('l6_2', (0, 0))
script_control_scene.add_persons_from_script(script_control_text)
if not any(person_stem(person.get('resource')) == person_stem(script_control_resource)
           for person in script_control_scene.persons):
    raise AssertionError('Scene.add_persons_from_script missed known P130 control')

level_text_keys = sorted(
    key for key in levels.by_name
    if in_level_modes(key) and key.casefold().endswith(('.sef', '.scr'))
)
sef_keys = [key for key in level_text_keys if key.casefold().endswith('.sef')]
scr_keys = [key for key in level_text_keys if key.casefold().endswith('.scr')]

# Search direct source strings in every level-side .sef/.scr member.
raw_target_hits = []
raw_control_hits = []
raw_script_control_hits = []
source_errors = []
for key in level_text_keys:
    try:
        text = text_for(key)
    except Exception as exc:
        source_errors.append({'key': key, 'error': repr(exc)})
        continue
    if has_literal(text, TARGET):
        position = text.casefold().find(TARGET.casefold())
        raw_target_hits.append({
            'key': key,
            'extension': Path(key).suffix.casefold(),
            'snippet': text[max(0, position - 120):position + len(TARGET) + 120]
        })
    if has_literal(text, kotar_resource):
        raw_control_hits.append(key)
    if has_literal(text, script_control_resource):
        raw_script_control_hits.append(key)

# Parse every distinct level carrying a same-name .sef, respecting the
# existing level_inhabitants single-before-multiplayer selection.
level_ids = sorted({
    match.group(1)
    for key in sef_keys
    for match in [re.match(
        r'^levels\\(?:single|multiplayer)\\([^\\]+)\\\1\.sef$',
        key, re.IGNORECASE)]
    if match
}, key=str.casefold)
parsed_inhabitants = []
inhabitant_errors = []
for level_id in level_ids:
    try:
        rows = level_inhabitants(levels, level_id)
        for resource, position, direction, display_name, scr_dialog, tribe, is_mover, scr_inv in rows:
            if person_stem(resource) == TARGET:
                parsed_inhabitants.append({
                    'level': level_id,
                    'resource': resource,
                    'position_raw': position,
                    'direction': direction,
                    'display_name': display_name,
                    'scr_dialog': scr_dialog,
                    'tribe': tribe,
                    'is_mover': is_mover,
                    'scr_inv': scr_inv
                })
    except Exception as exc:
        inhabitant_errors.append({'level': level_id, 'error': repr(exc)})

# Parse AddPerson records only in source members with a direct target text hit.
parsed_script_target_hits = []
for hit in raw_target_hits:
    if hit['extension'] != '.scr':
        continue
    scene = Scene('scan', (0, 0))
    scene.add_persons_from_script(text_for(hit['key']))
    matching = [person for person in scene.persons
                if person_stem(person.get('resource')) == TARGET]
    if matching:
        parsed_script_target_hits.append({'key': hit['key'], 'records': matching})
raw_target_sef_person_records = []
for hit in raw_target_hits:
    if hit['extension'] != '.sef':
        continue
    parts = hit['key'].split('\\')
    mode, level_id = parts[1], parts[2]
    parsed_people = parse_persons(text_for(hit['key']))
    table = dict(level_strings(levels, level_id, mode=mode, sef_name=hit['key']))
    sdb_key = hit['key'][:-4] + '.sdb'
    for person in parsed_people:
        if person_stem(person.get('resource')) != TARGET:
            continue
        literary_name = person.get('literary_name')
        raw_target_sef_person_records.append({
            'sef_key': hit['key'],
            'sdb_key': sdb_key,
            'sdb_key_exists': sdb_key in levels.by_name,
            'resource': person.get('resource'),
            'position_raw': person.get('position'),
            'direction': person.get('direction'),
            'route_type': person.get('route_type'),
            'literary_name_ordinal': literary_name,
            'sdb_record_count': len(table),
            'sdb_ordinal_resolves': literary_name in table if isinstance(literary_name, int) else False,
            'display_name_from_sdb': table.get(literary_name) if isinstance(literary_name, int) else None,
            'scr_dialog': person.get('scr_dialog'),
            'scr_inv': person.get('scr_inv'),
            'tribe': person.get('tribe')
        })

if kotar_sef_key not in raw_control_hits:
    raise AssertionError('same .sef/.scr corpus scan missed the known Kotar control')
if script_control_key not in scr_keys or script_control_key not in raw_script_control_hits:
    raise AssertionError('same .scr corpus scan missed the known P130 control')
if source_errors or inhabitant_errors:
    raise RuntimeError('corpus scan incomplete; do not interpret a zero: %r %r' %
                       (source_errors, inhabitant_errors))

result = {
    'schema': 'zlato2re.iteration792-p618-corpus-join.v1',
    'input_resolution': 'automation.host_paths.resolve_host_path("pak_data_dir", must_exist=True)',
    'archive': 'configured pak_data_dir/levels.pak (read-only)',
    'target': {'dialogue_key': TARGET_KEY, 'normalized_person_stem': TARGET},
    'scan_scope': {
        'mode_prefixes': list(MODE_PREFIXES),
        'level_source_members_scanned': len(level_text_keys),
        'sef_members_scanned': len(sef_keys),
        'scr_members_scanned': len(scr_keys),
        'distinct_sef_level_ids': len(level_ids),
        'raw_scan_errors': source_errors,
        'parsed_inhabitant_errors': inhabitant_errors,
        'matching_policy': 'case-folded literal target person stem; dotted extensionless resource IDs retain their semantic dot'
    },
    'positive_controls': {
        'sef': {
            'known_resource': kotar_resource,
            'known_key': kotar_sef_key,
            'existing_level_inhabitants_count': len(kotar),
            'same_literal_matcher_hit': kotar_sef_key in raw_control_hits
        },
        'scr': {
            'known_resource': script_control_resource,
            'known_key': script_control_key,
            'same_literal_matcher_hit': script_control_key in raw_script_control_hits,
            'same_scene_add_persons_parser_hit': any(
                person_stem(person.get('resource')) == person_stem(script_control_resource)
                for person in script_control_scene.persons),
            'parsed_records_in_control_script': len(script_control_scene.persons)
        }
    },
    'raw_target_source_hits': raw_target_hits,
    'parsed_target_inhabitants': parsed_inhabitants,
    'parsed_target_addperson_records': parsed_script_target_hits,
    'raw_target_sef_person_records': raw_target_sef_person_records,
    'interpretation': {
        'direct_source_candidate_found': bool(raw_target_sef_person_records or parsed_script_target_hits),
        'fully_joined_population_record_found': bool(parsed_inhabitants),
        'scope_guard': 'A direct SEF person block is a source-level candidate, not proof of native runtime loading. The .sdb join determines whether this helper labels it as an inhabitant. No exact source match means only that these configured level-side SEF/SCR text sources do not directly spell the target stem; indirect aliases, other resource types, conditional runtime state and identity-to-pixel mapping remain outside scope.'
    }
}
OUT = ROOT / 'runs' / 'iteration792-p618-corpus-join'
OUT.mkdir(parents=True, exist_ok=True)
path = OUT / 'corpus-join.json'
path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({
    'result_path': str(path.relative_to(ROOT)).replace('\\', '/'),
    'scanned': result['scan_scope'],
    'positive_controls': result['positive_controls'],
    'raw_target_hits': len(raw_target_hits),
    'parsed_target_inhabitants': len(parsed_inhabitants),
    'parsed_target_addperson_records': len(parsed_script_target_hits)
}, ensure_ascii=False, indent=2))
