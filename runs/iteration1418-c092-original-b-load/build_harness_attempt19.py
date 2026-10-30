from __future__ import annotations

import ast
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import (  # noqa: E402
    assert_writable_target, immutable_input_roots, is_within, resolve_host_path)

PROJECT = resolve_host_path('project_root', must_exist=True).resolve()
OUT = Path(__file__).resolve().parent
BASE = ROOT / 'runs' / 'iteration1417-c092-two-slot-checkpoints' / 'viewer_verify_attempt18.py'
DEST = OUT / 'viewer_verify_attempt19.py'
if not BASE.is_file():
    raise RuntimeError('retained C092 attempt18 harness is missing')
if DEST.exists():
    raise RuntimeError('attempt19 already exists; retain prior artifacts')
if (OUT / 'attempt19').exists():
    raise RuntimeError('attempt19 run artifacts already exist; retain prior artifacts')
assert_writable_target(OUT, label='Iteration1418 C092 harness output directory')
assert_writable_target(DEST, label='Iteration1418 C092 generated harness')
if not is_within(OUT.resolve(), PROJECT):
    raise RuntimeError('attempt19 output escaped project_root')
for name, protected in immutable_input_roots().items():
    if is_within(OUT.resolve(), protected):
        raise RuntimeError('attempt19 output overlaps immutable input %s' % name)

source = BASE.read_text(encoding='utf-8')


