#!/usr/bin/env python3
"""Test the exact SEF/person-dialogue association for the L1_1 target script.

Reads only archives resolved through automation.host_paths and writes one
reproducible JSON result under runs/iteration791-l1_1-target-join/.
"""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from automation.host_paths import resolve_host_path
from replay.dialogue_key import CALL, DialogueResolver
from replay.interaction import INFIX, build_index, person_dialogues, stem_of
from replay.pak_reader import Pak
from replay.scene_render import Scene
from replay.sef_text import level_inhabitants

PAK_DIR = Path(resolve_host_path('pak_data_dir', must_exist=True))
levels = Pak(os.fspath(PAK_DIR / 'levels.pak'))
scripts = Pak(os.fspath(PAK_DIR / 'scripts.pak'))
TARGET = 'scripts\\dialogs\\l1_1\\l1.p618_svet_1zav.d618.age.cs'
if TARGET not in scripts.by_name:
    raise KeyError('target compiled dialogue key absent: %s' % TARGET)
index = build_index(scripts)
target_stem = INFIX.sub('', stem_of(TARGET))
target_keys = index.get(target_stem, [])
if TARGET not in target_keys:
    raise AssertionError('target key missing from known dialogue stem index')
target_person_script_key = 'scripts\\persons\\%s.scr' % target_stem
target_person_script_exists = target_person_script_key in scripts.by_name
target_person_dialogue_records = (
    person_dialogues(scripts, target_person_script_key, index)
    if target_person_script_exists else [])
target_person_dialogue_summary = {
    'person_script_key': target_person_script_key,
    'person_script_exists': target_person_script_exists,
    'same_stem_compiled_dialogue_keys': index.get(target_stem, []),
    'parsed_record_count': len(target_person_dialogue_records),
    'parsed_node_counts': [len(record.get('nodes', []))
                           for record in target_person_dialogue_records]
}
resolver = DialogueResolver(scripts)
level_start_calls = resolver.keys_in(levels)
level_start_targets = []
for source, key, voice_arg in level_start_calls:
    resolved, method = resolver.resolve(key)
    if resolved and resolved.lower() == TARGET.lower():
        level_start_targets.append({
            'source': source, 'key': key, 'voice_argument': voice_arg,
            'resolved_dialogue': resolved, 'resolution_method': method
        })
level_start_calls_l1_1 = [
    {'source': source, 'key': key, 'voice_argument': voice_arg,
     'resolved_dialogue': resolver.resolve(key)[0],
     'resolution_method': resolver.resolve(key)[1]}
    for source, key, voice_arg in level_start_calls
    if '\\l1_1\\' in source.lower()
]

def resource_stem(value):
    # Unlike filenames, SEF resource IDs have a semantic dot, not an extension.
    return (value or '').replace('\\', '/').rsplit('/', 1)[-1].casefold()


inhabitants = level_inhabitants(levels, 'l1_1')
if not inhabitants:
    raise AssertionError('L1_1 has no inhabitants; negative result would be vacuous')
level_scene = Scene('l1_1', (0, 0))
level_script_keys = []
level_script_errors = []
for side in ('single', 'multiplayer'):
    found_script = False
    for stem in ('init', 'core'):
        key = ('levels\\%s\\l1_1\\scripts\\%s.scr' % (side, stem))
        if key not in levels.by_name:
            continue
        try:
            text = levels.read(key).decode('cp1251', 'replace')
            level_scene.add_persons_from_script(text)
            level_script_keys.append(key)
            found_script = True
        except Exception as exc:
            level_script_errors.append({'key': key, 'error': repr(exc)})
    if found_script:
        break
level_script_people = level_scene.persons
target_script_people = [
    person for person in level_script_people
    if resource_stem(person.get('resource', '')) == target_stem
]

target_script_definition_summary = {
    'person_id_from_same_stem': target_stem,
    'person_script_key': target_person_script_key,
    'person_script_exists': target_person_script_exists,
    'same_stem_dialogue_records': len(target_person_dialogue_records),
    'same_stem_dialogue_node_counts': [len(record.get('nodes', []))
                                       for record in target_person_dialogue_records],
    'l1_1_level_script_spawn_matches': target_script_people
}

