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
from interaction import dialogue_for_level, dialogue_phrase_keys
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
    # Provenance-keyed SDB phrase checkpoint (heuristic selection): the sef
    # binding and phrase texts are PROVEN_STATIC, but WHICH key the native
    # VM selects is UNKNOWN — so this reports what the heuristic resolves,
    # marked as such, and never promotes it to the native selection contract.
    heuristic = {'selection': 'HEURISTIC — native node-handle->phrase-index link UNKNOWN; keys pinned by corpus provenance (0x40A2 speech, 0x1E01 reply), reply-key ambiguity (0x1E01 vs 0x3551) unresolved',
                 'entries': []}
    try:
        levels = Pak(data_dir / 'levels.pak')
        sdb = Pak(data_dir / 'sdb.pak')
        for speaker, key, text, heur in dialogue_phrase_keys(
                scripts, levels, sdb, scenario['port']['level']):
            heuristic['entries'].append({'speaker': speaker, 'key': hex(key),
                                        'text': text, 'heuristic': heur})
    except (OSError, KeyError, ValueError):
        pass
    return {'scenario': scenario['id'], 'scope': scenario['scope'],
            'derived_from': scenario['derived_from'],
            'native_checkpoint': native, 'port_checkpoint': {'dialogue_lines': lines,
                'scripts_pak_sha256': digest, 'backend': scenario['port']['backend'],
                'phrase_provenance': heuristic},
            'diff': compare_text(native['visible_text'], lines),
            'limitations': ['Coverage comparison only; native script selection/state not replayed.',
                            'No inferred text/VO pairing, speaker attribution or pixel alignment.',
                            'phrase_provenance keys are heuristic provenance, not the native selection contract.']}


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
