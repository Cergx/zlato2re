"""Replay observed startup-Kotar type-12 checkpoints without native launch.

This reports coverage gaps, not equivalent dialogue-VM execution or pixel fidelity.
Native inputs/screenshots/cleanup remain attributed to the recorded run.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'replay'))
sys.path.insert(0, str(ROOT / 'tools'))
from automation.host_paths import resolve_host_path
from interaction import (dialogue_for_level, dialogue_phrase_keys,
                         type12_dialogue_keys)
from pak_reader import Pak


def compare_text(native, port):
    """Multiplicity-aware exact text coverage; whitespace wrapping is ignored."""
    expected = Counter(' '.join(line.split()) for line in native)
    actual = Counter(' '.join(line.split()) for line in port)
    if not expected or any(not line for line in expected):
        raise ValueError('native checkpoint must contain observable text')
    missing = list((expected - actual).elements())
    extra = list((actual - expected).elements())
    return {'classification': 'EXACT' if not missing and not extra else 'CONTENT_GAP',
            'missing_current': missing, 'extra_current': extra,
            'matched_count': sum((expected & actual).values()),
            'native_count': sum(expected.values()), 'port_count': sum(actual.values())}


def run(scenario, data_dir):
    native_root = scenario['native']
    native = native_root['checkpoint']
    screenshot = (ROOT / native['screenshot']).resolve()
    if not screenshot.is_relative_to(ROOT):
        raise ValueError('screenshot outside project')
    if hashlib.sha256(screenshot.read_bytes()).hexdigest() != native['screenshot_sha256']:
        raise ValueError('native screenshot identity mismatch')
    scripts = Pak(data_dir / 'scripts.pak')
    digest = hashlib.sha256(scripts.data).hexdigest()
    if digest != scenario['port']['scripts_pak_sha256']:
        raise ValueError('scenario resource identity mismatch')
    lines = dialogue_for_level(scripts, scenario['port']['level'])
    record_data = scenario['native']['type12_record']
    record = (bytes.fromhex(record_data['record_prefix_hex'])
              + bytes.fromhex(record_data['reply_entries_hex']))
    phrase_key, reply_keys = type12_dialogue_keys(record)
    selected_reply_key = int(record_data['selected_reply_key'], 0)
    if selected_reply_key not in reply_keys:
        raise ValueError('selected reply is absent from the native record')
    transition = record_data['selection_transition']
    if transition['transition_verified'] is not True:
        raise ValueError('native reply transition was not verified')
    transition_screenshot = (ROOT / transition['screenshot']).resolve()
    if not transition_screenshot.is_relative_to(ROOT):
        raise ValueError('selection screenshot outside project')
    transition_sha = hashlib.sha256(transition_screenshot.read_bytes()).hexdigest()
    if transition_sha != transition['screenshot_sha256']:
        raise ValueError('native selection screenshot identity mismatch')
    levels = Pak(data_dir / 'levels.pak')
    sdb = Pak(data_dir / 'sdb.pak')
    entries = [{'speaker': speaker, 'key': hex(key), 'text': text,
                'heuristic': heuristic}
               for speaker, key, text, heuristic in dialogue_phrase_keys(
                   levels, sdb, scenario['port']['level'], record)]
    if not entries:
        raise ValueError('native type-12 record did not resolve to Kotar')
    phrase_provenance = {
        'selection': ('PROVEN_RUNTIME: the initial Kotar record carries '
                      '%s and one reply %s; the gated post-selection '
                      'transition confirms that reply.' %
                      (hex(phrase_key), hex(selected_reply_key))),
        'record': {
            'source': record_data['source'],
            'phrase_key': hex(phrase_key),
            'reply_count': len(reply_keys),
            'reply_keys': [hex(key) for key in reply_keys],
            'selected_reply_key': hex(selected_reply_key)},
        'selection_transition': {
            'verified': True,
            'screenshot': transition['screenshot'],
            'screenshot_sha256': transition_sha},
        'entries': entries}
    result = {'scenario': scenario['id'], 'scope': scenario['scope'],
              'derived_from': scenario['derived_from'], 'native_checkpoint': native,
              'port_checkpoint': {'dialogue_lines': lines,
                  'scripts_pak_sha256': digest, 'backend': scenario['port']['backend'],
                  'phrase_provenance': phrase_provenance},
              'diff': compare_text(native['visible_text'], lines)}
    followup = native_root.get('followup_checkpoint')
    if followup is not None:
        followup_screenshot = (ROOT / followup['screenshot']).resolve()
        if not followup_screenshot.is_relative_to(ROOT):
            raise ValueError('follow-up screenshot outside project')
        if hashlib.sha256(followup_screenshot.read_bytes()).hexdigest() != followup['screenshot_sha256']:
            raise ValueError('follow-up screenshot identity mismatch')
        followup_data = followup['type12_record']
        followup_record = (bytes.fromhex(followup_data['record_prefix_hex'])
                           + bytes.fromhex(followup_data['reply_entries_hex']))
        followup_phrase, followup_replies = type12_dialogue_keys(followup_record)
        selected_followup = int(followup_data['selected_reply_key'], 0)
        if selected_followup not in followup_replies:
            raise ValueError('selected follow-up reply is absent from the native record')
        if (followup_phrase != int(followup_data['phrase_key'], 0)
                or [hex(key) for key in followup_replies] != followup_data['reply_keys_offered']):
            raise ValueError('follow-up type-12 metadata disagrees with its record bytes')
        transition = followup_data['selection_transition']
        if transition['transition_verified'] is not True:
            raise ValueError('follow-up native reply transition was not verified')
        transition_screenshot = (ROOT / transition['screenshot']).resolve()
        if not transition_screenshot.is_relative_to(ROOT):
            raise ValueError('follow-up transition screenshot outside project')
        transition_sha = hashlib.sha256(transition_screenshot.read_bytes()).hexdigest()
        if transition_sha != transition['screenshot_sha256']:
            raise ValueError('follow-up transition screenshot identity mismatch')
        next_data = followup_data['next_record_after_selection']
        next_record = (bytes.fromhex(next_data['record_prefix_hex'])
                       + bytes.fromhex(next_data['reply_entries_hex']))
        next_phrase, next_replies = type12_dialogue_keys(next_record)
        if (next_phrase != int(next_data['phrase_key'], 0)
                or [hex(key) for key in next_replies] != next_data['reply_keys_offered']
                or next_data.get('selected_reply_key') is not None):
            raise ValueError('post-selection record metadata disagrees with its captured bytes')
        followup_entries = [
            {'speaker': speaker, 'key': hex(key), 'text': text, 'heuristic': heuristic}
            for speaker, key, text, heuristic in dialogue_phrase_keys(
                levels, sdb, scenario['port']['level'], followup_record)]
        if not followup_entries:
            raise ValueError('follow-up type-12 record did not resolve to Kotar')
        followup_provenance = {
            'selection': ('PROVEN_RUNTIME: the stage-1 record offered '
                          '%s; the gated DRAG selected %s and a distinct next '
                          'record was captured at both Client.dll sites.' %
                          (', '.join(hex(key) for key in followup_replies),
                           hex(selected_followup))),
            'record': {
                'source': followup_data['source'],
                'phrase_key': hex(followup_phrase),
                'reply_count': len(followup_replies),
                'reply_keys': [hex(key) for key in followup_replies],
                'selected_reply_key': hex(selected_followup)},
            'selection_transition': {
                'verified': True,
                'screenshot': transition['screenshot'],
                'screenshot_sha256': transition_sha},
            'next_record_after_selection': {
                'source': next_data['source'],
                'phrase_key': hex(next_phrase),
                'reply_count': len(next_replies),
                'reply_keys': [hex(key) for key in next_replies],
                'selected_reply_key': None},
            'entries': followup_entries}
        result['followup_checkpoint'] = {
            'native_checkpoint': followup,
            'port_checkpoint': {
                'backend': scenario['port']['backend'],
                'phrase_provenance': followup_provenance},
            'diff': compare_text(followup['visible_text'], lines)}
        page_progression = followup.get('dialogue_page_progression')
        if page_progression is not None:
            page_data = page_progression['type12_record']
            page_record = (bytes.fromhex(page_data['record_prefix_hex'])
                           + bytes.fromhex(page_data['reply_entries_hex']))
            page_phrase, page_replies = type12_dialogue_keys(page_record)
            if (page_phrase != int(page_data['phrase_key'], 0)
                    or [hex(key) for key in page_replies] != page_data['reply_keys_offered']
                    or page_data.get('selected_reply_key') is not None):
                raise ValueError('page-progression metadata disagrees with its unselected type-12 record')
            if (page_data.get('same_record_pointer_at_both_sites') is not True
                    or {site['address'] for site in page_data['sites']}
                    != {'0x120c706c', '0x120a0f9c'}):
                raise ValueError('page-progression record was not gated at both Client.dll sites')

            control = page_progression['control']
            sequence = control['scroll_sequence']
            if (len(sequence) != control['clicks_to_first_visible_reply']
                    or control.get('unchanged_type12_record_during_scroll') is not True
                    or any(step.get('type12_hits') != 0
                           or step.get('changed_ratio', 0) <= 0
                           for step in sequence)):
                raise ValueError('dialogue page-control sequence lacks a clean visual-only progression')
            screen_refs = [page_progression['initial_screen']]
            screen_refs.extend({'screenshot': step['after_screenshot'],
                                'sha256': step['sha256']} for step in sequence)
            screen_refs.extend([
                control['reply_not_visible_after_six_clicks'],
                {'screenshot': page_progression['visible_reply']['screenshot'],
                 'sha256': page_progression['visible_reply']['screenshot_sha256']}])
            for screen_ref in screen_refs:
                page_screenshot = (ROOT / screen_ref['screenshot']).resolve()
                if not page_screenshot.is_relative_to(ROOT):
                    raise ValueError('page-progression screenshot outside project')
                if hashlib.sha256(page_screenshot.read_bytes()).hexdigest() != screen_ref['sha256']:
                    raise ValueError('page-progression screenshot identity mismatch')

            visible_reply = page_progression['visible_reply']
            visible_key = int(visible_reply['key'], 0)
            if visible_key not in page_replies:
                raise ValueError('visible page reply is absent from the native record')
            if (visible_reply['rendered_line'] not in page_progression['visible_text']
                    or not visible_reply['rendered_line'].endswith(visible_reply['text'])):
                raise ValueError('visible reply line does not match the recorded text')
            page_entries = [
                {'speaker': speaker, 'key': hex(key), 'text': text,
                 'heuristic': heuristic}
                for speaker, key, text, heuristic in dialogue_phrase_keys(
                    levels, sdb, scenario['port']['level'], page_record)]
            entries_by_key = {entry['key']: entry for entry in page_entries}
            visible_entry = entries_by_key.get(hex(visible_key))
            if (visible_entry is None or visible_entry['text'] != visible_reply['text']
                    or visible_entry['heuristic']):
                raise ValueError('visible page reply text is not record-backed SDB text')
            phrase_entry = entries_by_key.get(hex(page_phrase))
            if (phrase_entry is None or phrase_entry['heuristic']
                    or page_progression['visible_text'][0] not in phrase_entry['text']):
                raise ValueError('visible paragraph fragment is absent from record-backed SDB text')
            other_reply = page_progression['other_offered_reply']
            if (int(other_reply['key'], 0) not in page_replies
                    or other_reply['visible_in_captured_screen'] is not False
                    or other_reply['selected'] is not False):
                raise ValueError('other offered page reply was misclassified')
            attempt = page_progression['selection_attempt']
            if (attempt['status'] != 'FAILED_BEFORE_INPUT'
                    or attempt['inputs_sent'] != 0 or attempt['gates_passed']
                    or attempt['error'] != 'RuntimeError: could not focus the disposable GX-Class window'):
                raise ValueError('stage-2 selection attempt does not preserve the focus-gate failure')
            replication = page_progression.get('replication_check')
            if replication is not None:
                replication_manifest_path = (ROOT / replication['run_manifest']).resolve()
                if not replication_manifest_path.is_relative_to(ROOT):
                    raise ValueError('replication run manifest outside project')
                replication_manifest = json.loads(
                    replication_manifest_path.read_text(encoding='utf-8'))
                gate = replication_manifest.get('manual_stage2_selection_gate', {})
                observed = gate.get('record', {})
                observed_record = observed.get('record', {})
                replication_keys = [hex(key) for key in page_replies]
                if (replication['run_id'] != replication_manifest_path.parent.name
                        or replication_manifest.get('status') != 'STOPPED_AT_MANUAL_VISUAL_GATE'
                        or replication.get('visible_reply_in_screenshot') is not False
                        or gate.get('status') != 'REJECTED_VISUAL_GATE'
                        or gate.get('visible_in_screenshot') is not False
                        or gate.get('approval_file_created') is not False
                        or gate.get('selection_input_sent') is not False
                        or replication.get('selection_input_sent') is not False
                        or replication.get('manual_gate_status') != 'REJECTED_VISUAL_GATE'
                        or replication_manifest.get('foreground_gate') is not True
                        or replication.get('same_record_pointer_at_both_sites') is not True
                        or replication.get('selected_reply_key') is not None
                        or observed.get('same_record_pointer') is not True
                        or set(observed.get('sites', []))
                        != {'0x120c706c', '0x120a0f9c'}
                        or observed_record.get('record_ptr') != page_data['record_ptr']
                        or observed_record.get('record_prefix_hex') != page_data['record_prefix_hex']
                        or observed_record.get('reply_entries_hex') != page_data['reply_entries_hex']
                        or observed_record.get('phrase_u32') != hex(page_phrase)
                        or observed_record.get('reply_keys_u32') != replication_keys
                        or observed_record.get('reply_count') != len(page_replies)
                        or replication.get('record_ptr') != page_data['record_ptr']
                        or replication.get('phrase_key') != hex(page_phrase)
                        or replication.get('reply_keys_offered') != replication_keys):
                    raise ValueError('replication gate or record disagrees with the stage-two checkpoint')
                if (gate.get('screenshot') != replication.get('screenshot')
                        or gate.get('screenshot_sha256') != replication.get('screenshot_sha256')):
                    raise ValueError('replication screenshot disagrees with the withheld manual gate')

                page_control = replication_manifest.get('dialogue_page_control', {})
                additional = page_control.get('additional_scrolls', [])
                after_refs = [page_control.get('after_gate', {})]
                after_refs.extend(step.get('after_gate', {}) for step in additional)
                scroll_inputs = [
                    item for item in replication_manifest.get('inputs', [])
                    if item.get('step') == 'stage2-dialogue-scroll-down'
                    or item.get('step', '').startswith('stage2-dialogue-scroll-down-')]
                if (len(after_refs) != replication.get('scroll_count')
                        or len(scroll_inputs) != replication.get('scroll_count')
                        or [step.get('scroll_number') for step in additional]
                        != list(range(2, len(additional) + 2))
                        or page_control.get('branch_selection_sent') is not False
                        or page_control.get('selected_reply_key') is not None
                        or page_control.get('type12_hits_after_input') != []
                        or page_control.get('record_groups_after_input') != []
                        or page_control.get('debugger_errors') != []
                        or any(step.get('type12_hits') != []
                               or step.get('record_groups') != []
                               or step.get('debugger_errors') != []
                               or step.get('pixel_delta', {}).get('changed_ratio', 0) <= 0
                               for step in additional)):
                    raise ValueError('replication scroll sequence lacks seven clean, unselected gates')
                for screen_ref in after_refs:
                    screen_path = (ROOT / screen_ref['screenshot']).resolve()
                    if not screen_path.is_relative_to(ROOT):
                        raise ValueError('replication scroll screenshot outside project')
                    if (screen_ref.get('passed') is not True
                            or hashlib.sha256(screen_path.read_bytes()).hexdigest()
                            != screen_ref.get('sha256')):
                        raise ValueError('replication scroll screenshot identity mismatch')
                if (after_refs[-1].get('screenshot') != replication['screenshot']
                        or after_refs[-1].get('sha256') != replication['screenshot_sha256']):
                    raise ValueError('replication final screen is not the failed visual gate')

                recovery = replication_manifest.get('interrupted_run_recovery', {})
                cleanup = {
                    'hkcu_restored': replication_manifest.get('hkcu_restored'),
                    'disposable_reset_after': replication_manifest.get('disposable_reset_after'),
                    'baseline_hashes_match': recovery.get('baseline_hashes_match_after_reset'),
                    'external_writes': recovery.get('external_writes'),
                    'no_disposable_orphans': replication_manifest.get('no_disposable_orphans'),
                    'configured_inputs_unchanged':
                        replication_manifest.get('input_integrity_unchanged'),
                }
                if (cleanup['hkcu_restored'] is not True
                        or cleanup['disposable_reset_after'] is not True
                        or cleanup['baseline_hashes_match'] is not True
                        or cleanup['external_writes'] is not False
                        or cleanup['no_disposable_orphans'] is not True
                        or not all(cleanup['configured_inputs_unchanged'].get(key) is True
                                   for key in ('authoritative_zlato2',
                                               'authoritative_dxwnd', 'legacy_zlato2'))):
                    raise ValueError('replication cleanup or configured-input integrity failed')
                replication_result = {
                    'run_id': replication['run_id'],
                    'screenshot': replication['screenshot'],
                    'screenshot_sha256': replication['screenshot_sha256'],
                    'scroll_count': len(scroll_inputs),
                    'visible_reply_in_screenshot': False,
                    'record_ptr': observed_record['record_ptr'],
                    'phrase_key': hex(page_phrase),
                    'reply_keys_offered': replication_keys,
                    'same_record_pointer_at_both_sites': True,
                    'manual_gate_status': gate['status'],
                    'foreground_gate_passed': True,
                    'selection_input_sent': False,
                    'cleanup': cleanup,
                }
            else:
                replication_result = None

            result['followup_checkpoint']['dialogue_page_progression'] = {
                'native_screen': {
                    'initial_screen': page_progression['initial_screen'],
                    'scroll_sequence': sequence,
                    'visible_text': page_progression['visible_text'],
                    'visible_reply': visible_reply,
                    'other_offered_reply': other_reply,
                },
                'port_checkpoint': {
                    'record': {
                        'source': page_data['source'],
                        'phrase_key': hex(page_phrase),
                        'reply_count': len(page_replies),
                        'reply_keys': [hex(key) for key in page_replies],
                        'selected_reply_key': None,
                    },
                    'sdb_entries': page_entries,
                },
                'selection_attempt': attempt,
                'replication_check': replication_result,
                'diff': compare_text(page_progression['visible_text'], lines),
            }
    result['limitations'] = [
        'Coverage only: dialogue_lines still come from the .cs parser.',
        'The type-12 observation covers the initial checkpoint, two selected replies, the next records, one visible but unselected page reply, and a repeat route where that reply was not visible; not the full dialogue VM/tree.',
        'No speaker/text VO pairing or pixel alignment is inferred.']
    return result


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--scenario', type=Path, default=ROOT / 'evidence/scenarios/startup-kotar.json')
    ap.add_argument('--data', type=Path, default=None)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    out = args.output.resolve()
    if not out.is_relative_to(ROOT) or out.is_relative_to(ROOT / 'reference'):
        raise ValueError('output must be in project, outside reference')
    data_dir = args.data if args.data is not None else resolve_host_path('pak_data_dir', must_exist=True)
    result = run(json.loads(args.scenario.read_text(encoding='utf-8')), data_dir)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result['diff'], ensure_ascii=False))
    # A recorded known gap is a valid observation, not a fidelity PASS.
    return 0 if result['diff']['classification'] == 'EXACT' else 1


if __name__ == '__main__':
    sys.exit(main())