rows = []
person_script_calls = []
for resource, position, direction, display_name, scr_dialog, tribe, is_mover, scr_inv in inhabitants:
    scr_stem = INFIX.sub('', stem_of(scr_dialog or ''))
    resource_stem_value = resource_stem(resource)
    person_scr_key = 'scripts\\persons\\%s.scr' % (resource or '').lower()
    person_script_found = person_scr_key in scripts.by_name
    calls_for_person = []
    if person_script_found:
        person_text = scripts.read(person_scr_key).decode('cp1251', 'ignore')
        for match in CALL.finditer(person_text):
            dialogue_key, voice_arg = match.groups()
            resolved, method = resolver.resolve(dialogue_key)
            call_record = {
                'person_resource': resource,
                'person_display_name': display_name,
                'person_position': list(position) if position is not None else None,
                'person_script': person_scr_key,
                'dialogue_key': dialogue_key,
                'voice_argument': voice_arg,
                'resolved_dialogue': resolved,
                'resolution_method': method,
                'resolves_to_target': bool(resolved and
                                           resolved.lower() == TARGET.lower())
            }
            calls_for_person.append(call_record)
            person_script_calls.append(call_record)
    rows.append({
        'resource': resource,
        'position': list(position) if position is not None else None,
        'direction': direction,
        'display_name': display_name,
        'scr_dialog': scr_dialog,
        'scr_dialog_normalized_stem': scr_stem,
        'person_resource_normalized_stem': resource_stem_value,
        'person_script_key': person_scr_key,
        'person_script_found': person_script_found,
        'person_script_start_dialog_calls': calls_for_person,
        'tribe': tribe,
        'is_mover': is_mover,
        'scr_inv': scr_inv,
        'matches_target_dialogue_stem': scr_stem == target_stem,
        'matches_target_person_resource_stem': resource_stem_value == target_stem
    })

# Known-positive control from the existing Kotar dialogue path.
kotar_control = [row for row in level_inhabitants(levels, 'l1_3')
                 if 'Kotar' in (row[0] or '') or 'Котар' in (row[3] or '')]
if not kotar_control:
    raise AssertionError('known L1_3 Kotar inhabitant positive control did not resolve')

result = {
    'schema': 'zlato2re.l1_1-target-dialogue-join.v2',
    'input_resolution': 'automation.host_paths.resolve_host_path("pak_data_dir", must_exist=True)',
    'archives': ['configured pak_data_dir/levels.pak (read-only)',
                 'configured pak_data_dir/scripts.pak (read-only)'],
    'target_compiled_dialogue': TARGET,
    'target_normalized_stem': target_stem,
    'target_index_keys': target_keys,
    'positive_controls': {
        'L1_1_inhabitant_count': len(inhabitants),
        'L1_3_Kotar_resolved_count': len(kotar_control),
        'target_dialogue_key_present_in_archive_and_index': True,
        'level_RS_StartDialog_calls_scanned': len(level_start_calls),
        'person_scripts_found': sum(row['person_script_found'] for row in rows)
    },
    'all_level_RS_StartDialog_calls': [
        {'source': source, 'key': key, 'voice_argument': voice_arg,
         'resolved_dialogue': resolver.resolve(key)[0],
         'resolution_method': resolver.resolve(key)[1]}
        for source, key, voice_arg in level_start_calls
    ],
    'target_person_script_stem_join': target_person_dialogue_summary,
    'L1_1_inhabitants': rows,
    'L1_1_level_script_RS_StartDialog_calls': level_start_calls_l1_1,
    'all_level_script_target_calls': level_start_targets,
    'L1_1_level_script_resources': level_script_keys,
    'L1_1_level_script_parse_errors': level_script_errors,
    'L1_1_script_spawn_person_count': len(level_script_people),
    'L1_1_script_spawn_people': level_script_people,
    'target_person_script_definition': target_script_definition_summary,
    'L1_1_person_script_RS_StartDialog_calls': person_script_calls,
    'direct_SEF_string_matches': [row for row in rows
                                  if row['matches_target_dialogue_stem']
                                  or row['matches_target_person_resource_stem']],
    'exact_person_script_target_calls': [call for call in person_script_calls
                                         if call['resolves_to_target']],
    'scope': 'This is an exact normalized-string join over the existing SEF/sdb and DialogueResolver helpers, plus each inhabitant resource’s documented scripts\\persons\\<resource>.scr key. It does not prove that the native engine loads a given key in the same way, identity-to-pixel mapping, or interaction semantics.'
}
OUT = ROOT / 'runs' / 'iteration791-l1_1-target-join'
OUT.mkdir(parents=True, exist_ok=True)
path = OUT / 'join-result-expanded.json'
path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({
    'result_path': str(path.relative_to(ROOT)).replace('\\', '/'),
    'inhabitant_count': len(inhabitants),
    'target_index_keys': target_keys,
    'level_start_calls': len(level_start_calls),
    'l1_1_level_start_calls': level_start_calls_l1_1,
    'level_start_target_calls': level_start_targets,
    'person_scripts_found': sum(row['person_script_found'] for row in rows),
    'person_start_dialog_target_calls': result['exact_person_script_target_calls'],
    'direct_SEF_matches': result['direct_SEF_string_matches'],
    'positive_controls': result['positive_controls']
}, ensure_ascii=False, indent=2))
