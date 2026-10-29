"""Bounded exact-resource probe for global-map region string lookup."""
import hashlib
import json
import re
import shutil
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))

from automation.host_paths import assert_writable_target, resolve_host_path  # noqa: E402
from pak_reader import Pak  # noqa: E402
from sdb_text import walk_sdb  # noqa: E402
from sound_map import parse_region_names  # noqa: E402

EXPECTED_ARCHIVES = {
    'scripts.pak': '25c2cf44dc3b45b6a1cc5cf0ff768efa9b4b76032fa590bc99018e6daa5aab46',
    'sdb.pak': 'f1c9110c4fcfefb0b37ada7b99454289c57d259003970cf6382c1e68992e69bf',
}
REGION_MEMBER = 'scripts\\globalmap\\region_names.scr'
UI_MEMBER = 'scripts\\ui\\globalmap.scr'
REGION_MEMBER_SHA256 = '4e14bf0f5cecb40e9e1f5f19b0fd757b66eefb08b26a8fd5eec726fdc61f045e'
UI_MEMBER_SHA256 = 'e7ab56e60e17148e2f98dcc64e71aa48287f85ac292a53b677c6a9dc2e170d93'


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def stage_archive(source_dir, name):
    source = source_dir / name
    target = assert_writable_target(ROOT / 'runtime' / 'disposable' / 'pak' / name)
    source_bytes = source.read_bytes()
    source_hash = sha256(source_bytes)
    assert source_hash == EXPECTED_ARCHIVES[name], (name, source_hash)
    if not target.is_file() or sha256(target.read_bytes()) != source_hash:
        shutil.copyfile(source, target)
    staged_bytes = target.read_bytes()
    assert sha256(staged_bytes) == source_hash, (name, 'staged copy mismatch')
    return target, {
        'configured_source_sha256': source_hash,
        'staged_copy_sha256': sha256(staged_bytes),
        'size': len(staged_bytes),
        'staged_path': target.relative_to(ROOT).as_posix(),
    }


def exact_zlib_member(archive, name, expected_size, expected_sha256):
    entry = archive.by_name[name]
    assert entry.usize == expected_size, (name, entry.usize)
    codec, = struct.unpack_from('<I', archive.data, entry.offset)
    assert codec == 1, (name, codec)
    compressed_size, = struct.unpack_from('<I', archive.data, entry.offset + 4)
    begin = entry.offset + 8
    end = begin + compressed_size
    assert end <= len(archive.data), (name, end, len(archive.data))
    inflater = zlib.decompressobj()
    payload = inflater.decompress(archive.data[begin:end], entry.usize + 1)
    payload += inflater.flush()
    assert inflater.eof and not inflater.unused_data and not inflater.unconsumed_tail
    assert len(payload) == entry.usize, (name, len(payload), entry.usize)
    assert payload == archive.read(name), (name, 'Pak.read cross-check')
    assert sha256(payload) == expected_sha256, (name, sha256(payload))
    return entry, payload, compressed_size


