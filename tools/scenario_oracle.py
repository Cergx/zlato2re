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
sys.path.insert(0, str(ROOT / 'replay'))
from interaction import dialogue_for_level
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
    pak = Pak(data_dir / 'scripts.pak')
    digest = hashlib.sha256(pak.data).hexdigest()
    if digest != scenario['port']['scripts_pak_sha256']:
        raise ValueError('scenario resource identity mismatch')
    lines = dialogue_for_level(pak, scenario['port']['level'])
    return {'scenario': scenario['id'], 'scope': scenario['scope'],
            'derived_from': scenario['derived_from'],
            'native_checkpoint': native, 'port_checkpoint': {'dialogue_lines': lines,
                'scripts_pak_sha256': digest, 'backend': scenario['port']['backend']},
            'diff': compare_text(native['visible_text'], lines),
            'limitations': ['Coverage comparison only; native script selection/state not replayed.',
                            'No inferred text/VO pairing, speaker attribution or pixel alignment.']}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--scenario', type=Path, default=ROOT / 'evidence/scenarios/startup-kotar.json')
    ap.add_argument('--data', type=Path, default=ROOT / 'runtime/original-game/Data')
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    out = args.output.resolve()
    if not out.is_relative_to(ROOT) or out.is_relative_to(ROOT / 'reference'):
        raise ValueError('output must be in project, outside reference')
    result = run(json.loads(args.scenario.read_text(encoding='utf-8')), args.data)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(result['diff'], ensure_ascii=False))
    # A recorded known gap is a valid observation, not a fidelity PASS.
    return 0 if result['diff']['classification'] == 'EXACT' else 1


if __name__ == '__main__':
    sys.exit(main())
