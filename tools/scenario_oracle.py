"""Replay the real startup-Kotar text-coverage checkpoint without native launch.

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
    native = scenario['native']['checkpoint']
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
    return {'scenario': scenario['id'], 'scope': scenario['scope'],
            'derived_from': scenario['derived_from'],
            'native_checkpoint': native, 'port_checkpoint': {'dialogue_lines': lines,
                'scripts_pak_sha256': digest, 'backend': scenario['port']['backend'],
                'phrase_provenance': phrase_provenance},
            'diff': compare_text(native['visible_text'], lines),
            'limitations': ['Coverage only: dialogue_lines still come from the .cs parser.',
                            'The type-12 observation covers this startup checkpoint, not the full dialogue VM/tree.',
                            'No speaker/text VO pairing or pixel alignment is inferred.']}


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