def main():
    source_dir = resolve_host_path('pak_data_dir', must_exist=True)
    staged = {}
    for name in ('scripts.pak', 'sdb.pak'):
        path, identity = stage_archive(source_dir, name)
        staged[name] = (path, identity)

    scripts = Pak(str(staged['scripts.pak'][0]))
    sdb = Pak(str(staged['sdb.pak'][0]))
    region_entry, region_payload, region_csize = exact_zlib_member(
        scripts, REGION_MEMBER, 1063, REGION_MEMBER_SHA256)
    ui_entry, ui_payload, ui_csize = exact_zlib_member(
        scripts, UI_MEMBER, 835, UI_MEMBER_SHA256)

    region_text = region_payload.decode('cp1251', 'strict')
    records = parse_region_names(region_text)
    comment_rows = []
    pattern = re.compile(
        r'^\s*region_name:\s*(\d+)\s+(\d+)\s+(\d+)'
        r'(?:\s*//\s*(.*))?\s*$')
    for line in region_text.splitlines():
        if 'region_name:' not in line:
            continue
        match = pattern.match(line)
        assert match, line
        x, y, string_id, comment = match.groups()
        comment_rows.append({
            'x': int(x), 'y': int(y), 'string_id': int(string_id),
            'source_comment': (comment or '').strip(),
        })
    assert len(records) == len(comment_rows) == 21
    assert [(x, y, sid) for x, y, sid in records] == [
        (row['x'], row['y'], row['string_id']) for row in comment_rows]
    assert [row['string_id'] for row in comment_rows] == list(range(253, 274))
    assert all(row['source_comment'] for row in comment_rows)

    ui_text = ui_payload.decode('cp1251', 'strict')
    sdb_names = sorted(
        entry.name for entry in sdb.entries if entry.name.lower().endswith('.sdb'))
    path_terms = ('globalmap', 'global_map', 'region', 'worldmap', 'world_map', 'map')
    candidate_names = [
        name for name in sdb_names if any(term in name.lower() for term in path_terms)]
    candidate_set = set(candidate_names)
    ids = {row['string_id'] for row in comment_rows}
    comment_to_ids = {}
    for row in comment_rows:
        comment_to_ids.setdefault(row['source_comment'], []).append(row['string_id'])
    candidate_tables = []
    comment_candidate_tables = []
    key_occurrences = []
    comment_matches = []
    total_records = 0
    for name in sdb_names:
        payload = sdb.read(name)
        rows = walk_sdb(payload)
        total_records += len(rows)
        region_id_records = [
            {'name': name, 'key': key, 'text': text}
            for key, text in rows if key in ids]
        source_comment_matches = [
            {'name': name, 'key': key, 'text': text,
             'script_ids': comment_to_ids[text]}
            for key, text in rows if text in comment_to_ids]
        key_occurrences.extend(region_id_records)
        comment_matches.extend(source_comment_matches)
        if source_comment_matches:
            entry = sdb.by_name[name]
            codec, = struct.unpack_from('<I', sdb.data, entry.offset)
            compressed_size = (
                struct.unpack_from('<I', sdb.data, entry.offset + 4)[0]
                if codec == 1 else None)
            comment_candidate_tables.append({
                'name': name,
                'uncompressed_size': len(payload),
                'data_offset': entry.offset,
                'codec': codec,
                'compressed_size': compressed_size,
                'payload_sha256': sha256(payload),
                'raw_payload_hex': payload.hex(),
                'record_count': len(rows),
                'source_comment_matches': source_comment_matches,
            })
        if name in candidate_set:
            candidate_tables.append({
                'name': name,
                'uncompressed_size': len(payload),
                'payload_sha256': sha256(payload),
                'record_count': len(rows),
                'region_id_records': [
                    {'key': item['key'], 'text': item['text']}
                    for item in region_id_records],
                'source_comment_matches': [
                    {'key': item['key'], 'text': item['text'],
                     'script_ids': item['script_ids']}
                    for item in source_comment_matches],
            })

    covered_ids = sorted({item['key'] for item in key_occurrences})
    missing_ids = sorted(ids - set(covered_ids))
    matched_members = sorted({hit['name'] for hit in comment_matches})
    assert matched_members == ['sdb\\user_interface.sdb'], matched_members
    region_crosswalk = []
    for row in comment_rows:
        matches = [
            {'member': hit['name'], 'key': hit['key'], 'text': hit['text']}
            for hit in key_occurrences
            if (hit['key'] == row['string_id']
                and hit['text'] == row['source_comment'])]
        assert len(matches) == 1, (row['string_id'], matches)
        region_crosswalk.append({
            'x': row['x'], 'y': row['y'], 'string_id': row['string_id'],
            'source_comment': row['source_comment'], 'exact_sdb_matches': matches,
        })
    namespace_table = comment_candidate_tables[0]
    result = {
        'archives': {name: identity for name, (_path, identity) in staged.items()},
        'region_resource': {
            'member': REGION_MEMBER,
            'size': len(region_payload),
            'entry_offset': region_entry.offset,
            'codec': 1,
            'compressed_size': region_csize,
            'sha256': sha256(region_payload),
            'raw_payload_hex': region_payload.hex(),
            'decoded_cp1251_text': region_text,
            'records': comment_rows,
            'direct_string_namespace_declared_in_script': False,
        },
        'globalmap_ui_resource': {
            'member': UI_MEMBER,
            'size': len(ui_payload),
            'entry_offset': ui_entry.offset,
            'codec': 1,
            'compressed_size': ui_csize,
            'sha256': sha256(ui_payload),
            'raw_payload_hex': ui_payload.hex(),
            'cp1251_text': ui_text,
        },
        'sdb_archive': {
            'total_sdb_members': len(sdb_names),
            'total_records_scanned': total_records,
            'keys_253_through_273_occurrence_count': len(key_occurrences),
            'distinct_region_ids_covered_by_key_only_scan': covered_ids,
            'uncovered_region_ids': missing_ids,
            'all_key_occurrences': key_occurrences,
            'exact_source_comment_matches': comment_matches,
            'exact_comment_match_members': matched_members,
            'exact_namespace_table': namespace_table,
            'region_id_text_crosswalk': region_crosswalk,
            'path_filtered_candidate_members': candidate_names,
            'candidate_tables_exact_walk': candidate_tables,
        },
    }
    out = assert_writable_target(
        ROOT / 'runs' / 'iteration1407-c087-globalmap-name-join'
        / 'namespace_probe.json')
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n',
                   encoding='utf-8')
    print('sdb_members_scanned', len(sdb_names))
    print('sdb_records_scanned', total_records)
    print('keys_253_through_273_occurrences', len(key_occurrences))
    print('distinct_keys_covered', len(covered_ids), covered_ids)
    for hit in key_occurrences:
        print('key_hit', hit['name'], hit['key'], repr(hit['text']))
    print('exact_source_comment_matches', len(comment_matches))
    for hit in comment_matches:
        print('comment_hit', hit['name'], hit['key'], repr(hit['text']),
              'script_ids', hit['script_ids'])
    print('exact_comment_match_members', matched_members)
    print('exact_namespace_member', namespace_table['name'],
          'size', namespace_table['uncompressed_size'],
          'sha256', namespace_table['payload_sha256'],
          'record_count', namespace_table['record_count'])
    print('exact_region_id_text_joins', len(region_crosswalk))
    for row in region_crosswalk:
        print('region_join', row['string_id'], repr(row['source_comment']),
              row['exact_sdb_matches'][0]['member'])


if __name__ == '__main__':
    main()
