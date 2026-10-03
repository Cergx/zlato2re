"""Validator for zlato2re evidence.

Beyond JSON well-formedness, this asserts the CONSISTENCY INVARIANTS that have been
violated repeatedly across iterations: supersession claims must not survive beside the
text they contradict, and the shape tally must sum to 24 with no type in two kinds.
Failures are loud, so a future supersession cannot silently leave contradictory prose
behind - this replaces a multi-turn manual grep-and-patch loop.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
EV = ROOT / 'evidence'
STATE = ROOT / 'AUTONOMOUS_RE_STATE.md'
SHAPE = 'host-reassembly-buffer-20261003.json'
TOTAL_LEAVES = 24

failures = []


def check(cond, msg):
    if not cond:
        failures.append(msg)


files = sorted(EV.glob('*.json'))
parsed = {}
for f in files:
    try:
        parsed[f.name] = json.loads(f.read_text(encoding='utf-8'))
    except Exception as e:
        failures.append(f'{f.name}: invalid JSON: {e}')

# 1. shape tally: every leaf in exactly one kind
if SHAPE in parsed:
    res = parsed[SHAPE].get('message_dispatcher', {}).get(
        'leaf_shape_classification', {}).get('results', {})
    if res:
        listed = {}
        for kind, v in res.items():
            if isinstance(v, dict):
                for t in v.get('types', []) or []:
                    listed.setdefault(t, []).append(kind)
        dupes = {t: k for t, k in listed.items() if len(k) > 1}
        check(not dupes, f'shape kinds overlap (a type must appear in exactly one kind): {dupes}')
        check(len(listed) == TOTAL_LEAVES,
              f'shape tally covers {len(listed)} types, expected {TOTAL_LEAVES}')
        for kind, v in res.items():
            if isinstance(v, dict) and v.get('types'):
                check(v.get('count') == len(v['types']),
                      f'{kind}: count {v.get("count")} != len(types) {len(v["types"])}')

# 2. no surviving "length-prefixed" claim ABOUT type 20, unless it negates/supersedes
if (EV / SHAPE).exists():
    blob = (EV / SHAPE).read_text(encoding='utf-8')
    for m in re.finditer(r'[^"]*length-prefixed[^"]*', blob, re.I):
        frag = m.group(0)
        low = frag.lower()
        if 'type 20' in low or '0x411554' in low:
            ok = any(k in low for k in ('not length-prefixed', 'recorded as', 'was wrong',
                                        'superseded', 'fixed-size'))
            check(ok, f'type 20 still described as length-prefixed: ...{frag[-110:]}')

# 3. the state file must carry the current tally, not a superseded one.
#    Lines that QUOTE a stale tally as an example are exempt via a leading marker.
if STATE.exists():
    for line in STATE.read_text(encoding='utf-8').split('\n'):
        if line.lstrip().startswith('#'):
            continue
        exempt = 'validator-example' in line or line.lstrip().startswith('>')
        if not exempt and re.search(r'\b19 FIXED\b', line):
            failures.append(f'state carries stale "19 FIXED": {line.strip()[:140]}')
        if not exempt and 'ARRAY (types 19, 21, 22, 23)' in line and 'ARRAY_CONSTANT' not in line:
            failures.append(f'state has unsplit ARRAY tally: {line.strip()[:140]}')

print(f'evidence files: {len(files)}')
print(f'failures: {len(failures)}')
for f in failures:
    print('  FAIL:', f)
sys.exit(1 if failures else 0)