def replace_once(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError('%s anchor count changed: %d' % (label, count))
    source = source.replace(old, new, 1)


def replace_all_exact(old, new, expected, label):
    global source
    count = source.count(old)
    if count != expected:
        raise RuntimeError('%s anchor count changed: expected %d, found %d'
                           % (label, expected, count))
    source = source.replace(old, new)


def replace_text(text, old, new, label, expected=1):
    count = text.count(old)
    if count != expected:
        raise RuntimeError('%s anchor count changed: expected %d, found %d'
                           % (label, expected, count))
    return text.replace(old, new)


replace_all_exact('iteration1417-c092-two-slot-checkpoints',
                  'iteration1418-c092-original-b-load', 2,
                  'attempt run-directory metadata')
replace_all_exact('Iteration1417', 'Iteration1418', 15,
                  'iteration labels')
replace_all_exact('attempt18', 'attempt19', 5,
                  'attempt/output names')
replace_all_exact('RE-C092 r3/G5', 'RE-C092 r4/G5', 2,
                  'cycle metadata')
replace_all_exact("'iteration': 1417, 'cycle': 'RE-C092 r4/G5'",
                  "'iteration': 1418, 'cycle': 'RE-C092 r4/G5'", 2,
                  'iteration metadata')
replace_once(
    "BASE_HARNESS_PATH = ROOT / 'runs' / 'iteration1418-c092-original-b-load' / 'viewer_verify_attempt17.py'",
    "BASE_HARNESS_PATH = ROOT / 'runs' / 'iteration1417-c092-two-slot-checkpoints' / 'viewer_verify_attempt18.py'",
    'immediate base harness provenance')

replace_once(
    "        doc_b, bytes_b = save_selected('branch-b-slot2', 'save-branch-b-slot2', 2)\n",
    "        doc_b, bytes_b = save_selected('branch-b-slot2-original', 'save-branch-b-slot2', 2)\n",
    'immutable original B version identity')
replace_once("        run['branch_comparison'] = {\n",
            "        run['initial_branch_comparison'] = {\n",
            'preserve initial branch comparison separately')
replace_once(
    "            run['documents'][document_name] = {\n"
    "                'path': relative(path), 'size': len(blob),\n",
    "            run['documents'][document_name] = {\n"
    "                'version_identity': document_name,\n"
    "                'path': relative(path), 'size': len(blob),\n",
    'saved-document version identity')

replace_all_exact('select-slot2-before-writer-fault-after-reunion',
                  'select-slot2-before-original-B-load-after-reunion', 3,
                  'post-reunion selected-B load event labels')

helper_start_marker = (
    '        def load_selected(document_name, action, expected_slot, document, expected_files):\n')
helper_end_marker = '\n\n        expected_files = file_bytes()'
if source.count(helper_start_marker) != 1:
    raise RuntimeError('Load helper extraction anchor changed')
helper_start = source.index(helper_start_marker)
helper_end = source.index(helper_end_marker, helper_start)
load_helper = source[helper_start:helper_end]
source = source[:helper_start] + source[helper_end:]
load_helper = replace_text(
    load_helper,
    '        def load_selected(document_name, action, expected_slot, document, expected_files):\n',
    '        def load_selected(document_name, action, expected_slot, document, expected_files,\n'
    '                          loaded_document_identity=None):\n',
    'Load helper identity parameter')
load_helper = replace_text(
    load_helper,
    '            path = paths[expected_slot]\n',
    '            path = paths[expected_slot]\n'
    '            expected_payload = expected_files.get(expected_slot)\n'
    '            if expected_payload is None or path.read_bytes() != expected_payload:\n'
    "                raise AssertionError('%s expected document bytes are not the selected file'\n"
    '                                     % action)\n'
    '            expected_document_sha256 = hashlib.sha256(expected_payload).hexdigest()\n'
    "            if json.loads(expected_payload.decode('utf-8')) != document:\n"
    "                raise AssertionError('%s document identity does not match selected bytes'\n"
    '                                     % action)\n',
    'hash-bound Load precondition')
load_helper = replace_text(
    load_helper,
    "                'action': action, 'selected_slot': selected_slot(),\n"
    "                'path': relative(path), 'live_join': joined,\n",
    "                'action': action, 'selected_slot': selected_slot(),\n"
    "                'join_identity': document_name,\n"
    "                'loaded_document_identity': loaded_document_identity or document_name,\n"
    "                'loaded_document_sha256': expected_document_sha256,\n"
    "                'path': relative(path), 'live_join': joined,\n",
    'hash-bound Load event identity')

select_anchor = (
    "        click_selection(slot2_button,\n"
    "                        'select-slot2-before-original-B-load-after-reunion', 2)\n")
if source.count(select_anchor) != 1:
    raise RuntimeError('post-reunion selected-B insertion anchor changed')
source = source.replace(select_anchor,
                        load_helper.rstrip() + '\n\n' + select_anchor, 1)

old_original_load_route = (
    select_anchor +
    '        import rl5_checkpoint as checkpoint_module\n')
new_original_load_route = (
    "        click_selection(slot2_button,\n"
    "                        'select-slot2-before-original-B-load-after-reunion', 2)\n"
    '        original_b_files_before_load = file_bytes()\n'
    '        original_b_hash = hashlib.sha256(bytes_b).hexdigest()\n'
    '        if (original_b_files_before_load.get(1) != bytes_a\n'
    '                or original_b_files_before_load.get(2) != bytes_b):\n'
    "            raise AssertionError('original B Load precondition lost a saved slot version')\n"
    '        original_b_load_join = load_selected(\n'
    "            'branch-b-slot2-original-after-reunion',\n"
    "            'load-slot2-original-B-after-reunion', 2, doc_b,\n"
    "            original_b_files_before_load,\n"
    "            loaded_document_identity='branch-b-slot2-original')\n"
    "        original_b_load_event = run['events'][-1]\n"
    "        if (not original_b_load_join.get('equal')\n"
    "                or original_b_load_join['live']['policy_code'] != 1\n"
    "                or original_b_load_join['live']['policy_flag'] is not None\n"
    "                or tuple(original_b_load_join['live']['party_members'])\n"
    "                   != tuple(run['initial_roster'])\n"
    "                or original_b_load_event.get('loaded_document_identity')\n"
    "                   != 'branch-b-slot2-original'\n"
    "                or original_b_load_event.get('loaded_document_sha256') != original_b_hash):\n"
    "            raise AssertionError('ordinary post-reunion Load did not consume the immutable original code-1 B')\n"
    '        import rl5_checkpoint as checkpoint_module\n')
replace_once(old_original_load_route, new_original_load_route,
             'ordinary original-B Load before writer fault')

retry_start_marker = (
    "        doc_b, bytes_b = save_selected(\n"
    "            'branch-b-slot2', 'slot2-same-save-retry', 2)")
retry_end_marker = '\n\n        branch_files_before_restart = file_bytes()'
if source.count(retry_start_marker) != 1:
    raise RuntimeError('same-save retry block anchor changed')
retry_start = source.index(retry_start_marker)
retry_end = source.index(retry_end_marker, retry_start)
old_retry_block = source[retry_start:retry_end]
if ("run['joins']['branch-b-slot2'] = _live_join(ctx, doc_b)" not in old_retry_block
        or "'action': 'slot2-same-save-retry'" not in old_retry_block):
    raise RuntimeError('same-save retry block no longer has expected saved-version joins')
new_retry_block = """        retry_b_doc, retry_b_bytes = save_selected(
            'branch-b-slot2-retry-after-reunion', 'slot2-same-save-retry', 2)
        if paths[1].read_bytes() != slot1_before_fault:
            raise AssertionError('slot-2 retry changed the unselected slot 1 bytes')
        original_b_record = run['documents']['branch-b-slot2-original']
        retry_b_record = run['documents']['branch-b-slot2-retry-after-reunion']
        retry_b_hash = hashlib.sha256(retry_b_bytes).hexdigest()
        if (run['_saved_bytes'].get('branch-b-slot2-original') != bytes_b
                or original_b_record.get('version_identity') != 'branch-b-slot2-original'
                or original_b_record.get('sha256') != original_b_hash
                or retry_b_record.get('version_identity') != 'branch-b-slot2-retry-after-reunion'
                or retry_b_record.get('sha256') != retry_b_hash
                or original_b_record is retry_b_record):
            raise AssertionError('same-save retry overwrote or lost the immutable original B version')
        retry_b_join = run['joins']['branch-b-slot2-retry-after-reunion']
        if (not retry_b_join.get('equal')
                or retry_b_join['live']['policy_code'] != 1
                or retry_b_join['live']['policy_flag'] is not None
                or tuple(retry_b_join['live']['party_members']) != tuple(run['initial_roster'])):
            raise AssertionError('same-save retry did not preserve the reloaded code-1 B state')
        event_actions = [event.get('action') for event in run['events']]
        required_ordered_actions = (
            'load-slot2-original-B-after-reunion',
            'slot2-atomic-write-fault',
            'slot2-same-save-retry-published')
        if any(event_actions.count(action) != 1 for action in required_ordered_actions):
            raise AssertionError('original-B Load/fault/retry events are not unique')
        if not (event_actions.index(required_ordered_actions[0])
                < event_actions.index(required_ordered_actions[1])
                < event_actions.index(required_ordered_actions[2])):
            raise AssertionError('writer fault/retry did not follow ordinary Load of original B')
        run['events'].append({
            'action': 'slot2-same-save-retry', 'same_save_widget': id(save_button),
            'selected_slot': selected_slot(), 'path': relative(selected_path()),
            'original_b_identity': 'branch-b-slot2-original',
            'original_b_sha256': original_b_hash,
            'retry_b_identity': 'branch-b-slot2-retry-after-reunion',
            'sha256': retry_b_hash,
            'slot1_unchanged': paths[1].read_bytes() == slot1_before_fault,
            'retry_live_join': retry_b_join,
            'save_status': _status(ctx),
        })

        final_slot1_bytes = paths[1].read_bytes()
        final_slot2_bytes = paths[2].read_bytes()
        if final_slot1_bytes != bytes_a or final_slot2_bytes != retry_b_bytes:
            raise AssertionError('final branch comparison did not capture the actual saved A/retry-B files')
        final_slot1_document = json.loads(final_slot1_bytes.decode('utf-8'))
        final_slot2_document = json.loads(final_slot2_bytes.decode('utf-8'))
        final_slot1_sha256 = hashlib.sha256(final_slot1_bytes).hexdigest()
        final_slot2_sha256 = hashlib.sha256(final_slot2_bytes).hexdigest()
        final_slot1_record = run['documents']['branch-a-slot1']
        final_slot2_record = run['documents']['branch-b-slot2-retry-after-reunion']
        original_b_record = run['documents']['branch-b-slot2-original']
        if (final_slot1_document != doc_a
                or final_slot2_document != retry_b_doc
                or final_slot1_document != final_slot1_record['document']
                or final_slot2_document != final_slot2_record['document']):
            raise AssertionError('final checkpoint bytes do not decode to their recorded version identities')
        hashes_match_consumed_documents = (
            final_slot1_sha256 == final_slot1_record['sha256']
            and final_slot2_sha256 == final_slot2_record['sha256']
            and final_slot1_sha256 == hashlib.sha256(bytes_a).hexdigest()
            and final_slot2_sha256 == hashlib.sha256(retry_b_bytes).hexdigest())
        separate_version_identities = (
            original_b_record.get('version_identity') == 'branch-b-slot2-original'
            and final_slot2_record.get('version_identity') == 'branch-b-slot2-retry-after-reunion'
            and original_b_record is not final_slot2_record
            and 'branch-b-slot2-original' in run['_saved_bytes']
            and 'branch-b-slot2-retry-after-reunion' in run['_saved_bytes'])
        final_b_code = final_slot2_document['policies'].get(str(person_id))
        final_b_flag = final_slot2_document['policy_flags'].get(str(person_id))
        final_b_party = list(final_slot2_document['party_members'])
        run['branch_comparison'] = {
            'slot1_identity': 'branch-a-slot1',
            'slot2_identity': 'branch-b-slot2-retry-after-reunion',
            'slot1_sha256': final_slot1_sha256,
            'slot2_sha256': final_slot2_sha256,
            'slot1_document_sha256': final_slot1_record['sha256'],
            'slot2_document_sha256': final_slot2_record['sha256'],
            'hashes_match_consumed_documents': hashes_match_consumed_documents,
            'bytes_match_saved_versions': (
                final_slot1_bytes == bytes_a and final_slot2_bytes == retry_b_bytes),
            'original_b_identity': 'branch-b-slot2-original',
            'original_b_sha256': original_b_hash,
            'original_b_load_identity': original_b_load_event.get('loaded_document_identity'),
            'original_b_loaded_document_sha256': original_b_load_event.get(
                'loaded_document_sha256'),
            'original_b_load_join_equal': original_b_load_join.get('equal'),
            'original_b_hash_immutable': (
                run['_saved_bytes'].get('branch-b-slot2-original') == bytes_b
                and original_b_record.get('sha256') == original_b_hash),
            'original_b_loaded_after_reunion_before_writer_fault': True,
            'retry_b_identity': 'branch-b-slot2-retry-after-reunion',
            'retry_b_sha256': final_slot2_sha256,
            'separate_version_identities': separate_version_identities,
            'compared_before_restart': True,
            'documents_byte_distinct': final_slot1_bytes != final_slot2_bytes,
            'world_position_distinct': (
                final_slot1_document['world_position'] != final_slot2_document['world_position']),
            'camera_distinct': final_slot1_document['camera'] != final_slot2_document['camera'],
            'party_distinct': (
                final_slot1_document['party_members'] != final_slot2_document['party_members']),
            'policy_distinct': final_slot1_document['policies'] != final_slot2_document['policies'],
            'policy_flags_distinct': (
                final_slot1_document['policy_flags'] != final_slot2_document['policy_flags']),
            'session_overrides_distinct': (
                final_slot1_document['session_overrides']
                != final_slot2_document['session_overrides']),
            'session_overrides_a': final_slot1_document['session_overrides'],
            'session_overrides_b': final_slot2_document['session_overrides'],
            'branch_b_policy_code_after_retry': final_b_code,
            'branch_b_policy_flag_after_retry': final_b_flag,
            'branch_b_party_members_after_retry': final_b_party,
            'branch_a_walk': walk_a,
            'branch_b_walk': walk_b,
            'branch_b_camera_before_pan': list(camera_before_branch_b_pan),
            'branch_b_pan_result': list(branch_b_pan_result),
        }
        required_comparison_checks = (
            'hashes_match_consumed_documents', 'bytes_match_saved_versions',
            'original_b_hash_immutable', 'original_b_load_join_equal',
            'separate_version_identities', 'compared_before_restart',
            'documents_byte_distinct', 'world_position_distinct',
            'camera_distinct', 'party_distinct', 'policy_distinct',
            'policy_flags_distinct', 'session_overrides_distinct')
        if (not all(run['branch_comparison'].get(name) is True
                    for name in required_comparison_checks)
                or run['branch_comparison']['original_b_load_identity']
                   != 'branch-b-slot2-original'
                or run['branch_comparison']['original_b_loaded_document_sha256']
                   != original_b_hash
                or final_b_code != 1 or final_b_flag is not None
                or final_b_party != list(run['initial_roster'])):
            raise AssertionError('final A/B comparison is not hash-bound to the actual consumed branch documents')
        run['events'].append({
            'action': 'final-branch-comparison-before-restart',
            **run['branch_comparison'],
        })"""
source = source[:retry_start] + new_retry_block + source[retry_end:]

replace_once(
    "        join_a = load_selected('branch-a-slot1-after-restart',\n"
    "                               'load-slot1-after-restart', 1, doc_a, expected_files)\n",
    "        join_a = load_selected('branch-a-slot1-after-restart',\n"
    "                               'load-slot1-after-restart', 1, doc_a, expected_files,\n"
    "                               loaded_document_identity='branch-a-slot1')\n",
    'post-Restart A document identity')
replace_once(
    "        join_b = load_selected('branch-b-slot2-after-restart',\n"
    "                               'load-slot2-after-restart', 2, doc_b, expected_files)\n",
    "        join_b = load_selected('branch-b-slot2-after-restart',\n"
    "                               'load-slot2-after-restart', 2, retry_b_doc, expected_files,\n"
    "                               loaded_document_identity='branch-b-slot2-retry-after-reunion')\n",
    'post-Restart B loads the immutable retry version')

replace_once(
    "        click_button(load_button, 'same-load-slot2-retry-after-restoration')\n"
    "        retry_join = _live_join(ctx, doc_b)\n",
    "        click_button(load_button, 'same-load-slot2-retry-after-restoration')\n"
    "        restored_retry_sha256 = hashlib.sha256(slot2_bytes_before_corrupt).hexdigest()\n"
    "        if restored_retry_sha256 != run['documents'][\n"
    "                'branch-b-slot2-retry-after-reunion']['sha256']:\n"
    "            raise AssertionError('restored same-Load retry bytes do not match the saved retry version')\n"
    "        retry_join = _live_join(ctx, retry_b_doc)\n",
    'corrupt-load recovery joins the retry version')
replace_once(
    "            'path': relative(selected_path()), 'live_join': retry_join,\n"
    "            'slot_hashes_after': file_hashes(),\n",
    "            'path': relative(selected_path()), 'live_join': retry_join,\n"
    "            'loaded_document_identity': 'branch-b-slot2-retry-after-reunion',\n"
    "            'loaded_document_sha256': restored_retry_sha256,\n"
    "            'slot_hashes_after': file_hashes(),\n",
    'corrupt-load recovery identity/hash record')

replace_once(
    "        'slot2-same-save-retry-published',\n"
    "        'restart-with-both-slots-preserved',\n",
    "        'slot2-same-save-retry-published',\n"
    "        'load-slot2-original-B-after-reunion',\n"
    "        'final-branch-comparison-before-restart',\n"
    "        'restart-with-both-slots-preserved',\n",
    'required original-B load and final comparison events')
replace_once(
    "    required_joins = {\n"
    "        'branch-a-slot1', 'branch-b-slot2',\n"
    "        'branch-a-slot1-after-restart', 'branch-b-slot2-after-restart',\n",
    "    required_joins = {\n"
    "        'branch-a-slot1', 'branch-b-slot2-original',\n"
    "        'branch-b-slot2-original-after-reunion',\n"
    "        'branch-b-slot2-retry-after-reunion',\n"
    "        'branch-a-slot1-after-restart', 'branch-b-slot2-after-restart',\n",
    'required saved-version/live joins')

old_order_block = (
    "        select_fault_index, _ = indexed_event(\n"
    "            'select-slot2-before-original-B-load-after-reunion')\n"
    "        fault_index, _ = indexed_event('slot2-atomic-write-fault')\n"
    "        if not (select_b_index < order_b_index < walk_b_index < save_b_index\n"
    "                < pre_removal_index < code0_index < select_a_index\n"
    "                < remove_a_index < save_a_index < reunion_index\n"
    "                < reunion_walk_index < reunion_walk_boundary_index\n"
    "                < select_fault_index < fault_index):\n"
    "            raise AssertionError('%s did not earn/save B before A removal, reunion, settled walk and selected writer recovery' % route)\n")
new_order_block = (
    "        select_original_b_index, _ = indexed_event(\n"
    "            'select-slot2-before-original-B-load-after-reunion')\n"
    "        original_b_load_index, original_b_load_event = indexed_event(\n"
    "            'load-slot2-original-B-after-reunion')\n"
    "        fault_index, _ = indexed_event('slot2-atomic-write-fault')\n"
    "        retry_save_index, _ = indexed_event('slot2-same-save-retry-published')\n"
    "        final_comparison_index, final_comparison_event = indexed_event(\n"
    "            'final-branch-comparison-before-restart')\n"
    "        restart_index, _ = indexed_event('restart-with-both-slots-preserved')\n"
    "        fresh_index, _ = indexed_event(\n"
    "            'fresh-authored-play-walk-after-both-slot-restart-before-load')\n"
    "        load_a_index, load_a_event = indexed_event('load-slot1-after-restart')\n"
    "        load_b_index, load_b_event = indexed_event('load-slot2-after-restart')\n"
    "        if not (select_b_index < order_b_index < walk_b_index < save_b_index\n"
    "                < pre_removal_index < code0_index < select_a_index\n"
    "                < remove_a_index < save_a_index < reunion_index\n"
    "                < reunion_walk_index < reunion_walk_boundary_index\n"
    "                < select_original_b_index < original_b_load_index < fault_index\n"
    "                < retry_save_index < final_comparison_index < restart_index\n"
    "                < fresh_index < load_a_index < load_b_index):\n"
    "            raise AssertionError('%s did not load original B before the writer fault, compare final A/retry-B before Restart, then Load both branches' % route)\n"
    "        branch = current.get('branch_comparison', {})\n"
    "        if (original_b_load_event.get('loaded_document_identity')\n"
    "                != 'branch-b-slot2-original'\n"
    "                or original_b_load_event.get('loaded_document_sha256')\n"
    "                   != branch.get('original_b_sha256')\n"
    "                or not original_b_load_event.get('live_join', {}).get('equal')\n"
    "                or final_comparison_event.get('hashes_match_consumed_documents') is not True\n"
    "                or final_comparison_event.get('compared_before_restart') is not True\n"
    "                or load_a_event.get('loaded_document_identity') != 'branch-a-slot1'\n"
    "                or load_a_event.get('loaded_document_sha256') != branch.get('slot1_sha256')\n"
    "                or load_b_event.get('loaded_document_identity')\n"
    "                   != 'branch-b-slot2-retry-after-reunion'\n"
    "                or load_b_event.get('loaded_document_sha256') != branch.get('slot2_sha256')):\n"
    "            raise AssertionError('%s ordinary Load events are not bound to the original B and final saved A/retry-B hashes' % route)\n")
replace_once(old_order_block, new_order_block,
             'ordered original-B Load, retry, final comparison and post-Restart Loads')

replace_once(
    "        if (not branch.get('documents_byte_distinct')\n"
    "                or not branch.get('world_position_distinct')\n"
    "                or not branch.get('camera_distinct')\n"
    "                or not branch.get('party_distinct')\n"
    "                or not branch.get('policy_distinct')):\n"
    "            raise AssertionError('%s branch documents do not contain distinct supported state' % route)\n",
    "        if (not branch.get('documents_byte_distinct')\n"
    "                or not branch.get('world_position_distinct')\n"
    "                or not branch.get('camera_distinct')\n"
    "                or not branch.get('party_distinct')\n"
    "                or not branch.get('policy_distinct')\n"
    "                or not branch.get('policy_flags_distinct')\n"
    "                or not branch.get('session_overrides_distinct')\n"
    "                or branch.get('hashes_match_consumed_documents') is not True\n"
    "                or branch.get('bytes_match_saved_versions') is not True\n"
    "                or branch.get('original_b_hash_immutable') is not True\n"
    "                or branch.get('original_b_loaded_after_reunion_before_writer_fault') is not True\n"
    "                or branch.get('separate_version_identities') is not True\n"
    "                or branch.get('compared_before_restart') is not True\n"
    "                or branch.get('branch_b_policy_code_after_retry') != 1\n"
    "                or branch.get('branch_b_policy_flag_after_retry') is not None\n"
    "                or branch.get('branch_b_party_members_after_retry') != current.get('initial_roster')):\n"
    "            raise AssertionError('%s final branch documents are not distinct, hash-bound consumed versions with original-B preservation' % route)\n",
    'final branch comparison acceptance checks')

replace_once(
    "            'writer_replace_fault_after_temp_creation_and_same-save-retry': True,\n"
    "        },",
    "            'writer_replace_fault_after_temp_creation_and_same-save-retry': True,\n"
    "            'original_b_ordinary_load_after_reunion_before_writer_fault': all(\n"
    "                route_evidence[key]['branch_comparison'][\n"
    "                    'original_b_loaded_after_reunion_before_writer_fault']\n"
    "                for key in ('viewer-scale1', 'viewer-scale2')),\n"
    "            'writer_retry_has_separate_version_identity': all(\n"
    "                route_evidence[key]['branch_comparison']['separate_version_identities']\n"
    "                for key in ('viewer-scale1', 'viewer-scale2')),\n"
    "            'final_branch_comparison_hash_bound_before_restart': all(\n"
    "                route_evidence[key]['branch_comparison'][\n"
    "                    'hashes_match_consumed_documents']\n"
    "                and route_evidence[key]['branch_comparison']['compared_before_restart']\n"
    "                for key in ('viewer-scale1', 'viewer-scale2')),\n"
    "        },",
    'r4 branch-contract summary')
replace_once(
    "                for name in ('branch-a-slot1', 'branch-b-slot2')},\n",
    "                for name in ('branch-a-slot1', 'branch-b-slot2-original',\n"
    "                             'branch-b-slot2-retry-after-reunion')},\n",
    'summary hashes for original and retry B versions')

if source.count('iteration1417-c092-two-slot-checkpoints') != 1:
    raise RuntimeError('old run directory may remain only as immediate base-harness provenance')
if source.count('viewer_verify_attempt18.py') != 1:
    raise RuntimeError('attempt18 may remain only as immediate base-harness provenance')
if 'Iteration1417' in source or 'RE-C092 r3/G5' in source:
    raise RuntimeError('stale iteration/cycle metadata remains')
if 'branch-b-slot2\', \'slot2-same-save-retry' in source:
    raise RuntimeError('retry still aliases the immutable original-B identity')
if "_live_join(ctx, doc_b)" in source:
    raise RuntimeError('a later B Load/retry still compares against the overwritten original variable')
if 'load-slot2-original-B-after-reunion' not in source:
    raise RuntimeError('ordinary original-B Load insertion is missing')
if 'final-branch-comparison-before-restart' not in source:
    raise RuntimeError('hash-bound final comparison insertion is missing')

assert_writable_target(DEST, label='Iteration1418 C092 generated harness')
ast.parse(source, filename=str(DEST))
compile(source, str(DEST), 'exec')
DEST.write_text(source, encoding='utf-8', newline='\n')
print('generated', DEST.relative_to(PROJECT).as_posix())
print('base_sha256', hashlib.sha256(BASE.read_bytes()).hexdigest())
print('builder_sha256', hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
print('harness_sha256', hashlib.sha256(DEST.read_bytes()).hexdigest())
